// Lab 1 · SY0-801 1.1 · One phished password, one thin layer: defence in depth by category and type.
// The trap: Northstar's controls today (labs/resources/lab01/control_catalogue_template.csv), replayed against
// last quarter's credential-phishing chain. The fix: a layered set that puts at least two independent
// controls, of different categories and types, in front of every step after the click.
// (The full lab classifies all twelve catalogued controls; this shows the principle on the phishing chain only.)

const DATA = "sims/data/lab01/";

// Last quarter's attack chain (scenario brief: a finance clerk, a fake login page, two days in her mailbox,
// a supplier bank-account change that the supplier queried).
const CHAIN = [
  { id: "A1", step: "Lure email reaches the finance clerk", detail: "new phishing lure, not on any block list" },
  { id: "A2", step: "Clerk types her password into a fake login page", detail: "credential captured" },
  { id: "A3", step: "Attacker signs in to her SaaS mailbox", detail: "password only - she is not an administrator" },
  { id: "A4", step: "Attacker reads the mailbox", detail: "dwell time grows while nobody is alerted" },
  { id: "A5", step: "Supplier bank details are changed", detail: "integrity attack on a payment" },
];

// How each control acts on the chain. `works(ctx)` decides deterministically whether it fires in this attack.
// Today's controls are read from the catalogue template; their scope comes from its implementation text.
function todayControls(cat) {
  const byId = Object.fromEntries(cat.map((r) => [r.control_id, r]));
  const mfa = byId["CTL-04"].implementation, siem = byId["CTL-05"].implementation;
  const mfaAllStaff = !/not yet enforced for all staff/i.test(mfa);
  const siemSaaS = /saas|sign-in/i.test(siem);
  return {
    mfaAllStaff, siemSaaS,
    list: [
      { id: "CTL-03", name: byId["CTL-03"].control_name, cat: "technical", type: "preventive", step: "A1",
        works: (ctx) => ctx.lureKnown, why: "signatures and reputation miss a brand-new lure" },
      { id: "CTL-04", name: byId["CTL-04"].control_name, cat: "technical", type: "preventive", step: "A3",
        works: (ctx) => mfaAllStaff || ctx.victimIsAdmin, why: mfaAllStaff ? "MFA required" : "scope is administrators only" },
      { id: "CTL-05", name: byId["CTL-05"].control_name, cat: "technical", type: "detective", step: "A3",
        works: () => siemSaaS, why: siemSaaS ? "SaaS sign-ins collected" : "SaaS sign-in logs are not collected" },
      { id: "CTL-09", name: byId["CTL-09"].control_name, cat: "operational", type: "detective", step: "A4",
        works: () => siemSaaS, why: "can only watch what the SIEM collects" },
    ],
  };
}

// The layered set: today's gateway stays, and new controls of different categories and types are added.
const LAYERED = [
  { id: "CTL-03", name: "Email security gateway", cat: "technical", type: "preventive", step: "A1", works: (ctx) => ctx.lureKnown, why: "still misses a brand-new lure" },
  { id: "N-01", name: "Phishing awareness + report button", cat: "operational", type: "preventive", step: "A2", works: (ctx) => !ctx.humanFails, why: "trained staff report the page", whyNot: "worst case: the clerk still clicks" },
  { id: "N-02", name: "Login banner on SaaS sign-in", cat: "technical", type: "deterring", step: "A2", works: () => false, why: "warns; never stops a real attacker" },
  { id: "N-03", name: "MFA for every staff account", cat: "technical", type: "preventive", step: "A3", works: (ctx) => !ctx.mfaBypassed, why: "a stolen password alone is not enough", whyNot: "bypassed in this replay (push fatigue)" },
  { id: "N-04", name: "SaaS sign-in logs + impossible-travel alert", cat: "technical", type: "detective", step: "A3", works: () => true, why: "unusual sign-in raised to the SOC" },
  { id: "N-08", name: "Mailbox audit: alert on new forwarding rules", cat: "technical", type: "detective", step: "A4", works: () => true, why: "attacker mailbox rules raise an alert" },
  { id: "N-05", name: "Revoke sessions and reset password playbook", cat: "operational", type: "corrective", step: "A4", works: (ctx) => ctx.detected, why: "acts once an alert fires" },
  { id: "N-06", name: "Payment-change policy: call back on a known number", cat: "managerial", type: "directive", step: "A5", works: () => true, why: "states the rule for every bank-detail change" },
  { id: "N-07", name: "Finance call-back check before any change", cat: "operational", type: "preventive", step: "A5", works: () => true, why: "the forged request fails the call-back" },
];

