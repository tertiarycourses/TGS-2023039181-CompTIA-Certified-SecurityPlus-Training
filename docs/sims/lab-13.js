// Lab 13 · SY0-801 4.4 and 4.5 · Detect the behaviour, not yesterday's address; review identity, not just idle time.
// The trap: a SIEM rule keyed on the attacker's IP, and an access clean-up that disables anything idle 90+ days.
// The fix: a threshold rule grouped by source address (tuned so a typo does not alert), and an access review that
// joins accounts with HR records and reads each account's type.
// The "next week" spray is the same 14 events replayed from a new address - generated here, deterministically.
// (The full lab writes four rules and reviews all 16 accounts; this shows the principle on one rule and two accounts.)

const DATA = "sims/data/lab13/";
const ATTACKER = "203.0.113.45";
const NEW_ADDR = "198.51.100.77";            // documentation range: the same attacker next week
const DRAFT_THRESHOLD = 3, THRESHOLD = 8, WINDOW_MIN = 10;
const IDLE_DAYS = 90, REVIEW_DATE = "2026-11-10";
const FOCUS = ["c.ng", "breakglass01"];      // the two accounts this simulation reviews in detail

const ts = (e) => Date.parse(e.ts);
// Same semantics as labs/resources/lab13/detect.py: alert on every event in a window holding >= threshold events.
function thresholdHits(events, groupBy, threshold, windowMin) {
  const groups = {};
  for (const e of events) (groups[e[groupBy]] ||= []).push(e);
  const fired = new Set();
  for (const evs of Object.values(groups)) {
    evs.sort((a, b) => ts(a) - ts(b));
    evs.forEach((first, i) => {
      const inside = evs.slice(i).filter((e) => ts(e) - ts(first) <= windowMin * 60000);
      if (inside.length >= threshold) inside.forEach((e) => fired.add(e.id));
    });
  }
  return fired;
}
const days = (a, b) => Math.round((Date.parse(b) - Date.parse(a)) / 86400000);

