// Lab 15 · SY0-801 5.2 · High, Medium, Low funds the wrong control: price the risk.
// The trap: a qualitative-only register. Each risk gets a coarse likelihood and impact label, the score is
// compared with the appetite bands, anything "Low" is accepted and only the "Medium or above" risk is funded.
// The fix: the same three risks from labs/resources/lab15/loss_estimates.csv priced with SLE, ARO and ALE, each
// candidate control compared with the ALE it removes, spending chosen by net benefit within the budget, and the
// risk that needs more than the budget escalated with a business case.
// (The full lab scores, owns and treats all eight risks and writes the BIA; this shows the principle on three.)

const DATA = "sims/data/lab15/";
const BUDGET = 100000; // synthetic annual security budget available this quarter (S$)

// Candidate controls (synthetic costs and effects). Each changes EF or ARO for one risk.
const CONTROLS = [
  { id: "C1", risk: "RISK-01", name: "MFA for all staff on the SaaS suite", cost: 60000, aro: 0.2 },
  { id: "C2", risk: "RISK-04", name: "Quarterly restore tests + immutable copy", cost: 40000, ef: 0.05 },
  { id: "C3", risk: "RISK-05", name: "DDoS protection + warm standby for e-commerce", cost: 150000, aro: 0.1 },
];

// Qualitative labels from risk_appetite.md: impact by loss per event, likelihood by expected frequency.
function impactScore(loss) { return loss < 10000 ? 1 : loss < 100000 ? 2 : loss < 1000000 ? 3 : loss < 5000000 ? 4 : 5; }
function likelihoodScore(aro) { return aro >= 2 ? 5 : aro >= 1 ? 4 : aro >= 1 / 3 ? 3 : aro >= 0.2 ? 2 : 1; }
const band = (score) => (score <= 8 ? "Low" : score <= 14 ? "Medium" : "High");