// Walk the chain; the first control that works at a step stops (preventive) or exposes (detective) the attack.
async function walk(s, controls, ctx, P, label) {
  const res = { reached: [], stoppedAt: null, stoppedBy: null, detectedAt: null, layers: {} };
  for (const a of CHAIN) {
    const here = controls.filter((c) => c.step === a.id);
    res.layers[a.id] = here.length;
    s.log(`${a.id} ${a.step} (${a.detail})`, "turn");
    if (!here.length) s.log("   no Northstar control acts at this step", "bad");
    let blocked = false;
    for (const c of here) {
      const ok = c.works(ctx);
      if (ok && c.type === "detective" && !ctx.detected) { ctx.detected = true; res.detectedAt = a.id; }
      if (ok && (c.type === "preventive" || c.type === "corrective")) blocked = true;
      s.log(`   ${c.id} ${c.name} [${c.cat}/${c.type}] -> ${ok ? (c.type === "detective" ? "ALERT" : "STOPS") : "no effect"}: ${ok ? c.why : (c.whyNot || c.why)}`, ok ? "good" : "bad");
      await s.wait(220);
    }
    res.reached.push(a.id);
    s.trace.push({ label: `${label}: ${a.id} ${a.step}`, outcome: blocked ? `stopped by ${here.filter((c) => c.works(ctx) && c.type !== "detective" && c.type !== "deterring").map((c) => c.id).join(", ")}` : (here.length ? `${here.length} control(s), none stopped it` : "no control"), good: blocked });
    if (blocked) { res.stoppedAt = a.id; res.stoppedBy = here.filter((c) => c.works(ctx) && c.type !== "detective" && c.type !== "deterring").map((c) => c.id); break; }
  }
  return res;
}

const panelOf = (controls) => ["id      category/type            acts at  control", ...controls.map((c) =>
  `${c.id.padEnd(7)} ${(c.cat + "/" + c.type).padEnd(24)} ${c.step.padEnd(8)} ${c.name}`)].join("\n");

