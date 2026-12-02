// Lab 11 · SY0-801 4.2 and 4.1 · The CMDB says 11 assets are in service: is that the real estate?
// The trap: trust the CMDB as the only source of truth for patching, monitoring and hardening scope.
// The fix: reconcile the CMDB with the network discovery scan and the EDR console, and check a server's
// actual configuration against the hardening baseline instead of assuming it.
// (The full lab reconciles all 15 assets and all 12 baseline deviations; this shows the principle on
// two representative discrepancies and one server.)

const DATA = "sims/data/lab11/";
// The two discrepancies this simulation walks through in detail (the lab finds the rest).
const FOCUS_IP = "10.30.2.250";        // seen only by the discovery scan
const FOCUS_HOST = "LAP-HR-0198";      // recorded as disposed in the CMDB
const BASELINE_SERVER = "DC01";        // one server diffed against the baseline

function parseCfg(text) {
  const cfg = {};
  for (const line of String(text).split(/\r?\n/)) {
    const t = line.trim();
    if (!t || t.startsWith("#") || !t.includes("=")) continue;
    const i = t.indexOf("=");
    cfg[t.slice(0, i).trim()] = t.slice(i + 1).trim();
  }
  return cfg;
}
// Same scoping logic as labs/resources/lab11/compare_baseline.py
function applies(rule, cfg) {
  if (rule.applies_to === "all") return true;
  if (rule.applies_to === "windows") return (cfg.os || "").toLowerCase().startsWith("windows");
  if (rule.applies_to === "servers-without-printing") return (cfg.printing || "no") === "no";
  return false;
}