export default {
  id: 15,
  panelTitle: "The risk register entries being decided",
  scene: {
    title: "Three priced risks, one budget: which control does the money buy?",
    caption: "Both lanes see the same three risks and the same three controls. Only the method of analysis changes.",
    lanes: [
      { key: "qual", label: "Heat map only", sub: "High / Medium / Low labels", tone: "trap", on: /heat map/i, stages: [
        { id: "q-load", icon: "📋", t: "Load risks", s: "3 risks from the register" },
        { id: "q-score", icon: "🌡️", t: "Label each risk", s: "likelihood x impact, 1-5" },
        { id: "q-band", icon: "⚖️", t: "Compare with appetite", s: "Low = accept", diff: true },
        { id: "q-fund", icon: "💸", t: "Fund controls", s: "only the risks above appetite" },
        { id: "q-out", icon: "🏁", t: "Outcome", s: "loss left on the table", out: true } ] },
      { key: "quant", label: "Priced risk", sub: "SLE, ARO, ALE vs control cost", tone: "fix", on: /priced/i, stages: [
        { id: "p-load", icon: "📋", t: "Load risks", s: "the same 3 risks" },
        { id: "p-ale", icon: "🧮", t: "SLE and ALE", s: "AV x EF, then x ARO" },
        { id: "p-net", icon: "⚖️", t: "Control value", s: "ALE removed minus cost", diff: true },
        { id: "p-fund", icon: "💸", t: "Fund within budget", s: "best net benefit first" },
        { id: "p-out", icon: "🏁", t: "Outcome", s: "fund, escalate, record residual", out: true } ] },
    ],
  },

  async run(s, H) {
    const rows = await H.loadCSV(s, DATA + "loss_estimates.csv");
    const risks = rows.map((r) => {
      const av = Number(r.asset_value_sgd), loss = Number(r.expected_loss_per_event_sgd);
      const ef = loss / av, aro = Number(r.events_observed) / Number(r.years_observed);
      return { id: r.risk_id, scenario: r.scenario, av, loss, ef, aro, sle: av * ef, ale: av * ef * aro };
    });
    const byId = Object.fromEntries(risks.map((r) => [r.id, r]));
    const aleAfter = (c) => { const r = byId[c.risk]; return r.av * (c.ef ?? r.ef) * (c.aro ?? r.aro); };
    const totalAle = (funded) => risks.reduce((sum, r) => {
      const c = funded.find((x) => x.risk === r.id);
      return sum + (c ? aleAfter(c) : r.ale);
    }, 0);
    const before = totalAle([]);

    // ---------------------------------------------------------------- Method 1
    s.phase("Method 1: heat map only (qualitative labels, appetite bands)");
    s.log("The register labels each risk High, Medium or Low and accepts anything inside the appetite band (score 1-8).", "note");
    s.show("q-load", `${risks.length} risks loaded`, "done");
    await s.wait(500);
    s.show("q-score", "labelling…", "hot");
    const qual = [];
    for (const r of risks) {
      const L = likelihoodScore(r.aro), I = impactScore(r.loss), score = L * I;
      qual.push({ ...r, L, I, score, band: band(score) });
      s.log(`  ${r.id} ${r.scenario.split("(")[0].trim()}: L${L} x I${I} = ${score} (${band(score)})`, "flow");
      await s.wait(350);
    }
    s.panel(["risk_id  L  I  score  band     decision", ...qual.map((q) =>
      `${q.id}  ${q.L}  ${q.I}  ${String(q.score).padStart(5)}  ${q.band.padEnd(7)}  ${q.score <= 8 ? "accept" : "treat"}`)].join("\n"));
    s.show("q-score", qual.map((q) => `${q.id.slice(5)}:${q.score}`).join("  "), "done");
    const accepted = qual.filter((q) => q.score <= 8);
    s.show("q-band", `${accepted.length} accepted as Low`, accepted.length ? "bad" : "good");
    for (const q of accepted) {
      s.log(`  ${q.id} accepted: inside appetite, so no control is funded`, "bad");
      s.trace.push({ label: `${q.id} heat-map decision`, outcome: `score ${q.score} (${q.band}) -> accepted, nothing funded`, good: false });
      await s.wait(300);
    }
    const trapFunded = CONTROLS.filter((c) => qual.find((q) => q.id === c.risk).score > 8);
    const trapSpend = trapFunded.reduce((a, c) => a + c.cost, 0);
    for (const c of trapFunded) {
      s.log(`  Fund ${c.id} ${c.name} (${H.money(c.cost)}) for ${c.risk}, the only risk above appetite`, "turn");
      s.trace.push({ label: `${c.risk} heat-map decision`, outcome: `above appetite -> fund ${c.id} for ${H.money(c.cost)}`, good: true });
    }
    s.show("q-fund", `${trapFunded.map((c) => c.id).join(", ")} for ${H.money(trapSpend)}`, "done");
    const trapAfter = totalAle(trapFunded);
    s.log(`Expected yearly loss left: ${H.money(trapAfter)} (was ${H.money(before)}); ${H.money(BUDGET - trapSpend)} of budget unspent.`, "bad");
    s.show("q-out", `${H.money(trapAfter)} a year still expected`, "bad");
    await s.pause({
      title: "the heat-map decision is made",
      outcome: `The labels accepted **${accepted.map((q) => q.id).join(" and ")}** as Low and funded only ${trapFunded.map((c) => c.id).join(", ")}. Expected loss still left: **${H.money(trapAfter)} a year**, with ${H.money(BUDGET - trapSpend)} unspent. Nobody compared what each control removes with what it costs.`,
      next: "price the same three risks with SLE, ARO and ALE",
    });

    // ---------------------------------------------------------------- Method 2
    s.phase("Method 2: priced risk (SLE, ARO, ALE against control cost)");
    s.log("SLE = asset value x exposure factor; ARO = events / years; ALE = SLE x ARO (loss_estimates.csv).", "note");
    s.show("p-load", `${risks.length} risks loaded`, "done");
    await s.wait(400);
    s.show("p-ale", "calculating…", "hot");
    for (const r of risks) {
      s.log(`  ${r.id}: SLE ${H.money(r.av)} x ${r.ef.toFixed(2)} = ${H.money(r.sle)}; ALE ${H.money(r.sle)} x ${r.aro.toFixed(2)} = ${H.money(r.ale)}`, "flow");
      s.trace.push({ label: `${r.id} priced`, outcome: `SLE ${H.money(r.sle)}, ARO ${r.aro.toFixed(2)}, ALE ${H.money(r.ale)}`, good: true });
      await s.wait(350);
    }
    s.show("p-ale", risks.map((r) => `${r.id.slice(5)}:${H.money(r.ale)}`).join(" "), "done");
    s.show("p-net", "comparing…", "hot");
    const valued = CONTROLS.map((c) => {
      const saving = byId[c.risk].ale - aleAfter(c);
      return { ...c, saving, net: saving - c.cost };
    }).sort((a, b) => b.net - a.net);
    s.panel(["control  risk     ALE removed   cost        net", ...valued.map((c) =>
      `${c.id}       ${c.risk}  ${H.money(c.saving).padStart(11)}  ${H.money(c.cost).padStart(9)}  ${H.money(c.net).padStart(9)}`)].join("\n"));
    for (const c of valued) {
      s.log(`  ${c.id} ${c.name}: removes ${H.money(c.saving)} of ALE for ${H.money(c.cost)} -> net ${H.money(c.net)}`, c.net > 0 ? "good" : "bad");
      await s.wait(350);
    }
    s.show("p-net", `best: ${valued[0].id} (net ${H.money(valued[0].net)})`, "good");
    const fixFunded = [], escalated = [];
    let spend = 0;
    for (const c of valued) {
      if (c.net <= 0) continue;
      if (spend + c.cost <= BUDGET) {
        fixFunded.push(c); spend += c.cost;
        s.log(`  Fund ${c.id} for ${c.risk} (${H.money(c.cost)}); spend so far ${H.money(spend)}`, "good");
        s.trace.push({ label: `${c.risk} priced decision`, outcome: `fund ${c.id}: net benefit ${H.money(c.net)}`, good: true });
      } else {
        escalated.push(c);
        s.log(`  ${c.id} for ${c.risk} is worth it (net ${H.money(c.net)}) but exceeds the budget: escalate to the Board Audit & Risk Committee`, "turn");
        s.trace.push({ label: `${c.risk} priced decision`, outcome: `escalate ${c.id} with a business case (needs ${H.money(c.cost)})`, good: true });
      }
      await s.wait(300);
    }
    s.show("p-fund", `${fixFunded.map((c) => c.id).join(" + ")} for ${H.money(spend)}`, "good");
    const fixAfter = totalAle(fixFunded);
    s.log(`Expected yearly loss left: ${H.money(fixAfter)} (was ${H.money(before)}), with ${escalated.map((c) => c.risk).join(", ")} escalated rather than accepted.`, "result");
    s.show("p-out", `${H.money(fixAfter)} a year; ${escalated.length} escalated`, "good");

    const r01 = byId["RISK-01"], r04 = byId["RISK-04"];
    return {
      final: `Pricing the risks cut expected yearly loss to ${H.money(fixAfter)} for ${H.money(spend)}, against ${H.money(trapAfter)} for ${H.money(trapSpend)} with the heat map. The labels called failed restores "Low" although their ALE (${H.money(r04.ale)}) is higher than the mailbox risk the heat map funded (${H.money(r01.ale)}).`,
      compare: {
        cols: [
          { title: "Heat map only (qualitative)", short: "Heat map", tone: "trap", verdict: `Funds ${trapFunded.map((c) => c.id).join(", ")} and **accepts ${accepted.length} risks as Low**. ${H.money(trapAfter)} a year of expected loss left.` },
          { title: "Priced risk (SLE, ARO, ALE)", short: "Priced", tone: "fix", verdict: `Funds ${fixFunded.map((c) => c.id).join(" + ")} within budget and **escalates ${escalated.map((c) => c.risk).join(", ")}**. ${H.money(fixAfter)} a year left.` },
        ],
        rows: [
          ["Controls funded", trapFunded.map((c) => c.id).join(", "), fixFunded.map((c) => c.id).join(", ")],
          ["Budget spent", H.money(trapSpend), H.money(spend)],
          ["Expected loss left per year", { v: H.money(trapAfter), tone: "bad" }, { v: H.money(fixAfter), tone: "good" }],
          ["RISK-04 (untested restores)", { v: "accepted as Low", tone: "bad" }, { v: "funded (C2)", tone: "good" }],
          ["RISK-05 (e-commerce outage)", { v: "accepted as Low", tone: "bad" }, { v: "escalated with a business case", tone: "good" }],
        ],
        note: "Same risks, same controls, same budget. Only the method of analysis changes.",
      },
      checks: [
        { label: "SLE and ALE are recomputed from loss_estimates.csv (RISK-01 ALE = S$100,000)", pass: Math.round(r01.ale) === 100000 && Math.round(r01.sle) === 100000 },
        { label: "The heat map accepts RISK-04 even though its ALE is higher than RISK-01's", pass: accepted.some((q) => q.id === "RISK-04") && r04.ale > r01.ale },
        { label: "Every control the priced method funds removes more ALE than it costs", pass: fixFunded.length > 0 && fixFunded.every((c) => c.net > 0) },
        { label: "The priced method stays within the budget", pass: spend <= BUDGET },
        { label: "The priced method leaves less expected loss than the heat map", pass: fixAfter < trapAfter },
        { label: "A worthwhile control above the budget is escalated, not silently accepted", pass: escalated.length === 1 && escalated[0].risk === "RISK-05" },
      ],
    };
  },
};