export default {
  id: 1,
  panelTitle: "The controls in force, by category, type and the attack step they act on",
  scene: {
    title: "The same phishing chain against two control sets",
    caption: "Each lane replays last quarter's attack, step by step. A step with one control is a single point of failure.",
    lanes: [
      { key: "today", label: "Today's controls", sub: "catalogue template · CTL-03/04/05/09", tone: "trap", on: /today/i, stages: [
        { id: "t-lure", icon: "📧", t: "Lure email", s: "email gateway" },
        { id: "t-cred", icon: "🔑", t: "Password captured", s: "no control at this step" },
        { id: "t-login", icon: "🚪", t: "Mailbox sign-in", s: "MFA scope? SaaS logs?", diff: true },
        { id: "t-pay", icon: "💸", t: "Bank-detail change", s: "who checks it?" },
        { id: "t-out", icon: "🏁", t: "Outcome", s: "how far the attacker gets", out: true } ] },
      { key: "layer", label: "Layered controls", sub: "3 categories · 5 types · 2+ layers per step", tone: "fix", on: /layer/i, stages: [
        { id: "l-lure", icon: "📧", t: "Lure email", s: "gateway (still misses it)" },
        { id: "l-cred", icon: "🔑", t: "Password captured", s: "assume the human layer fails" },
        { id: "l-login", icon: "🚪", t: "Mailbox sign-in", s: "MFA + sign-in alert", diff: true },
        { id: "l-fail", icon: "🧪", t: "What if MFA fails?", s: "replay with MFA bypassed" },
        { id: "l-out", icon: "🏁", t: "Outcome", s: "stopped early, and again later", out: true } ] },
    ],
  },

  async run(s, H) {
    const cat = await H.loadCSV(s, DATA + "control_catalogue_template.csv");
    const today = todayControls(cat);
    // The real incident: a new lure, a clerk who is not an administrator, a click that happened.
    const incident = () => ({ lureKnown: false, victimIsAdmin: false, humanFails: true, mfaBypassed: false, detected: false });

    s.phase("Method 1: today's controls (catalogue template, as the brief describes them)");
    s.log(`Catalogue loaded: ${cat.length} controls. Reading scope from the implementation text...`, "note");
    s.log(`CTL-04 MFA covers all staff? ${today.mfaAllStaff ? "yes" : "no - administrators only"}`, today.mfaAllStaff ? "good" : "bad");
    s.log(`CTL-05 SIEM collects SaaS sign-in logs? ${today.siemSaaS ? "yes" : "no - firewall, DC, VPN and email gateway only"}`, today.siemSaaS ? "good" : "bad");
    s.panel(panelOf(today.list));
    s.show("t-lure", "gateway misses a new lure", "hot");
    const t = await walk(s, today.list, incident(), "t", "Today");
    s.show("t-lure", "CTL-03: no effect", "bad");
    s.show("t-cred", "nothing acts here", "bad");
    s.show("t-login", today.mfaAllStaff ? "MFA stops it" : "MFA out of scope, SIEM blind", today.mfaAllStaff ? "good" : "bad");
    s.show("t-pay", t.stoppedAt ? "never reached" : "no Northstar check", t.stoppedAt ? "good" : "bad");
    s.show("t-out", t.stoppedAt ? `stopped at ${t.stoppedAt}` : "attacker reaches A5", t.stoppedAt ? "good" : "bad");
    const todayCats = new Set(today.list.map((c) => c.cat)), todayTypes = new Set(today.list.map((c) => c.type));
    s.log(`Result: attack ${t.stoppedAt ? "stopped at " + t.stoppedAt : "reached " + t.reached.at(-1) + " with no Northstar control stopping it"}; detected: ${t.detectedAt || "never"}.`, t.stoppedAt ? "good" : "bad");
    await s.pause({
      title: "today's controls have finished",
      outcome: `The attack reaches **${t.reached.at(-1)}, the bank-detail change**, and nothing detects it. One preventive control acts before the click and it misses a new lure. MFA does not cover the clerk, and the SIEM never sees SaaS sign-ins. Only the supplier's query stopped the real incident, and the supplier is not a Northstar control.`,
      next: "replay the same chain against layered controls",
    });

    s.phase("Method 2: layered controls (defence in depth across categories and types)");
    s.log("Worst case on purpose: the lure is new AND the clerk still clicks. Can later layers hold?", "note");
    s.panel(panelOf(LAYERED));
    s.show("l-lure", "CTL-03 misses it again", "bad");
    s.show("l-cred", "training fails this time", "hot");
    const l1 = await walk(s, LAYERED, incident(), "l", "Layered");
    s.show("l-cred", "human layer failed", "bad");
    s.show("l-login", l1.stoppedAt === "A3" ? `stopped by ${l1.stoppedBy.join(", ")}` : `reached ${l1.reached.at(-1)}`, l1.stoppedAt === "A3" ? "good" : "bad");
    await s.wait(300);
    s.log("Now remove the strongest layer: assume MFA is bypassed (for example, push fatigue).", "turn");
    s.show("l-fail", "replaying with MFA bypassed", "hot");
    const ctx2 = { ...incident(), mfaBypassed: true };
    const l2 = await walk(s, LAYERED, ctx2, "l", "MFA bypassed");
    s.show("l-fail", `alert at ${l2.detectedAt}, stopped at ${l2.stoppedAt}`, l2.stoppedAt && l2.detectedAt ? "good" : "bad");
    const cats = new Set(LAYERED.map((c) => c.cat)), types = new Set(LAYERED.map((c) => c.type));
    const twoPlus = CHAIN.slice(1).every((a) => LAYERED.filter((c) => c.step === a.id).length >= 2);
    s.show("l-out", `${cats.size} categories, ${types.size} types`, l1.stoppedAt && l2.stoppedAt ? "good" : "bad");
    s.log(`Layered set: ${LAYERED.length} controls, ${cats.size} categories, ${types.size} types; 2+ layers on every step after the click: ${twoPlus ? "yes" : "no"}.`, "result");

    return {
      final: `With layered controls the same attack is stopped at ${l1.stoppedAt} by MFA, even though the gateway and the clerk both fail. With MFA bypassed as well, the sign-in alert fires at ${l2.detectedAt} and the session is revoked at ${l2.stoppedAt}. Today the attack reaches ${t.reached.at(-1)} undetected, because each step has at most one control and none of them applies to this clerk.`,
      compare: {
        cols: [
          { title: "Today's controls (CTL-03, 04, 05, 09)", short: "Today", tone: "trap", verdict: `Attack reaches **${t.reached.at(-1)}** undetected. ${todayCats.size} categories, ${todayTypes.size} types.` },
          { title: "Layered controls (gateway + 8 new)", short: "Layered", tone: "fix", verdict: `Stopped at **${l1.stoppedAt}**; with MFA bypassed, detected at ${l2.detectedAt} and stopped at ${l2.stoppedAt}.` },
        ],
        rows: [
          ["Furthest step reached", { v: t.reached.at(-1), tone: "bad" }, { v: l1.reached.at(-1), tone: "good" }],
          ["Attack detected", { v: t.detectedAt || "never", tone: "bad" }, { v: `${l2.detectedAt} (even with MFA bypassed)`, tone: "good" }],
          ["Controls at the sign-in step (A3)", { v: String(t.layers.A3), tone: "bad" }, { v: String(LAYERED.filter((c) => c.step === "A3").length), tone: "good" }],
          ["Categories used", String(todayCats.size), String(cats.size)],
          ["Types used", [...todayTypes].join(", "), [...types].join(", ")],
        ],
        note: "Both runs replay the same five steps with the same worst-case assumptions; only the control set changes.",
      },
      checks: [
        { label: "Today, MFA scope read from the catalogue excludes the clerk (administrators only)", pass: !today.mfaAllStaff },
        { label: "Today, the SIEM collects no SaaS sign-in logs, so the mailbox sign-in is invisible", pass: !today.siemSaaS },
        { label: "Today, no Northstar control stops the chain before the bank-detail change", pass: !t.stoppedAt && t.reached.at(-1) === "A5" },
        { label: "Layered controls stop the attack at the mailbox sign-in even when the gateway and the clerk fail", pass: l1.stoppedAt === "A3" },
        { label: "With MFA bypassed too, a detective layer fires and a corrective layer stops the attack before A5", pass: !!l2.detectedAt && !!l2.stoppedAt && l2.stoppedAt !== "A5" },
        { label: "The layered set mixes 3+ categories and 5+ types, with 2+ layers on every step after the click", pass: cats.size >= 3 && types.size >= 5 && twoPlus },
      ],
    };
  },
};
