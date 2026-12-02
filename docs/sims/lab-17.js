// Lab 17 · SY0-801 5.6 · Completion rate is not behaviour: find the department at risk.
// The trap: judge the awareness programme by training completion (labs/resources/lab17/training_completion.csv),
// report the organisation-wide figure to the board and target the department with the lowest completion.
// The fix: measure behaviour from three quarters of phishing simulations (phishing_simulation_results.csv) -
// click, credential-entry and report rates and their trend - and combine them into a department-level personnel
// behaviour risk score (the same formula as awareness_metrics.py) to choose targeted and corrective training.
// (The full lab writes the whole programme, the 90-day plan and the board report; this shows the targeting decision.)

const DATA = "sims/data/lab17/";
// Same weights as labs/resources/lab17/awareness_metrics.py
const W = { cred: 0.4, click: 0.3, noReport: 0.2, noRefresh: 0.1 };
const pct = (part, whole) => Math.round((1000 * Number(part)) / Number(whole)) / 10;

export default {
  id: 17,
  panelTitle: "The awareness report going to the board",
  scene: {
    title: "900 staff, eight departments: who gets the targeted training?",
    caption: "Both lanes use the same Northstar data. One reads who finished a course; the other reads what people did.",
    lanes: [
      { key: "comp", label: "Completion rate", sub: "training_completion.csv", tone: "trap", on: /completion/i, stages: [
        { id: "c-load", icon: "📚", t: "Load records", s: "onboarding and refresher" },
        { id: "c-org", icon: "📊", t: "Headline figure", s: "organisation-wide %" },
        { id: "c-rank", icon: "🎯", t: "Pick the target", s: "lowest completion", diff: true },
        { id: "c-out", icon: "🏁", t: "Board message", s: "programme a success?", out: true } ] },
      { key: "beh", label: "Behaviour metrics", sub: "phishing simulations Q1-Q3", tone: "fix", on: /behaviour/i, stages: [
        { id: "b-load", icon: "🎣", t: "Load simulations", s: "3 campaigns x 8 departments" },
        { id: "b-rates", icon: "📊", t: "Click, credential, report", s: "latest quarter + trend" },
        { id: "b-score", icon: "🎯", t: "Behaviour risk score", s: "per department", diff: true },
        { id: "b-plan", icon: "🗓️", t: "Training plan", s: "targeted + corrective" },
        { id: "b-out", icon: "🏁", t: "Board message", s: "what changed, what next", out: true } ] },
    ],
  },

  async run(s, H) {
    const training = await H.loadCSV(s, DATA + "training_completion.csv");
    const sims = await H.loadCSV(s, DATA + "phishing_simulation_results.csv");
    const staff = training.reduce((a, t) => a + Number(t.headcount), 0);

    // ---------------------------------------------------------------- Method 1
    s.phase("Method 1: judge the programme by training completion rate");
    s.log("The quarterly report counts who finished the onboarding course and the annual refresher.", "note");
    s.show("c-load", `${training.length} departments, ${staff} staff`, "done");
    await s.wait(400);
    const onboard = training.reduce((a, t) => a + Number(t.onboarding_complete), 0);
    const refresh = training.reduce((a, t) => a + Number(t.annual_refresher_complete), 0);
    const onboardPct = pct(onboard, staff), refreshPct = pct(refresh, staff);
    s.log(`  Onboarding complete: ${onboard}/${staff} = ${onboardPct}%`, "good");
    s.log(`  Annual refresher complete: ${refresh}/${staff} = ${refreshPct}%`, "flow");
    s.show("c-org", `${onboardPct}% onboarded`, "done");
    s.trace.push({ label: "Headline completion", outcome: `${onboardPct}% onboarding, ${refreshPct}% refresher`, good: true });
    s.show("c-rank", "ranking…", "hot");
    const byCompletion = training.map((t) => ({ dept: t.department, rate: pct(t.annual_refresher_complete, t.headcount) }))
      .sort((a, b) => a.rate - b.rate);
    s.panel(["department                refresher %", ...byCompletion.map((d) => `${d.dept.padEnd(26)}${String(d.rate).padStart(6)}`)].join("\n"));
    for (const d of byCompletion.slice(0, 4)) {
      s.log(`  ${d.dept}: ${d.rate}% refresher completion`, "flow");
      await s.wait(250);
    }
    const trapTarget = byCompletion[0].dept;
    const finRankTrap = byCompletion.findIndex((d) => d.dept === "Finance") + 1;
    s.log(`  Target chosen: ${trapTarget} (lowest completion). Finance ranks ${finRankTrap} of ${byCompletion.length}.`, "turn");
    s.show("c-rank", `target: ${trapTarget}`, "bad");
    s.trace.push({ label: "Department targeted (completion)", outcome: `${trapTarget}; Finance ranked ${finRankTrap}`, good: false });
    s.show("c-out", `"${onboardPct}% trained - success"`, "bad");
    s.log(`Board message: "${onboardPct}% of staff are trained". No measure of what anyone does with a phishing email.`, "bad");
    await s.pause({
      title: "the completion report is ready",
      outcome: `The board hears **${onboardPct}% of staff trained**, and the targeted training goes to **${trapTarget}**, the lowest completion rate. Finance - where last quarter's phishing victim worked - ranks **${finRankTrap} of ${byCompletion.length}** and gets nothing extra. Completion says who sat a course, not who still enters passwords.`,
      next: "measure behaviour from the phishing simulations instead",
    });

    // ---------------------------------------------------------------- Method 2
    s.phase("Method 2: behaviour metrics from phishing simulations");
    s.log("Latest quarter rates, the change since Q1, and a department-level behaviour risk score (never per person).", "note");
    const camps = [...new Set(sims.map((r) => r.campaign))].sort();
    s.show("b-load", `${camps.length} campaigns loaded`, "done");
    await s.wait(300);
    s.show("b-rates", "calculating…", "hot");
    const tByDept = Object.fromEntries(training.map((t) => [t.department, t]));
    const depts = [...new Set(sims.map((r) => r.department))].map((dept) => {
      const rows = sims.filter((r) => r.department === dept).sort((a, b) => a.campaign.localeCompare(b.campaign));
      const first = rows[0], last = rows[rows.length - 1];
      const click = pct(last.clicked, last.emails_sent), cred = pct(last.credentials_entered, last.emails_sent);
      const report = pct(last.reported, last.emails_sent), change = Math.round(10 * (click - pct(first.clicked, first.emails_sent))) / 10;
      const completion = pct(tByDept[dept].annual_refresher_complete, tByDept[dept].headcount);
      const score = Math.round(10 * (W.cred * cred + W.click * click + W.noReport * (100 - report) + W.noRefresh * (100 - completion))) / 10;
      return { dept, n: Number(last.emails_sent), click, cred, report, change, completion, score, sent: Number(last.emails_sent),
        credN: Number(last.credentials_entered), repN: Number(last.reported) };
    }).sort((a, b) => b.score - a.score);
    for (const d of depts) {
      s.log(`  ${d.dept.padEnd(24)} click ${String(d.click).padStart(4)}%  cred ${String(d.cred).padStart(4)}%  report ${String(d.report).padStart(4)}%  (click ${d.change >= 0 ? "+" : ""}${d.change} pts since Q1)`, d.cred >= 10 ? "bad" : "flow");
      await s.wait(220);
    }
    s.show("b-rates", `${depts.length} departments measured`, "done");
    s.show("b-score", "scoring…", "hot");
    s.panel(["department                risk  cred%  report%", ...depts.map((d) =>
      `${d.dept.padEnd(26)}${String(d.score).padStart(4)}  ${String(d.cred).padStart(5)}  ${String(d.report).padStart(7)}`)].join("\n"));
    const top = depts[0];
    for (const d of depts.slice(0, 3)) {
      s.trace.push({ label: `Behaviour risk: ${d.dept}`, outcome: `score ${d.score} (cred ${d.cred}%, report ${d.report}%)`, good: d !== top });
    }
    s.show("b-score", `${top.dept} highest (${top.score})`, "good");
    s.log(`  Highest behaviour risk: ${top.dept} at ${top.score} - ${top.cred}% entered credentials, only ${top.report}% reported.`, "turn");
    await s.wait(400);
    const totalSent = depts.reduce((a, d) => a + d.sent, 0);
    const orgCred = pct(depts.reduce((a, d) => a + d.credN, 0), totalSent);
    const orgReport = pct(depts.reduce((a, d) => a + d.repN, 0), totalSent);
    const plan = [
      `targeted: ${top.dept} - business email compromise and payment verification`,
      `corrective: one-to-one follow-up for anyone who entered credentials`,
      `targeted next: ${depts[1].dept}, ${depts[2].dept} - short one-to-many shift briefings`,
      `measure: credential-entry (org ${orgCred}%) and report rate (org ${orgReport}%) every quarter`,
    ];
    for (const p of plan) { s.log(`  Plan: ${p}`, "good"); await s.wait(200); }
    s.show("b-plan", `start with ${top.dept}`, "good");
    s.trace.push({ label: "Department targeted (behaviour)", outcome: `${top.dept}, with corrective follow-up`, good: true });
    const allFalling = depts.every((d) => d.change < 0);
    s.show("b-out", `clicks down in ${depts.filter((d) => d.change < 0).length}/${depts.length}; report rate ${orgReport}%`, "good");
    s.log(`Board message: clicks fell in every department since Q1, but ${orgCred}% still enter credentials and only ${orgReport}% report; ${top.dept} goes first.`, "result");

    const trapFin = byCompletion.find((d) => d.dept === "Finance");
    return {
      final: `Behaviour metrics put ${top.dept} first (risk score ${top.score}, ${top.cred}% credential entry against ${orgCred}% overall), so targeted and corrective training start there. The completion report would have told the board ${onboardPct}% were trained and sent the targeted training to ${trapTarget} instead.`,
      compare: {
        cols: [
          { title: "Training completion rate", short: "Completion", tone: "trap", verdict: `**"${onboardPct}% trained"** and the target is ${trapTarget}. Finance, ranked ${finRankTrap}, gets nothing extra.` },
          { title: "Behaviour metrics", short: "Behaviour", tone: "fix", verdict: `**${top.dept} first** (score ${top.score}), with corrective follow-up and quarterly click, credential and report rates.` },
        ],
        rows: [
          ["Department targeted first", { v: trapTarget, tone: "bad" }, { v: top.dept, tone: "good" }],
          ["Finance as seen by the method", `${trapFin.rate}% completion (rank ${finRankTrap})`, `${top.cred}% credential entry (rank 1)`],
          ["Credential entry measured?", { v: "no", tone: "bad" }, { v: `yes - ${orgCred}% overall`, tone: "good" }],
          ["Report rate measured?", { v: "no", tone: "bad" }, { v: `yes - ${orgReport}% overall`, tone: "good" }],
          ["Board message", { v: `${onboardPct}% trained`, tone: "bad" }, { v: "clicks falling; credentials and reporting still need work", tone: "good" }],
        ],
        note: "Same staff, same quarter. Completion measures attendance; simulations measure behaviour.",
      },
      checks: [
        { label: "Completion looks healthy: at least 85% of staff finished onboarding", pass: onboardPct >= 85 },
        { label: "The completion method targets a department other than Finance", pass: trapTarget !== "Finance" && finRankTrap > 1 },
        { label: "Behaviour risk scoring puts Finance first (same formula as awareness_metrics.py)", pass: top.dept === "Finance" && top.score === 33.8 },
        { label: "Finance has the highest credential-entry rate of all departments", pass: depts.every((d) => d.cred <= top.cred) },
        { label: "Click rates fell in every department from Q1 to Q3", pass: allFalling },
        { label: "The organisation-wide report rate is still below a 25% target", pass: orgReport < 25 },
      ],
    };
  },
};
