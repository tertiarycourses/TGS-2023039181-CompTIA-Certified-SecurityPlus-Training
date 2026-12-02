// Page layer for the TGS-2023039181 Lab Simulator: the home page (the Northstar story, five moves, the labs by day)
// and each lab page (situation, question, simulation, result).
// Lab text (question, answer, explanation, exam tip, key logic) comes from data/labs.json, which
// build_simulator.py exports from the courseware's single source (data_domainN.py), so the deck,
// the Learner Guide and this site always say the same thing. Each lab's scenario board comes from sims/lab-NN.js.
import * as E from "./engine.js";
import { sceneBox, sceneLive } from "./scene.js";

const $ = (s, r = document) => r.querySelector(s);
const esc = (t) => String(t ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const md = (t) => esc(t).replace(/`([^`]+)`/g, "<code>$1</code>").replace(/\*\*(.+?)\*\*/g, "<b>$1</b>");
const pad2 = (n) => String(n).padStart(2, "0");

// The five-day schedule in course_data.py: which labs run on which day.
const DAYS = [
  { d: 1, labs: [1, 2, 3, 4], title: "Controls, change and cryptography, then the threats",
    pitch: "Defence in depth after a phished password, a change pushed past the CAB, a price file anyone can re-hash, and two 9.8s ranked against the real estate." },
  { d: 2, labs: [5, 6, 7, 8], title: "Find the attack surface, catch the spray, guard the AI",
    pitch: "The 21 assets the scanner never saw, a password spray under every threshold, StarHelp's prompt-only defences, and choosing what replaces LEGACY01." },
  { d: 3, labs: [9, 10, 11, 12], title: "Segment, recover, reconcile, then patch what matters",
    pitch: "Guest Wi-Fi that can reach the tills, backups that said success, a CMDB that says all is well, and four fix slots for nineteen findings." },
  { d: 4, labs: [13, 14, 15, 16], title: "Detect and respond, then price the risk and vet the vendor",
    pitch: "Detections that outlive the attacker's IP, an incident where containing first destroys the evidence, risks priced in dollars, and ConveyTech's contract renewal." },
  { d: 5, labs: [17], title: "Change behaviour, then brief the board",
    pitch: "Find the department at risk from behaviour, not completion rates, and assemble the evidence that Northstar's security is improving." },
];
const dayOf = (n) => (DAYS.find((x) => x.labs.includes(n)) || {}).d;

async function data() {
  const [labs, course] = await Promise.all(["data/labs.json", "data/course.json"].map((f) => fetch(f).then((r) => r.json())));
  return { labs, course };
}
const loadSpec = (n) => import(`../sims/lab-${pad2(n)}.js`).then((m) => m.default);

function footer(D) {
  return `<footer class="site"><div class="wrap">Northstar Retail Group Pte Ltd is fictitious, and so are its people, vendors (ConveyTech Automation, PayLink Asia, Lumen AI), hosts and records in these labs. Every simulation runs in your browser on synthetic data; these pages send nothing anywhere. Questions are original, written from the official CompTIA SY0-801 exam objectives. CompTIA and Security+ are trademarks of CompTIA, Inc.; this site is not affiliated with or endorsed by CompTIA. &copy; 2026 Tertiary Infotech Academy Pte Ltd · UEN 201200696W · ${esc(D.course.code)} ${esc(D.course.title)} · ${esc(D.course.version)}</div></footer>`;
}

export async function home() {
  const D = await data();
  const N = D.labs.length;
  const got = new Set(D.labs.flatMap((l) => l.objectives));
  const scen = Object.entries(D.course.objectives).filter(([, t]) => t.startsWith("Given a scenario")).map(([k]) => k);
  document.title = `${D.course.title} · Northstar lab simulator (${D.course.code})`;
  $("#app").innerHTML = `
