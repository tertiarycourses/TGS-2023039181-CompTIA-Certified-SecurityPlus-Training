// Lab 10 · SY0-801 3.4 · The backups said "success": ransomware against untested, mutable backups.
// The trap: today's backup jobs (labs/resources/lab10/backup_job_report.csv) when ransomware reaches the
// data centre. The fix: the same systems with an immutable offsite copy, a backup interval that meets the
// tolerable data loss, and a restore test that measured the restore time (business_impact.csv sets the limits).
// (The full lab plans all seven services and every backup gap; this shows the principle on three systems.)

const DATA = "sims/data/lab10/";
const REPORT_DATE = Date.UTC(2026, 10, 20);
const SYSTEMS = ["ERPDB01", "WMS01", "DC01"];
// The attack: ransomware detonates at 16:40 on the report date, with domain admin rights in the data centre.
const ATTACK_H = 16 + 40 / 60;
const JOB_HOUR = 23;                      // today's nightly jobs finish at 23:00
// Places the attacker can reach: BKP01 is on the domain, and BKP01 holds the bucket's delete credentials
// (object lock was switched off by hand - Lab 8 drift DR-01). An immutable copy survives wherever it is.
const REACHABLE = ["BKP01", "bucket-backup"];
// The fix: restore times measured in each system's restore test (synthetic results for this simulation).
const MEASURED_RESTORE_H = { ERPDB01: 5.5, WMS01: 3, DC01: 1.5 };

const days = (iso) => (iso && iso !== "never" ? Math.round((REPORT_DATE - Date.parse(iso + "T00:00:00Z")) / 86400000) : null);
const survives = (c) => c.immutable || !REACHABLE.includes(c.location);

// Replay the attack against one system's backup design.
function attack(j) {
  const clean = j.copies.filter(survives);
  const lossH = clean.length ? j.lastCopyAgoH : null;          // no clean copy = nothing to roll back to
  const rpoOk = lossH !== null && lossH <= j.svc.maxLoss;
  const rtoOk = clean.length > 0 && j.restoreH !== null && j.restoreH < j.svc.mtd;
  return { system: j.system, clean, lossH, rpoOk, rtoOk, intervalOk: j.interval <= j.svc.maxLoss };
}

const table = (jobs) => ["system   every  copies (location: immutable?)          restore test", ...jobs.map((j) =>
  `${j.system.padEnd(8)} ${String(j.interval).padStart(4)}h  ${j.copies.map((c) => `${c.location}: ${c.immutable ? "yes" : "no"}`).join(", ").padEnd(36)} ${
    j.restoreH !== null ? j.restoreH + " h measured" : j.testAge === null ? "never" : j.testAge + " days ago"}`)].join("\n");

