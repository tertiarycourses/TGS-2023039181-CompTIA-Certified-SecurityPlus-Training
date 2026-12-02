"""Build the lab step pages docs/lab-01.html ... docs/lab-17.html from labs/*.md.

Each page: lab navigation, the lab brief, a "watch it first" link to the simulation,
Before you start, numbered steps with a Copy button on every command or prompt,
then Test it, Checkpoint, Troubleshooting, Challenge and Reflection.
Plain static HTML in the site's house style (assets/site.css + assets/labpage.css);
no external fonts, scripts or CDNs.

Run from the repository root:  python docs/tools/build_lab_pages.py
"""
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs"
REPO = "https://github.com/tertiarycourses/TGS-2023039181-CompTIA-Certified-SecurityPlus-Training"
BLOB = REPO + "/blob/main/"
TREE = REPO + "/tree/main/"
TOPIC_NAMES = {}

ICON = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' "
        "height='64' rx='14' fill='%2321201C'/%3E%3Cpath d='M32 12l16 6v12c0 10-7 18-16 22-9-4-16-12-16-22V18z' "
        "fill='%23D97757'/%3E%3C/svg%3E")


def esc(s):
    return html.escape(s, quote=True)


def link_target(url, labs_by_md):
    """Relative links in the lab Markdown point at repo files; lab links point at the lab pages."""
    if re.match(r"^[a-z]+://", url) or url.startswith("#"):
        return url
    name = url.split("/")[-1]
    if name in labs_by_md:
        return f"lab-{labs_by_md[name]:02d}.html"
    path = url[3:] if url.startswith("../") else "labs/" + url
    return (TREE if not Path(path).suffix else BLOB) + path


def inline(text, labs_by_md):
    """Inline Markdown: code, links, bold, italics. Escapes everything else."""
    out, pos = [], 0
    for m in re.finditer(r"`([^`]+)`|\[([^\]]+)\]\(([^)\s]+)\)", text):
        out.append(_emph(esc(text[pos:m.start()])))
        if m.group(1) is not None:
            out.append(f"<code>{esc(m.group(1))}</code>")
        else:
            href = link_target(m.group(3), labs_by_md)
            ext = ' target="_blank" rel="noopener"' if href.startswith("http") else ""
            out.append(f'<a href="{esc(href)}"{ext}>{_emph(esc(m.group(2)))}</a>')
        pos = m.end()
    out.append(_emph(esc(text[pos:])))
    return "".join(out)


def _emph(s):
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    return re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", s)


def code_block(code, label):
    return ('<div class="lp-code"><div class="lp-code-bar"><span>' + esc(label) + '</span>'
            '<button type="button" class="lp-copy" aria-label="Copy to clipboard">Copy</button></div>'
            '<pre><code>' + esc(code) + '</code></pre></div>')


def code_label(code):
    first = code.strip().splitlines()[0] if code.strip() else ""
    if re.match(r"^(python3?|pip|cd|ls|cat|git|sha256sum|openssl|curl|uv|py)\b", first):
        return "Run in your terminal, from the repository root"
    return "Paste into an approved AI chat assistant (synthetic data only)"


def blocks(lines, labs_by_md):
    """Convert a run of Markdown lines (paragraphs, lists, quotes, code) to HTML."""
    out, i, para, items = [], 0, [], []

    def flush():
        nonlocal para, items
        if para:
            out.append("<p>" + inline(" ".join(para), labs_by_md) + "</p>")
            para = []
        if items:
            out.append("<ul>" + "".join(f"<li>{inline(t, labs_by_md)}</li>" for t in items) + "</ul>")
            items = []

    while i < len(lines):
        line = lines[i]
        if line.startswith("```"):
            flush()
            j = i + 1
            while j < len(lines) and not lines[j].startswith("```"):
                j += 1
            code = "\n".join(lines[i + 1:j])
            out.append(code_block(code, code_label(code)))
            i = j + 1
            continue
        if line.startswith("> "):
            flush()
            text = line[2:]
            kind = "lp-note"
            if text.startswith("**Data note.**"):
                kind = "lp-note lp-note-data"
            elif text.startswith("**Rejoin path.**"):
                kind = "lp-note lp-note-rejoin"
            out.append(f'<div class="{kind}">{inline(text, labs_by_md)}</div>')
        elif line.startswith("- "):
            if para:
                flush()
            items.append(line[2:])
        elif not line.strip():
            flush()
        else:
            if items:
                flush()
            para.append(line.strip())
        i += 1
    flush()
    return "\n".join(out)


