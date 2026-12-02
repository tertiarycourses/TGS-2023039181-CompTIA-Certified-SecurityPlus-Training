// Lab 12 · SY0-801 4.3 · Highest CVSS first? Severity is not the same as risk.
// The trap: this week's four fix slots go to the four highest CVSS base scores.
// The fix: apply the first rule of Northstar's remediation standard (known-exploited on an internet-facing or
// critical asset = P1), then prove the work with validation rescans.
// (The full lab prioritises all 21 findings P1-P4, adds the penetration test, SLAs, owners and every P1/P2 rescan;
// this shows the principle on the P1 rule and two rescans.)

const DATA = "sims/data/lab12/";
const SLOTS = 4;                                    // fixes the team can do this week
const CSPM_EQUIV = { critical: 9.5, high: 7.5, medium: 5.0, low: 2.0 };   // sla_policy.md section 1
const RESCAN_FOCUS = ["V-008", "V-006"];            // the two rescans this simulation shows
const P1_SLA_DAYS = 7;

const isP1 = (f) => f.kev === "yes" && (f.exposure === "internet" || f.criticality === "critical");
const row = (f) => `${f.id.padEnd(5)} ${f.host.padEnd(19)} ${f.cvss.toFixed(1).padStart(4)}  kev=${f.kev.padEnd(3)} ${f.criticality.padEnd(8)} ${f.exposure}`;
const addDays = (iso, d) => { const t = new Date(iso + "T00:00:00Z"); t.setUTCDate(t.getUTCDate() + d); return t.toISOString().slice(0, 10); };

