#!/usr/bin/env python3
"""Build HTML follow-along lessons for use without RangeOS or Moodle.

Each lesson becomes one self-contained HTML page (styles and script inline)
holding the same slides the cmi5 packages carry: the same lesson Markdown, the
same slide split, the same link rules (no reviewer guides, fixture source or
instructor paths) and the same captures, linked from a pcaps/ folder beside
the pages. Where a lesson has a spec in lab/ansible/lessons, each stage also
shows the command that sets up that stage on a single lab box
(lab/contabo/README.md). Learner notes are kept in the browser and can be
downloaded; nothing is sent anywhere.

  python3 lab/build-offline-lessons.py --out build/offline-lessons

Needs Python-Markdown and PyYAML (apt: python3-markdown python3-yaml).
"""
import argparse
import hashlib
import html
import importlib.util
import json
from pathlib import Path
import re
import shutil
import sys

ROOT = Path(__file__).resolve().parents[1]


def load(name, file):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(file))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


dns = load("native_course", "build-dns-course.py")
transport = load("transport_course", "build-transport-course.py")

STAGES = {"worked_example": "Worked example", "guided_practice": "Guided practice",
          "independent_practice": "Independent practice"}
STAGE_WORDS = (("worked", "worked_example"), ("guided", "guided_practice"),
               ("independent", "independent_practice"), ("transfer", "independent_practice"))
FORBIDDEN = ("reviewer.md", "Expected evidence", "lab/ansible", "dns-range-cases")


def lesson_specs(root):
    import yaml
    specs = {}
    for path in sorted((root / "lab" / "ansible" / "lessons").glob("*.yml")):
        spec = yaml.safe_load(path.read_text(encoding="utf-8"))
        for source in spec.get("sources", []):
            specs.setdefault(Path(source).stem, []).append(spec)
    return specs


def courses(root, specs):
    """[(course title, [(block, unit title, lesson stem)], captures)] in delivery order."""
    out = [(dns.TITLE, list(dns.UNITS), dict(dns.CAPTURES)),
           (transport.TITLE, list(transport.UNITS), dict(transport.CAPTURES))]
    covered = {stem for _, units, _ in out for _, _, stem in units}
    # The first lesson is written reasoning; include it without a lab-box spec.
    extra, captures = [], {}
    for stem in ("00-baseline-alert", "01-what-the-analyst-is-for"):
        if stem in covered:
            continue
        text = (root / "lessons" / (stem + ".md")).read_text(encoding="utf-8")
        title = re.search(r"^# (.+)$", text, re.M).group(1).strip()
        extra.append(("Foundations", title, stem))
    for stem in sorted(specs):
        if stem in covered:
            continue
        text = (root / "lessons" / (stem + ".md")).read_text(encoding="utf-8")
        title = re.search(r"^# (.+)$", text, re.M).group(1).strip()
        extra.append(("Analyst lab practice", title, stem))
        for name in re.findall(r"\.\./assets/pcaps/([\w.-]+\.pcapn?g?)", text):
            data = (root / "assets" / "pcaps" / name).read_bytes()
            captures[name] = hashlib.sha256(data).hexdigest()
    if extra:
        out.insert(0, ("NADF analyst lab practice", extra, captures))
    return out


def stage_of(label):
    low = label.lower()
    for word, stage in STAGE_WORDS:
        if word in low:
            return stage
    return None


def box_panel(stem, specs):
    """Lab-box commands for every stage of every spec that uses this lesson."""
    rows = []
    for spec in specs.get(stem, []):
        for stage, name in STAGES.items():
            if stage in spec:
                rows.append(f"<tr><td>{name}</td><td><code>sudo nadf-lab stage {spec['lesson']} {stage}</code></td></tr>")
    if not rows:
        return ("<p>This lesson needs no lab services on the box. Use the captures it links, "
                "or the Security Onion or other access the lesson names.</p>")
    return ("<p>Before each part, set up the box for it. Each change archives your <code>~/work</code> "
            "folder first. <code>sudo nadf-lab verify</code> checks the box; <code>sudo nadf-lab reset</code> "
            "starts the same part again.</p><table>" + "".join(rows) + "</table>")


