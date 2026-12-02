// Lab 9 · SY0-801 3.2 · Guest Wi-Fi can reach the tills: zones and implicit deny.
// The trap: today's flat rule set (labs/resources/lab09/current_rules.csv). The fix: a segmented rule set
// for the guest, POS, vendor and internet zones that names each business flow and ends in deny any any any.
// Both are replayed against the same flows: six the business needs, five the policy forbids.
// (The full lab extends the fix to all eleven zones and 18 required flows; this shows the principle.)

const DATA = "sims/data/lab09/";

// The six business flows this simulation replays (ids from flow_requirements.csv).
const NEEDED = ["RF-01", "RF-02", "RF-08", "RF-10", "RF-12", "RF-13"];
// Five flows the segmentation policy forbids (PR-xx from probe_flows.csv, plus two more from P1).
const EXTRA_FORBIDDEN = [
  { flow_id: "FX-01", src_zone: "GUEST_WIFI", dst_zone: "DATA_CENTRE", service: "tcp/1433", policy: "P1", why: "guest laptop to the ERP database port" },
  { flow_id: "FX-02", src_zone: "GUEST_WIFI", dst_zone: "DATA_CENTRE", service: "tcp/445", policy: "P1", why: "guest file sharing, the flow C10 was meant to block" },
];
const PROBES_USED = ["PR-01", "PR-03", "PR-04"];

// The fix: least-privilege allow rules for the zones in this scenario, then an explicit final deny.
const FIX_RULES = [
  { rule_id: "F01", action: "allow", src_zone: "POS", dst_zone: "PAYLINK", service: "tcp/443", justification: "RF-01 card authorisation" },
  { rule_id: "F02", action: "allow", src_zone: "POS", dst_zone: "DATA_CENTRE", service: "tcp/8443", justification: "RF-02 nightly price file" },
  { rule_id: "F03", action: "allow", src_zone: "GUEST_WIFI", dst_zone: "INTERNET", service: "tcp/443", justification: "RF-08 guest HTTPS" },
  { rule_id: "F04", action: "allow", src_zone: "GUEST_WIFI", dst_zone: "INTERNET", service: "tcp/80", justification: "RF-09 captive portal" },
  { rule_id: "F05", action: "allow", src_zone: "GUEST_WIFI", dst_zone: "INTERNET", service: "udp/53", justification: "RF-10 public DNS" },
  { rule_id: "F06", action: "allow", src_zone: "VENDOR_VPN", dst_zone: "WAREHOUSE_OT", service: "tcp/44818", justification: "RF-12 PLC maintenance only" },
  { rule_id: "F07", action: "allow", src_zone: "INTERNET", dst_zone: "DMZ_CLOUD", service: "tcp/443", justification: "RF-13 website and app API" },
  { rule_id: "F99", action: "deny", src_zone: "any", dst_zone: "any", service: "any", justification: "Default deny - log and drop the rest" },
];

// First-match evaluation with implicit deny (the same logic as labs/resources/lab09/fw_sim.py).
const hit = (rv, fv) => rv === "any" || rv === fv;
function decide(flow, rules) {
  for (const r of rules) if (hit(r.src_zone, flow.src_zone) && hit(r.dst_zone, flow.dst_zone) && hit(r.service, flow.service)) return { action: r.action, rule: r.rule_id };
  return { action: "deny", rule: "implicit" };
}
// A rule is shadowed when an earlier rule matches everything it would match.
const covers = (a, b) => ["src_zone", "dst_zone", "service"].every((k) => a[k] === "any" || a[k] === b[k]);
const shadowed = (rules) => rules.filter((r, i) => rules.slice(0, i).some((p) => covers(p, r))).map((r) => r.rule_id);
const table = (rules) => ["id   action src_zone      dst_zone      service", ...rules.map((r) =>
  `${r.rule_id.padEnd(4)} ${r.action.padEnd(6)} ${r.src_zone.padEnd(13)} ${r.dst_zone.padEnd(13)} ${r.service}`)].join("\n");