export default {
  id: 12,
  panelTitle: "This week's fix list (what the team will work on)",
  scene: {
    title: "19 findings, four fix slots this week: which four?",
    caption: "Both lanes read the same scanner and CSPM findings. Only the second weighs exploitation, exposure and asset value - and then checks the fixes worked.",
    lanes: [
      { key: "cvss", label: "Sort by CVSS alone", sub: "highest base score first", tone: "trap", on: /cvss/i, stages: [
        { id: "v-load", icon: "📥", t: "Load findings", s: "scanner + CSPM" },
        { id: "v-sort", icon: "🔢", t: "Sort", s: "base score, descending", diff: true },
        { id: "v-pick", icon: "📋", t: "Pick top 4", s: "this week's slots" },
        { id: "v-miss", icon: "🕳️", t: "Left for later", s: "known-exploited items?" },
        { id: "v-out", icon: "🏁", t: "Outcome", s: "what attackers can still use", out: true } ] },
      { key: "pol", label: "Policy: exploitation + context", sub: "sla_policy.md rule P1, then rescan", tone: "fix", on: /policy/i, stages: [
        { id: "p-load", icon: "📥", t: "Load + enrich", s: "asset criticality and exposure" },
        { id: "p-rule", icon: "⚖️", t: "Apply P1 rule", s: "known-exploited AND internet/critical", diff: true },
        { id: "p-pick", icon: "📋", t: "This week", s: "the P1 findings" },
        { id: "p-scan", icon: "🔁", t: "Validation rescan", s: "did the fix work?" },
        { id: "p-out", icon: "🏁", t: "Outcome", s: "risk reduced, proven", out: true } ] },
    ],
  },

  async run(s, H) {
    const crit = Object.fromEntries((await H.loadCSV(s, DATA + "asset_criticality.csv")).map((r) => [r.host, r]));
    const scan = await H.loadCSV(s, DATA + "scanner_export.csv");
    const cspm = await H.loadCSV(s, DATA + "cspm_findings.csv");
    const rescans = await H.loadJSON(s, DATA + "rescan_results.json");
    const findings = [
      ...scan.map((r) => ({ id: r.finding_id, host: r.host, title: r.title, cvss: Number(r.cvss_base), expl: r.exploit_available, kev: r.known_exploited, first: r.first_seen, method: r.detection_method })),
      ...cspm.map((r) => ({ id: r.finding_id, host: r.host, title: r.rule, cvss: CSPM_EQUIV[r.severity], expl: "no", kev: "no", first: r.first_seen, method: "cspm" })),
    ].map((f) => ({ ...f, criticality: crit[f.host].criticality, exposure: crit[f.host].exposure }));
    const rescan = (id) => rescans.results[id] || { status: "still-open", detail: "not remediated yet" };

    // ---------------------------------------------------------------- the trap
    s.phase("Method 1: sort by CVSS base score alone");
    s.log(`${findings.length} findings from the monthly scan and CSPM. The team has ${SLOTS} fix slots this week.`, "note");
    s.show("v-load", `${findings.length} findings`, "done");
    await s.wait(400);
    // stable sort: score descending, then finding order
    const byCvss = findings.map((f, i) => ({ f, i })).sort((a, b) => b.f.cvss - a.f.cvss || a.i - b.i).map((x) => x.f);
    s.show("v-sort", `top score ${byCvss[0].cvss.toFixed(1)}`, "done");
    const cvssPick = byCvss.slice(0, SLOTS);
    s.panel(["id    host                cvss  context", ...cvssPick.map(row)].join("\n"));
    s.log("This week's list, highest CVSS first:", "turn");
    for (const f of cvssPick) {
      s.log(`  ${f.id} ${f.title} on ${f.host} - CVSS ${f.cvss.toFixed(1)} (${f.method})`, "flow");
      s.trace.push({ label: `CVSS pick: ${f.id} ${f.host}`, outcome: `CVSS ${f.cvss.toFixed(1)}, known-exploited ${f.kev}`, good: isP1(f) });
      await s.wait(300);
    }
    s.show("v-pick", cvssPick.map((f) => f.id).join(", "), "done");
    const missedKev = findings.filter(isP1).filter((f) => !cvssPick.includes(f));
    s.log("Known-exploited findings on internet-facing or critical assets that did NOT make the list:", "turn");
    for (const f of missedKev) {
      s.log(`  ${f.id} ${f.title} on ${f.host} - CVSS ${f.cvss.toFixed(1)}, ${f.exposure}, ${f.criticality}`, "bad");
      s.trace.push({ label: `Deferred: ${f.id} ${f.host}`, outcome: `known-exploited, ${f.exposure}/${f.criticality} - waits a month`, good: false });
      await s.wait(250);
    }
    s.show("v-miss", `${missedKev.length} known-exploited deferred`, "bad");
    const unpatchable = cvssPick.filter((f) => /unsupported/i.test(f.title));
    const bannerOnly = cvssPick.filter((f) => f.method === "network-banner");
    s.log(`Slots spent on items that cannot be patched (${unpatchable.map((f) => f.id).join(", ") || "none"}) or were inferred from a file name (${bannerOnly.map((f) => f.id).join(", ") || "none"}).`, "bad");
    s.show("v-out", `${missedKev.length} actively exploited flaws left open`, "bad");
    s.log(`Result: four 'critical' tickets, while ${missedKev.length} vulnerabilities attackers are already using wait for next month.`, "result");

    await s.pause({
      title: "sorting by CVSS has finished",
      outcome: `The four highest scores filled every slot, so **${missedKev.length} known-exploited findings** (${missedKev.map((f) => `${f.id} ${f.host}`).join(", ")}) wait a month. One slot went to an OS with no patch and one to a result **inferred from a file name**.`,
      next: "apply the remediation standard's P1 rule, then rescan",
    });

    // ----------------------------------------------------------------- the fix
    s.phase("Method 2: policy - known-exploited, exposure and asset criticality");
    s.log("sla_policy.md, rule P1: known_exploited = yes AND (exposure = internet OR criticality = critical) -> fix in 7 days.", "note");
    s.show("p-load", `${findings.length} findings enriched`, "done");
    s.show("p-rule", "testing each finding…", "hot");
    const p1 = [];
    for (const f of byCvss) {
      const hit = isP1(f);
      if (hit) p1.push(f);
      if (f.kev === "yes" || f.cvss >= 9) {
        s.log(`  ${f.id} ${f.host.padEnd(18)} CVSS ${f.cvss.toFixed(1)} kev=${f.kev} ${f.exposure}/${f.criticality} -> ${hit ? "P1" : "not P1"}`, hit ? "good" : "flow");
        await s.wait(200);
      }
    }
    s.show("p-rule", `${p1.length} findings match P1`, "good");
    s.panel(["id    host                cvss  context", ...p1.map(row)].join("\n"));
    for (const f of p1) s.trace.push({ label: `P1: ${f.id} ${f.host}`, outcome: `due ${addDays(f.first, P1_SLA_DAYS)} (CVSS ${f.cvss.toFixed(1)})`, good: true });
    s.show("p-pick", p1.map((f) => f.id).join(", "), "good");
    await s.wait(400);

    s.log(`Verification: rescans on ${rescans.rescan_date}, a week after the team reported fixes.`, "turn");
    s.show("p-scan", "rescanning…", "hot");
    const shown = {};
    for (const id of RESCAN_FOCUS) {
      const f = findings.find((x) => x.id === id);
      const r = rescan(id);
      shown[id] = r.status;
      const overdue = isP1(f) && r.status === "still-open" && rescans.rescan_date > addDays(f.first, P1_SLA_DAYS);
      s.log(`  ${id} ${f.host}: ${r.status} - ${r.detail}${overdue ? "  [OVERDUE]" : ""}`, r.status === "verified-fixed" ? "good" : "bad");
      s.trace.push({ label: `Rescan ${id} ${f.host}`, outcome: `${r.status}${overdue ? ", past its 7-day SLA" : ""}`, good: true });
      await s.wait(400);
    }
    s.show("p-scan", `${RESCAN_FOCUS[0]} ${shown[RESCAN_FOCUS[0]]}, ${RESCAN_FOCUS[1]} ${shown[RESCAN_FOCUS[1]]}`, "good");
    s.show("p-out", "the right four, and proof of what is still open", "good");
    s.log(`Result: the ${p1.length} P1 slots go to flaws attackers are using; the rescan catches one reported fix that failed and one 10.0 that was never real.`, "result");

    const v008 = findings.find((f) => f.id === "V-008");
    const v006 = findings.find((f) => f.id === "V-006");
    return {
      final: `The P1 rule puts ${p1.map((f) => f.id).join(", ")} into this week's slots - every one known-exploited on an internet-facing or critical asset, including ${p1.filter((f) => f.cvss < 9).length} with CVSS below 9. Sorting by CVSS deferred ${missedKev.length} of them and spent slots on an unpatchable OS and a banner guess. Rescans then show V-008 is still open after its "fix" and V-006 is a false positive.`,
      compare: {
        cols: [
          { title: "Highest CVSS first", short: "CVSS only", tone: "trap", verdict: `**${missedKev.length}/${p1.length} known-exploited P1s deferred**; slots spent on a false positive and an unpatchable OS.` },
          { title: "P1 rule + validation rescan", short: "Policy", tone: "fix", verdict: `**${p1.length}/${p1.length} P1s** in this week's slots; the rescan proves which fix failed and which finding was never real.` },
        ],
        rows: [
          ["This week's slots", cvssPick.map((f) => f.id).join(", "), p1.map((f) => f.id).join(", ")],
          ["Known-exploited P1s covered", { v: `${p1.length - missedKev.length}/${p1.length}`, tone: "bad" }, { v: `${p1.length}/${p1.length}`, tone: "good" }],
          ["Internet-facing V-011 (CVSS 7.5, exploited)", { v: "deferred", tone: "bad" }, { v: "P1, due in 7 days", tone: "good" }],
          ["V-006 Log4Shell (10.0, file-name guess)", { v: "slot used", tone: "bad" }, { v: `rescan: ${shown["V-006"]}`, tone: "good" }],
          ["V-008 backup server after 'fix'", { v: "not checked", tone: "bad" }, { v: `rescan: ${shown["V-008"]}`, tone: "good" }],
        ],
        note: "Same 19 findings in both runs. The full lab adds the penetration test, P2-P4, SLAs, owners and every rescan.",
      },
      checks: [
        { label: "Sorting by CVSS alone defers at least two known-exploited P1 findings", pass: missedKev.length >= 2 },
        { label: "The CVSS-only list spends a slot on a finding the rescan proves is a false positive", pass: cvssPick.some((f) => rescan(f.id).status === "false-positive") },
        { label: "Every finding the P1 rule selects is known-exploited on an internet-facing or critical asset", pass: p1.length > 0 && p1.every((f) => f.kev === "yes" && (f.exposure === "internet" || f.criticality === "critical")) },
        { label: "The P1 rule includes the internet-facing V-011 despite its CVSS of 7.5", pass: p1.some((f) => f.id === "V-011" && f.cvss < 9) },
        { label: "The rescan shows V-008 still open after its 7-day SLA (a failed fix)", pass: isP1(v008) && shown["V-008"] === "still-open" && rescans.rescan_date > addDays(v008.first, P1_SLA_DAYS) },
        { label: "The rescan proves the CVSS 10.0 V-006 result is a false positive", pass: v006.cvss === 10 && shown["V-006"] === "false-positive" },
      ],
    };
  },
};
