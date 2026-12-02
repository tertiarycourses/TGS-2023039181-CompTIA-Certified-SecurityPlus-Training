// Lab 14 · SY0-801 4.7, 4.8 and 4.6 · Contain first and the evidence is gone.
// The trap: isolate and reboot WMS01 straight away, then collect - and convert the VPN log's UTC times by editing
// the evidence file itself. The fix: hash the artifacts first, run the triage playbook (enrich, score, capture
// memory, block the IP) and let the disruptive steps wait for a named approver before isolation.
// Hashes are real SHA-256 over the artifact files; the playbook run ID matches labs/resources/lab14/triage_playbook.py.
// (The full lab builds the whole timeline and the phase-by-phase report; this shows preservation order and guardrails.)

const DATA = "sims/data/lab14/";
const ARTIFACTS = ["edr_alerts.json", "firewall_traffic.csv", "vpn_sessions.csv", "wms01_security_events.csv"];
const ALERT = "EDR-0901";
const SEVERITY = { low: 1, medium: 2, high: 3, critical: 4 };
const INTEL = { "known-good": 0, suspicious: 2, malicious: 3 };
const SGT_MS = 8 * 3600000;

const sgt = (utcIso) => new Date(Date.parse(utcIso) + SGT_MS).toISOString().replace("T", " ").slice(0, 19);
const short = (h) => `${h.slice(0, 16)}…`;

