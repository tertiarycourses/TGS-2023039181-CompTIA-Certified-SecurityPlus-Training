// Lab 4 · SY0-801 2.1 · Two 9.8s, one Northstar doesn't run: rank by risk, not by headline score.
// The trap: rank the vendor advisories by CVSS base score alone. The fix: confirm each product and
// version against the estate inventory (estate_software.csv), then rank by likelihood x impact.
// Both use the real vectors in labs/resources/lab04/advisories.json, scored with H.cvss31.
// (The full lab scores all five advisories, ten intelligence notes, actors and vectors; this shows the principle
//  on three advisories.)

const DATA = "sims/data/lab04/";
const USED = ["ADV-01", "ADV-03", "ADV-05"];

// "9.0.0 - 9.2.3" contains "9.2.1"?  Numeric part-by-part comparison; non-numeric versions must match exactly.
const parts = (v) => v.split(".").map((x) => Number(x));
function cmp(a, b) {
  const pa = parts(a), pb = parts(b);
  for (let i = 0; i < Math.max(pa.length, pb.length); i++) { const d = (pa[i] || 0) - (pb[i] || 0); if (d) return d; }
  return 0;
}
function inRange(range, version) {
  const m = range.match(/^([\d.]+)\s*-\s*([\d.]+)$/);
  if (m && /^[\d.]+$/.test(version)) return cmp(version, m[1]) >= 0 && cmp(version, m[2]) <= 0;
  return range.trim().toLowerCase() === version.trim().toLowerCase();
}
const band = (x) => (x === 0 ? "none" : x < 4 ? "low" : x < 7 ? "medium" : x < 9 ? "high" : "critical");

// Likelihood from threat context and exposure; impact from the CVSS impact on that asset (1-5 scales).
function likelihood(a, asset) {
  let l = a.exploited_in_wild ? 5 : /proof-of-concept/i.test(a.summary) ? 4 : 2;
  if (!/internet/i.test(asset.exposure)) l = Math.max(1, l - 1);
  return l;
}
const impact = (score) => Math.max(1, Math.min(5, Math.round(score / 2)));

