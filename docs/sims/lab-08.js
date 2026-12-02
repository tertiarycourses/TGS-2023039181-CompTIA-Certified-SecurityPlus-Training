// Lab 8 · SY0-801 3.1 · Cheapest wins and the template says it is fine: architecture trade-offs and IaC drift.
// The trap: pick the LEGACY01 replacement on five-year cost alone, and judge the cloud tenancy by reading its
// IaC template. The fix: weight a subset of the 3.1 considerations before scoring, and compare the template
// with what the console says is actually deployed (labs/resources/lab08/*).
// (The full lab weights and scores all fifteen considerations; this shows the principle on four of them.)

const DATA = "sims/data/lab08/";
const OPTS = ["A", "B", "C"];
const YEARS = 5;
// Four of the fifteen considerations, weighted BEFORE any option is scored (1 = minor, 5 = decisive).
const WEIGHTS = { "Cost": 3, "Power requirements": 4, "Ease of recovery": 5, "Data sovereignty": 4 };

const num = (t) => Number(String(t).replace(/,/g, ""));

// Pull the facts the scoring needs out of architecture_options.md (one section per option).
function parseOptions(md) {
  const budget = num(md.match(/power budget \|\s*([\d.]+) kVA/i)[1]);
  const drawing = num(md.match(/currently drawing ([\d.]+) kVA/i)[1]);
  const out = {};
  for (const k of OPTS) {
    const sec = md.split(`## Option ${k}`)[1].split("\n## ")[0];
    const oneOff = num(sec.match(/(?:capex|one-off build) S\$([\d,]+)/i)[1]);
    const yr = sec.match(/S\$([\d,]+) a year/i);
    const mo = sec.match(/S\$([\d,]+) a month/i);
    const annual = yr ? num(yr[1]) : num(mo[1]) * 12;
    const added = sec.match(/adds about ([\d.]+) kVA|about ([\d.]+) kVA added/i);
    const kva = added ? num(added[1] || added[2]) : 0;
    const hrs = sec.match(/estimated (\d+) hours/i), mins = sec.match(/about (\d+) minutes/i);
    const recoveryH = hrs ? num(hrs[1]) : /under an hour/i.test(sec) ? 1 : mins ? num(mins[1]) / 60 : 99;
    const title = sec.split("\n")[0].replace(/^\s*-\s*/, "").trim();
    out[k] = { title, oneOff, annual, tco: oneOff + YEARS * annual, headroom: +(budget - drawing - kva).toFixed(2),
      recoveryH, abroad: /Malaysia/.test(sec) };
  }
  return { budget, drawing, opts: out };
}

// Scores 1-5, derived mechanically from the facts (5 = best for Northstar).
function score(o, all) {
  const minTco = Math.min(...OPTS.map((k) => all[k].tco));
  const maxHead = Math.max(...OPTS.map((k) => all[k].headroom));
  return {
    "Cost": Math.round(5 * minTco / o.tco),
    "Power requirements": 1 + Math.round(4 * Math.max(0, o.headroom) / maxHead),
    "Ease of recovery": o.recoveryH <= 1 ? 5 : o.recoveryH <= 4 ? 4 : o.recoveryH <= 12 ? 2 : 1,
    "Data sovereignty": o.abroad ? 2 : 5,
  };
}

// Compare the IaC desired state with the deployed state (same logic as labs/resources/lab08/iac_drift.py).
function drift(tpl, live) {
  const out = [];
  for (const rid of [...new Set([...Object.keys(tpl), ...Object.keys(live)])].sort()) {
    if (!live[rid]) { out.push({ rid, prop: "(resource)", kind: "missing" }); continue; }
    if (!tpl[rid]) { out.push({ rid, prop: "(resource)", kind: "unmanaged" }); continue; }
    for (const p of [...new Set([...Object.keys(tpl[rid]), ...Object.keys(live[rid])])].sort()) {
      const a = JSON.stringify(tpl[rid][p]), b = JSON.stringify(live[rid][p]);
      if (a !== b) out.push({ rid, prop: p, kind: "changed", want: a, have: b });
    }
  }
  return out.map((d, i) => ({ ...d, id: `DR-${String(i + 1).padStart(2, "0")}` }));
}