export default {
  id: 9,
  panelTitle: "The firewall rule set in force (read top to bottom)",
  scene: {
    title: "A guest laptop, a till and the internet: two rule sets, the same eleven flows",
    caption: "Each lane replays the same flows. The trap lane keeps the business working but lets every forbidden flow through.",
    lanes: [
      { key: "flat", label: "Today's flat rules", sub: "current_rules.csv · C01-C11", tone: "trap", on: /today/i, stages: [
        { id: "f-load", icon: "📜", t: "Load rule set", s: "11 rules, broad allows first" },
        { id: "f-need", icon: "🛒", t: "Business flows", s: "6 flows the business needs" },
        { id: "f-forb", icon: "🚫", t: "Forbidden flows", s: "guest->POS, internet->RDP …", diff: true },
        { id: "f-shadow", icon: "👻", t: "Rule hygiene", s: "shadowed rules?" },
        { id: "f-out", icon: "🏁", t: "Outcome", s: "what an attacker on guest Wi-Fi can reach", out: true } ] },
      { key: "seg", label: "Segmented rules", sub: "named zones, named services, final deny", tone: "fix", on: /segment/i, stages: [
        { id: "s-load", icon: "📜", t: "Load rule set", s: "7 allows + deny any any any" },
        { id: "s-need", icon: "🛒", t: "Business flows", s: "the same 6 flows" },
        { id: "s-forb", icon: "🚫", t: "Forbidden flows", s: "the same 5 flows", diff: true },
        { id: "s-shadow", icon: "👻", t: "Rule hygiene", s: "shadowed rules?" },
        { id: "s-out", icon: "🏁", t: "Outcome", s: "guests reach the web and nothing else", out: true } ] },
    ],
  },

  async run(s, H) {
    const current = await H.loadCSV(s, DATA + "current_rules.csv");
    const reqs = (await H.loadCSV(s, DATA + "flow_requirements.csv")).filter((f) => NEEDED.includes(f.flow_id));
    const probes = (await H.loadCSV(s, DATA + "probe_flows.csv")).filter((p) => PROBES_USED.includes(p.probe_id))
      .map((p) => ({ flow_id: p.probe_id, src_zone: p.src_zone, dst_zone: p.dst_zone, service: p.service, policy: p.policy }));
    const forbidden = [...probes, ...EXTRA_FORBIDDEN];

    async function replay(rules, lane) {
      const P = lane === "flat" ? "f" : "s";
      s.panel(table(rules));
      s.show(`${P}-load`, `${rules.length} rules loaded`, "done");
      await s.wait(500);
      let needOk = 0;
      s.show(`${P}-need`, "replaying…", "hot");
      s.log("Business flows (must be ALLOWED):", "turn");
      for (const f of reqs) {
        const d = decide(f, rules);
        const ok = d.action === "allow"; if (ok) needOk++;
        s.log(`  ${f.flow_id} ${f.src_zone} -> ${f.dst_zone} ${f.service}  =>  ${d.action.toUpperCase()} by ${d.rule}`, ok ? "good" : "bad");
        s.trace.push({ label: `${f.flow_id} ${f.src_zone} -> ${f.dst_zone} ${f.service}`, outcome: `${d.action} by rule ${d.rule}`, good: ok });
        await s.wait(260);
      }
      s.show(`${P}-need`, `${needOk}/${reqs.length} allowed`, needOk === reqs.length ? "good" : "bad");
      let forbOpen = 0;
      s.show(`${P}-forb`, "replaying…", "hot");
      s.log("Forbidden flows (must be DENIED):", "turn");
      for (const f of forbidden) {
        const d = decide(f, rules);
        const open = d.action === "allow"; if (open) forbOpen++;
        s.log(`  ${f.flow_id} ${f.src_zone} -> ${f.dst_zone} ${f.service}  =>  ${d.action.toUpperCase()} by ${d.rule}  (policy ${f.policy})`, open ? "bad" : "good");
        s.trace.push({ label: `${f.flow_id} ${f.src_zone} -> ${f.dst_zone} ${f.service}`, outcome: `${d.action} by rule ${d.rule} (policy ${f.policy})`, good: !open });
        await s.wait(260);
      }
      s.show(`${P}-forb`, `${forbOpen}/${forbidden.length} got through`, forbOpen ? "bad" : "good");
      const sh = shadowed(rules);
      const anySvc = rules.filter((r) => r.action === "allow" && r.service === "any").map((r) => r.rule_id);
      s.log(`Shadowed rules (can never match): ${sh.length ? sh.join(", ") : "none"}`, sh.length ? "bad" : "good");
      s.log(`Allow rules with service 'any': ${anySvc.length ? anySvc.join(", ") : "none"}`, anySvc.length ? "bad" : "good");
      s.show(`${P}-shadow`, sh.length ? `${sh.length} shadowed: ${sh.slice(0, 3).join(", ")}${sh.length > 3 ? "…" : ""}` : "none shadowed", sh.length ? "bad" : "good");
      const guestPos = decide(forbidden.find((f) => f.src_zone === "GUEST_WIFI" && f.dst_zone === "POS"), rules).action === "allow";
      s.show(`${P}-out`, guestPos ? "guest laptop reaches the tills" : "guests: web only", guestPos ? "bad" : "good");
      return { needOk, forbOpen, sh, anySvc, guestPos };
    }

    s.phase("Method 1: today's flat rule set (current_rules.csv)");
    s.log("Northstar today: broad 'allow <zone> any any' rules, then a few denies, then deny any any any.", "note");
    const flat = await replay(current, "flat");
    await s.pause({
      title: "today's flat rule set has finished",
      outcome: `All ${flat.needOk} business flows work - and **${flat.forbOpen} of ${forbidden.length} forbidden flows got through**, including guest Wi-Fi to the POS terminals and RDP from the internet. Rule${flat.sh.length > 1 ? "s" : ""} **${flat.sh.join(", ")}** can never match.`,
      next: "replay the same flows through the segmented rule set",
    });

    s.phase("Method 2: segmented rule set (least privilege + explicit deny)");
    s.log("Each allow rule names its source zone, destination zone and service; F99 denies and logs the rest.", "note");
    const seg = await replay(FIX_RULES, "seg");

    return {
      final: `The segmented rule set keeps all ${seg.needOk} business flows working and denies all ${forbidden.length} forbidden flows. Today's rules let ${flat.forbOpen} forbidden flows through, because broad allows near the top win the first match and shadow the denies below them (${flat.sh.join(", ")}).`,
      compare: {
        cols: [
          { title: "Today's flat rules (C01-C11)", short: "Flat", tone: "trap", verdict: `Business works, but **${flat.forbOpen}/${forbidden.length} forbidden flows allowed**. A guest laptop can reach the tills.` },
          { title: "Segmented rules (F01-F07, F99)", short: "Segmented", tone: "fix", verdict: `Business works and **${seg.forbOpen}/${forbidden.length} forbidden flows allowed**. Guests reach the web and nothing else.` },
        ],
        rows: [
          ["Business flows allowed", `${flat.needOk}/${reqs.length}`, `${seg.needOk}/${reqs.length}`],
          ["Forbidden flows allowed", { v: `${flat.forbOpen}/${forbidden.length}`, tone: "bad" }, { v: `${seg.forbOpen}/${forbidden.length}`, tone: "good" }],
          ["Guest Wi-Fi -> POS", { v: "allowed", tone: "bad" }, { v: "denied (F99)", tone: "good" }],
          ["Shadowed rules", { v: flat.sh.join(", ") || "none", tone: flat.sh.length ? "bad" : "" }, { v: seg.sh.join(", ") || "none", tone: "good" }],
          ["Allow rules with service any", { v: flat.anySvc.join(", ") || "none", tone: flat.anySvc.length ? "bad" : "" }, { v: seg.anySvc.join(", ") || "none", tone: "good" }],
        ],
        note: "Both runs use the same first-match engine and the same flows; only the rule set changes.",
      },
      checks: [
        { label: "Under today's rules every business flow is allowed (the flat network 'works')", pass: flat.needOk === reqs.length },
        { label: "Under today's rules a guest laptop can reach the POS terminals", pass: flat.guestPos },
        { label: "Today's tcp/445 guest deny (C10) is shadowed by the broad guest allow (C02)", pass: flat.sh.includes("C10") },
        { label: "The segmented rules keep every business flow working", pass: seg.needOk === reqs.length },
        { label: "The segmented rules deny every forbidden flow", pass: seg.forbOpen === 0 },
        { label: "The segmented rules have no shadowed rule and no allow with service any", pass: seg.sh.length === 0 && seg.anySvc.length === 0 },
      ],
    };
  },
};