export default {
  id: 10,
  panelTitle: "The backup design in force",
  scene: {
    title: "Ransomware reaches the data centre at 16:40: what can Northstar restore?",
    caption: "Both lanes face the same attack on ERPDB01, WMS01 and DC01. Only the backup design changes.",
    lanes: [
      { key: "today", label: "Today's backups", sub: "backup_job_report.csv · every job says success", tone: "trap", on: /today/i, stages: [
        { id: "t-report", icon: "📋", t: "Backup design", s: "copies, immutability, tests" },
        { id: "t-attack", icon: "💥", t: "Ransomware", s: "encrypts and deletes what it reaches" },
        { id: "t-clean", icon: "🧊", t: "Clean copies left", s: "immutable or out of reach?", diff: true },
        { id: "t-rpo", icon: "⏱️", t: "Data lost vs RPO", s: "max tolerable data loss" },
        { id: "t-out", icon: "🏁", t: "Outcome", s: "restored within the downtime limit?", out: true } ] },
      { key: "fixed", label: "Immutable, offsite, tested", sub: "object lock · interval from the RPO · restore tests", tone: "fix", on: /immutable/i, stages: [
        { id: "f-report", icon: "📋", t: "Backup design", s: "same three systems" },
        { id: "f-attack", icon: "💥", t: "Ransomware", s: "the same attack at 16:40" },
        { id: "f-clean", icon: "🧊", t: "Clean copies left", s: "immutable offsite copy", diff: true },
        { id: "f-rpo", icon: "⏱️", t: "Data lost vs RPO", s: "interval set from the RPO" },
        { id: "f-out", icon: "🏁", t: "Outcome", s: "measured restore vs downtime limit", out: true } ] },
    ],
  },

  async run(s, H) {
    const report = await H.loadCSV(s, DATA + "backup_job_report.csv");
    const impact = await H.loadCSV(s, DATA + "business_impact.csv");
    const svcOf = (id) => { const r = impact.find((x) => x.service_id === id);
      return { id, name: r.service, mtd: Number(r.max_tolerable_downtime_h), maxLoss: Number(r.max_tolerable_data_loss_h) }; };

    // Whole-report view: the three numbers behind "every job reported success".
    const immutableJobs = report.filter((j) => j.immutable === "yes").length;
    const testedJobs = report.filter((j) => days(j.last_restore_test) !== null && days(j.last_restore_test) <= 365).length;
    const twoCopyJobs = report.filter((j) => Number(j.backup_copies) >= 2).length;

    const todayJobs = report.filter((j) => SYSTEMS.includes(j.system)).map((j) => ({
      system: j.system, svc: svcOf(j.service_id), interval: Number(j.interval_hours),
      copies: j.locations.split(";").map((x) => ({ location: x.trim(), immutable: j.immutable === "yes" })),
      lastCopyAgoH: (days(j.last_success) - 1) * 24 + (24 - JOB_HOUR) + ATTACK_H,
      testAge: days(j.last_restore_test), restoreH: null,             // untested: restore time unknown
    }));

    async function replay(jobs, P) {
      s.panel(table(jobs));
      s.show(`${P}-report`, `${jobs.length} systems`, "done");
      await s.wait(400);
      s.show(`${P}-attack`, "16:40 detonation", "hot");
      s.log("16:40 - ransomware runs with domain admin rights: it encrypts BKP01 and deletes every mutable copy it can reach.", "turn");
      await s.wait(600);
      s.show(`${P}-attack`, `reached: ${REACHABLE.join(", ")}`, "done");
      const res = jobs.map(attack);

      s.show(`${P}-clean`, "checking…", "hot");
      for (const [i, r] of res.entries()) {
        s.log(`  ${r.system}: ${jobs[i].copies.map((c) => `${c.location}${c.immutable ? " (immutable)" : ""} -> ${survives(c) ? "survives" : "destroyed"}`).join("; ")}`, r.clean.length ? "good" : "bad");
        s.trace.push({ label: `${r.system}: backup copies after the attack`, outcome: r.clean.length ? `clean copy in ${r.clean.map((c) => c.location).join(", ")}` : "no clean copy left", good: r.clean.length > 0 });
        await s.wait(350);
      }
      const cleanN = res.filter((r) => r.clean.length).length;
      s.show(`${P}-clean`, `${cleanN}/${res.length} keep a clean copy`, cleanN === res.length ? "good" : "bad");

      s.show(`${P}-rpo`, "measuring…", "hot");
      for (const [i, r] of res.entries()) {
        const j = jobs[i];
        const loss = r.lossH === null ? "everything - no clean copy" : `${r.lossH.toFixed(1)} h since the last clean copy`;
        s.log(`  ${r.system} (${j.svc.name}): data lost ${loss}; tolerable ${j.svc.maxLoss} h; backups every ${j.interval} h${r.intervalOk ? "" : " - too slow even without an attack"}`, r.rpoOk ? "good" : "bad");
        s.trace.push({ label: `${r.system}: data lost vs tolerable ${j.svc.maxLoss} h`, outcome: loss, good: r.rpoOk });
        await s.wait(300);
      }
      const rpoN = res.filter((r) => r.rpoOk).length;
      s.show(`${P}-rpo`, `${rpoN}/${res.length} within tolerable loss`, rpoN === res.length ? "good" : "bad");

      for (const [i, r] of res.entries()) {
        const j = jobs[i];
        const how = !r.clean.length ? "impossible - nothing to restore" : j.restoreH === null
          ? `unknown - last restore test ${j.testAge === null ? "never" : j.testAge + " days ago"}` : `${j.restoreH} h, measured in the restore test`;
        s.log(`  ${r.system}: restore ${how}; downtime limit ${j.svc.mtd} h`, r.rtoOk ? "good" : "bad");
        s.trace.push({ label: `${r.system}: restore vs ${j.svc.mtd} h downtime limit`, outcome: how, good: r.rtoOk });
        await s.wait(300);
      }
      const okN = res.filter((r) => r.rtoOk && r.rpoOk).length;
      s.show(`${P}-out`, `${okN}/${res.length} recovered within limits`, okN === res.length ? "good" : "bad");
      return { res, cleanN, rpoN, okN, slow: res.filter((r) => !r.intervalOk).map((r) => r.system) };
    }

    // ------------------------------------------------------------ Method 1
    s.phase("Method 1: today's backups (every job reports success)");
    s.log(`Whole report: ${immutableJobs}/${report.length} jobs immutable, ${testedJobs}/${report.length} restore-tested in the last 12 months, ${twoCopyJobs}/${report.length} with two copies (3-2-1 needs more).`, "note");
    s.show("t-report", "reading…", "hot");
    const today = await replay(todayJobs, "t");

    await s.pause({
      title: "today's backups have been attacked",
      outcome: `Every job reported success, yet **${today.cleanN} of ${todayJobs.length}** systems keep a clean copy and **${today.okN} of ${todayJobs.length}** recover within their limits. Across the report, ${immutableJobs} of ${report.length} jobs are immutable and ${testedJobs} of ${report.length} were restore-tested in the last 12 months.`,
      next: "replay the same attack against immutable, offsite, tested backups",
    });

    // ------------------------------------------------------------ Method 2
    s.phase("Method 2: immutable offsite copies, interval from the RPO, tested restores");
    s.log("Per system: keep BKP01, add a bucket-backup copy under object lock (immutable for its retention), back up at least as often as the tolerable data loss, and run a restore test that measures the time.", "note");
    const fixedJobs = todayJobs.map((j) => {
      const interval = Math.min(24, j.svc.maxLoss);
      return { ...j, interval, copies: [{ location: "BKP01", immutable: false }, { location: "bucket-backup", immutable: true }],
        lastCopyAgoH: ATTACK_H % interval, restoreH: MEASURED_RESTORE_H[j.system] };
    });
    s.show("f-report", "reading…", "hot");
    const fixed = await replay(fixedJobs, "f");

    return {
      final: `With an immutable offsite copy, a backup interval set from each tolerable data loss and a measured restore test, all ${fixed.okN} of ${fixedJobs.length} systems recover within their limits. Today's design reports success every night but leaves ${today.cleanN} clean copies after the same attack, because every copy is mutable and reachable and no restore has been proven.`,
      compare: {
        cols: [
          { title: "Today's backups", short: "Today", tone: "trap", verdict: `**${today.cleanN}/${todayJobs.length}** clean copies after the attack; **${today.okN}/${todayJobs.length}** services recovered within limits.` },
          { title: "Immutable, offsite, tested", short: "Fixed", tone: "fix", verdict: `**${fixed.cleanN}/${fixedJobs.length}** clean copies; **${fixed.okN}/${fixedJobs.length}** recovered within RPO and downtime limits.` },
        ],
        rows: [
          ["Immutable copy", { v: "none", tone: "bad" }, { v: "bucket-backup (object lock)", tone: "good" }],
          ["Clean copies after the attack", { v: `${today.cleanN}/${todayJobs.length}`, tone: "bad" }, { v: `${fixed.cleanN}/${fixedJobs.length}`, tone: "good" }],
          ["Backup interval meets tolerable loss", { v: today.slow.length ? `no: ${today.slow.join(", ")}` : "yes", tone: today.slow.length ? "bad" : "" }, { v: fixed.slow.length ? `no: ${fixed.slow.join(", ")}` : "yes", tone: "good" }],
          ["Within tolerable data loss", { v: `${today.rpoN}/${todayJobs.length}`, tone: "bad" }, { v: `${fixed.rpoN}/${fixedJobs.length}`, tone: "good" }],
          ["Restore time known", { v: "no (never or 14 months)", tone: "bad" }, { v: "yes (measured)", tone: "good" }],
          ["Recovered within limits", { v: `${today.okN}/${todayJobs.length}`, tone: "bad" }, { v: `${fixed.okN}/${fixedJobs.length}`, tone: "good" }],
        ],
        note: "Same attack, same systems and the same business impact limits; only the backup design changes.",
      },
      checks: [
        { label: "Today no backup job in the report has an immutable copy", pass: immutableJobs === 0 },
        { label: "Today no job has had a restore test in the last 12 months", pass: testedJobs === 0 },
        { label: "Under today's design the attack leaves no clean copy of ERPDB01, WMS01 or DC01", pass: today.cleanN === 0 },
        { label: "Nightly backups cannot meet the tolerable data loss for ERPDB01 and WMS01", pass: ["ERPDB01", "WMS01"].every((x) => today.slow.includes(x)) },
        { label: "With an immutable offsite copy every system keeps a clean copy", pass: fixed.cleanN === fixedJobs.length },
        { label: "With the fixed design every system's data loss is within its tolerable loss", pass: fixed.rpoN === fixedJobs.length },
        { label: "Every measured restore finishes within the maximum tolerable downtime", pass: fixed.okN === fixedJobs.length },
      ],
    };
  },
};