CSS = """
:root{--bg:#f6f7f9;--card:#fff;--ink:#1d2330;--muted:#5b6475;--line:#d9dde5;--accent:#1f5fa8;--code:#f0f2f5}
@media (prefers-color-scheme:dark){:root{--bg:#14171c;--card:#1d2128;--ink:#e6e9ee;--muted:#a3acbb;--line:#323844;--accent:#7fb0ef;--code:#262b34}}
*{box-sizing:border-box}body{margin:0;font:16px/1.6 system-ui,-apple-system,Segoe UI,Roboto,sans-serif;background:var(--bg);color:var(--ink)}
header{padding:16px 24px;border-bottom:1px solid var(--line);background:var(--card)}header .course{color:var(--muted);font-size:14px}
header h1{margin:2px 0 0;font-size:22px}a{color:var(--accent)}
.wrap{display:grid;grid-template-columns:260px 1fr;gap:0;min-height:calc(100vh - 80px)}
nav{border-right:1px solid var(--line);padding:16px;background:var(--card)}nav ol{padding-left:20px;margin:0}
nav li{margin:4px 0}nav button{all:unset;cursor:pointer;color:var(--accent)}nav li.on button{font-weight:600;color:var(--ink)}
main{padding:24px;max-width:900px}section.slide{display:none;background:var(--card);border:1px solid var(--line);border-radius:10px;padding:8px 28px 24px}
section.slide.on{display:block}body.all section.slide{display:block;margin-bottom:16px}
pre{background:var(--code);padding:12px;border-radius:8px;overflow:auto}code{background:var(--code);padding:1px 4px;border-radius:4px}
pre code{background:none;padding:0}table{border-collapse:collapse;margin:12px 0}td,th{border:1px solid var(--line);padding:6px 10px;vertical-align:top}
.box{border-left:4px solid var(--accent);background:var(--code);padding:8px 14px;margin:14px 0;border-radius:0 8px 8px 0}
.controls{display:flex;gap:8px;margin:16px 0}.controls button,.notes button{padding:6px 14px;border:1px solid var(--line);border-radius:6px;background:var(--card);color:var(--ink);cursor:pointer}
.notes textarea{width:100%;min-height:140px;font:14px/1.5 ui-monospace,Consolas,monospace;background:var(--code);color:var(--ink);border:1px solid var(--line);border-radius:6px;padding:8px}
.notes h3{margin-bottom:4px}.muted{color:var(--muted);font-size:14px}
@media (max-width:800px){.wrap{display:block}nav{border-right:none;border-bottom:1px solid var(--line)}}
@media print{nav,.controls,.notes button{display:none}section.slide{display:block!important;border:none}}
"""

SCRIPT = """
const slides=[...document.querySelectorAll('section.slide')],items=[...document.querySelectorAll('nav li')];
let at=0;function show(i){at=Math.max(0,Math.min(slides.length-1,i));slides.forEach((s,j)=>s.classList.toggle('on',j===at));
items.forEach((l,j)=>l.classList.toggle('on',j===at));location.hash='s'+(at+1);window.scrollTo(0,0)}
items.forEach((l,j)=>l.querySelector('button').onclick=()=>show(j));
document.getElementById('prev').onclick=()=>show(at-1);document.getElementById('next').onclick=()=>show(at+1);
document.getElementById('all').onclick=()=>document.body.classList.toggle('all');
const m=location.hash.match(/^#s(\\d+)$/);show(m?+m[1]-1:0);
const key='nadf-notes:'+document.body.dataset.lesson;
const saved=JSON.parse(localStorage.getItem(key)||'{}');
document.querySelectorAll('.notes textarea').forEach(t=>{t.value=saved[t.name]||'';
 t.oninput=()=>{saved[t.name]=t.value;saved.updated=new Date().toISOString();localStorage.setItem(key,JSON.stringify(saved))}});
document.getElementById('save').onclick=()=>{const lines=['# '+document.title,'',
 'Saved '+new Date().toISOString(),'','## Initial work','',saved.initial||'','','## Revision','',saved.revision||''];
 const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([lines.join('\\n')],{type:'text/markdown'}));
 a.download=document.body.dataset.lesson+'-notes.md';a.click()};
"""


def render(md, text):
    md.reset()
    body = md.convert(text)
    # Lesson links use ../assets/pcaps/; a few raw-HTML download buttons use
    # the website's assets/pcaps/. Both point at the pcaps folder here.
    return body.replace('href="../assets/pcaps/', 'href="../pcaps/').replace('href="assets/pcaps/', 'href="../pcaps/')