def parse(md):
    lines = md.splitlines()
    title = re.sub(r"^#\s*", "", lines[0]).strip()
    meta, body_start = {}, 1
    for k, line in enumerate(lines[1:], 1):
        m = re.match(r"^- \*\*(.+?):\*\* (.*)$", line)
        if m:
            meta[m.group(1)] = m.group(2)
        m2 = re.match(r"^\*\*Duration:\*\* (.*)$", line)
        if m2:
            meta["Duration"] = m2.group(1)
        if line.strip() == "---":
            body_start = k + 1
            break
    sections, current, pre = {}, None, []
    for line in lines[body_start:]:
        if line.strip() == "---":
            break
        h = re.match(r"^## (.+)$", line)
        if h:
            current = h.group(1).strip()
            sections[current] = []
        elif current is None:
            pre.append(line)
        else:
            sections[current].append(line)
    return title, meta, pre, sections


def split_steps(lines):
    steps, cur = [], None
    for line in lines:
        m = re.match(r"^\*\*(\d+)\.\s+(.*)\*\*$", line)
        if m:
            cur = {"n": int(m.group(1)), "text": m.group(2), "body": []}
            steps.append(cur)
        elif cur is not None:
            cur["body"].append(line)
    return steps


def short_step(text):
    first = re.split(r"(?<=[.:])\s", text, 1)[0].rstrip(".:")
    first = re.sub(r"`", "", first)
    return first if len(first) <= 70 else first[:67].rstrip() + "..."


def nav(labs, current):
    parts = []
    for t in sorted({int(l["topic"]) for l in labs}):
        parts.append(f'<span class="lp-nav-topic">T{t}</span>')
        for l in labs:
            if int(l["topic"]) == t:
                n = int(l["id"])
                cls = ' class="is-current" aria-current="page"' if n == current else ""
                parts.append(f'<a href="lab-{n:02d}.html"{cls}>{n}</a>')
    return '<nav class="lp-nav" aria-label="All lab pages">' + "".join(parts) + "</nav>"


def page(lab, labs, md, labs_by_md):
    n = int(lab["id"])
    title, meta, pre, sec = parse(md)
    steps = split_steps(sec.get("Steps", []))
    topic_no = int(lab["topic"])
    topic_name = lab.get("topic_name") or ""
    sim_url = f"lab.html?n={n}"
    folder = f"{TREE}labs/resources/lab{n:02d}"
    md_url = BLOB + lab["lab_md"]

    toc = ['<a href="#before">Before you start</a>'] + [
        f'<a href="#step-{s["n"]}">Step {s["n"]}</a>' for s in steps] + ['<a href="#test">Test it</a>']
    meta_line = " · ".join(x for x in [
        f"Topic {topic_no} · {topic_name}",
        f"SY0-801 objective {', '.join(lab.get('objectives', []))}" if lab.get("objectives") else "",
        meta.get("Duration", ""),
    ] if x)

    pre_notes = blocks([l for l in pre if l.strip()], labs_by_md)
    before = blocks(sec.get("Prerequisites", []), labs_by_md)
    step_html = []
    for s in steps:
        step_html.append(
            f'<section class="lp-step card" id="step-{s["n"]}"><h2><span class="lp-step-no">Step {s["n"]}</span></h2>'
            f'<p class="lp-step-text">{inline(s["text"], labs_by_md)}</p>{blocks(s["body"], labs_by_md)}</section>')

    def sect(name, anchor, heading=None):
        if name not in sec:
            return ""
        return (f'<section class="card lp-sec" id="{anchor}"><h2>{esc(heading or name)}</h2>'
                f'{blocks(sec[name], labs_by_md)}</section>')

    prev_link = f'<a href="lab-{n - 1:02d}.html">&larr; Lab {n - 1}</a>' if n > 1 else '<a href="./">&larr; All labs</a>'
    next_link = f'<a href="lab-{n + 1:02d}.html">Lab {n + 1} &rarr;</a>' if n < len(labs) else '<a href="./">All labs &rarr;</a>'

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Lab {n} steps · {esc(lab['title'])} · CompTIA Security+ (SY0-801 V8)</title>
<meta name="description" content="Lab {n} step-by-step instructions with Copy buttons: {esc(lab['title'])}. Northstar Retail Group (fictitious), synthetic data only.">
<link rel="icon" href="{ICON}">
<link rel="stylesheet" href="assets/site.css">
<link rel="stylesheet" href="assets/labpage.css">
</head>
<body>
<a class="skip" href="#main">Skip to the lab</a>
<header class="topbar"><div class="wrap">
  <a href="./">Labs and simulators</a>
  <span class="course">CompTIA Security+ (SY0-801 V8) · Northstar Retail Group (fictitious)</span>
  <a href="{sim_url}">Lab {n} simulation</a>
