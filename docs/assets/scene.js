// The scenario board: each lab's own story, drawn as lanes of stages, lit live while the simulation runs.
// A lab declares it in sims/lab-NN.js as `scene`:
//   scene: { title, caption?, lanes: [ { key, label, sub?, tone: "trap" | "fix" | "", on?: /phase regex/,
//            stages: [ { id, icon?, t, s?, out?: true, diff?: true } ] } ] }
// - A lane becomes active when a phase title (s.phase("...")) matches its `on`; the first lane is active at the start.
// - `out` marks the outcome stage; `diff` marks the stage that differs between the two methods.
// - The lab sets any stage's text and state with s.show(id, text, state): "hot" | "done" | "good" | "bad".

// The board names which method is the trap and which is the fix, so it would give the answer away.
// It stays veiled (blurred) until the learner picks an answer, presses Simulate, or chooses to show it.
if (typeof document !== "undefined") document.addEventListener("click", (e) => {
  if (e.target.closest?.(".opts label, #run, .scene .unveil")) document.querySelectorAll(".scene.veiled").forEach((s) => s.classList.remove("veiled"));
});

const esc = (t) => String(t ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const CHIP = { trap: "✘ the trap", fix: "✔ the fix", "": "" };

export function sceneBox(sc) {
  const lanes = sc.lanes.map((ln) => `
    <div class="lane tone-${ln.tone || "plain"}" data-lane="${esc(ln.key)}">
      <div class="ln">${ln.tone ? `<span class="chip">${CHIP[ln.tone]}</span>` : ""}<b>${esc(ln.label)}</b>${ln.sub ? `<small>${esc(ln.sub)}</small>` : ""}<span class="pz"></span></div>
      <div class="sts">${ln.stages.map((st, i) => `${i ? '<i class="arw" aria-hidden="true">➜</i>' : ""}<div class="st${st.out ? " out" : ""}${st.diff ? " diff" : ""}" data-id="${esc(st.id)}">
        ${st.diff ? '<span class="dtag">the change</span>' : ""}<div class="sh">${st.icon ? `<span class="ic">${st.icon}</span>` : ""}<b>${esc(st.t)}</b></div>${st.s ? `<small>${esc(st.s)}</small>` : ""}<em class="v"></em></div>`).join("")}</div>
    </div>`).join("");
  const veiled = sc.lanes.some((l) => l.tone);
  return `<div class="box scene${veiled ? " veiled" : ""}" id="scene"><h4>${esc(sc.title)}</h4><div class="veil"><div>The scenario board shows which method is the trap and which is the fix.<br><b>Pick your answer to the question first.</b></div><button type="button" class="unveil">Show the board anyway</button></div><div class="lanes">${lanes}
    <div class="caption">${sc.caption ? esc(sc.caption) + " " : ""}<span class="rmkey"><i class="k hot"></i> running now <i class="k done"></i> done <i class="k good"></i> the outcome you want <i class="k bad"></i> the outcome that goes wrong</span></div></div></div>`;
}

export function sceneLive(el, sc) {
  const lanes = [...el.querySelectorAll(".lane")];
  const laneOf = (key) => el.querySelector(`.lane[data-lane="${CSS.escape(key)}"]`);
  const stageEl = (id) => el.querySelector(`.st[data-id="${CSS.escape(id)}"]`);
  const laneOfStage = Object.fromEntries(sc.lanes.flatMap((ln) => ln.stages.map((st) => [st.id, ln.key])));
  let active = null;
  const setState = (st, state) => { if (!st) return; st.classList.remove("hot", "done", "good", "bad"); if (state) st.classList.add(state); };
  const activate = (key) => {
    if (active === key) return;
    if (active) { const prev = laneOf(active); prev?.classList.remove("active"); prev?.classList.add("ran");
      prev?.querySelectorAll(".st.hot").forEach((s) => setState(s, "done")); }
    active = key; const ln = laneOf(key); if (!ln) return;
    ln.classList.remove("wait"); ln.classList.add("active");
    ln.scrollIntoView?.({ block: "nearest", behavior: "smooth" });
  };
  return {
    reset() {
      active = null;
      lanes.forEach((l) => { l.classList.remove("active", "ran", "paused"); l.classList.add("wait"); l.querySelector(".pz").textContent = ""; });
      el.querySelectorAll(".st").forEach((s) => { setState(s, ""); s.querySelector(".v").textContent = ""; });
      if (sc.lanes[0]) activate(sc.lanes[0].key);
    },
    phase(title) { const ln = sc.lanes.find((l) => l.on && l.on.test(title)); if (ln) activate(ln.key); },
    show(id, text, state) {
      const e = stageEl(id); if (!e) return;
      const ln = laneOfStage[id]; if (ln && ln !== active && state === "hot") activate(ln);
      if (text !== undefined && text !== null) e.querySelector(".v").textContent = text;
      if (state) setState(e, state);
    },
    paused(on) { const ln = laneOf(active); if (!ln) return; ln.classList.toggle("paused", on); ln.querySelector(".pz").textContent = on ? "⏸ paused here" : ""; },
    finish() { el.querySelectorAll(".st.hot").forEach((s) => setState(s, "done")); lanes.forEach((l) => l.classList.remove("active", "wait")); },
  };
}