export default {
  id: 14,
  panelTitle: "Evidence and response actions, in the order they happen",
  scene: {
    title: "02:29 Saturday: EDR blocks a credential dump on WMS01 during a vendor VPN session",
    caption: "Both lanes respond to the same alert with the same artifacts. Only the order of the steps differs.",
    lanes: [
      { key: "rush", label: "Contain first", sub: "isolate + reboot, then collect", tone: "trap", on: /isolate and reboot/i, stages: [
        { id: "x-alert", icon: "🚨", t: "Alert", s: `${ALERT} credential dump` },
        { id: "x-iso", icon: "🔌", t: "Isolate + reboot", s: "end the session fast", diff: true },
        { id: "x-mem", icon: "🧠", t: "Memory capture", s: "after the reboot" },
        { id: "x-log", icon: "🕒", t: "Fix the VPN times", s: "edit vpn_sessions.csv in place" },
        { id: "x-out", icon: "🏁", t: "Outcome", s: "what evidence survives", out: true } ] },
      { key: "pres", label: "Preserve first", sub: "hash, playbook, approval, then isolate", tone: "fix", on: /preserve/i, stages: [
        { id: "p-hash", icon: "🔒", t: "Hash artifacts", s: "SHA-256 before analysis" },
        { id: "p-enrich", icon: "🧩", t: "Playbook: enrich", s: "VPN session + threat intel" },
        { id: "p-mem", icon: "🧠", t: "Capture memory", s: "AUTO, before containment", diff: true },
        { id: "p-gate", icon: "✋", t: "Approval gate", s: "disable account, isolate host" },
        { id: "p-out", icon: "🏁", t: "Outcome", s: "contained, evidence intact", out: true } ] },
    ],
  },

  async run(s, H) {
    const texts = {};
    for (const f of ARTIFACTS) texts[f] = await H.loadText(s, DATA + "artifacts/" + f);
    const alert = JSON.parse(texts["edr_alerts.json"]).alerts.find((a) => a.alert_id === ALERT);
    const vpn = H.csv(texts["vpn_sessions.csv"]);
    const intel = Object.fromEntries((await H.loadCSV(s, DATA + "threat_intel.csv")).map((r) => [r.indicator, r]));
    // What is only in WMS01's memory at the moment of the alert (from the alert record itself).
    const VOLATILE = [
      `process ${alert.process.split("\\").pop()}`,
      `parent ${alert.parent} and its encoded command`,
      `${alert.user} RDP logon session and tokens`,
      "network connections and the attacker's tools in RAM",
    ];

    // ---------------------------------------------------------------- the trap
    s.phase("Method 1: isolate and reboot WMS01, then collect");
    s.log(`${alert.timestamp.slice(11, 19)} SGT ${ALERT} [${alert.severity}] ${alert.title} (${alert.action_taken})`, "note");
    s.show("x-alert", "critical alert", "done");
    const trapOrder = ["isolate WMS01 (EDR network containment)", "reboot WMS01 to end the session", "capture memory", "image disk"];
    s.panel(trapOrder.map((a, i) => `${i + 1}. ${a}`).join("\n"));
    await s.wait(400);
    s.log("The on-call engineer isolates WMS01 and reboots it to kick the intruder out.", "turn");
    s.show("x-iso", "rebooted at once", "bad");
    let memory = [];                                     // the reboot cleared RAM before anyone captured it
    const trapMem = memory.length;
    s.log(`Memory capture after the reboot: ${memory.length}/${VOLATILE.length} volatile items recovered.`, "bad");
    for (const v of VOLATILE) s.trace.push({ label: `Volatile: ${v}`, outcome: "lost in the reboot", good: false });
    s.show("x-mem", `${memory.length}/${VOLATILE.length} items`, "bad");
    await s.wait(400);

    s.log("An analyst opens vpn_sessions.csv, converts the UTC times to SGT in place and saves it - then hashes it for the report.", "turn");
    const original = await H.sha256(texts["vpn_sessions.csv"]);
    const edited = texts["vpn_sessions.csv"].replace(/(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ)/g, (m) => sgt(m));
    const editedHash = await H.sha256(edited);
    const trapIntegrity = editedHash === original;
    s.log(`  SHA-256 of the file as collected: ${short(original)}`, "flow");
    s.log(`  SHA-256 of the file in the report: ${short(editedHash)}  ${trapIntegrity ? "match" : "MISMATCH"}`, trapIntegrity ? "good" : "bad");
    s.trace.push({ label: "vpn_sessions.csv integrity", outcome: trapIntegrity ? "hash matches" : "evidence altered before it was hashed", good: trapIntegrity });
    s.show("x-log", "hash no longer matches", "bad");
    s.show("x-out", "no memory, altered log", "bad");
    s.log("Result: the attacker is cut off, but the memory evidence is gone and the VPN log can no longer be proved unaltered.", "result");

    await s.pause({
      title: "contain-first has finished",
      outcome: `WMS01 was cut off within minutes, but the reboot erased **${VOLATILE.length - trapMem}/${VOLATILE.length} volatile items** (the dumping tool, the encoded PowerShell, the vendor session), and editing the VPN log changed its SHA-256, so **its integrity can no longer be shown**.`,
      next: "hash first, run the triage playbook, and let isolation wait for approval",
    });

    // ----------------------------------------------------------------- the fix
    s.phase("Method 2: preserve first - hash, playbook, approval gate");
    s.log("Hash every artifact before anyone opens it; analysis happens on working copies.", "turn");
    const hashes = {};
    for (const f of ARTIFACTS) {
      hashes[f] = await H.sha256(texts[f]);
      s.log(`  ${hashes[f]}  ${f}`, "good");
      await s.wait(200);
    }
    s.show("p-hash", `${Object.keys(hashes).length} files hashed`, "good");

    // enrichment: which VPN session was live at the alert? (VPN log is UTC; alert is SGT)
    const alertUtc = Date.parse(alert.timestamp);
    const starts = {}; let session = null;
    for (const r of vpn) {
      if (r.event === "session_start") starts[r.assigned_ip] = r;
      if (r.event === "session_end" && starts[r.assigned_ip]) {
        const st = starts[r.assigned_ip];
        if (Date.parse(st.timestamp_utc) <= alertUtc && alertUtc <= Date.parse(r.timestamp_utc)) session = st;
        delete starts[r.assigned_ip];
      }
    }
    const ti = intel[session?.src_ip] || { reputation: "unknown", note: "no intelligence" };
    const account = alert.user.split("\\").pop();
    s.log(`Playbook enrich: VPN session ${session?.event_id} started ${session?.timestamp_utc} UTC = ${sgt(session?.timestamp_utc)} SGT`, "flow");
    s.log(`  user ${session?.user} from ${session?.src_ip} -> ${ti.reputation} (${ti.note})`, ti.reputation === "malicious" ? "bad" : "flow");
    const score = SEVERITY[alert.severity] + 2 /* WMS01 high criticality */ + (account === "convey.vendor" ? 1 : 0) + (INTEL[ti.reputation] ?? 1);
    const priority = score >= 8 ? "P1" : score >= 5 ? "P2" : "P3";
    const runId = "PB-" + (await H.sha256("northstar-soar-v1:" + ALERT)).slice(0, 8).toUpperCase();
    s.log(`Score ${score} -> ${priority}. Playbook run ID ${runId}.`, "turn");
    s.show("p-enrich", `${priority}, ${session?.src_ip} ${ti.reputation}`, "good");
    s.trace.push({ label: "Playbook enrichment", outcome: `${session?.event_id} from ${session?.src_ip} (${ti.reputation}); score ${score} -> ${priority}`, good: true });
    await s.wait(400);

    const steps = [
      { mode: "AUTO", act: "open incident ticket with alert, enrichment and run ID" },
      { mode: "AUTO", act: "page the on-call Security Operations Lead" },
      { mode: "AUTO", act: "capture WMS01 memory and process list through EDR", mem: true },
      { mode: "AUTO", act: `block ${session?.src_ip} at the firewall (reversible)` },
      { mode: "APPROVAL", act: `disable the ${account} VPN account`, approver: "Farah Aziz" },
      { mode: "APPROVAL", act: "network-isolate WMS01 (stops the warehouse)", approver: "Kumar Selvam", iso: true },
      { mode: "MANUAL", act: "snapshot and bit-level image of WMS01, hashed" },
    ];
    s.panel(steps.map((x, i) => `${i + 1}. [${x.mode}] ${x.act}`).join("\n"));
    const executed = []; let autoDisruptive = 0;
    for (const st of steps) {
      if (st.mode === "APPROVAL") {
        s.show("p-gate", `waiting: ${st.act}`, "hot");
        s.log(`  [APPROVAL REQUIRED] ${st.act} - waits for ${st.approver}`, "turn");
        await s.wait(400);
        s.log(`    approved by ${st.approver}; executed`, "good");
      } else {
        if (st.iso) autoDisruptive++;
        s.log(`  [${st.mode}] ${st.act}`, "good");
      }
      executed.push(st);
      if (st.mem) { memory = [...VOLATILE]; s.show("p-mem", `${memory.length}/${VOLATILE.length} items captured`, "good"); }
      s.trace.push({ label: `${executed.length}. [${st.mode}] ${st.act}`, outcome: st.mode === "APPROVAL" ? `after approval by ${st.approver}` : "done", good: true });
      await s.wait(300);
    }
    const memIdx = executed.findIndex((x) => x.mem), isoIdx = executed.findIndex((x) => x.iso);
    const gated = steps.filter((x) => x.mode === "APPROVAL").length;
    s.show("p-gate", `${gated} disruptive steps approved`, "good");

    const recheck = await H.sha256(texts["vpn_sessions.csv"]);
    const fixIntegrity = recheck === hashes["vpn_sessions.csv"];
    s.log(`Re-hash vpn_sessions.csv after analysis: ${fixIntegrity ? "MATCH" : "MISMATCH"} - times were converted on a working copy.`, fixIntegrity ? "good" : "bad");
    s.show("p-out", "contained, memory + hashes kept", "good");
    s.log(`Result: memory captured before isolation, every artifact provably unchanged, and isolation only after the business owner agreed.`, "result");

    return {
      final: `Preserving first captured all ${memory.length} volatile items before WMS01 was isolated, hashed the four artifacts before analysis (the VPN log still matches afterwards), and kept ${gated} disruptive steps behind named approvals. The playbook linked ${ALERT} to session ${session?.event_id} from ${session?.src_ip}, a malicious address, and scored it ${priority} (run ${runId}). Contain-first lost the memory and altered the VPN log.`,
      compare: {
        cols: [
          { title: "Isolate and reboot first", short: "Contain first", tone: "trap", verdict: `Attacker cut off, but **${trapMem}/${VOLATILE.length} volatile items** and an **altered VPN log**.` },
          { title: "Hash, playbook, approval, then isolate", short: "Preserve first", tone: "fix", verdict: `**${memory.length}/${VOLATILE.length} volatile items**, **4 verified hashes**, disruptive steps **approved by a person**.` },
        ],
        rows: [
          ["Memory evidence", { v: `${trapMem}/${VOLATILE.length}`, tone: "bad" }, { v: `${memory.length}/${VOLATILE.length}`, tone: "good" }],
          ["VPN log integrity", { v: "hash mismatch", tone: "bad" }, { v: "hash matches", tone: "good" }],
          ["Isolation", "immediate, no approval", { v: `step ${isoIdx + 1}, after memory (step ${memIdx + 1}) and approval`, tone: "good" }],
          ["Source of the session", "not established", { v: `${session?.src_ip} (${ti.reputation})`, tone: "good" }],
          ["Playbook priority", "-", `${priority} (score ${score}, ${runId})`],
        ],
        note: "Same alert and artifacts in both runs; only the order of the steps changes. Hashes are real SHA-256 of the files.",
      },
      checks: [
        { label: "Contain-first: rebooting before capture leaves no volatile memory evidence", pass: trapMem === 0 && trapOrder.indexOf("capture memory") > trapOrder.indexOf("reboot WMS01 to end the session") },
        { label: "Contain-first: editing the VPN log in place changes its SHA-256", pass: !trapIntegrity },
        { label: "Preserve-first: all four artifacts have a 64-character SHA-256 before analysis", pass: ARTIFACTS.every((f) => /^[0-9a-f]{64}$/.test(hashes[f])) && fixIntegrity },
        { label: "Preserve-first: memory capture runs before isolation", pass: memIdx >= 0 && isoIdx > memIdx && memory.length === VOLATILE.length },
        { label: "The playbook ties the alert to the VPN session from a malicious address (UTC converted to SGT)", pass: session?.event_id === "VPN-0112" && ti.reputation === "malicious" && sgt(session.timestamp_utc).startsWith("2026-11-14 02:02") },
        { label: "Disabling the account and isolating the host both wait for a named approver", pass: gated === 2 && autoDisruptive === 0 },
        { label: "The run ID and P1 priority match the Python triage playbook", pass: runId === "PB-65596FC4" && priority === "P1" },
      ],
    };
  },
};