export default {
  id: 4,
  panelTitle: "The advisory record being scored now",
  scene: {
    title: "Three advisories, one estate: a headline score versus real risk",
    caption: "Both lanes score the same vectors. Only the fix asks whether Northstar runs the product and whether anyone is exploiting it.",
    lanes: [
      { key: "score", label: "Rank by CVSS alone", sub: "highest base score first", tone: "trap", on: /cvss score alone/i, stages: [
        { id: "t-load", icon: "📰", t: "Load advisories", s: "3 vendor advisories" },
        { id: "t-score", icon: "🧮", t: "CVSS base score", s: "decode each vector" },
        { id: "t-estate", icon: "🏢", t: "Estate check", s: "skipped", diff: true },
        { id: "t-rank", icon: "📊", t: "Rank", s: "by score" },
        { id: "t-out", icon: "🏁", t: "Outcome", s: "what gets patched first", out: true } ] },
      { key: "risk", label: "Likelihood x impact", sub: "estate inventory + threat context", tone: "fix", on: /estate/i, stages: [
        { id: "x-load", icon: "📰", t: "Load advisories", s: "the same 3 advisories" },
        { id: "x-score", icon: "🧮", t: "CVSS base score", s: "the same vectors" },
        { id: "x-estate", icon: "🏢", t: "Estate check", s: "product + version range", diff: true },
        { id: "x-rank", icon: "📊", t: "Rank", s: "likelihood x impact" },
        { id: "x-out", icon: "🏁", t: "Outcome", s: "what gets patched first", out: true } ] },
    ],
  },

  async run(s, H) {
    const advs = (await H.loadJSON(s, DATA + "advisories.json")).advisories.filter((a) => USED.includes(a.id));
    const estate = await H.loadCSV(s, DATA + "estate_software.csv");
    const scored = advs.map((a) => ({ ...a, score: H.cvss31(a.cvss_vector) }));

    async function load(P) {
      s.show(`${P}-load`, `${advs.length} advisories`, "done");
      s.show(`${P}-score`, "decoding…", "hot");
      for (const a of scored) {
        s.panel(`${a.id}  ${a.cve}\nproduct : ${a.product} ${a.versions_affected}\nvector  : ${a.cvss_vector}\nexploited in the wild: ${a.exploited_in_wild ? "yes" : "no"}`);
        s.log(`  ${a.id} ${a.product.padEnd(20)} ${a.cvss_vector}  =>  ${a.score.toFixed(1)} ${band(a.score)}`, "flow");
        await s.wait(450);
      }
      s.show(`${P}-score`, scored.map((a) => a.score.toFixed(1)).join(" · "), "done");
    }

    // ---------------------------------------------------------------- trap
    s.phase("Method 1: rank by CVSS score alone (the headline number)");
    s.log("The feed arrives; the team sorts by base score and patches from the top.", "note");
    await load("t");
    s.show("t-estate", "not checked", "bad");
    s.log("Estate check: not done - every advisory is assumed to apply.", "bad");
    const byScore = [...scored].sort((a, b) => b.score - a.score || a.id.localeCompare(b.id));
    s.log("Ranking by base score:", "turn");
    byScore.forEach((a, i) => {
      s.log(`  #${i + 1} ${a.id} ${a.product} ${a.score.toFixed(1)}`, a.id === "ADV-05" ? "bad" : "flow");
      s.trace.push({ label: `Trap #${i + 1}: ${a.id} ${a.product}`, outcome: `CVSS ${a.score.toFixed(1)} ${band(a.score)}`, good: a.id !== "ADV-05" });
    });
    const decoyRank = byScore.findIndex((a) => a.id === "ADV-05") + 1;
    const emergency = byScore.filter((a) => a.score >= 9);
    s.show("t-rank", byScore.map((a) => a.id).join(" > "), "done");
    s.show("t-out", `${emergency.length} emergency patches, one for software Northstar does not run`, "bad");
    await s.wait(500);
    await s.pause({
      title: "the score-only ranking has finished",
      outcome: `**${emergency.length} advisories tie at ${emergency[0].score.toFixed(1)}** and both become emergencies. MailCore Server ranks **#${decoyRank}** - but Northstar has no on-premises mail server, so that effort protects nothing.`,
      next: "check each product against the estate inventory and rank by likelihood x impact",
    });

    // ---------------------------------------------------------------- fix
    s.phase("Method 2: likelihood x impact against the estate inventory");
    s.log("Same vectors. First ask: do we run this product and version, where, and is it being exploited?", "note");
    await load("x");
    s.show("x-estate", "matching…", "hot");
    const rows = [];
    for (const a of scored) {
      const hit = estate.find((e) => e.product.toLowerCase() === a.product.toLowerCase() && inRange(a.versions_affected, e.version));
      if (!hit) {
        s.log(`  ${a.id} ${a.product}: no matching product/version in estate_software.csv -> not applicable`, "good");
        s.trace.push({ label: `Fix: ${a.id} ${a.product}`, outcome: "not in the estate - excluded with a reason", good: true });
        rows.push({ ...a, asset: null, L: 0, I: 0, risk: 0 });
      } else {
        const L = likelihood(a, hit), I = impact(a.score);
        s.log(`  ${a.id} affects ${hit.asset} (${hit.product} ${hit.version}, ${hit.exposure}): likelihood ${L} x impact ${I} = ${L * I}`, "flow");
        s.trace.push({ label: `Fix: ${a.id} on ${hit.asset}`, outcome: `L${L} x I${I} = ${L * I}`, good: true });
        rows.push({ ...a, asset: hit, L, I, risk: L * I });
      }
      await s.wait(500);
    }
    const applicable = rows.filter((r) => r.asset);
    s.show("x-estate", `${applicable.length} of ${rows.length} apply`, "good");
    const byRisk = [...applicable].sort((a, b) => b.risk - a.risk);
    s.log("Ranking by risk:", "turn");
    byRisk.forEach((a, i) => s.log(`  #${i + 1} ${a.id} on ${a.asset.asset}: risk ${a.risk}`, i === 0 ? "good" : "flow"));
    s.show("x-rank", byRisk.map((a) => `${a.id}=${a.risk}`).join(" > "), "done");
    s.show("x-out", `${byRisk[0].id} on ${byRisk[0].asset.asset} first; MailCore excluded`, "good");
    s.log(`Result: patch ${byRisk[0].asset.asset} first. ${rows.length - applicable.length} advisory excluded with a written reason.`, "result");

    const adv05 = rows.find((r) => r.id === "ADV-05");
    const adv01 = rows.find((r) => r.id === "ADV-01");
    return {
      final: `Ranking by base score alone made ${emergency.length} emergencies, including MailCore Server, which Northstar does not run. Checking the estate first and scoring likelihood x impact puts the exploited VPN flaw on ${adv01.asset.asset} first (risk ${adv01.risk}) and excludes MailCore with a reason.`,
      compare: {
        cols: [
          { title: "CVSS base score alone", short: "Score only", tone: "trap", verdict: `**${emergency.length} emergencies**, one for software that is not installed.` },
          { title: "Estate check + likelihood x impact", short: "Risk", tone: "fix", verdict: `**1 emergency** - the exploited, internet-facing VPN gateway.` },
        ],
        rows: [
          ["Advisories treated as applicable", { v: `${scored.length}/${scored.length}`, tone: "bad" }, { v: `${applicable.length}/${scored.length}`, tone: "good" }],
          ["MailCore Server (ADV-05)", { v: `rank #${decoyRank}, emergency`, tone: "bad" }, { v: "excluded: not in estate", tone: "good" }],
          ["First to patch", byScore[0].id, { v: `${byRisk[0].id} on ${byRisk[0].asset.asset}`, tone: "good" }],
          ["Uses exploitation evidence", { v: "no", tone: "bad" }, { v: "yes", tone: "good" }],
        ],
        note: "Both lanes compute identical CVSS base scores; the score is technical severity, not Northstar's risk.",
      },
      checks: [
        { label: "H.cvss31 reproduces the published base scores (9.8, 6.1, 9.8)", pass: scored.map((a) => a.score).join() === "9.8,6.1,9.8" },
        { label: "Score-only ranking puts the MailCore decoy in the top two", pass: decoyRank <= 2 },
        { label: "Score-only ranking creates more than one emergency (score >= 9.0)", pass: emergency.length > 1 },
        { label: "The estate check matches ADV-01 to VPNGW01 by version range", pass: adv01.asset?.asset === "VPNGW01" },
        { label: "The estate check excludes ADV-05 (no MailCore Server in the estate)", pass: adv05.asset === null },
        { label: "Risk ranking puts the exploited advisory first and every risk = L x I", pass: byRisk[0].id === "ADV-01" && byRisk.every((r) => r.risk === r.L * r.I) },
      ],
    };
  },
};