export default {
  id: 13,
  panelTitle: "The detection rule or review rule in force",
  scene: {
    title: "A password-spraying run, its sequel, and two accounts nobody has used lately",
    caption: "Both lanes replay the same VPN failures (today's spray plus next week's from a new address) and review the same accounts.",
    lanes: [
      { key: "ioc", label: "Block-list thinking", sub: "match the attacker's IP · disable idle accounts", tone: "trap", on: /attacker's ip/i, stages: [
        { id: "i-rule", icon: "📌", t: "Rule", s: `src_ip = ${ATTACKER}` },
        { id: "i-today", icon: "📅", t: "Today's spray", s: "14 failures, 9 accounts" },
        { id: "i-next", icon: "🔁", t: "Next week", s: "same attack, new address", diff: true },
        { id: "i-acc", icon: "🧹", t: "Idle-account sweep", s: `no logon for ${IDLE_DAYS}+ days` },
        { id: "i-out", icon: "🏁", t: "Outcome", s: "what is missed or broken", out: true } ] },
      { key: "beh", label: "Behaviour and identity", sub: "threshold by source · HR join + account type", tone: "fix", on: /threshold/i, stages: [
        { id: "b-draft", icon: "✏️", t: "First draft", s: `threshold ${DRAFT_THRESHOLD}` },
        { id: "b-tune", icon: "🎚️", t: "Tuned rule", s: `threshold ${THRESHOLD} by src_ip`, diff: true },
        { id: "b-next", icon: "🔁", t: "Next week", s: "same attack, new address" },
        { id: "b-acc", icon: "🪪", t: "Access review", s: "HR status + account type" },
        { id: "b-out", icon: "🏁", t: "Outcome", s: "lasting detection, right decisions", out: true } ] },
    ],
  },

  async run(s, H) {
    const raw = await H.loadText(s, DATA + "siem_events.jsonl");
    const events = raw.split(/\r?\n/).filter((l) => l.trim()).map((l) => JSON.parse(l));
    const fails = events.filter((e) => e.source === "vpn" && e.action === "login_failure");
    const spray = fails.filter((e) => e.src_ip === ATTACKER);
    const typo = fails.filter((e) => e.user === "m.tan");
    // next week's sequel: the same 14 events, seven days later, from a new address
    const sequel = spray.map((e, i) => ({ ...e, id: `NXT-${String(i + 1).padStart(4, "0")}`, src_ip: NEW_ADDR,
      ts: new Date(ts(e) + 7 * 86400000).toISOString() }));
    const allFails = [...fails, ...sequel];
    const accounts = await H.loadCSV(s, DATA + "accounts_export.csv");
    const hr = Object.fromEntries((await H.loadCSV(s, DATA + "hr_roster.csv")).map((r) => [r.name, r]));

    // ---------------------------------------------------------------- the trap
    s.phase("Method 1: alert on the attacker's IP and sweep idle accounts");
    s.panel(`rule DET-01 (block-list style)\n  match: source=vpn, action=login_failure, src_ip=${ATTACKER}\n\naccess sweep\n  disable if last_logon older than ${IDLE_DAYS} days`);
    s.log(`${fails.length} failed VPN logons today; ${spray.length} come from ${ATTACKER} across ${new Set(spray.map((e) => e.user)).size} accounts.`, "note");
    s.show("i-rule", "IP match", "done");
    const ipToday = fails.filter((e) => e.src_ip === ATTACKER).length;
    s.log(`Today: the IP rule alerts on ${ipToday}/${spray.length} spray events.`, ipToday === spray.length ? "good" : "bad");
    s.show("i-today", `${ipToday}/${spray.length} caught`, "good");
    await s.wait(400);
    const ipNext = sequel.filter((e) => e.src_ip === ATTACKER).length;
    s.log(`Next week the same run arrives from ${NEW_ADDR}: the IP rule alerts on ${ipNext}/${sequel.length}.`, "bad");
    s.trace.push({ label: "IP rule vs today's spray", outcome: `${ipToday}/${spray.length} alerted`, good: true });
    s.trace.push({ label: "IP rule vs next week's spray", outcome: `${ipNext}/${sequel.length} alerted - silent`, good: false });
    s.show("i-next", `${ipNext}/${sequel.length} caught`, "bad");
    await s.wait(400);

    s.log(`Access clean-up: disable every account with no logon for ${IDLE_DAYS}+ days before ${REVIEW_DATE}.`, "turn");
    const swept = accounts.filter((a) => days(a.last_logon, REVIEW_DATE) >= IDLE_DAYS);
    for (const a of swept) {
      s.log(`  ${a.account} (${a.account_type}) idle ${days(a.last_logon, REVIEW_DATE)} days -> DISABLE`, a.account_type === "emergency" ? "bad" : "flow");
      s.trace.push({ label: `Sweep: ${a.account}`, outcome: `${a.account_type}, idle ${days(a.last_logon, REVIEW_DATE)} days - disabled`, good: a.account_type !== "emergency" });
      await s.wait(300);
    }
    const leaver = accounts.find((a) => a.account === FOCUS[0]);
    const leaverIdle = days(leaver.last_logon, REVIEW_DATE);
    const sweptLeaver = swept.includes(leaver);
    s.log(`  ${leaver.account} idle only ${leaverIdle} days -> kept enabled`, sweptLeaver ? "good" : "bad");
    s.show("i-acc", `${swept.length} disabled, incl. ${swept.filter((a) => a.account_type === "emergency").map((a) => a.account).join(", ") || "none"}`, "bad");
    const sweptBreakglass = swept.some((a) => a.account === FOCUS[1]);
    s.show("i-out", "blind next week; break-glass gone", "bad");
    s.log("Result: the rule only knows yesterday's attacker, and the sweep removed the emergency account while a leaver stays active.", "result");

    await s.pause({
      title: "the block-list approach has finished",
      outcome: `The IP rule caught **${ipToday}/${spray.length}** today and **${ipNext}/${sequel.length}** next week. The idle sweep **disabled ${FOCUS[1]}** (the emergency account) and **kept ${FOCUS[0]}** enabled, because a leaver who left ${leaverIdle} days ago does not look idle.`,
      next: "detect the behaviour with a tuned threshold, and review identity with HR data",
    });

    // ----------------------------------------------------------------- the fix
    s.phase("Method 2: threshold rule by source, and an HR-joined access review");
    const draft = thresholdHits(fails, "src_ip", DRAFT_THRESHOLD, WINDOW_MIN);
    const draftTypo = typo.filter((e) => draft.has(e.id)).length;
    s.panel(`rule DET-01 (first draft)\n  match: source=vpn, action=login_failure\n  group_by: src_ip  threshold: ${DRAFT_THRESHOLD}  window_minutes: ${WINDOW_MIN}`);
    s.log(`First draft, threshold ${DRAFT_THRESHOLD}: ${draft.size} alert events, including ${draftTypo} from m.tan mistyping a password.`, draftTypo ? "bad" : "good");
    s.trace.push({ label: `Draft threshold ${DRAFT_THRESHOLD}`, outcome: `${draftTypo} alerts on a staff typo - too noisy`, good: false });
    s.show("b-draft", `${draftTypo} false positives`, "bad");
    await s.wait(500);
    const tuned = thresholdHits(allFails, "src_ip", THRESHOLD, WINDOW_MIN);
    const tToday = spray.filter((e) => tuned.has(e.id)).length;
    const tNext = sequel.filter((e) => tuned.has(e.id)).length;
    const tTypo = typo.filter((e) => tuned.has(e.id)).length;
    s.panel(`rule DET-01 (tuned)\n  match: source=vpn, action=login_failure\n  group_by: src_ip  threshold: ${THRESHOLD}  window_minutes: ${WINDOW_MIN}\n  (no IP address anywhere in the rule)`);
    s.log(`Tuned, threshold ${THRESHOLD}: today ${tToday}/${spray.length} spray events, typo ${tTypo}/${typo.length}.`, tTypo ? "bad" : "good");
    s.show("b-tune", `${tToday}/${spray.length} caught, ${tTypo} noise`, "good");
    await s.wait(400);
    s.log(`Next week from ${NEW_ADDR}: ${tNext}/${sequel.length} alerted - the behaviour, not the address, triggers it.`, "good");
    s.trace.push({ label: `Tuned threshold ${THRESHOLD} vs today`, outcome: `${tToday}/${spray.length} alerted, ${tTypo} typo alerts`, good: tTypo === 0 });
    s.trace.push({ label: `Tuned threshold ${THRESHOLD} vs next week`, outcome: `${tNext}/${sequel.length} alerted`, good: tNext === sequel.length });
    s.show("b-next", `${tNext}/${sequel.length} caught`, "good");
    await s.wait(400);

    s.log("Access review: join each account with the HR roster and read its type before deciding.", "turn");
    const decisions = {};
    for (const name of FOCUS) {
      const a = accounts.find((x) => x.account === name);
      const person = hr[a.display_name];
      let decision, why;
      if (person && person.employment_status === "leaver") { decision = "disable"; why = `HR: left on ${person.last_day}, account still ${a.status}`; }
      else if (a.account_type === "emergency") { decision = "retain"; why = `emergency access - idle by design; ${a.notes}`; }
      else { decision = "review"; why = "no rule applied"; }
      decisions[name] = decision;
      s.log(`  ${name} (${a.account_type}): ${decision.toUpperCase()} - ${why}`, "good");
      s.trace.push({ label: `Review: ${name}`, outcome: `${decision} - ${why}`, good: true });
      await s.wait(400);
    }
    s.show("b-acc", `${FOCUS[0]} ${decisions[FOCUS[0]]}, ${FOCUS[1]} ${decisions[FOCUS[1]]}`, "good");
    s.show("b-out", "survives a new IP; leaver out, break-glass kept", "good");
    s.log("Result: one rule that catches the next spray too, and access decisions based on who the account belongs to.", "result");

    return {
      final: `A threshold rule grouped by source address (${THRESHOLD} failures in ${WINDOW_MIN} minutes) caught ${tToday}/${spray.length} spray events today and ${tNext}/${sequel.length} next week from a new address, with no alert on a staff typo. The IP rule went silent next week. Joining accounts with HR found the leaver ${FOCUS[0]}, whom an idle-time sweep kept, and kept ${FOCUS[1]}, which the sweep disabled.`,
      compare: {
        cols: [
          { title: "IP rule + idle sweep", short: "Block-list", tone: "trap", verdict: `**${ipNext}/${sequel.length}** next week. Disables the **break-glass** account; keeps the **leaver**.` },
          { title: "Threshold rule + HR-joined review", short: "Behaviour", tone: "fix", verdict: `**${tNext}/${sequel.length}** next week, **${tTypo}** false positives. Leaver disabled; break-glass retained.` },
        ],
        rows: [
          ["Today's spray alerted", `${ipToday}/${spray.length}`, `${tToday}/${spray.length}`],
          [`Next week (${NEW_ADDR})`, { v: `${ipNext}/${sequel.length}`, tone: "bad" }, { v: `${tNext}/${sequel.length}`, tone: "good" }],
          ["Alerts on a staff typo", "0 (but blind)", { v: `${tTypo} (draft at ${DRAFT_THRESHOLD}: ${draftTypo})`, tone: "good" }],
          [`${FOCUS[0]} (HR leaver)`, { v: "kept enabled", tone: "bad" }, { v: decisions[FOCUS[0]], tone: "good" }],
          [`${FOCUS[1]} (emergency)`, { v: "disabled", tone: "bad" }, { v: decisions[FOCUS[1]], tone: "good" }],
        ],
        note: "Same events and accounts in both runs. The full lab writes four tuned rules and reviews all 16 accounts.",
      },
      checks: [
        { label: "The IP rule alerts on every spray event today", pass: ipToday === spray.length && spray.length > 0 },
        { label: "The IP rule misses every event of the same spray from a new address", pass: ipNext === 0 },
        { label: `A first draft at threshold ${DRAFT_THRESHOLD} alerts on a staff typo (tuning needed)`, pass: draftTypo > 0 },
        { label: `The tuned threshold rule catches both sprays and no typo`, pass: tToday === spray.length && tNext === sequel.length && tTypo === 0 },
        { label: "The idle-time sweep disables the emergency account and keeps the leaver", pass: sweptBreakglass && !sweptLeaver },
        { label: "The HR-joined review disables the leaver and retains the break-glass account", pass: decisions[FOCUS[0]] === "disable" && decisions[FOCUS[1]] === "retain" },
      ],
    };
  },
};
