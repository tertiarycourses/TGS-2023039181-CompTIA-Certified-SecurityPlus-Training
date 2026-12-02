// The simulation engine for the TGS-2023039181 Lab Simulator.
// Every lab runs fully in the browser on the same synthetic Northstar Retail Group data as the
// Python labs. Nothing is sent anywhere: no API key, no network calls except loading this site's own files.
//
// A lab (sims/lab-NN.js) exports a default object:
//   { id, scene?, panelTitle?, async run(s, H) -> { final, compare?, checks } }
// and drives the page through the session `s`:
//   s.log(text, kind?)        one console line; kind: "note" | "turn" | "flow" | "good" | "bad" | "result" | "error"
//   s.phase(title)            a section header in the console; activates the matching scenario-board lane
//   s.show(stageId, text, state)  update a scenario-board stage; state: "hot" | "done" | "good" | "bad"
//   s.panel(text)             replace the "being applied now" panel (the rule set, config or record in force)
//   await s.wait(ms)          pacing, scaled by the speed control; throws if the learner pressed Stop
//   await s.pause({ title, outcome, next })   stop between the trap and the fix until the learner presses Proceed
//   s.trace                   push { phase, label, outcome, good } rows; the page lists them as "step by step"
// and the helpers `H` below.
//
// SECURITY: lab text is untrusted. Labs deliberately log attack payloads (e.g. <img onerror=...> in Lab 7),
// so the page must only ever insert s.log / s.show / s.panel / result text as textContent or escaped HTML -
// never as raw innerHTML.

export function makeSession(opts = {}) {
  const s = {
    stopped: false,
    speed: opts.speed ?? 1,
    trace: [],
    log: opts.log || (() => {}),
    phase(title) { s.log(`\n== ${title}`, "note"); s.onPhase?.(title); s.trace.push({ phase: title, header: true }); },
    show: (id, text, state) => s.onShow?.(id, text, state),
    panel: (text) => s.onPanel?.(text),
    async wait(ms) {
      if (s.stopped) throw new Error("Stopped.");
      const t = Math.max(0, ms * (s.speed || 0));
      if (t) await new Promise((r) => setTimeout(r, t));
      if (s.stopped) throw new Error("Stopped.");
    },
    pause: opts.pause || (async () => {}),
    load: opts.load || ((path) => fetch(path).then((r) => { if (!r.ok) throw new Error(`Could not load ${path} (${r.status})`); return r.text(); })),
  };
  return s;
}

// ---------------------------------------------------------------- helpers (H)
const enc = new TextEncoder();
const hex = (buf) => [...new Uint8Array(buf)].map((b) => b.toString(16).padStart(2, "0")).join("");
const subtle = () => globalThis.crypto?.subtle || null;

export const H = {
  // Real cryptography through the browser's WebCrypto API.
  async sha256(text) { return hex(await subtle().digest("SHA-256", typeof text === "string" ? enc.encode(text) : text)); },
  // HMAC-SHA256. The key is UTF-8 text by default; pass { keyHex: true } for a hex key (Python bytes.fromhex).
  async hmac(key, text, opts = {}) {
    const raw = opts.keyHex ? new Uint8Array(key.match(/../g).map((h) => parseInt(h, 16))) : enc.encode(key);
    const k = await subtle().importKey("raw", raw, { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
    return hex(await subtle().sign("HMAC", k, enc.encode(text)));
  },
  randomHex(bytes = 16) { const a = new Uint8Array(bytes); globalThis.crypto.getRandomValues(a); return hex(a); },
  // CSV with quoted fields -> array of objects keyed by the header row.
  csv(text) {
    const rows = []; let row = [], f = "", q = false;
    const t = String(text).replace(/\r\n?/g, "\n");
    for (let i = 0; i < t.length; i++) {
      const c = t[i];
      if (q) { if (c === '"') { if (t[i + 1] === '"') { f += '"'; i++; } else q = false; } else f += c; }
      else if (c === '"') q = true;
      else if (c === ",") { row.push(f); f = ""; }
      else if (c === "\n") { row.push(f); rows.push(row); row = []; f = ""; }
      else f += c;
    }
    if (f !== "" || row.length) { row.push(f); rows.push(row); }
    const [hdr, ...body] = rows.filter((r) => r.some((x) => x.trim() !== ""));
    return body.map((r) => Object.fromEntries(hdr.map((h, i) => [h.trim(), (r[i] ?? "").trim()])));
  },
  async loadCSV(s, path) { return H.csv(await s.load(path)); },
  async loadJSON(s, path) { return JSON.parse(await s.load(path)); },
  async loadText(s, path) { return s.load(path); },
  // IPv4 helpers for network labs.
  ip2n(ip) { return ip.split(".").reduce((a, o) => (a * 256) + Number(o), 0); },
  inCidr(ip, cidr) { const [base, bits] = cidr.split("/"); const m = bits === "0" ? 0 : (2 ** 32 - 2 ** (32 - Number(bits))); return (H.ip2n(ip) & m) >>> 0 === (H.ip2n(base) & m) >>> 0; },
  // CVSS 3.1 base score from a vector string (AV/AC/PR/UI/S/C/I/A).
  cvss31(vector) {
    const v = Object.fromEntries(vector.replace(/^CVSS:3\.1\//, "").split("/").map((p) => p.split(":")));
    const W = { AV: { N: 0.85, A: 0.62, L: 0.55, P: 0.2 }, AC: { L: 0.77, H: 0.44 }, UI: { N: 0.85, R: 0.62 }, CIA: { H: 0.56, L: 0.22, N: 0 } };
    const changed = v.S === "C";
    const PR = { N: 0.85, L: changed ? 0.68 : 0.62, H: changed ? 0.5 : 0.27 }[v.PR];
    const iss = 1 - (1 - W.CIA[v.C]) * (1 - W.CIA[v.I]) * (1 - W.CIA[v.A]);
    const impact = changed ? 7.52 * (iss - 0.029) - 3.25 * Math.pow(iss - 0.02, 15) : 6.42 * iss;
    const expl = 8.22 * W.AV[v.AV] * W.AC[v.AC] * PR * W.UI[v.UI];
    if (impact <= 0) return 0;
    const roundup = (x) => { const i = Math.round(x * 100000); return i % 10000 === 0 ? i / 100000 : (Math.floor(i / 10000) + 1) / 10; };
    return roundup(changed ? Math.min(1.08 * (impact + expl), 10) : Math.min(impact + expl, 10));
  },
  pad: (t, n) => String(t).padEnd(n).slice(0, Math.max(n, String(t).length)),
  money: (x) => "S$" + Math.round(x).toLocaleString("en-SG"),
  pct: (x, d = 0) => (100 * x).toFixed(d) + "%",
};