def page(course, unit, stem, slides, specs, md):
    nav, sections = [], []
    for i, (label, body) in enumerate(slides, 1):
        stage = stage_of(label)
        callout = ""
        for spec in specs.get(stem, []):
            if stage and stage in spec:
                callout = (f'<div class="box">On your lab box: <code>sudo nadf-lab stage {spec["lesson"]} {stage}</code></div>')
                break
        nav.append(f'<li><button>{html.escape(label)}</button></li>')
        sections.append(f'<section class="slide" id="s{i}">{callout}{render(md, body)}</section>')
    setup = ('<section class="slide"><h1>Set up your lab box</h1>' + box_panel(stem, specs) +
             '<p class="muted">Captures this lesson links are in the <code>pcaps</code> folder next to these pages.</p></section>')
    nav.insert(0, "<li><button>Set up your lab box</button></li>")
    sections.insert(0, setup)
    notes = ('<div class="notes"><h3>Your work</h3><p class="muted">Kept in this browser only. Write your first attempt '
             'before asking for feedback, then your revision separately.</p>'
             '<textarea name="initial" placeholder="Initial work"></textarea>'
             '<textarea name="revision" placeholder="Revision after feedback"></textarea>'
             '<p><button id="save">Download my notes</button></p></div>')
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(unit)}</title><style>{CSS}</style></head>
<body data-lesson="{html.escape(stem)}"><header><div class="course"><a href="../index.html">{html.escape(course)}</a></div>
<h1>{html.escape(unit)}</h1></header><div class="wrap"><nav><ol>{''.join(nav)}</ol></nav>
<main>{''.join(sections)}<div class="controls"><button id="prev">Previous</button><button id="next">Next</button>
<button id="all">Show all slides</button></div>{notes}</main></div><script>{SCRIPT}</script></body></html>
"""


def build(out, root=ROOT):
    import markdown
    out = Path(out)
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        raise ValueError("Choose a new or empty output directory")
    specs = lesson_specs(root)
    md = markdown.Markdown(extensions=["fenced_code", "tables", "sane_lists"])
    (out / "lessons").mkdir(parents=True)
    (out / "pcaps").mkdir()
    index, written = [], []
    for course, units, captures in courses(root, specs):
        for name, digest in captures.items():
            data = (root / "assets" / "pcaps" / name).read_bytes()
            if hashlib.sha256(data).hexdigest() != digest:
                raise ValueError("Capture hash mismatch: " + name)
            (out / "pcaps" / name).write_bytes(data)
        index.append(f"<h2>{html.escape(course)}</h2><ol>")
        block = None
        for blk, unit, stem in units:
            if blk != block:
                index.append(f"</ol><h3>{html.escape(blk)}</h3><ol>")
                block = blk
            text = (root / "lessons" / (stem + ".md")).read_text(encoding="utf-8")
            slides = list(dns.split_slides(dns.rewrite_links(text, captures, dns.HELP)))
            slides.append(("Submit your work", dns.SUBMIT.replace(
                "using the instructor's\napproved course submission method",
                "to your reviewer\n(Download my notes keeps a copy)")))
            doc = page(course, unit, stem, slides, specs, md)
            for word in FORBIDDEN:
                if word in doc:
                    raise ValueError(f"{stem}: instructor-only text in the page ({word})")
            (out / "lessons" / (stem + ".html")).write_text(doc, encoding="utf-8")
            written.append(stem)
            spec_note = " (lab box)" if stem in specs else ""
            index.append(f'<li><a href="lessons/{stem}.html">{html.escape(unit)}</a>{spec_note}</li>')
        index.append("</ol>")
    (out / "index.html").write_text(f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>NADF lessons</title><style>{CSS} main{{max-width:760px;margin:0 auto}}</style></head><body>
<header><h1>NADF lessons</h1><div class="course">Follow-along pages for use without Moodle. Lessons marked (lab box)
set up their own services on the lab box with <code>sudo nadf-lab</code>.</div></header>
<main>{''.join(index).replace('<ol></ol>', '')}</main></body></html>
""", encoding="utf-8")
    return written


def check(out):
    """Every local link resolves; no instructor-only text."""
    out = Path(out)
    bad = []
    for page_path in out.rglob("*.html"):
        doc = page_path.read_text(encoding="utf-8")
        for target in re.findall(r'href="([^"#]+)"', doc):
            if target.startswith(("https://", "http://", "mailto:")):
                continue
            if not (page_path.parent / target).resolve().exists():
                bad.append(f"{page_path.relative_to(out)} -> {target}")
        for word in FORBIDDEN:
            if word in doc:
                bad.append(f"{page_path.relative_to(out)} contains {word}")
    if bad:
        raise ValueError("Offline lessons check failed:\n" + "\n".join(bad))
    return len(list(out.rglob("*.html")))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--out", required=True, type=Path)
    a = p.parse_args()
    try:
        stems = build(a.out)
        print(f"Wrote {len(stems)} lesson pages and index.html; {check(a.out)} pages checked.")
    except (OSError, ValueError, KeyError, ImportError) as exc:
        print("Offline lessons stopped: " + str(exc), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
