// Lab 3 · SY0-801 1.3 · A hash anyone can recompute: plain-hash manifest vs HMAC on the nightly price file.
// Real WebCrypto SHA-256 and HMAC-SHA256 over the synthetic store price file
// labs/resources/lab03/price_transfer/outbound/prices_S03_20261119.csv.
// The trap: the manifest lists only SHA-256 digests, so an attacker who alters the file simply recomputes
// the digest. The fix: the manifest also carries an HMAC that only key holders can produce.
// (The full lab works on all three stores, the real manifests, a signature and certificates; this simulation
// uses its own demonstration key and its own tampering, so it does not reveal the lab's findings.)

const DATA = "sims/data/lab03/";
const FILE = "prices_S03_20261119.csv";
const SHARED_KEY = "sim-demo-key-LEGACY01-and-stores";   // demonstration only - not the lab's key
const ATTACKER_GUESS = "northstar2026";                    // the attacker does not hold the shared key
const enc = new TextEncoder();

// The files are published with LF line endings; normalise in case a checkout converted them to CRLF.
const lf = (t) => t.replace(/\r\n?/g, "\n");
// Canonical JSON with sorted keys - the same bytes Python's json.dumps(sort_keys=True, separators=(",",":")) gives.
function canon(v) {
  if (Array.isArray(v)) return "[" + v.map(canon).join(",") + "]";
  if (v && typeof v === "object") return "{" + Object.keys(v).sort().map((k) => JSON.stringify(k) + ":" + canon(v[k])).join(",") + "}";
  return JSON.stringify(v);
}
const short = (h) => h.slice(0, 16) + "…" + h.slice(-8);

