// Run every simulation headless and check it: node docs/tools/test_sims.mjs [labNumber ...]
// Each lab must load, run both methods at speed 0, return a final outcome, a two-column comparison
// with one trap and one fix, and checks that all PASS. Exit code 1 if any lab fails.
import { readFile } from "node:fs/promises";
import { existsSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";
import { makeSession, H } from "../assets/engine.js";

const docs = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const labs = JSON.parse(await readFile(resolve(docs, "data/labs.json"), "utf8"));
const want = process.argv.slice(2).map(Number);
let bad = 0;
for (const l of labs) {
  if (want.length && !want.includes(l.id)) continue;
  const f = resolve(docs, `sims/lab-${String(l.id).padStart(2, "0")}.js`);
  const problems = [];
  if (!existsSync(f)) { console.log(`Lab ${l.id}: MISSING sims/lab-${String(l.id).padStart(2, "0")}.js`); bad++; continue; }
  const lines = []; let pauses = 0;
  try {
    const spec = (await import(pathToFileURL(f))).default;
    if (spec.id !== l.id) problems.push(`spec.id ${spec.id} != ${l.id}`);
    const s = makeSession({
      speed: 0, log: (t, k) => lines.push(`${k ? `[${k}] ` : ""}${t}`),
      load: (p) => readFile(resolve(docs, p), "utf8"),
      pause: async () => { pauses++; },
    });
    const stages = new Set((spec.scene?.lanes || []).flatMap((ln) => ln.stages.map((st) => st.id)));
    const unknown = new Set();
    s.onShow = (id) => { if (spec.scene && !stages.has(id)) unknown.add(id); };
    // Every phase title must light exactly one scenario-board lane, or the wrong lane would light up.
    const lanes = spec.scene?.lanes || [];
    s.onPhase = (title) => {
      if (!lanes.length) return;
      const hits = lanes.filter((ln) => ln.on && ln.on.test(title)).map((ln) => ln.key);
      if (hits.length !== 1) problems.push(`phase "${title}" matches ${hits.length} lanes (${hits.join(", ") || "none"}); it must match exactly one`);
    };
    let waited = 0; const rawWait = s.wait; s.wait = (ms) => { waited += ms; return rawWait(ms); };
    const res = await spec.run(s, H);
    if (waited > 25000) problems.push(`run paces ${(waited / 1000).toFixed(1)} s at Normal speed (target <= 25 s)`);
    if (!res?.final) problems.push("no final outcome");
    const tones = (res?.compare?.cols || []).map((c) => c.tone);
    if (!(tones.includes("trap") && tones.includes("fix"))) problems.push("compare needs one trap and one fix column");
    if (pauses < 1) problems.push("never paused between the trap and the fix");
    const checks = res?.checks || [];
    if (checks.length < 3) problems.push(`only ${checks.length} checks (need 3+)`);
    for (const c of checks) if (!c.pass) problems.push(`check FAILED: ${c.label}`);
    if (unknown.size) problems.push(`s.show() used unknown stage ids: ${[...unknown].join(", ")}`);
    if (lines.length < 10) problems.push(`only ${lines.length} console lines`);
    console.log(`Lab ${l.id}: ${problems.length ? "FAIL" : "PASS"} · ${checks.length} checks · ${lines.length} console lines · ${pauses} pause(s) · ${(waited / 1000).toFixed(1)} s at Normal`);
  } catch (e) { problems.push(`threw: ${e.stack || e.message}`); console.log(`Lab ${l.id}: FAIL`); }
  for (const p of problems) console.log(`   - ${p}`);
  if (problems.length) bad++;
}
console.log(bad ? `RESULT: FAIL - ${bad} lab(s)` : "RESULT: PASS - every simulation ran and every check passed");
process.exit(bad ? 1 : 0);
