// Lab 6 · SY0-801 2.5 · 42 failed logins, no alert: why per-account thresholds miss password spraying.
// The trap: Northstar's current rule - alert when ONE account fails 5 times in 15 minutes - run over the real
// vpn_auth.log and saas_signin.csv. The fix adds two indicator-based rules: distinct usernames per source
// (spraying + enumeration) and impossible travel on successful sign-ins.
// (The full lab reconstructs the whole phishing timeline and the web attacks; this shows the detection principle.)

const DATA = "sims/data/lab06/";
const WINDOW_MS = 15 * 60 * 1000;
const PER_ACCOUNT = 5;          // trap rule: failures on one account in the window
const PER_SOURCE_USERS = 10;    // fix rule: distinct usernames failed from one source in the window
const TRAVEL_MS = 2 * 60 * 60 * 1000; // fix rule: different country within 2 hours

const t = (iso) => Date.parse(iso);

function vpnFailures(text) {
  const out = [];
  for (const line of text.split("\n")) {
    const m = line.match(/^(\S+) vpngw01 auth user=(\S+) src=(\S+) result=fail reason=(\S+)/);
    if (m) out.push({ time: m[1], user: m[2], src: m[3], reason: m[4] });
  }
  return out;
}
// Largest number of events in any 15-minute window, per key.
function burst(events, keyFn, valFn) {
  const by = {};
  for (const e of events) (by[keyFn(e)] ||= []).push(e);
  const res = {};
  for (const [k, list] of Object.entries(by)) {
    list.sort((a, b) => t(a.time) - t(b.time));
    let best = { n: 0 };
    for (let i = 0; i < list.length; i++) {
      const win = list.filter((e) => t(e.time) >= t(list[i].time) && t(e.time) < t(list[i].time) + WINDOW_MS);
      const n = valFn ? new Set(win.map(valFn)).size : win.length;
      if (n > best.n) best = { n, start: list[i].time, win };
    }
    res[k] = best;
  }
  return res;
}