// What a reviewer reading only the template would flag.
function templateReview(tpl) {
  const issues = [];
  for (const [rid, r] of Object.entries(tpl)) {
    if (r.type === "storage_bucket" && (!r.object_lock || r.public_access)) issues.push(`${rid}: backups not immutable or public`);
    if (r.type === "managed_database" && (r.read_replica_regions || []).some((x) => !/Singapore/.test(x))) issues.push(`${rid}: replica outside Singapore`);
    if (r.type === "flow_logs" && !r.enabled) issues.push(`${rid}: flow logs off`);
    if (r.type === "security_group" && (r.ingress || []).some((x) => /0\.0\.0\.0\/0/.test(x))) issues.push(`${rid}: open to the internet`);
  }
  return issues;
}

const money = (x) => "S$" + Math.round(x).toLocaleString("en-SG");

export default {
  id: 8,
  panelTitle: "What the decision is based on right now",
  scene: {
    title: "Replacing LEGACY01: one decision by price tag, one by weighted evidence",
    caption: "Both lanes read the same option facts and the same cloud tenancy. Only the method changes.",
    lanes: [
      { key: "cheap", label: "Cheapest option, trust the template", sub: "five-year cost · iac_template.json", tone: "trap", on: /cheapest/i, stages: [
        { id: "c-cost", icon: "💰", t: "Rank by cost", s: "five-year total cost" },
        { id: "c-pick", icon: "✅", t: "Pick the cheapest", s: "one consideration decides" },
        { id: "c-power", icon: "🔌", t: "Rack power", s: "6.0 kVA budget" },
        { id: "c-tpl", icon: "📄", t: "Review the cloud", s: "read the IaC template", diff: true },
        { id: "c-out", icon: "🏁", t: "Outcome", s: "what the board is told", out: true } ] },
      { key: "weigh", label: "Weighted scoring + drift check", sub: "weights first · template vs console", tone: "fix", on: /weighted/i, stages: [
        { id: "w-weights", icon: "⚖️", t: "Set weights first", s: "4 of the 15 considerations" },
        { id: "w-score", icon: "🧮", t: "Score each option", s: "from the option facts" },
        { id: "w-pick", icon: "✅", t: "Highest total", s: "weight x score" },
        { id: "w-drift", icon: "🔍", t: "Review the cloud", s: "template vs console export", diff: true },
        { id: "w-out", icon: "🏁", t: "Outcome", s: "what the board is told", out: true } ] },
    ],
  },

  async run(s, H) {
    const md = await H.loadText(s, DATA + "architecture_options.md");
    const tpl = (await H.loadJSON(s, DATA + "iac_template.json")).resources;
    const live = (await H.loadJSON(s, DATA + "console_export.json")).resources;
    const { budget, drawing, opts } = parseOptions(md);

    // ------------------------------------------------------------ Method 1
    s.phase("Method 1: cheapest option, then trust the IaC template");
    s.log(`Procurement compares ${YEARS}-year cost only: one-off cost + ${YEARS} x annual cost.`, "note");
    s.show("c-cost", "ranking…", "hot");
    s.panel(["option  one-off     annual      5-year total", ...OPTS.map((k) =>
      `${k}       ${money(opts[k].oneOff).padEnd(11)} ${money(opts[k].annual).padEnd(11)} ${money(opts[k].tco)}`)].join("\n"));
    for (const k of OPTS) {
      s.log(`  Option ${k}: ${money(opts[k].oneOff)} + ${YEARS} x ${money(opts[k].annual)} = ${money(opts[k].tco)}`, "flow");
      await s.wait(350);
    }
    const cheapest = OPTS.reduce((a, b) => (opts[b].tco < opts[a].tco ? b : a));
    s.show("c-cost", `cheapest: Option ${cheapest}`, "done");
    s.show("c-pick", `Option ${cheapest} chosen`, "hot");
    s.log(`Chosen: Option ${cheapest} (${opts[cheapest].title}) - lowest ${YEARS}-year cost.`, "turn");
    s.trace.push({ label: "Rank options by five-year cost", outcome: `Option ${cheapest} cheapest at ${money(opts[cheapest].tco)}`, good: true });
    await s.wait(500);
    s.show("c-pick", `Option ${cheapest} chosen`, "done");
    const head = opts[cheapest].headroom;
    s.show("c-power", `${(budget - head).toFixed(1)} of ${budget.toFixed(1)} kVA`, head <= 0 ? "bad" : "good");
    s.log(`  Rack today: ${drawing.toFixed(1)} of ${budget.toFixed(1)} kVA. After Option ${cheapest}: headroom ${head.toFixed(1)} kVA.`, head <= 0 ? "bad" : "good");
    s.log(`  Recovery for Option ${cheapest}: about ${opts[cheapest].recoveryH} hours, from backups nobody has restored in 14 months.`, "bad");
    s.trace.push({ label: "Check rack power for the chosen option", outcome: `${head.toFixed(1)} kVA headroom left`, good: head > 0 });
    await s.wait(500);

    s.show("c-tpl", "reading template…", "hot");
    s.log("Cloud review: read iac_template.json - 'the template is our configuration'.", "turn");
    s.panel(JSON.stringify(tpl, null, 1).split("\n").slice(0, 26).join("\n"));
    const tplIssues = templateReview(tpl);
    for (const rid of Object.keys(tpl)) { s.log(`  ${rid}: matches policy on paper`, "flow"); await s.wait(250); }
    s.show("c-tpl", `${tplIssues.length} issues found`, "bad");
    s.log(`Template review finds ${tplIssues.length} issue(s). The deployed tenancy was never looked at.`, "bad");
    s.trace.push({ label: "Review the cloud tenancy from the IaC template", outcome: `${tplIssues.length} issues (deployed state not checked)`, good: false });
    s.show("c-out", `Option ${cheapest}; cloud 'clean'`, "bad");

    await s.pause({
      title: "the price-tag decision has finished",
      outcome: `Option **${cheapest}** wins on cost alone - and leaves **${head.toFixed(1)} kVA** of rack power and a recovery that depends on untested backups. Reading the template found **${tplIssues.length} issues**, because the template is what should exist, not what does.`,
      next: "set weights first, score the same options, and compare the template with the console export",
    });

    // ------------------------------------------------------------ Method 2
    s.phase("Method 2: weighted scoring plus a drift check");
    s.log("Weights are written down BEFORE any option is scored, so cost cannot quietly decide alone.", "note");
    s.show("w-weights", "weights set", "hot");
    for (const [c, w] of Object.entries(WEIGHTS)) { s.log(`  weight ${w}  ${c}`, "flow"); await s.wait(200); }
    s.show("w-weights", Object.values(WEIGHTS).join(" / "), "done");

    s.show("w-score", "scoring…", "hot");
    const sc = Object.fromEntries(OPTS.map((k) => [k, score(opts[k], opts)]));
    const total = Object.fromEntries(OPTS.map((k) => [k, Object.entries(WEIGHTS).reduce((t, [c, w]) => t + w * sc[k][c], 0)]));
    s.panel(["consideration        w   A   B   C", ...Object.entries(WEIGHTS).map(([c, w]) =>
      `${c.padEnd(20)} ${String(w).padStart(1)}  ${OPTS.map((k) => String(w * sc[k][c]).padStart(3)).join(" ")}`),
      `${"weighted total".padEnd(22)} ${OPTS.map((k) => String(total[k]).padStart(3)).join(" ")}`].join("\n"));
    for (const k of OPTS) {
      s.log(`  Option ${k}: ${Object.entries(WEIGHTS).map(([c]) => `${c.split(" ")[0]} ${sc[k][c]}`).join(", ")} -> total ${total[k]}`, "flow");
      s.trace.push({ label: `Weighted score, Option ${k}`, outcome: `${total[k]} points`, good: true });
      await s.wait(350);
    }
    s.show("w-score", OPTS.map((k) => `${k}=${total[k]}`).join(" "), "done");
    const best = OPTS.reduce((a, b) => (total[b] > total[a] ? b : a));
    s.show("w-pick", `Option ${best}`, best !== cheapest ? "good" : "bad");
    s.log(`Highest weighted total: Option ${best} (${opts[best].title}). Cost still counted - it just stopped deciding alone.`, "good");
    await s.wait(400);

    s.show("w-drift", "diffing…", "hot");
    s.log("Drift check: compare iac_template.json with console_export.json.", "turn");
    const dr = drift(tpl, live);
    s.panel(["ID     KIND       RESOURCE        PROPERTY", ...dr.map((d) =>
      `${d.id}  ${d.kind.padEnd(10)} ${d.rid.padEnd(15)} ${d.prop}`)].join("\n"));
    for (const d of dr) {
      s.log(`  ${d.id} ${d.kind} ${d.rid} ${d.prop}${d.kind === "changed" ? `: ${d.want} -> ${d.have}` : ""}`, "bad");
      s.trace.push({ label: `${d.id} ${d.rid} ${d.prop}`, outcome: `${d.kind} by hand in the console`, good: false });
      await s.wait(300);
    }
    const replica = dr.find((d) => d.prop === "read_replica_regions");
    const lock = dr.find((d) => d.prop === "object_lock");
    s.show("w-drift", `${dr.length} drift findings`, "good");
    s.log(`${dr.length} hand-made changes found, including customer data replicated outside Singapore (${replica?.id}) and backup object lock switched off (${lock?.id}).`, "good");
    s.show("w-out", `Option ${best}; ${dr.length} drifts to fix`, "good");

    return {
      final: `Weighted scoring picks Option ${best} (${total[best]} points against ${total[cheapest]} for the cheapest, Option ${cheapest}), and the drift check finds ${dr.length} hand-made changes the template review missed. Cost is one consideration of fifteen, and an IaC template only proves what should exist.`,
      compare: {
        cols: [
          { title: "Cheapest option, trust the template", short: "Cheapest", tone: "trap", verdict: `Option **${cheapest}**, **${head.toFixed(1)} kVA** rack headroom, cloud reported clean with **${tplIssues.length} issues**.` },
          { title: "Weighted scoring + drift check", short: "Weighted", tone: "fix", verdict: `Option **${best}** on the evidence, and **${dr.length} drift findings** ready to remediate.` },
        ],
        rows: [
          ["Option chosen", { v: `Option ${cheapest}`, tone: "bad" }, { v: `Option ${best}`, tone: "good" }],
          ["Considerations used", "1 (cost)", `${Object.keys(WEIGHTS).length} weighted (lab: 15)`],
          ["Rack power headroom left", { v: `${head.toFixed(1)} kVA`, tone: head <= 0 ? "bad" : "" }, { v: `${opts[best].headroom.toFixed(1)} kVA`, tone: "good" }],
          ["Recovery estimate", `${opts[cheapest].recoveryH} h`, `${opts[best].recoveryH} h`],
          ["Cloud issues found", { v: String(tplIssues.length), tone: "bad" }, { v: String(dr.length), tone: "good" }],
          ["Customer replica outside Singapore", { v: "not seen", tone: "bad" }, { v: replica ? `found (${replica.id})` : "none", tone: "good" }],
        ],
        note: "Both methods read the same option facts and the same tenancy; only the decision method changes.",
      },
      checks: [
        { label: "Cost alone picks the on-premises rebuild (Option A)", pass: cheapest === "A" },
        { label: "The cheapest option leaves no rack power headroom", pass: head <= 0 },
        { label: "Reading only the IaC template finds no issues", pass: tplIssues.length === 0 },
        { label: "Weighted scoring picks a different option from cost alone", pass: best !== cheapest },
        { label: "The weighted winner keeps pricing data in Singapore", pass: !opts[best].abroad },
        { label: "The drift check finds 5 hand-made changes, including the foreign replica and object lock", pass: dr.length === 5 && !!replica && !!lock },
      ],
    };
  },
};