<a class="skip" href="#labs">Skip to the labs</a>
<header class="site-head"><div class="wrap">
  <div class="eyebrow">Lab simulator · ${esc(D.course.code)} · 5 days · ${N} labs</div>
  <h1>${esc(D.course.title)}</h1>
  <p>Last quarter a phished password let an attacker read a finance clerk's mailbox for two days. Northstar's board now wants one thing: proof that its security is improving. You are the new security lead. In each of ${N} labs you answer an exam-style question, watch the common mistake play out on Northstar's systems, then run the fix on the same data.</p>
  <p class="fiction">Northstar Retail Group Pte Ltd (fictitious), its people, vendors, hosts and records are made up. Every simulation runs in your browser on synthetic data: no sign-in, no API key, nothing to install.</p>
</div></header>

<main class="wrap">
  <section class="card" aria-labelledby="who">
    <h2 id="who">Meet Northstar Retail Group (fictitious)</h2>
    <p>A Singapore-headquartered retailer of home electronics and household goods: about 900 staff, 24 stores in Singapore and Malaysia, a distribution warehouse in Tuas, the website <code>shop.northstar.example</code> and the StarRewards loyalty app. Card payments put it under PCI DSS; customer and staff data fall under Singapore's PDPA and Malaysia's PDPA 2010.</p>
    <div class="grid-3">
      <div class="panel">
        <h3>The people</h3>
        <ul class="people">
          <li>Hannah Lee, CISO</li>
          <li>Vikram Nair, CIO and chair of the CAB</li>
          <li>Jason Tan, IT Infrastructure Manager</li>
          <li>Farah Aziz, Security Operations Lead</li>
          <li>Mei Ling Goh, Data Protection Officer</li>
          <li>Rachel Ong, Head of Procurement</li>
          <li><b>The new security lead: you</b></li>
        </ul>
      </div>
      <div class="panel">
        <h3>The estate you secure</h3>
        <ul class="people">
          <li><b>Stores:</b> POS terminals paying through PayLink Asia</li>
          <li><b>Warehouse:</b> WMS01, scanners and PLCs, with ConveyTech on a vendor VPN</li>
          <li><b>Data centre:</b> DC01/02, FS01, ERPDB01, BKP01 and the old LEGACY01</li>
          <li><b>Cloud:</b> the website and the StarRewards API</li>
          <li><b>SaaS suite:</b> MFA for administrators only</li>
          <li><b>StarHelp:</b> an AI assistant on Lumen AI</li>
        </ul>
      </div>
      <div class="panel attacker">
        <h3>What went wrong last quarter</h3>
        <p>A finance clerk typed her password into a fake login page. The attacker read her mailbox for two days, and nobody noticed until a supplier queried a changed bank account. No money was lost. The board's one ask: <b>show us our security posture, and show us it is improving.</b></p>
      </div>
    </div>
  </section>

  <section class="card" aria-labelledby="flow">
    <h2 id="flow">Every lab plays out in five moves</h2>
    <ol class="steps">
      <li><b>Answer.</b> Read the SY0-801 objective and pick an answer to the exam-style question.</li>
      <li><b>Simulate.</b> Watch the common mistake, the trap, run on Northstar's systems step by step.</li>
      <li><b>Proceed.</b> Read what went wrong, then run the fix on the same data.</li>
      <li><b>Compare.</b> Trap and fix side by side, with the checks, why it happens and an exam tip.</li>
      <li><b>Build.</b> Do the full lab with the Python scripts to build your own evidence.</li>
    </ol>
  </section>

  <section class="card" aria-labelledby="how">
    <h2 id="how">Deterministic, offline and the same every time</h2>
    <p>The simulations run in your browser on the same synthetic data as the full Python labs, so the whole class sees the same outcome. Nothing is sent anywhere and no AI model or key is needed.</p>
    <div class="statrow">
      <div class="stat"><b>${N}</b> simulations</div>
      <div class="stat"><b>${got.size}</b> of 27 objectives practised</div>
      <div class="stat"><b>${scen.filter((k) => got.has(k)).length} of ${scen.length}</b> "Given a scenario" objectives</div>
      <div class="stat"><b>0</b> installs</div>
    </div>
    <p class="links"><a href="${esc(D.course.repo)}">Course repository (full labs) →</a> <a href="${esc(D.course.objectives_url)}">Official SY0-801 exam objectives →</a></p>
  </section>

  <div id="labs"></div>