export default {
  id: 11,
  panelTitle: "The asset record or configuration being trusted right now",
  scene: {
    title: "One estate, three asset sources: who decides what gets patched and monitored?",
    caption: "Both lanes start from the same CMDB export. Only the second asks the network and the EDR console what is really there.",
    lanes: [
      { key: "cmdb", label: "Trust the CMDB", sub: "cmdb_export.csv as the only source", tone: "trap", on: /trusting/i, stages: [
        { id: "c-load", icon: "🗂️", t: "Load CMDB", s: "13 records" },
        { id: "c-scope", icon: "🎯", t: "Build scope", s: "in-service records only" },
        { id: "c-blind", icon: "🙈", t: "Blind spots", s: "what the CMDB cannot see", diff: true },
        { id: "c-cfg", icon: "⚙️", t: "Server config", s: "assumed to match the build" },
        { id: "c-out", icon: "🏁", t: "Outcome", s: "patching and monitoring scope", out: true } ] },
      { key: "rec", label: "Reconcile three sources", sub: "CMDB + discovery scan + EDR console", tone: "fix", on: /reconcil/i, stages: [
        { id: "r-load", icon: "🗂️", t: "Load sources", s: "CMDB, discovery, EDR" },
        { id: "r-merge", icon: "🔀", t: "Merge", s: "by hostname and IP" },
        { id: "r-gap", icon: "🔎", t: "Disagreements", s: "seen in one source, not another", diff: true },
        { id: "r-cfg", icon: "⚙️", t: "Baseline diff", s: "DC01 vs hardening baseline" },
        { id: "r-out", icon: "🏁", t: "Outcome", s: "findings with an action and owner", out: true } ] },
    ],
  },

  async run(s, H) {
    const cmdb = await H.loadCSV(s, DATA + "cmdb_export.csv");
    const disc = await H.loadCSV(s, DATA + "discovery_scan.csv");
    const edr = await H.loadCSV(s, DATA + "edr_inventory.csv");
    const baseline = await H.loadCSV(s, DATA + "hardening_baseline.csv");
    const dc01 = parseCfg(await H.loadText(s, DATA + "server_configs/DC01.cfg"));

    // ---------------------------------------------------------------- the trap
    s.phase("Method 1: trusting the CMDB as the single source of truth");
    s.log("The CMDB is the system of record, so the team patches, monitors and hardens what it lists as in service.", "note");
    s.panel(["asset_tag    hostname      status", ...cmdb.map((r) => `${r.asset_tag.padEnd(12)} ${r.hostname.padEnd(13)} ${r.status}`)].join("\n"));
    s.show("c-load", `${cmdb.length} records loaded`, "done");
    await s.wait(500);
    const scope = cmdb.filter((r) => r.status === "in-service");
    const dropped = cmdb.filter((r) => r.status !== "in-service");
    s.show("c-scope", `${scope.length} in service`, "hot");
    s.log(`Scope = ${scope.length} in-service records. Dropped as no longer relevant:`, "turn");
    for (const r of dropped) {
      s.log(`  ${r.hostname} (${r.status} ${r.status_date}) - removed from patching and monitoring`, "flow");
      s.trace.push({ label: `CMDB: ${r.hostname}`, outcome: `${r.status} - left out of scope without checking`, good: false });
      await s.wait(300);
    }
    s.show("c-scope", `${scope.length} assets in scope`, "done");
    const cmdbHosts = new Set(cmdb.map((r) => r.hostname));
    const cmdbIps = new Set(cmdb.map((r) => r.ip).filter(Boolean));
    const trapSeesRogue = cmdbIps.has(FOCUS_IP);
    const trapScopesLaptop = scope.some((r) => r.hostname === FOCUS_HOST);
    s.log(`Is ${FOCUS_IP} in scope? ${trapSeesRogue ? "yes" : "no - the CMDB has never heard of it"}`, trapSeesRogue ? "good" : "bad");
    s.log(`Is ${FOCUS_HOST} in scope? ${trapScopesLaptop ? "yes" : "no - the CMDB says it was disposed"}`, trapScopesLaptop ? "good" : "bad");
    s.show("c-blind", "nothing outside the CMDB exists", "bad");
    await s.wait(400);
    s.log(`${BASELINE_SERVER} is in service, so it is assumed to match its build standard - nobody checks its settings.`, "flow");
    s.trace.push({ label: `${BASELINE_SERVER} configuration`, outcome: "assumed compliant, not checked", good: false });
    s.show("c-cfg", "not checked", "bad");
    s.show("c-out", `${scope.length} assets, 0 discrepancies found`, "bad");
    s.log(`Result: a clean-looking scope of ${scope.length} assets and no findings at all.`, "result");

    await s.pause({
      title: "trusting the CMDB has finished",
      outcome: `The CMDB gives a tidy scope of **${scope.length} in-service assets** and reports **no discrepancies** - because it cannot report what it does not know. The device at ${FOCUS_IP} and the laptop recorded as disposed are both outside every control.`,
      next: "merge the CMDB with the discovery scan and the EDR console",
    });

    // ----------------------------------------------------------------- the fix
    s.phase("Method 2: reconcile the CMDB with discovery and EDR");
    s.log("Ask the network (discovery scan) and the endpoints (EDR console) what exists, then compare with the record.", "note");
    s.show("r-load", `${cmdb.length} + ${disc.length} + ${edr.length} rows`, "done");
    await s.wait(400);
    // merge by hostname or IP (same idea as compare_baseline.py --assets)
    const merged = new Map();
    for (const r of cmdb) merged.set(r.hostname, { host: r.hostname, ip: r.ip, cmdb: r.status, disc: false, edr: null });
    for (const r of disc) {
      const hit = [...merged.values()].find((m) => (r.reverse_dns && m.host === r.reverse_dns) || (m.ip && m.ip === r.ip));
      const m = hit || { host: r.reverse_dns || `(no DNS) ${r.ip}`, ip: r.ip, cmdb: null, disc: false, edr: null };
      m.disc = true; m.ip = m.ip || r.ip; m.vendor = r.mac_vendor; m.ports = r.open_ports;
      if (!hit) merged.set(m.host, m);
    }
    for (const r of edr) {
      const m = merged.get(r.hostname) || { host: r.hostname, ip: "", cmdb: null, disc: false, edr: null };
      m.edr = r.last_checkin; merged.set(r.hostname, m);
    }
    const all = [...merged.values()];
    s.show("r-merge", `${all.length} distinct assets`, "done");
    s.panel(["asset            CMDB            discovery  EDR", ...all.map((m) =>
      `${m.host.padEnd(16)} ${(m.cmdb || "-").padEnd(15)} ${(m.disc ? "seen" : "-").padEnd(10)} ${m.edr ? "checks in" : "-"}`)].join("\n"));
    const disagree = all.filter((m) => !m.cmdb || (m.cmdb !== "in-service" && (m.disc || m.edr)));
    s.log(`${all.length} assets exist across the three sources; the CMDB in-service scope had ${scope.length}.`, "turn");
    s.log(`${disagree.length} assets are known to one source but missing or retired in another. Two examples:`, "turn");
    s.show("r-gap", "checking…", "hot");
    await s.wait(400);

    const rogue = all.find((m) => m.ip === FOCUS_IP);
    const rogueFound = !!rogue && !rogue.cmdb && rogue.disc;
    s.log(`  ${FOCUS_IP}: discovery only, vendor "${rogue?.vendor}", ports ${rogue?.ports} - no CMDB record, no EDR agent`, rogueFound ? "bad" : "good");
    s.log("    -> unknown device on the warehouse network: investigate, then quarantine through NAC", "flow");
    s.trace.push({ label: `Discovery: ${FOCUS_IP}`, outcome: "not in CMDB or EDR - rogue device to investigate", good: true });
    await s.wait(400);

    const lap = all.find((m) => m.host === FOCUS_HOST);
    const lapRec = cmdb.find((r) => r.hostname === FOCUS_HOST);
    const checkinAfterDisposal = !!lap?.edr && lap.edr.slice(0, 10) > lapRec.status_date;
    s.log(`  ${FOCUS_HOST}: CMDB says disposed ${lapRec.status_date}; EDR last check-in ${lap?.edr}`, checkinAfterDisposal ? "bad" : "good");
    s.log("    -> disposal never happened as recorded: find the device and verify sanitisation", "flow");
    s.trace.push({ label: `EDR: ${FOCUS_HOST}`, outcome: `checked in ${lap?.edr}, after its recorded disposal`, good: true });
    s.show("r-gap", `${disagree.length} disagreements found`, "good");
    await s.wait(400);

    // baseline diff on one server
    s.log(`Hardening: diff ${BASELINE_SERVER}'s collected settings against hardening_baseline.csv`, "turn");
    s.show("r-cfg", "comparing…", "hot");
    const devs = [];
    for (const rule of baseline) {
      if (!applies(rule, dc01)) continue;
      const actual = dc01[rule.setting] ?? "MISSING";
      const ok = actual === rule.required_value;
      if (!ok) devs.push({ id: `DEV-${BASELINE_SERVER}-${rule.control_id}`, setting: rule.setting, required: rule.required_value, actual });
      s.log(`  ${rule.control_id} ${rule.setting.padEnd(21)} required=${rule.required_value.padEnd(15)} actual=${actual}`, ok ? "good" : "bad");
      await s.wait(120);
    }
    for (const d of devs) s.trace.push({ label: `${d.id} ${d.setting}`, outcome: `required ${d.required}, actual ${d.actual}`, good: true });
    s.show("r-cfg", devs.length ? `${devs.length} deviation: ${devs.map((d) => d.setting).join(", ")}` : "compliant", devs.length ? "good" : "done");
    s.show("r-out", `${disagree.length} asset findings + ${devs.length} on ${BASELINE_SERVER}`, "good");
    s.log(`Result: ${disagree.length} asset discrepancies to own and act on, and ${devs.length} real deviation on a server everyone assumed was fine.`, "result");

    return {
      final: `Reconciling three sources finds ${all.length} assets where the CMDB scope had ${scope.length}, and ${disagree.length} disagreements - including a rogue device at ${FOCUS_IP} and a "disposed" laptop that checked in on ${lap?.edr?.slice(0, 10)}. Diffing ${BASELINE_SERVER} against the baseline finds ${devs.map((d) => d.setting).join(", ")} still enabled. Trusting the CMDB alone found nothing, because a record cannot report what it does not contain.`,
      compare: {
        cols: [
          { title: "Trust the CMDB", short: "CMDB only", tone: "trap", verdict: `**${scope.length} assets** in scope and **no findings**. The rogue device and the active "disposed" laptop are invisible.` },
          { title: "Reconcile CMDB + discovery + EDR", short: "Reconciled", tone: "fix", verdict: `**${all.length} assets**, **${disagree.length} disagreements** with actions, and a real baseline deviation on ${BASELINE_SERVER}.` },
        ],
        rows: [
          ["Assets known", `${scope.length} (in service)`, `${all.length}`],
          [`Device at ${FOCUS_IP}`, { v: "unknown", tone: "bad" }, { v: "rogue device - investigate", tone: "good" }],
          [FOCUS_HOST, { v: "disposed, out of scope", tone: "bad" }, { v: "still checking in - verify disposal", tone: "good" }],
          [`${BASELINE_SERVER} configuration`, { v: "assumed compliant", tone: "bad" }, { v: `${devs.length} deviation (${devs.map((d) => d.setting).join(", ")})`, tone: "good" }],
          ["Discrepancies found", { v: "0", tone: "bad" }, { v: String(disagree.length), tone: "good" }],
        ],
        note: "Same CMDB export in both runs; the fix only adds the network's and the endpoints' view and a real configuration check.",
      },
      checks: [
        { label: `The CMDB holds ${cmdb.length} records but scopes only ${scope.length} as in service`, pass: scope.length < cmdb.length && scope.length === cmdb.filter((r) => r.status === "in-service").length },
        { label: `Trusting the CMDB leaves the device at ${FOCUS_IP} out of scope`, pass: !trapSeesRogue && !cmdbHosts.has(rogue?.host) },
        { label: `Trusting the CMDB leaves ${FOCUS_HOST} out of scope although EDR still sees it`, pass: !trapScopesLaptop && !!lap?.edr },
        { label: `Reconciliation surfaces ${FOCUS_IP} from the discovery scan alone`, pass: rogueFound },
        { label: `Reconciliation shows ${FOCUS_HOST} checked in after its recorded disposal date`, pass: checkinAfterDisposal },
        { label: `The baseline diff finds a real deviation on ${BASELINE_SERVER} (print spooler enabled)`, pass: devs.some((d) => d.setting === "print_spooler") },
      ],
    };
  },
};
