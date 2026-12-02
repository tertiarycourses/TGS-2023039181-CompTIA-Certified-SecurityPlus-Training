// Lab 16 · SY0-801 5.3 · Signed on the sales pitch: due diligence before vendor access.
// The trap: renew ConveyTech because every questionnaire question has an answer, keep the 2019 MSA and SOW as
// they are, and leave the shared, always-on vendor VPN account in place.
// The fix: treat every answer in labs/resources/lab16/conveytech_questionnaire.md as an assertion and flag the
// risky ones, check the contract register (vendor_contracts.csv) for audit, breach-notice and SLA terms, show what
// service-level monitoring can prove when an SLO exists (sla_report.csv), and renew only on conditions.
// (The full lab registers all five vendors, maps 13 obligations and drafts rules of engagement.)

const DATA = "sims/data/lab16/";
const VENDOR = "ConveyTech Automation";

// Phrases that turn a vendor answer into a due diligence finding (the assertion is the risk).
const RED_FLAGS = [
  { re: /share one|shared/i, why: "shared credential - no individual accountability" },
  { re: /not currently/i, why: "no MFA on remote access" },
  { re: /spreadsheet/i, why: "password stored in a spreadsheet" },
  { re: /any time|always enabled/i, why: "access is always on, not time-limited" },
  { re: /own laptop/i, why: "unmanaged personal device on the vendor VPN" },
  { re: /rely on northstar/i, why: "vendor keeps no logs of its own actions" },
  { re: /as soon as practical/i, why: "no committed breach-notification time" },
  { re: /^none/i, why: "no certification or audit report to rely on" },
  { re: /freelance/i, why: "unvetted subcontractor with access" },
  { re: /not in our contract/i, why: "no contractual right to audit" },
];
// Contract terms a critical vendor with network access must have.
const REQUIRED_TERMS = [
  { key: "right_to_audit", label: "Right to audit", ok: (c) => c.right_to_audit === "yes" },
  { key: "breach_notice_hours", label: "Breach notification <= 24 h", ok: (c) => c.breach_notice_hours !== "" && Number(c.breach_notice_hours) <= 24 },
  { key: "slo_metric", label: "SLA with a measurable SLO", ok: (c) => c.slo_metric !== "" },
];

function parseQuestionnaire(md) {
  return md.split("\n").filter((l) => /^\|\s*\d+\s*\|/.test(l)).map((l) => {
    const [n, q, a] = l.split("|").slice(1, 4).map((x) => x.trim());
    return { n: Number(n), q, a };
  });
}