</div></header>
<div class="lp-navbar"><div class="wrap">{nav(labs, n)}</div></div>
<div class="wrap lp-layout">
  <aside class="lp-toc" aria-label="On this page">
    <p class="eyebrow">On this page</p>
    {''.join(toc)}
    <p class="eyebrow lp-toc-gap">Files</p>
    <a href="{folder}" target="_blank" rel="noopener">Lab {n} files on GitHub</a>
    <a href="{md_url}" target="_blank" rel="noopener">Instructions (Markdown)</a>
  </aside>
  <main id="main" class="lp-main">
    <p class="eyebrow">Lab {n} of {len(labs)} · steps and commands</p>
    <h1>{esc(title)}</h1>
    <p class="lp-meta">{esc(meta_line)}</p>
    {f'<p class="lp-tools"><strong>Tools:</strong> {inline(meta["Tools"], labs_by_md)}</p>' if meta.get("Tools") else ''}
    <section class="card lp-brief">
      <h2>Goal</h2>{blocks(sec.get('Goal', []), labs_by_md)}
      <h2>What you will do</h2>{blocks(sec.get('What You Will Do', []), labs_by_md)}
      <h2>What you will build</h2>{blocks(sec.get('What You Will Build', []), labs_by_md)}
    </section>
    <div class="lp-watch"><strong>Watch it first:</strong> open the <a href="{sim_url}">simulation for Lab {n}</a>, answer the question, press <em>Simulate it</em> to see the trap, then <em>Proceed</em> to the fix.</div>
    <section class="card lp-sec" id="before"><h2>Before you start</h2>{before}{pre_notes}</section>
    {''.join(step_html)}
    {sect('Test It', 'test', 'Test it')}
    {sect('Checkpoint for the Next Lab', 'checkpoint', 'Checkpoint for the next lab')}
    {sect('Troubleshooting', 'troubleshooting')}
    {sect('Challenge', 'challenge')}
    {sect('Reflection', 'reflection')}
    <nav class="lp-pager" aria-label="Previous and next lab">{prev_link}<a href="./">All labs</a>{next_link}</nav>
  </main>
</div>
<footer class="lp-foot"><div class="wrap">Tertiary Infotech Academy Pte Ltd · Northstar Retail Group is fictitious; use only the synthetic files in labs/resources/.</div></footer>
<script>
document.addEventListener('click', function (e) {{
  var b = e.target.closest('.lp-copy'); if (!b) return;
  var code = b.closest('.lp-code').querySelector('code').innerText;
  var done = function () {{ b.textContent = 'Copied'; b.classList.add('is-done');
    setTimeout(function () {{ b.textContent = 'Copy'; b.classList.remove('is-done'); }}, 1600); }};
  if (navigator.clipboard && window.isSecureContext) {{ navigator.clipboard.writeText(code).then(done); }}
  else {{ var t = document.createElement('textarea'); t.value = code; document.body.appendChild(t); t.select();
    document.execCommand('copy'); document.body.removeChild(t); done(); }}
}});
</script>
</body>
</html>
"""


def main():
    labs = json.loads((DOCS / "data" / "labs.json").read_text(encoding="utf-8"))
    labs_by_md = {Path(l["lab_md"]).name: int(l["id"]) for l in labs}
    count = 0
    for lab in labs:
        md = (ROOT / lab["lab_md"]).read_text(encoding="utf-8")
        out = DOCS / f"lab-{int(lab['id']):02d}.html"
        out.write_text(page(lab, labs, md, labs_by_md), encoding="utf-8", newline="\n")
        count += 1
    print(f"wrote {count} lab pages")


if __name__ == "__main__":
    main()
