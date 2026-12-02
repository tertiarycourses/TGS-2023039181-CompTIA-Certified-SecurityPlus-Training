// Lab 2 · SY0-801 1.2 · Pushed straight to production: the guest Wi-Fi change without a CAB.
// The trap: an engineer moves NS-GUEST to the new VLAN in the next Sunday window, with no impact analysis,
// no staging test and no backout. The fix: the CAB process - impact analysis from dependency_map.csv, the
// staging results in staging_test_results.csv, and a window check against change_calendar.csv.
// (The full lab analyses all ten dependencies and chooses the window; this replays a three-dependency sample
// and shows how two unsafe windows are rejected.)

const DATA = "sims/data/lab02/";
const SAMPLE = ["DEP-01", "DEP-03", "DEP-06"];      // two that cross the guest network, one that does not
const TODAY = "2026-11-20";
// Which staging test proves each sampled dependency is prepared for the move.
const PROOF = { "DEP-01": "TC-01", "DEP-03": "TC-06R" };

const affected = (d) => /NS-GUEST/.test(d.current_path);           // the change moves the NS-GUEST path
const mins = (hhmm) => { const [h, m] = hhmm.split(":").map(Number); return h * 60 + m; };

// A window is unsafe if it falls in a freeze, or overlaps an approved change that touches a provider we depend on.
function windowCheck(w, cal, providers) {
  const why = [];
  for (const o of cal) {
    if (o.type === "change freeze") {
      const [a, b] = o.date.split(" to ").map((x) => x.trim());
      if (w.date >= a && w.date <= b) why.push(`inside ${o.entry_id} (${o.description.split(" (")[0]})`);
    } else if (o.type === "approved change" && o.date === w.date &&
               mins(o.start_sgt) < mins(w.end_sgt) && mins(w.start_sgt) < mins(o.end_sgt)) {
      const hits = providers.filter((p) => o.description.includes(p));
      why.push(`overlaps ${o.entry_id}${hits.length ? ` which touches ${hits.join(", ")}, a provider we depend on` : ""}`);
    }
  }
  return why;
}