export default {
  id: 16,
  panelTitle: "The vendor record being approved",
  scene: {
    title: "One integrator, one VPN account, two ways to renew the contract",
    caption: "Both lanes read the same questionnaire and contract. The trap counts answers; the fix tests them.",
    lanes: [
      { key: "pitch", label: "Renew on the sales pitch", sub: "answered = acceptable", tone: "trap", on: /sales pitch/i, stages: [
        { id: "t-q", icon: "📝", t: "Questionnaire", s: "12 questions answered?" },
        { id: "t-c", icon: "📄", t: "Contract", s: "MSA and SOW from 2019" },
        { id: "t-m", icon: "📈", t: "Monitoring", s: "what can be measured?", diff: true },
        { id: "t-a", icon: "🔑", t: "Access", s: "vendor VPN account" },
        { id: "t-out", icon: "🏁", t: "Decision", s: "renewed as is", out: true } ] },
      { key: "dd", label: "Due diligence", sub: "assertions, terms, SLO monitoring", tone: "fix", on: /due diligence/i, stages: [
        { id: "d-q", icon: "🔎", t: "Test each answer", s: "assertion -> finding" },
        { id: "d-c", icon: "📄", t: "Contract terms", s: "audit, breach notice, SLA" },
        { id: "d-m", icon: "📈", t: "SLA monitoring", s: "SLO vs monthly report", diff: true },
        { id: "d-a", icon: "🔑", t: "Access", s: "named, MFA, time-limited" },
        { id: "d-out", icon: "🏁", t: "Decision", s: "renew on conditions", out: true } ] },
    ],
  },

  async run(s, H) {
    const qa = parseQuestionnaire(await H.loadText(s, DATA + "conveytech_questionnaire.md"));
    const contracts = await H.loadCSV(s, DATA + "vendor_contracts.csv");
    const report = await H.loadCSV(s, DATA + "sla_report.csv");
    const ct = contracts.find((c) => c.vendor === VENDOR);

    // ---------------------------------------------------------------- Method 1
    s.phase("Method 1: renew on the sales pitch (every question answered)");
    s.log("Procurement's checklist: did the vendor answer every question? Is there a signed contract?", "note");
    s.show("t-q", "counting answers…", "hot");
    let answered = 0;
    for (const x of qa) {
      if (x.a) answered++;
      s.log(`  Q${x.n} answered: "${x.a.slice(0, 60)}${x.a.length > 60 ? "…" : ""}"  -> accepted`, "flow");
      await s.wait(150);
    }
    s.show("t-q", `${answered}/${qa.length} answered`, "done");
    s.trace.push({ label: "Questionnaire (sales pitch)", outcome: `${answered}/${qa.length} answered, all accepted at face value`, good: false });
    s.show("t-c", `${ct.agreements} signed`, "done");
    s.log(`  Contract on file: ${ct.agreements}. Signed, so the contract box is ticked.`, "flow");
    await s.wait(400);
    const trapMeasurable = ct.slo_metric !== "";
    s.show("t-m", trapMeasurable ? "SLO exists" : "nothing to measure", trapMeasurable ? "good" : "bad");
    s.log(`  Service levels: ${trapMeasurable ? ct.slo_metric : "none in the contract - nobody notices"}`, "bad");
    s.trace.push({ label: "Service-level monitoring (sales pitch)", outcome: "no SLO, so nothing is measured", good: false });
    const trapAccess = { account: "conveytech-support (shared)", mfa: "no", hours: "always enabled", device: "any, incl. personal" };
    s.panel(`vendor:  ${VENDOR}\nstatus:  RENEWED (auto-renewal)\naccount: ${trapAccess.account}\nMFA:     ${trapAccess.mfa}\nhours:   ${trapAccess.hours}\ndevices: ${trapAccess.device}\naudit:   ${ct.right_to_audit}`);
    s.show("t-a", "shared, always on, no MFA", "bad");
    s.log("  Access unchanged: one shared account, no MFA, always enabled.", "bad");
    s.trace.push({ label: "Vendor access (sales pitch)", outcome: "shared, always-on account kept", good: false });
    s.show("t-out", "renewed as is", "bad");
    await s.pause({
      title: "the sales-pitch renewal is done",
      outcome: `ConveyTech answered **${answered} of ${qa.length}** questions, so it was renewed. The contract still has **no right to audit, no breach-notice time and no SLA**, and the **shared, always-on VPN account** that was misused in Lab 14 stays exactly as it was.`,
      next: "run due diligence on the same answers and contract",
    });

    // ---------------------------------------------------------------- Method 2
    s.phase("Method 2: due diligence (answers are assertions, terms are tested)");
    s.log("Each answer is a claim made by the vendor. Flag the ones that describe a risk, and ask for evidence.", "note");
    s.show("d-q", "testing answers…", "hot");
    const findings = [];
    for (const x of qa) {
      const hitFlags = RED_FLAGS.filter((f) => f.re.test(x.a));
      if (hitFlags.length) {
        findings.push({ n: x.n, why: hitFlags[0].why });
        s.log(`  Q${x.n}: ${hitFlags[0].why}`, "bad");
      } else {
        s.log(`  Q${x.n}: no finding - still ask for evidence`, "good");
      }
      await s.wait(180);
    }
    s.show("d-q", `${findings.length} findings from ${qa.length} answers`, "bad");
    s.trace.push({ label: "Questionnaire (due diligence)", outcome: `${findings.length} answers are findings, not assurances`, good: true });
    s.show("d-c", "checking terms…", "hot");
    const gaps = [];
    for (const t of REQUIRED_TERMS) {
      const ok = t.ok(ct);
      if (!ok) gaps.push(t.label);
      s.log(`  ${t.label}: ${ok ? "present" : "MISSING"}`, ok ? "good" : "bad");
      s.trace.push({ label: `Contract term: ${t.label}`, outcome: ok ? "present" : "missing from the MSA/SOW", good: ok });
      await s.wait(300);
    }
    s.show("d-c", `${gaps.length} of ${REQUIRED_TERMS.length} terms missing`, gaps.length ? "bad" : "good");

    // What SLA monitoring proves when an SLO exists: ManagedSOC Partners' P1 acknowledgement objective.
    s.show("d-m", "replaying SLA reports…", "hot");
    const soc = contracts.find((c) => c.vendor === "ManagedSOC Partners");
    const target = Number(soc.slo_target);
    const months = report.filter((r) => r.vendor === soc.vendor && r.metric === soc.slo_metric);
    const breaches = months.filter((r) => (soc.slo_direction === "max" ? Number(r.value) > target : Number(r.value) < target));
    s.log(`  Comparison: ${soc.vendor} SLO ${soc.slo_metric} <= ${target}. Monthly values: ${months.map((m) => m.value).join(", ")}`, "flow");
    s.log(`  ${breaches.length} breach month(s): ${breaches.map((b) => b.month).join(", ")} - service credits can be claimed`, "turn");
    s.log(`  ${VENDOR}: no SLO in the contract, so the same check is impossible until one is added`, "bad");
    s.trace.push({ label: "SLA monitoring", outcome: `${soc.vendor} breached in ${breaches.length} months; ${VENDOR} cannot be measured`, good: true });
    s.show("d-m", `SOC: ${breaches.length} breaches; ConveyTech: no SLO`, "good");
    await s.wait(400);
    const conditions = [
      "individual named accounts, one per engineer",
      "MFA on the vendor VPN",
      "account enabled only for approved support windows",
      "no personal or freelance devices unless approved",
      "right to audit, 24-hour breach notice and an SLA at renewal",
    ];
    s.panel(`vendor:  ${VENDOR}\nstatus:  CONDITIONAL - renew only if:\n${conditions.map((c, i) => `  ${i + 1}. ${c}`).join("\n")}\nowner:   Rachel Ong (contract), Kumar Selvam (service)`);
    s.show("d-a", "named + MFA + time-limited", "good");
    s.log(`  Conditions set: ${conditions.length}. Shared account to be retired.`, "good");
    s.trace.push({ label: "Vendor access (due diligence)", outcome: "named MFA accounts, time-limited windows", good: true });
    s.show("d-out", "renew on conditions", "good");
    s.log(`Decision: conditional renewal with ${conditions.length} conditions; ${findings.length} findings and ${gaps.length} contract gaps recorded.`, "result");

    return {
      final: `Due diligence turned ${findings.length} of ConveyTech's ${qa.length} answers into findings and found ${gaps.length} missing contract terms, so renewal became conditional: named MFA accounts, time-limited access and audit, breach-notice and SLA terms. The sales-pitch renewal kept the shared, always-on account because every question had an answer.`,
      compare: {
        cols: [
          { title: "Renew on the sales pitch", short: "Sales pitch", tone: "trap", verdict: `**${answered}/${qa.length} answered = approved.** Shared, always-on account kept; nothing can be measured or audited.` },
          { title: "Due diligence", short: "Due diligence", tone: "fix", verdict: `**${findings.length} findings, ${gaps.length} contract gaps.** Renewal is conditional on named MFA accounts and new terms.` },
        ],
        rows: [
          ["Questionnaire answers", `${answered} accepted`, { v: `${findings.length} findings`, tone: "bad" }],
          ["Right to audit", { v: "not checked", tone: "bad" }, { v: "missing - required at renewal", tone: "good" }],
          ["Service levels", { v: "not measured", tone: "bad" }, { v: `SLO required; SOC breaches found: ${breaches.length}`, tone: "good" }],
          ["Vendor VPN account", { v: "shared, always on, no MFA", tone: "bad" }, { v: "named, MFA, time-limited", tone: "good" }],
          ["Decision", { v: "renewed as is", tone: "bad" }, { v: "conditional renewal", tone: "good" }],
        ],
        note: "Same questionnaire, same contract register, same SLA reports. Only the review method changes.",
      },
      checks: [
        { label: "The sales-pitch review accepts every answered question", pass: answered === qa.length && qa.length === 12 },
        { label: "The sales-pitch renewal leaves the shared, always-on account in place", pass: /shared/.test(trapAccess.account) && trapAccess.mfa === "no" },
        { label: "Due diligence finds at least six answers that are risks, not assurances", pass: findings.length >= 6 },
        { label: "ConveyTech's contract lacks all three required terms (audit, breach notice, SLO)", pass: gaps.length === REQUIRED_TERMS.length },
        { label: "SLA monitoring catches ManagedSOC's breach months from sla_report.csv", pass: breaches.length === 2 },
        { label: "The due diligence decision is conditional and requires named MFA accounts", pass: conditions.some((c) => /named/.test(c)) && conditions.some((c) => /MFA/.test(c)) },
      ],
    };
  },
};