</main>
${footer(D)}`;

  const specs = await Promise.all(D.labs.map((l) => loadSpec(l.id).catch(() => null)));
  const scene = Object.fromEntries(D.labs.map((l, i) => [l.id, specs[i]?.scene?.title || ""]));
  $("#labs").innerHTML = DAYS.map((day) => {
    const ls = D.labs.filter((l) => day.labs.includes(l.id));
    const doms = [...new Map(ls.map((l) => [l.topic, `Domain ${l.topic}: ${l.topic_name} (${l.weight} of the exam)`])).values()];
    return `<section class="day" aria-labelledby="day${day.d}"><h2 id="day${day.d}">Day ${day.d} · ${esc(day.title)}</h2>
      <p class="pitch">${esc(day.pitch)}</p><p class="domains">${doms.map(esc).join(" · ")}</p><div class="labs">${ls.map((l) => `
      <a class="labcard" href="lab.html?n=${l.id}">
        <span class="num">Lab ${pad2(l.id)} · Domain ${l.topic} · ${esc(l.objectives.join(", "))}</span>
        <h3>${esc(l.sim_title)}</h3>
        ${scene[l.id] ? `<span class="line"><b>Scenario:</b> ${esc(scene[l.id])}</span>` : ""}
        <span class="line"><b>Objective:</b> ${esc(D.course.objectives[l.objectives[0]] || "")}</span>
        <span class="line"><b>Full lab:</b> ${esc(l.title)}</span>
        <span class="meta"><span class="badge ready">Ready</span><span class="badge soon">${esc(l.duration)}</span></span>
      </a>`).join("")}</div></section>`;
  }).join("");
}

// res.compare = { cols: [{ title, short?, tone: "trap" | "fix", verdict }], rows: [[label, ...values]], note? }
// A value may be { v, tone: "good" | "bad" } to shade its cell.
function compareHTML(c) {
  if (!c || !(c.cols || []).length) return "";
  const cell = (x) => (x && typeof x === "object" ? `<td class="${x.tone || ""}">${md(String(x.v ?? ""))}</td>` : `<td>${md(String(x ?? ""))}</td>`);
  return `<div class="box"><h4>Side by side: ${c.cols.map((x) => esc(x.short || x.title)).join(" vs ")}</h4>
    <div class="cmp">${c.cols.map((x) => `<div class="col ${x.tone || ""}">${x.tone ? `<div class="chip">${x.tone === "trap" ? "✘ the trap" : "✔ the fix"}</div>` : ""}<h5>${esc(x.title)}</h5>
      <div class="verdict">${md(x.verdict || "")}</div></div>`).join("")}</div>
    ${(c.rows || []).length ? `<div class="tscroll"><table class="cmpt"><tr><th></th>${c.cols.map((x) => `<th>${esc(x.short || x.title)}</th>`).join("")}</tr>${c.rows.map((r) => `<tr><td>${md(r[0])}</td>${r.slice(1).map(cell).join("")}</tr>`).join("")}</table></div>` : ""}
    ${c.note ? `<div class="caption">${md(c.note)}</div>` : ""}</div>`;
}

function traceHTML(trace) {
  const groups = [];
  for (const t of trace) { if (t.header) groups.push([t.phase, []]); else { if (!groups.length) groups.push(["", []]); groups.at(-1)[1].push(t); } }
  const rows = groups.filter(([, ts]) => ts.length);
  if (!rows.length) return "";
  return `<div class="box"><h4>Step by step</h4>${rows.map(([ph, ts]) => `${ph ? `<div class="phaseh">${esc(ph)}</div>` : ""}<ol>${ts.map((t) =>
    `<li>${t.good === true ? "✔ " : t.good === false ? "✘ " : ""}<b>${esc(t.label)}</b>${t.outcome ? ` · ${md(t.outcome)}` : ""}</li>`).join("")}</ol>`).join("")}</div>`;
}

const phaseHead = (n, title) => `<h2><span class="tag-phase">Phase ${n}</span>${esc(title)}</h2>`;

export async function lab() {
  const D = await data();
  const n = Number(new URLSearchParams(location.search).get("n") || 1);
  const l = D.labs.find((x) => x.id === n);
  const N = D.labs.length;
  const prev = D.labs.find((x) => x.id === n - 1), next = D.labs.find((x) => x.id === n + 1);
  const top = `<a class="skip" href="#phase1">Skip to the question</a>
