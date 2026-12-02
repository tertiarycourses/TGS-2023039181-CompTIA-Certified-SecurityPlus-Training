// Lab 5 · SY0-801 2.4 · The scanner says two findings; the attack surface says twenty-three.
// The trap: Northstar's current view - the monthly CVE scanner (labs/resources/lab05/discovery_export.json,
// tool = "vulnerability scanner"). The fix: read every discovery source in the same export, then classify by
// mechanism. (The full lab classifies all 23 observations; this classifies six representative ones.)

const DATA = "sims/data/lab05/";
// Six observations the CVE scanner cannot see, classified here by mechanism rules on their evidence text.
const SAMPLE = ["OBS-06", "OBS-14", "OBS-15", "OBS-16", "OBS-18", "OBS-23"];
const RULES = [
  { cat: "race-condition", why: "two parallel requests both passed one balance check (TOC/TOU)", re: /parallel|40 ms apart|both returned 200/i },
  { cat: "unmanaged-stale-credentials", why: "unused or shared accounts nobody rotates", re: /no logon in 180|shared by several|password last changed/i },
  { cat: "rogue-device", why: "unknown hardware on the network, in no inventory", re: /unknown device|not in any inventory/i },
  { cat: "shadow-it", why: "unapproved services used without IT approval", re: /unapproved|neither service is approved/i },
  { cat: "llm", why: "an LLM assistant reveals its prompt and calls a tool freely", re: /system prompt|order_status/i },
  { cat: "public-object-storage", why: "a cloud bucket readable by all users", re: /bucket policy grants read to all users/i },
];
const family = (tool) => tool.split(/ \(| \+| vs /)[0].trim();

export default {
  id: 5,
  panelTitle: "The observation being read now",
  scene: {
    title: "One CVE scanner versus every discovery source",
    caption: "Both lanes read the same 23-row discovery export. The trap only reads what the monthly scanner produced.",
    lanes: [
      { key: "scan", label: "Monthly CVE scanner", sub: "data centre, signatures with a CVE", tone: "trap", on: /scanner only/i, stages: [
        { id: "t-src", icon: "🛰️", t: "Sources", s: "1 tool" },
        { id: "t-seen", icon: "👀", t: "Observations seen", s: "of 23" },
        { id: "t-cat", icon: "🏷️", t: "2.4 categories", s: "what it can name", diff: true },
        { id: "t-pii", icon: "🪣", t: "Public bucket", s: "4,100 customer records?" },
        { id: "t-out", icon: "🏁", t: "Outcome", s: "reported attack surface", out: true } ] },
      { key: "all", label: "Every discovery source", sub: "network, identity, SaaS, cloud, code, app tests", tone: "fix", on: /every discovery source/i, stages: [
        { id: "x-src", icon: "🛰️", t: "Sources", s: "all tool families" },
        { id: "x-seen", icon: "👀", t: "Observations seen", s: "of 23" },
        { id: "x-cat", icon: "🏷️", t: "2.4 categories", s: "classify by mechanism", diff: true },
        { id: "x-pii", icon: "🪣", t: "Public bucket", s: "4,100 customer records?" },
        { id: "x-out", icon: "🏁", t: "Outcome", s: "reported attack surface", out: true } ] },
    ],
  },

  async run(s, H) {
    const obs = (await H.loadJSON(s, DATA + "discovery_export.json")).observations;
    const bucket = obs.find((o) => /bucket policy grants read to all users/i.test(o.evidence));
    const records = Number((bucket.evidence.match(/([\d,]+) customer/) || [, "0"])[1].replace(/,/g, ""));

    // ---------------------------------------------------------------- trap
    s.phase("Method 1: the monthly vulnerability scanner only");
    s.log("Northstar today: the monthly scanner covers the data centre; the cloud is scanned ad hoc.", "note");
    const scanned = obs.filter((o) => /vulnerability scanner/i.test(o.tool));
    s.show("t-src", "vulnerability scanner (monthly)", "done");
    for (const o of scanned) {
      s.panel(`${o.id}  ${o.asset}\nsource  : ${o.tool}\nevidence: ${o.evidence}`);
      s.log(`  ${o.id} ${o.asset}: ${o.evidence.length > 110 ? o.evidence.slice(0, 107) + "..." : o.evidence}`, "flow");
      s.trace.push({ label: `Scanner: ${o.id} ${o.asset}`, outcome: "found (a patch exists)", good: true });
      await s.wait(600);
    }
    s.show("t-seen", `${scanned.length}/${obs.length}`, "bad");
    s.show("t-cat", "unpatched-system, virtualization", "bad");
    s.log(`The scanner reports ${scanned.length} of ${obs.length} observations - only flaws with a CVE and a patch.`, "bad");
    const trapSeesBucket = scanned.includes(bucket);
    s.show("t-pii", trapSeesBucket ? "seen" : "invisible", trapSeesBucket ? "good" : "bad");
    s.log(`${bucket.id} (${bucket.asset}): ${trapSeesBucket ? "seen" : "not seen"} - ${records.toLocaleString("en-SG")} customer records readable by anyone.`, trapSeesBucket ? "good" : "bad");
    s.trace.push({ label: `Scanner: ${bucket.id} public bucket`, outcome: trapSeesBucket ? "seen" : "missed", good: trapSeesBucket });
    s.show("t-out", `${scanned.length} findings, report says 'low exposure'`, "bad");
    await s.wait(400);
    await s.pause({
      title: "the scanner-only view has finished",
      outcome: `The scanner found **${scanned.length} of ${obs.length}** observations. Shadow IT, stale credentials, a rogue device, an LLM leak and a **public bucket with ${records.toLocaleString("en-SG")} customer records** have no CVE, so it cannot see them.`,
      next: "read every discovery source and classify by mechanism",
    });

    // ---------------------------------------------------------------- fix
    s.phase("Method 2: every discovery source in the export");
    s.log("Same export. Group by the tool that produced each observation.", "note");
    const fams = {};
    for (const o of obs) (fams[family(o.tool)] ||= []).push(o.id);
    for (const [f, ids] of Object.entries(fams)) { s.log(`  ${f.padEnd(34)} ${ids.join(", ")}`, "flow"); await s.wait(120); }
    const famCount = Object.keys(fams).length;
    s.show("x-src", `${famCount} tool families`, "done");
    s.show("x-seen", `${obs.length}/${obs.length}`, "good");
    s.show("x-cat", "classifying a sample…", "hot");
    s.log("Classify by mechanism, not by asset name (a sample of six the scanner missed):", "turn");
    const found = [];
    for (const id of SAMPLE) {
      const o = obs.find((x) => x.id === id);
      const r = RULES.find((rule) => rule.re.test(o.evidence));
      s.panel(`${o.id}  ${o.asset}\nsource  : ${o.tool}\nevidence: ${o.evidence}\n\n=> ${r ? r.cat : "unclassified"}`);
      s.log(`  ${o.id} ${o.asset} -> ${r ? r.cat : "?"}  (${r ? r.why : "no rule"})`, r ? "good" : "bad");
      s.trace.push({ label: `Classify ${o.id} ${o.asset}`, outcome: r ? r.cat : "unclassified", good: !!r });
      found.push({ id, cat: r ? r.cat : null, scanned: scanned.includes(o) });
      await s.wait(550);
    }
    const cats = new Set(found.map((f) => f.cat).filter(Boolean));
    s.show("x-cat", `${cats.size} more categories in the sample`, "good");
    const fixSeesBucket = found.some((f) => f.id === bucket.id && f.cat === "public-object-storage");
    s.show("x-pii", fixSeesBucket ? "found: public-object-storage" : "missed", fixSeesBucket ? "good" : "bad");
    s.show("x-out", `${obs.length} observations to classify, score and own`, "good");
    s.log(`Result: ${obs.length} observations from ${famCount} sources; the lab classifies the other ${obs.length - SAMPLE.length}.`, "result");

    return {
      final: `The monthly scanner saw ${scanned.length} of ${obs.length} observations. Reading every discovery source surfaces all ${obs.length}, and classifying by mechanism names exposures a CVE scanner never reports - including a public bucket with ${records.toLocaleString("en-SG")} customer records.`,
      compare: {
        cols: [
          { title: "Monthly CVE scanner only", short: "Scanner", tone: "trap", verdict: `**${scanned.length}/${obs.length}** observations; only flaws with a CVE.` },
          { title: "Every discovery source", short: "All sources", tone: "fix", verdict: `**${obs.length}/${obs.length}** observations from ${famCount} sources, classified by mechanism.` },
        ],
        rows: [
          ["Observations seen", { v: `${scanned.length}/${obs.length}`, tone: "bad" }, { v: `${obs.length}/${obs.length}`, tone: "good" }],
          ["Discovery sources used", "1", `${famCount}`],
          ["Public bucket (PDPA exposure)", { v: "invisible", tone: "bad" }, { v: "public-object-storage", tone: "good" }],
          ["Shadow IT, stale credentials, LLM", { v: "invisible", tone: "bad" }, { v: "classified", tone: "good" }],
        ],
        note: "A CVE scanner answers 'which known flaws are unpatched?' - not 'what can an attacker reach?'.",
      },
      checks: [
        { label: "The scanner-only view sees no more than 2 of the 23 observations", pass: scanned.length <= 2 && obs.length === 23 },
        { label: "The scanner-only view misses the publicly readable bucket", pass: !trapSeesBucket },
        { label: "The bucket evidence exposes 4,100 customer records", pass: records === 4100 },
        { label: "Reading every source covers all 23 observations from at least 6 tool families", pass: famCount >= 6 },
        { label: "Every sampled observation is classified, into 6 different 2.4 categories", pass: found.every((f) => f.cat) && cats.size === 6 },
        { label: "None of the sampled observations was in the scanner's report", pass: found.every((f) => !f.scanned) },
      ],
    };
  },
};