export default {
  id: 6,
  panelTitle: "The detection rules in force",
  scene: {
    title: "The same week of logs through two sets of detection rules",
    caption: "Both lanes read vpn_auth.log and saas_signin.csv. Only the rules change.",
    lanes: [
      { key: "acct", label: "Per-account failure threshold", sub: "5 failures on one account in 15 min", tone: "trap", on: /per-account/i, stages: [
        { id: "t-load", icon: "📥", t: "Load logs", s: "VPN + SaaS sign-ins" },
        { id: "t-brute", icon: "🔨", t: "Brute force", s: "one account, many passwords" },
        { id: "t-spray", icon: "🌧️", t: "Password spray", s: "many accounts, one try each", diff: true },
        { id: "t-travel", icon: "✈️", t: "Phished sign-in", s: "a successful login" },
        { id: "t-out", icon: "🏁", t: "Outcome", s: "alerts raised", out: true } ] },
      { key: "ioc", label: "Indicator-based rules", sub: "distinct users per source · impossible travel", tone: "fix", on: /indicator/i, stages: [
        { id: "x-load", icon: "📥", t: "Load logs", s: "the same logs" },
        { id: "x-brute", icon: "🔨", t: "Brute force", s: "kept: per-account rule" },
        { id: "x-spray", icon: "🌧️", t: "Password spray", s: "distinct users per source", diff: true },
        { id: "x-travel", icon: "✈️", t: "Phished sign-in", s: "impossible travel" },
        { id: "x-out", icon: "🏁", t: "Outcome", s: "alerts raised", out: true } ] },
    ],
  },

  async run(s, H) {
    const fails = vpnFailures(await H.loadText(s, DATA + "vpn_auth.log"));
    const signins = await H.loadCSV(s, DATA + "saas_signin.csv");
    const saasFails = signins.filter((r) => r.result === "failure").map((r) => ({ time: r.timestamp, user: r.user, src: r.src_ip }));

    // trap rule, applied to both logs
    function perAccount(P) {
      const vb = burst(fails, (e) => e.user);
      const sb = burst(saasFails, (e) => e.user);
      const alerts = [...Object.entries(vb), ...Object.entries(sb)].filter(([, b]) => b.n >= PER_ACCOUNT)
        .map(([user, b]) => ({ user, n: b.n, src: [...new Set(b.win.map((e) => e.src))].join(","), start: b.start }));
      for (const a of alerts) s.log(`  ALERT per-account: ${a.user} failed ${a.n} times from ${a.src} at ${a.start.slice(0, 16)}`, "good");
      s.show(`${P}-brute`, alerts.length ? `alert: ${alerts.map((a) => a.user).join(", ")}` : "no alert", alerts.length ? "good" : "bad");
      return alerts;
    }

    // ---------------------------------------------------------------- trap
    s.phase("Method 1: per-account failure threshold (Northstar's current SIEM rule)");
    s.panel(`RULE A  count failed logins per ACCOUNT\n        alert if >= ${PER_ACCOUNT} in 15 minutes`);
    s.show("t-load", `${fails.length} VPN failures, ${signins.length} sign-ins`, "done");
    s.log(`Loaded ${fails.length} failed VPN logins and ${signins.length} SaaS sign-in records.`, "note");
    await s.wait(500);
    const trapAlerts = perAccount("t");
    await s.wait(600);
    const sprayTrap = burst(fails, (e) => e.src, (e) => e.user);
    const spraySrc = Object.entries(sprayTrap).sort((a, b) => b[1].n - a[1].n)[0];
    const sprayCaught = trapAlerts.some((a) => a.src.includes(spraySrc[0]));
    const maxPerUser = Math.max(...Object.values(burst(spraySrc[1].win, (e) => e.user)).map((b) => b.n));
    s.log(`Failures from ${spraySrc[0]}, first four of ${spraySrc[1].win.length}:`, "turn");
    for (const e of spraySrc[1].win.slice(0, 4)) s.log(`  ${e.time.slice(0, 19)}  user=${e.user}  reason=${e.reason}`, "flow");
    s.log(`  ${spraySrc[0]} failed against ${spraySrc[1].n} usernames, at most ${maxPerUser} attempt per account - below the threshold.`, "bad");
    s.show("t-spray", sprayCaught ? "alert" : `missed: ${spraySrc[1].n} accounts tried`, sprayCaught ? "good" : "bad");
    s.trace.push({ label: `Per-account rule vs ${spraySrc[0]}`, outcome: sprayCaught ? "alert" : `no alert (${spraySrc[1].n} accounts, ${maxPerUser} try each)`, good: sprayCaught });
    const attacker = signins.filter((r) => r.country !== "SG" && r.result === "success");
    s.log(`  ${attacker.length} successful sign-ins from outside Singapore produce no failures - Rule A cannot see them.`, "bad");
    s.show("t-travel", `missed: ${attacker.length} foreign successes`, "bad");
    s.trace.push({ label: "Per-account rule vs phished account", outcome: `no alert (${attacker.length} successful foreign sign-ins)`, good: false });
    s.show("t-out", `${trapAlerts.length} alert(s): brute force only`, "bad");
    await s.wait(400);
    await s.pause({
      title: "the per-account rule has finished",
      outcome: `Rule A caught the brute force on **${trapAlerts.map((a) => a.user).join(", ")}** - and missed **${spraySrc[1].n} accounts sprayed from ${spraySrc[0]}** and **${attacker.length} successful sign-ins** from Frankfurt on a phished account.`,
      next: "add indicator-based rules: distinct users per source and impossible travel",
    });

    // ---------------------------------------------------------------- fix
    s.phase("Method 2: indicator-based rules");
    s.panel(`RULE A  failed logins per ACCOUNT >= ${PER_ACCOUNT} / 15 min   (brute force)\n` +
      `RULE B  DISTINCT usernames failed per SOURCE >= ${PER_SOURCE_USERS} / 15 min   (spraying)\n` +
      `        + share of unknown_user responses   (user enumeration)\n` +
      `RULE C  successful sign-ins, same user, different country < 2 h   (impossible travel)`);
    s.show("x-load", "same logs", "done");
    await s.wait(400);
    const fixAlerts = perAccount("x");
    await s.wait(400);
    const sprayAlerts = Object.entries(sprayTrap).filter(([, b]) => b.n >= PER_SOURCE_USERS);
    s.log("Rule B - distinct usernames failed per source (largest 15-minute window):", "turn");
    for (const [src, b] of Object.entries(sprayTrap).sort((x, y) => y[1].n - x[1].n).slice(0, 3))
      s.log(`  ${src.padEnd(15)} ${String(b.n).padStart(3)} user(s)${b.n >= PER_SOURCE_USERS ? "  >= threshold" : ""}`, b.n >= PER_SOURCE_USERS ? "bad" : "flow");
    for (const [src, b] of sprayAlerts) {
      const unknown = new Set(b.win.filter((e) => e.reason === "unknown_user").map((e) => e.user)).size;
      s.log(`  ALERT Rule B: ${src} failed against ${b.n} distinct usernames from ${b.start.slice(0, 16)}; ${unknown} do not exist (enumeration)`, "good");
      s.trace.push({ label: `Rule B vs ${src}`, outcome: `alert: ${b.n} accounts, ${unknown} unknown`, good: true });
      b.unknown = unknown;
    }
    s.show("x-spray", sprayAlerts.length ? `alert: ${sprayAlerts[0][0]} (${sprayAlerts[0][1].n} users)` : "missed", sprayAlerts.length ? "good" : "bad");
    await s.wait(500);
    const ok = signins.filter((r) => r.result === "success").sort((a, b) => t(a.timestamp) - t(b.timestamp));
    const travel = [];
    const last = {};
    for (const r of ok) {
      const p = last[r.user];
      if (p && p.country !== r.country && t(r.timestamp) - t(p.timestamp) < TRAVEL_MS) travel.push({ user: r.user, from: p, to: r });
      last[r.user] = r;
    }
    for (const x of travel) {
      const mins = Math.round((t(x.to.timestamp) - t(x.from.timestamp)) / 60000);
      s.log(`  ALERT Rule C: ${x.user} ${x.from.city} ${x.from.timestamp.slice(11, 16)} -> ${x.to.city} ${x.to.timestamp.slice(11, 16)} (${mins} min, ${x.to.src_ip})`, "good");
      s.trace.push({ label: `Rule C vs ${x.user}`, outcome: `impossible travel in ${mins} min`, good: true });
    }
    s.show("x-travel", travel.length ? `alert: ${travel[0].to.city} ${travel[0].to.timestamp.slice(0, 16).replace("T", " ")}` : "missed", travel.length ? "good" : "bad");
    const total = fixAlerts.length + sprayAlerts.length + travel.length;
    s.show("x-out", `${total} alerts: brute force, spray, phished account`, "good");
    s.log(`Result: ${total} alerts. The phishing timeline in the lab starts from the Rule C alert.`, "result");

    const sp = sprayAlerts[0]?.[1];
    return {
      final: `Counting failures per account caught only the brute force on ${trapAlerts.map((a) => a.user).join(", ")}. Counting distinct usernames per source caught the spray from ${spraySrc[0]} (${spraySrc[1].n} accounts, ${sp?.unknown} non-existent), and impossible travel caught the phished account the moment the attacker signed in.`,
      compare: {
        cols: [
          { title: "Per-account threshold only", short: "Per-account", tone: "trap", verdict: `**${trapAlerts.length} alert** - brute force only.` },
          { title: "Indicator-based rules A + B + C", short: "Indicators", tone: "fix", verdict: `**${total} alerts** - brute force, spraying and the phished account.` },
        ],
        rows: [
          ["Brute force on one account", { v: "alert", tone: "good" }, { v: "alert", tone: "good" }],
          [`Spray from ${spraySrc[0]}`, { v: "missed", tone: "bad" }, { v: `alert (${spraySrc[1].n} users)`, tone: "good" }],
          ["User enumeration", { v: "missed", tone: "bad" }, { v: `${sp?.unknown} unknown usernames`, tone: "good" }],
          ["Phished account (successful logins)", { v: "missed", tone: "bad" }, { v: "impossible travel", tone: "good" }],
        ],
        note: "Spraying stays under per-account lockout by design; the indicator is breadth per source, not depth per account.",
      },
      checks: [
        { label: "The per-account rule catches the brute-force run (svc_backup)", pass: trapAlerts.some((a) => a.user === "svc_backup") },
        { label: "The per-account rule raises no alert for the spraying source", pass: !sprayCaught },
        { label: "The spraying source tried 42 distinct usernames, one attempt each", pass: spraySrc[1].n === 42 && maxPerUser === 1 },
        { label: "Rule B flags the spraying source and finds 12 non-existent usernames", pass: sprayAlerts.length === 1 && sp?.unknown === 12 },
        { label: "Rule C flags impossible travel for the phished clerk (Singapore -> Frankfurt)", pass: travel.some((x) => x.user.startsWith("nurul.huda") && x.to.city === "Frankfurt") },
        { label: "The per-account rule saw none of the attacker's successful sign-ins", pass: attacker.length >= 4 && !trapAlerts.some((a) => a.user.startsWith("nurul.huda")) },
      ],
    };
  },
};