<nav class="topbar" aria-label="Lab navigation"><div class="wrap">
  <a href="index.html">← All ${N} labs</a>
  ${prev ? `<a href="lab.html?n=${prev.id}">◀ Lab ${pad2(prev.id)}</a>` : ""}${next ? `<a href="lab.html?n=${next.id}">Lab ${pad2(next.id)} ▶</a>` : ""}
  <span class="course">${esc(D.course.title)} · ${esc(D.course.code)} · Northstar lab simulator</span>
  <span class="mode-badge" title="The simulation is scripted and runs only in this browser"><span class="dot"></span>Deterministic · no API key</span>
</div></nav>`;
  if (!l) { $("#app").innerHTML = `${top}<main class="wrap"><section class="lab-hero"><h1>Lab not found</h1><p><a href="index.html">See all ${N} labs</a>.</p></section></main>${footer(D)}`; return; }
  let spec;
  try { spec = await loadSpec(n); }
  catch (e) { $("#app").innerHTML = `${top}<main class="wrap"><section class="lab-hero"><h1>Lab ${pad2(n)}: ${esc(l.sim_title)}</h1><div class="fb no">This simulation could not be loaded (${esc(e.message)}).</div></section></main>${footer(D)}`; return; }
  const src = await fetch(`sims/lab-${pad2(n)}.js`).then((r) => r.text());
  document.title = `Lab ${pad2(n)} · ${l.sim_title} · Northstar lab simulator`;
  $("#app").innerHTML = `${top}