export default {
  id: 3,
  panelTitle: "The manifest the store receives with tonight's price file",
  scene: {
    title: "One altered price, two kinds of manifest",
    caption: "In both lanes an attacker on the transfer path changes one price and rewrites the manifest. Only the HMAC lane can tell.",
    lanes: [
      { key: "hash", label: "Plain-hash manifest", sub: "SHA-256 digests only", tone: "trap", on: /plain/i, stages: [
        { id: "h-send", icon: "📤", t: "LEGACY01 sends", s: "file + digest" },
        { id: "h-tamper", icon: "✏️", t: "Price altered", s: "one line changed" },
        { id: "h-naive", icon: "🔁", t: "Digest recomputed", s: "attacker updates the manifest", diff: true },
        { id: "h-store", icon: "🏪", t: "Store verifies", s: "file digest = manifest?" },
        { id: "h-out", icon: "🏁", t: "Outcome", s: "accepted or rejected", out: true } ] },
      { key: "mac", label: "HMAC-protected manifest", sub: "HMAC-SHA256 with a shared key", tone: "fix", on: /hmac/i, stages: [
        { id: "m-send", icon: "📤", t: "LEGACY01 sends", s: "file + digest + HMAC" },
        { id: "m-tamper", icon: "✏️", t: "Price altered", s: "the same change" },
        { id: "m-forge", icon: "🔁", t: "Manifest rewritten", s: "digest yes, HMAC? no key", diff: true },
        { id: "m-store", icon: "🏪", t: "Store verifies", s: "HMAC first, then digests" },
        { id: "m-out", icon: "🏁", t: "Outcome", s: "accepted or rejected", out: true } ] },
    ],
  },

  async run(s, H) {
    const original = lf(await H.loadText(s, DATA + "price_transfer/outbound/" + FILE));
    const hadCR = /\r/.test(original);
    const lines = original.split("\n");
    const target = lines.findIndex((l) => /,101044,/.test(l));         // robot vacuum line
    const before = lines[target];
    const altered = lines.map((l, i) => (i === target ? l.replace(/,699\.00,/, ",69.90,") : l)).join("\n");
    const digestOrig = await H.sha256(original);
    const digestAlt = await H.sha256(altered);
    const manifestFor = (text, digest) => ({ transfer: "LEGACY01 nightly store price files", transfer_date: "2026-11-19",
      files: [{ name: FILE, bytes: enc.encode(text).length, sha256: digest }] });

    // ---------------------------------------------------------------- trap
    s.phase("Method 1: plain-hash manifest (SHA-256 digests only)");
    const mPlain = manifestFor(original, digestOrig);
    s.panel(JSON.stringify(mPlain, null, 2));
    s.log(`${FILE}: ${lines.filter(Boolean).length - 1} price lines, ${mPlain.files[0].bytes} bytes, LF line endings${hadCR ? " (normalised)" : ""}.`, "note");
    s.log(`SHA-256 of the file LEGACY01 sends: ${digestOrig}`, "flow");
    s.show("h-send", short(digestOrig), "done");
    await s.wait(400);
    s.log(`Attacker changes one line:\n  - ${before}\n  + ${altered.split("\n")[target]}`, "bad");
    s.show("h-tamper", "S$699.00 -> S$69.90", "bad");
    s.log(`SHA-256 of the altered file: ${digestAlt}`, "flow");
    await s.wait(300);
    // First a careless tamper that leaves the manifest alone: the hash does its job.
    const careless = digestAlt === mPlain.files[0].sha256;
    s.log(`If the attacker leaves the manifest alone: digest ${careless ? "matches" : "does NOT match"} -> ${careless ? "accepted" : "REJECTED"}. A hash detects change.`, careless ? "bad" : "good");
    s.trace.push({ label: "Plain hash: file altered, manifest untouched", outcome: careless ? "accepted" : "rejected - the digest no longer matches", good: !careless });
    await s.wait(300);
    // But SHA-256 needs no secret, so the attacker recomputes it.
    const mForgedPlain = manifestFor(altered, digestAlt);
    s.panel(JSON.stringify(mForgedPlain, null, 2));
    s.show("h-naive", "attacker recomputes SHA-256", "bad");
    s.log("But SHA-256 needs no secret: the attacker recomputes it and rewrites the manifest.", "turn");
    await s.wait(300);
    const storeCalc = await H.sha256(altered);
    const plainAccepted = storeCalc === mForgedPlain.files[0].sha256;
    s.log(`Store: SHA-256(received file) ${short(storeCalc)} vs manifest ${short(mForgedPlain.files[0].sha256)} -> ${plainAccepted ? "MATCH, ACCEPTED" : "MISMATCH"}`, plainAccepted ? "bad" : "good");
    s.trace.push({ label: "Plain hash: file altered, digest recomputed", outcome: plainAccepted ? "accepted - S$69.90 goes to the tills" : "rejected", good: !plainAccepted });
    s.show("h-store", plainAccepted ? "digests match" : "mismatch", plainAccepted ? "bad" : "good");
    s.show("h-out", plainAccepted ? "forged price accepted" : "rejected", plainAccepted ? "bad" : "good");
    await s.pause({
      title: "the plain-hash manifest has finished",
      outcome: `A hash detects a change only when the attacker cannot update the digest. Here the attacker recomputed SHA-256 for the altered file (${short(digestAlt)}), and the store **accepted a S$69.90 robot vacuum**. A digest that travels with the file proves integrity against accidents, not against an attacker.`,
      next: "protect the manifest with an HMAC",
    });

    // ---------------------------------------------------------------- fix
    s.phase("Method 2: HMAC-protected manifest (HMAC-SHA256, key shared by LEGACY01 and the stores)");
    const body = canon(mPlain);
    const tag = await H.hmac(SHARED_KEY, body);
    const mMac = { ...mPlain, hmac_sha256: tag };
    s.panel(JSON.stringify(mMac, null, 2));
    s.log(`LEGACY01 computes HMAC-SHA256 over the canonical manifest with the shared key: ${tag}`, "flow");
    s.show("m-send", "HMAC " + short(tag), "done");
    await s.wait(400);
    // Store check on the genuine manifest.
    const genuineOk = (await H.hmac(SHARED_KEY, canon(mPlain))) === mMac.hmac_sha256 && (await H.sha256(original)) === mPlain.files[0].sha256;
    s.log(`Control run - genuine file and manifest: HMAC ${genuineOk ? "VALID" : "INVALID"}, digest ${genuineOk ? "matches" : "differs"} -> ${genuineOk ? "ACCEPTED" : "REJECTED"}`, genuineOk ? "good" : "bad");
    s.trace.push({ label: "HMAC: genuine file and manifest", outcome: genuineOk ? "accepted" : "rejected", good: genuineOk });
    await s.wait(300);
    s.show("m-tamper", "S$699.00 -> S$69.90", "bad");
    s.log("Attacker makes the same change and recomputes the SHA-256 digest, as before.", "turn");
    const forged = manifestFor(altered, digestAlt);
    const forgedBody = canon(forged);
    // Option 1: keep the old HMAC. Option 2: compute one with a guessed key. Neither has the shared key.
    const tryKeep = { ...forged, hmac_sha256: tag };
    const tryGuess = { ...forged, hmac_sha256: await H.hmac(ATTACKER_GUESS, forgedBody) };
    s.show("m-forge", "digest updated, HMAC cannot be", "hot");
    s.panel(JSON.stringify(tryGuess, null, 2));
    const expected = await H.hmac(SHARED_KEY, forgedBody);
    const keepOk = expected === tryKeep.hmac_sha256, guessOk = expected === tryGuess.hmac_sha256;
    s.log(`Store recomputes HMAC with the shared key: ${short(expected)}`, "flow");
    s.log(`  forged manifest, old HMAC kept     : ${short(tryKeep.hmac_sha256)} -> ${keepOk ? "VALID" : "INVALID, REJECTED"}`, keepOk ? "bad" : "good");
    s.log(`  forged manifest, HMAC with a guess : ${short(tryGuess.hmac_sha256)} -> ${guessOk ? "VALID" : "INVALID, REJECTED"}`, guessOk ? "bad" : "good");
    s.trace.push({ label: "HMAC: altered file, digest recomputed, old HMAC kept", outcome: keepOk ? "accepted" : "rejected - HMAC invalid", good: !keepOk });
    s.trace.push({ label: "HMAC: altered file, HMAC from a guessed key", outcome: guessOk ? "accepted" : "rejected - HMAC invalid", good: !guessOk });
    await s.wait(300);
    // Avalanche: one character in the manifest changes the whole tag.
    const flipped = canon({ ...mPlain, transfer_date: "2026-11-18" });
    const flipTag = await H.hmac(SHARED_KEY, flipped);
    const diffChars = [...flipTag].filter((c, i) => c !== tag[i]).length;
    s.log(`One character changed in the manifest date changes ${diffChars} of 64 hex characters of the HMAC.`, "note");
    const macRejects = !keepOk && !guessOk;
    s.show("m-store", macRejects ? "HMAC invalid" : "HMAC valid", macRejects ? "good" : "bad");
    s.show("m-out", macRejects ? "forgery rejected" : "forgery accepted", macRejects ? "good" : "bad");
    s.log("An HMAC proves integrity and origin among key holders, but every store holds the key, so it cannot give non-repudiation. A digital signature with LEGACY01's private key can (Lab 3, step 5).", "result");

    return {
      final: `With digests only, the attacker recomputed SHA-256 for the altered file and the store accepted a S$69.90 price. With an HMAC over the manifest, the same forgery fails because the attacker cannot compute a valid tag without the shared key: keeping the old tag and guessing a key both fail, while the genuine manifest still verifies.`,
      compare: {
        cols: [
          { title: "Plain-hash manifest (SHA-256)", short: "Hash only", tone: "trap", verdict: "Forged price **accepted**: anyone can recompute a digest." },
          { title: "HMAC-protected manifest", short: "HMAC", tone: "fix", verdict: "Forged price **rejected**: the tag needs the shared key." },
        ],
        rows: [
          ["Accidental or careless change", { v: "detected", tone: "good" }, { v: "detected", tone: "good" }],
          ["Altered file + recomputed digest", { v: "accepted", tone: "bad" }, { v: "rejected (HMAC invalid)", tone: "good" }],
          ["Secret needed to forge", { v: "none", tone: "bad" }, { v: "the shared key", tone: "good" }],
          ["Genuine manifest", "accepted", genuineOk ? "accepted" : "rejected"],
          ["Non-repudiation", "no", "no - every key holder could make the tag; use a signature"],
        ],
        note: "Both runs use real WebCrypto SHA-256 and HMAC-SHA256 on the same synthetic price file and the same one-line change.",
      },
      checks: [
        { label: "The altered price file has a different SHA-256 digest from the original", pass: /^[0-9a-f]{64}$/.test(digestOrig) && digestOrig !== digestAlt },
        { label: "A plain hash detects a change when the attacker leaves the manifest alone", pass: !careless },
        { label: "With digests only, a recomputed digest makes the forged file pass", pass: plainAccepted },
        { label: "The genuine manifest's HMAC verifies with the shared key", pass: genuineOk },
        { label: "The forged manifest fails the HMAC check whether the old tag is kept or a key is guessed", pass: macRejects },
        { label: "Changing one character of the manifest changes most of the HMAC (avalanche effect)", pass: diffChars > 48 },
      ],
    };
  },
};