export default {
  id: 2,
  panelTitle: "The change record as it stands (what the CAB would see)",
  scene: {
    title: "Moving guest Wi-Fi to VLAN 250: pushed straight in, or through the CAB",
    caption: "Both lanes make the same technical change to the same three sampled dependencies. Only the process differs.",
    lanes: [
      { key: "push", label: "Pushed straight in", sub: "no impact analysis · no test · no backout", tone: "trap", on: /straight/i, stages: [
        { id: "p-win", icon: "📅", t: "Window", s: "next Sunday slot" },
        { id: "p-imp", icon: "🔍", t: "Impact analysis", s: "skipped" },
        { id: "p-run", icon: "⚙️", t: "Production change", s: "SSID re-mapped", diff: true },
        { id: "p-back", icon: "↩️", t: "Backout", s: "is there one?" },
        { id: "p-out", icon: "🏁", t: "Outcome", s: "guest service on Monday", out: true } ] },
      { key: "cab", label: "Through the CAB", sub: "impact analysis · staging · window check", tone: "fix", on: /through the cab/i, stages: [
        { id: "c-imp", icon: "🔍", t: "Impact analysis", s: "current_path of each dependency" },
        { id: "c-test", icon: "🧪", t: "Staging tests", s: "find failures first", diff: true },
        { id: "c-back", icon: "↩️", t: "Backout rehearsal", s: "timed in staging" },
        { id: "c-win", icon: "📅", t: "Window check", s: "freeze and clashes" },
        { id: "c-out", icon: "🏁", t: "Outcome", s: "what breaks in production", out: true } ] },
    ],
  },

  async run(s, H) {
    const deps = (await H.loadCSV(s, DATA + "dependency_map.csv")).filter((d) => SAMPLE.includes(d.dep_id));
    const cal = await H.loadCSV(s, DATA + "change_calendar.csv");
    const tests = await H.loadCSV(s, DATA + "staging_test_results.csv");
    const test = Object.fromEntries(tests.map((t) => [t.test_id, t]));
    const providers = [...new Set(deps.filter(affected).flatMap((d) => d.provider.match(/\b(DC0\d|WLC0\d)\b/g) || []))];

    // ---------------------------------------------------------------- trap
    s.phase("Method 1: pushed straight to production (no CAB)");
    s.log("The engineer wants it done quickly and takes the next Sunday maintenance window after today.", "note");
    const next = cal.filter((c) => c.type === "maintenance window" && c.date >= TODAY).sort((a, b) => a.date.localeCompare(b.date))[0];
    const nextWhy = windowCheck(next, cal, providers);
    s.panel(`Change: move NS-GUEST from VLAN 200 to VLAN 250\nWindow: ${next.entry_id} ${next.date} ${next.start_sgt}-${next.end_sgt}\nImpact analysis: none\nTest results: none\nBackout plan: none\nStakeholders informed: none`);
    s.show("p-win", `${next.entry_id} ${next.date}`, nextWhy.length ? "bad" : "good");
    s.log(`Window ${next.entry_id} on ${next.date}: ${nextWhy.length ? nextWhy.join("; ") : "clear"}`, nextWhy.length ? "bad" : "good");
    s.trace.push({ label: `Pushed: window ${next.entry_id} ${next.date}`, outcome: nextWhy.join("; ") || "clear", good: !nextWhy.length });
    await s.wait(400);
    s.show("p-imp", "skipped", "bad");
    s.log("Impact analysis: skipped - nobody checked what depends on the guest network.", "bad");
    await s.wait(300);
    s.show("p-run", "SSID moved to VLAN 250", "hot");
    s.log("Production change: SSID re-mapped, portal service restarted. Replaying the sampled dependencies:", "turn");
    const pushBroken = [];
    for (const d of deps) {
      const hit = affected(d);
      const broken = hit;                       // nothing was prepared, so every crossed dependency fails
      if (broken) pushBroken.push(d.dep_id);
      s.log(`  ${d.dep_id} ${d.consumer} -> ${d.provider}: ${hit ? "BROKEN" : "unaffected"}${hit ? ` (path was ${d.current_path.split(" -> ").slice(0, 2).join(" -> ")} ...)` : ""}`, broken ? "bad" : "good");
      s.trace.push({ label: `Pushed: ${d.dep_id} ${d.consumer} -> ${d.provider}`, outcome: broken ? "broken in production" : "unaffected", good: !broken });
      await s.wait(300);
    }
    s.log(`  Why DEP-03 fails: ${test["TC-06"].notes} - found in production instead of staging.`, "bad");
    s.show("p-run", `${pushBroken.length} of ${deps.length} sampled dependencies broken`, "bad");
    await s.wait(300);
    s.show("p-back", "no saved config, no trigger", "bad");
    s.log("Backout: no saved configuration, no trigger, nobody empowered to decide - the outage is open-ended.", "bad");
    s.show("p-out", "guests offline, cause unknown", "bad");
    await s.pause({
      title: "the straight-to-production change has finished",
      outcome: `The change ran in **${next.entry_id}**, which is ${nextWhy.join("; ")}. It broke **${pushBroken.length} of ${deps.length} sampled dependencies** (${pushBroken.join(", ")}). There is no saved configuration to back out to, so guests stay offline until someone rebuilds it by hand.`,
      next: "run the same change through the CAB process",
    });

    // ---------------------------------------------------------------- fix
    s.phase("Method 2: through the CAB (impact analysis, staging, backout, window check)");
    s.show("c-imp", "reading current_path…", "hot");
    s.log("Impact analysis - does the dependency's current path cross the guest network?", "turn");
    const flagged = [];
    for (const d of deps) {
      const hit = affected(d); if (hit) flagged.push(d.dep_id);
      s.log(`  ${d.dep_id} ${d.consumer} -> ${d.provider}: ${hit ? "AFFECTED" : "not affected"}  [${d.current_path}]`, hit ? "flow" : "good");
      await s.wait(260);
    }
    s.show("c-imp", `flagged ${flagged.join(", ")}`, "good");
    s.show("c-test", "running staging tests…", "hot");
    s.log("Staging results for the flagged dependencies:", "turn");
    const prepared = [];
    for (const id of flagged) {
      const first = id === "DEP-03" ? test["TC-06"] : null;
      if (first) s.log(`  ${first.test_id} ${first.result}: ${first.test} - ${first.notes}`, "bad");
      const t = test[PROOF[id]];
      s.log(`  ${t.test_id} ${t.result}: ${t.test}`, t.result === "PASS" ? "good" : "bad");
      if (t.result === "PASS") prepared.push(id);
      s.trace.push({ label: `CAB: ${id} proven by ${t.test_id}`, outcome: first ? `${first.test_id} failed in staging, fixed, ${t.test_id} ${t.result}` : `${t.test_id} ${t.result}`, good: t.result === "PASS" });
      await s.wait(300);
    }
    const tc06Caught = test["TC-06"].result === "FAIL" && test["TC-06R"].result === "PASS";
    s.show("c-test", tc06Caught ? "TC-06 failed in staging, retest passed" : "check results", tc06Caught ? "good" : "bad");
    const rehearsal = test["TC-07"];
    const backMin = Number((rehearsal.notes.match(/(\d+) minutes/) || [])[1]);
    s.log(`  ${rehearsal.test_id} ${rehearsal.result}: ${rehearsal.test} - ${rehearsal.notes}`, rehearsal.result === "PASS" ? "good" : "bad");
    s.show("c-back", `rehearsed in ${backMin} min`, rehearsal.result === "PASS" ? "good" : "bad");
    await s.wait(300);
    s.show("c-win", "checking windows…", "hot");
    s.log(`Window check (providers in the sample: ${providers.join(", ")}):`, "turn");
    const rejected = {};
    for (const id of ["MW-01", "MW-03"]) {
      const w = cal.find((c) => c.entry_id === id);
      const why = windowCheck(w, cal, providers);
      rejected[id] = why;
      s.log(`  ${id} ${w.date} ${w.start_sgt}-${w.end_sgt}: ${why.length ? "REJECT - " + why.join("; ") : "clear"}`, why.length ? "bad" : "good");
      s.trace.push({ label: `CAB: window ${id} ${w.date}`, outcome: why.length ? "rejected: " + why.join("; ") : "clear", good: !!why.length });
      await s.wait(300);
    }
    const mw = cal.find((c) => c.entry_id === "MW-01");
    const winLen = mins(mw.end_sgt) - mins(mw.start_sgt);
    s.show("c-win", "MW-01 and MW-03 rejected", "good");
    s.log("The CAB holds the change for a window outside the freeze with no clashing change (you choose it in the full lab).", "note");
    s.panel(`Change: move NS-GUEST from VLAN 200 to VLAN 250\nImpact analysis: ${flagged.join(", ")} affected; ${deps.filter((d) => !affected(d)).map((d) => d.dep_id).join(", ")} not affected (sample)\nTest results: ${flagged.map((id) => PROOF[id] + " PASS").join(", ")}; TC-06 failure fixed before production\nBackout: restore saved configs, rehearsed in ${backMin} min (TC-07)\nWindow: MW-01 rejected (freeze), MW-03 rejected (clash) - awaiting a clean window\nStatus: Submitted - pending CAB decision`);
    const cabBroken = flagged.filter((id) => !prepared.includes(id));
    s.show("c-out", `${cabBroken.length} broken in production`, cabBroken.length ? "bad" : "good");
    s.log(`Production replay of the sample after the CAB process: ${cabBroken.length} dependency failures.`, "result");

    return {
      final: `Through the CAB, impact analysis flags ${flagged.join(" and ")} from their current paths, staging catches the portal certificate failure (TC-06) before production, the backout is rehearsed in ${backMin} minutes, and two unsafe windows are rejected. Pushed straight in, the same change ran during the peak-season freeze and broke ${pushBroken.length} of ${deps.length} sampled dependencies with no way back.`,
      compare: {
        cols: [
          { title: "Pushed straight to production", short: "Pushed", tone: "trap", verdict: `**${pushBroken.length}/${deps.length}** sampled dependencies broken, inside the freeze, no backout.` },
          { title: "Through the CAB", short: "CAB", tone: "fix", verdict: `**${cabBroken.length}/${deps.length}** broken; the failure was found in staging and the backout is rehearsed.` },
        ],
        rows: [
          ["Window", { v: `${next.entry_id} (in freeze)`, tone: "bad" }, { v: "unsafe windows rejected", tone: "good" }],
          ["Dependencies identified before the change", { v: "0", tone: "bad" }, { v: `${flagged.length} of ${flagged.length} affected`, tone: "good" }],
          ["Portal certificate fault found", { v: "in production", tone: "bad" }, { v: "in staging (TC-06)", tone: "good" }],
          ["Backout", { v: "none", tone: "bad" }, { v: `rehearsed, ${backMin} min`, tone: "good" }],
          ["Sampled dependencies broken", { v: `${pushBroken.length}/${deps.length}`, tone: "bad" }, { v: `${cabBroken.length}/${deps.length}`, tone: "good" }],
        ],
        note: "Both runs make the same technical change to the same three dependencies; only the change process differs.",
      },
      checks: [
        { label: "The next Sunday window the engineer took falls inside the peak-season change freeze", pass: nextWhy.some((w) => /FREEZE/.test(w)) },
        { label: "Pushed straight in, every affected dependency in the sample breaks in production", pass: pushBroken.length === deps.filter(affected).length && pushBroken.length > 0 },
        { label: "Impact analysis flags the guest-path dependencies and leaves DEP-06 (POS to PayLink Asia) out", pass: flagged.length === 2 && !flagged.includes("DEP-06") },
        { label: "Staging finds the portal certificate failure (TC-06) and the retest passes before production", pass: tc06Caught },
        { label: `The rehearsed backout (${backMin} min) fits easily inside a ${winLen}-minute window`, pass: rehearsal.result === "PASS" && backMin > 0 && backMin < winLen },
        { label: "The window check rejects MW-01 (freeze) and MW-03 (clash with DC01 patching)", pass: rejected["MW-01"].length > 0 && rejected["MW-03"].some((w) => /DC01/.test(w)) },
        { label: "After the CAB process, no sampled dependency breaks in production", pass: cabBroken.length === 0 },
      ],
    };
  },
};