<main class="wrap">
  <section class="lab-hero">
    <div class="eyebrow">Lab ${pad2(n)} · Day ${dayOf(n)} · Domain ${l.topic} · ${esc(l.objectives.join(", "))}</div>
    <h1>${esc(l.sim_title)}</h1>
    ${spec.scene ? `<p class="hook">${esc(spec.scene.title)}.</p>` : ""}
    <p class="fiction">Northstar Retail Group and everyone in it are fictional. Every name, host and record on this page is synthetic, and the simulation runs only in this browser.</p>
  </section>

  <section class="card" aria-labelledby="sit">
    <h2 id="sit">The situation</h2>
    <div class="grid-3">
      <div class="panel">
        <h3>The exam objective</h3>
        <dl>${l.objectives.map((o) => `<dt>SY0-801 objective ${esc(o)}</dt><dd>${esc(D.course.objectives[o] || "")}</dd>`).join("")}
        <dt>Domain ${l.topic}</dt><dd>${esc(l.topic_name)}, ${esc(l.weight)} of the exam</dd></dl>
      </div>
      <div class="panel attacker">
        <h3>What to look for</h3>
        <p>${md(l.see)}</p>
      </div>
      <div class="panel defender">
        <h3>The full lab</h3>
        <dl><dt>Lab ${pad2(n)} · ${esc(l.duration)}</dt><dd>${esc(l.title)}</dd>
        <dt>Goal</dt><dd>Build the evidence yourself with the Python scripts in the course repository. <a href="${esc(D.course.repo)}/blob/main/${esc(l.lab_md)}">Open the lab instructions</a>.</dd></dl>
      </div>
    </div>
  </section>

  <section class="card phase ask" id="phase1">
    ${phaseHead(1, "Answer the question")}
    <p>${md(l.stem)}</p>
    <div class="opts">${Object.entries(l.options).map(([k, v]) => `<label data-k="${k}"><input type="radio" name="pick" value="${k}"> <span><b>${k}.</b> ${md(v)}</span></label>`).join("")}</div>
    <div id="fb"></div>
  </section>

  ${spec.scene ? `<section class="card flowcard" id="flow" aria-labelledby="fvh">
    <div class="fv-head"><h2 id="fvh">Visual flow: watch the trap, then the fix</h2><span class="fv-phase" id="fvphase">Waiting · answer, then press Simulate it</span></div>
    <p class="fv-sub">Each lane runs one method on the same Northstar data. The box running now lights up, and each outcome stays shaded when its lane finishes.</p>
    ${sceneBox(spec.scene)}
  </section>` : ""}

  <section class="card phase attack" id="phase2">
    ${phaseHead(2, "Simulate it")}
    <p>The run stops after the first method, the trap, so you can read its outcome. Press <b>Proceed</b> to run the fix on the same data.</p>
    <div class="row"><button class="primary" id="run">▶ Simulate it</button>
    <label class="speed">Speed <select id="speed"><option value="1.6">Slow</option><option value="1" selected>Normal</option><option value="0.35">Fast</option><option value="0">Instant</option></select></label></div>
    <div id="pausehere"></div>
    <div class="live">
      <div class="panelbox"><div class="caption"><b>${esc(spec.panelTitle || "Being applied now")}</b></div><pre class="code wrap" id="panel">Press Simulate it.</pre></div>
      <div><div class="caption"><b>Live output</b></div><pre class="console" id="out">Press Simulate it. The events appear here line by line.</pre></div>
    </div>
    <details><summary>See the code this simulation runs (sims/lab-${pad2(n)}.js)</summary><pre class="code wrap">${esc(src)}</pre></details>
  </section>

  <div id="result"></div>

  <div class="row actions"><button class="ghost" id="reset">Reset this lab</button><button class="ghost" id="print">Print or save as PDF</button></div>

  <details class="card howto"><summary>How this simulation works</summary><ol>
    <li>Read the question and click the answer you would choose. The page tells you at once whether it is right, and why.</li>
    <li>Press <b>Simulate it</b>. The scenario board shows the story as it runs; the panel on the left shows what is being applied (rules, configuration or records) and the console on the right shows every event.</li>
    <li>The run <b>stops after the first method</b> (the trap) and shows you its outcome. Read it, then press <b>Proceed</b> to run the fix.</li>
    <li>Read the result, the two methods side by side, the step-by-step trace and the checks, then the exam tip.</li>
    <li>Open <b>See the code this simulation runs</b> to read every line, then do the full lab to build your own evidence.</li></ol>
    <p class="caption">Everything runs in this browser on synthetic Northstar Retail Group data. The outcome is the same every time you run it. Source: an original question written from SY0-801 objective ${esc(l.objectives.join(", "))}.</p></details>

  <div class="navrow">${prev ? `<a href="lab.html?n=${prev.id}">◀ Lab ${pad2(prev.id)}: ${esc(prev.sim_title)}</a>` : "<span></span>"}${next ? `<a href="lab.html?n=${next.id}">Lab ${pad2(next.id)}: ${esc(next.sim_title)} ▶</a>` : `<a href="index.html">All ${N} labs ▶</a>`}</div>
</main>
${footer(D)}`;

  $("#reset").onclick = () => location.reload();
  $("#print").onclick = () => window.print();

  for (const opt of document.querySelectorAll(".opts label")) opt.onclick = () => {
    const k = opt.dataset.k; opt.querySelector("input").checked = true;
    document.querySelectorAll(".opts label").forEach((x) => x.classList.remove("right", "wrong"));
    opt.classList.add(k === l.answer ? "right" : "wrong");
    document.querySelector(`.opts label[data-k="${l.answer}"]`).classList.add("right");
    const wrong = Object.entries(l.wrong || {});
    $("#fb").innerHTML = `<div class="fb ${k === l.answer ? "ok" : "no"}"><b>${k === l.answer ? `Yes, ${k} is right.` : `Not quite. The answer is ${l.answer}.`}</b> ${md(l.why)}</div>` +
      (wrong.length ? `<details><summary>Why the other answers fall short</summary>${wrong.map(([w, t]) => `<p><b>${w}.</b> ${md(t)}</p>`).join("")}</details>` : "");
  };

  const pill = (text, tone = "") => { const p = $("#fvphase"); if (p) { p.textContent = text; p.className = `fv-phase ${tone}`; } };
  let session = null;
  $("#speed").onchange = () => { if (session) session.speed = Number($("#speed").value); };
  $("#run").onclick = async () => {
    if (session) { session.stopped = true; session._resume?.(); return; }
    const out = $("#out"); out.innerHTML = ""; $("#result").innerHTML = ""; $("#pausehere").innerHTML = ""; $("#panel").textContent = "";
    const board = spec.scene ? sceneLive($("#scene"), spec.scene) : null; board?.reset();
    const log = (t, kind = "") => { const sp = document.createElement("span"); sp.className = kind; sp.textContent = t + "\n"; out.appendChild(sp); out.scrollTop = out.scrollHeight; };
    session = E.makeSession({ log, speed: Number($("#speed").value) });
    session.onPhase = (t) => board?.phase(t);
    session.onShow = (id, text, state) => board?.show(id, text, state);
    session.onPanel = (text) => { $("#panel").textContent = text; };
    session.pause = (info = {}) => new Promise((resolve) => {
      if (session.stopped) return resolve();
      board?.paused(true); pill("Paused · read the trap's outcome", "mixed");
      const card = document.createElement("div"); card.className = "pausecard";
      card.innerHTML = `<div class="ph">⏸ Paused · ${esc(info.title || "the first method has finished")}</div><div class="po">${md(info.outcome || "")}</div>` +
        `<button class="primary proceed">▶ Proceed: ${esc(info.next || "run the fix")}</button><div class="caption" style="margin-top:6px">Read the outcome above and in the live output first.</div>`;
      $("#pausehere").replaceChildren(card); card.scrollIntoView({ block: "center", behavior: "smooth" });
      const go = () => { session && (session._resume = null); board?.paused(false); pill("Running the fix", "run"); card.remove(); resolve(); };
      session._resume = go; card.querySelector(".proceed").onclick = go;
    });
    $("#run").textContent = "■ Stop"; $("#run").classList.add("stop"); pill("Running the trap", "run");
    let res = null;
    try { res = await spec.run(session, E.H); } catch (e) { log(`!! ${e.message}`, "error"); }
    $("#run").textContent = "▶ Simulate it again"; $("#run").classList.remove("stop");
    pill(res ? "Finished · trap and fix compared below" : "Stopped · press Simulate it again", res ? "good" : "");
    board?.finish(); $("#pausehere").innerHTML = "";
    const trace = session.trace; session = null;
    if (!res) return;
    const checks = res.checks || [];
    $("#result").innerHTML = `<section class="card phase defend" id="phase3">${phaseHead(3, "Read your result")}
      <div class="box final"><h4>Outcome</h4><div>${md(res.final || "").replace(/\n/g, "<br>")}</div></div>
      <div class="box"><h4>Checks on what the simulation showed</h4><div class="checks">${checks.map((x) => `<div class="${x.pass ? "pass" : "fail"}">${x.pass ? "✔ PASS" : "✘ FAIL"} · ${esc(x.label)}</div>`).join("")}</div></div></section>
      <section class="card phase explain" id="phase4">${phaseHead(4, "The observation explained")}
      ${compareHTML(res.compare)}
      ${traceHTML(trace)}
      <div class="box"><h4>Why it happens</h4>${md(l.explain)}</div>
      <div class="box tip"><h4>Exam tip</h4>${md(l.exam_tip)}</div>
      ${l.try_next ? `<div class="box"><h4>Try this next</h4>${md(l.try_next)}</div>` : ""}
      ${l.code ? `<div class="box"><h4>The key logic: ${esc(l.code_title)}</h4><pre class="code">${esc(l.code)}</pre>${(l.code_keys || []).map((k) => `<div class="caption"><b>${esc(k[0])}. ${esc(k[1])}</b> ${esc(k[2])}</div>`).join("")}</div>` : ""}</section>`;
  };
}
