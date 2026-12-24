#!/usr/bin/env python3
"""Build the generic nine-AU DNS course source; no RangeOS/VM/API access.

Generate MkDocs input for the By Light RapidCMI5 v0.28.0 builder. The
lesson Markdown stays canonical. No reviewer solutions, fixture source, quiz,
client details or deployment IDs go into the learner package.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import sys
import xml.etree.ElementTree as ET
import zipfile

ROOT = Path(__file__).resolve().parents[1]
COURSE_ID = "https://example.org/courses/nadf-dns-native"
TITLE = "NADF DNS - From lookup to investigation"
DESCRIPTION = "Real DNS packet and indexed evidence investigations."
UNITS = (
    ("D1 Foundations", "D1.1 A name resolved", "dns-resolution-vs-connection"),
    ("D1 Foundations", "D1.2 Match the exchange", "dns-pair-exchange"),
    ("D1 Foundations", "D1.3 Names aliases and addresses", "dns-alias-addresses"),
    ("D2 Behavior and diagnosis", "D2.1 When DNS answers change", "dns-answer-variation"),
    ("D2 Behavior and diagnosis", "D2.2 First Hunt", "dns-first-hunt"),
    ("D2 Behavior and diagnosis", "D2.3 What actually failed", "dns-failure-lab"),
    ("D3 Applied investigation", "D3.1 Where did the request fail", "dns-http-troubleshooting"),
    ("D3 Applied investigation", "D3.2 Same count different behavior", "dns-timing-patterns"),
    ("D3 Applied investigation", "D3.3 DNS investigation", "dns-independent-investigation"),
)
CAPTURES = {
    "03-dns.pcap": "40fb8f26ecba79a85d6f2e5091a6fc36f392f64330ccebf599aa428a4c0b5000",
    "07-suspicious.pcap": "a56beb8960bc33e8f2ced3fc45084a3ff311d6d53b705ee40852c282280f4131",
}
HELP = {
    "wireshark-first-look.md": "https://www.wireshark.org/docs/wsug_html_chunked/ChapterWork.html",
    "wireshark-fields-primer.md": "https://www.wireshark.org/docs/wsug_html_chunked/ChWorkBuildDisplayFilterSection.html",
    "security-onion-groupby-primer.md": "https://docs.securityonion.net/en/3/main/hunt/",
    "field-names.md": "https://docs.securityonion.net/en/3/main/zeek-fields/",
}
LINK = re.compile(r"\[([^\]\n]+)\]\(([^)\n]+)\)")
SUBMIT = """# Save and submit your work

Submit the actual work product requested in the lesson using the instructor's
approved course submission method. Preserve the initial attempt before
requesting feedback. Save the revised finding separately when requested.

Completion of this instructional activity is not evidence of demonstrated
analyst performance. The work product and reviewer feedback are separate
from the course player's completion record.
"""


def rewrite_links(text, captures=CAPTURES, help_links=HELP):
    """Keep public references and packaged captures; avoid exporting spoilers."""
    def replace(match):
        label, target = match.groups()
        if target.startswith("https://"):
            return match.group(0)
        path = target.split("#", 1)[0]
        if path.startswith("../assets/pcaps/") and Path(path).name in captures:
            return f"[{label}](../assets/pcaps/{Path(path).name})"
        if path in help_links:
            return f"[{label}]({help_links[path]})"
        # Course-to-course references become titles. Lab setup, reviewer and
        # ATF references remain words, not URLs into an instructor repository.
        return label
    return LINK.sub(replace, text)


def split_slides(text):
    """Split only level-two headings outside fenced code."""
    label, lines, fence = "Assignment", [], None
    for line in text.splitlines():
        marker = re.match(r"^\s*([\x60~]{3,})(.*)$", line)
        if marker:
            run, tail = marker.groups()
            if fence is None and len(set(run)) == 1:
                fence = run
            elif (fence and run[0] == fence[0] and len(run) >= len(fence)
                  and not tail.strip() and len(set(run)) == 1):
                fence = None
        if fence is None and line.startswith("## "):
            if lines:
                yield label, "\n".join(lines).strip() + "\n"
            label = line[3:].strip()
            lines = ["# " + label]
        else:
            lines.append(line)
    if fence is not None:
        raise ValueError("Unclosed Markdown code fence")
    if lines:
        yield label, "\n".join(lines).strip() + "\n"


def build(out, root=ROOT, *, units=UNITS, captures=CAPTURES, course_id=COURSE_ID,
          title=TITLE, description=DESCRIPTION, help_links=HELP):
    out = Path(out)
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        raise ValueError("Choose a new or empty output directory")
    # Check prerequisites before writing anything.
    for name, digest in captures.items():
        data = (root / "assets" / "pcaps" / name).read_bytes()
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError("Capture hash mismatch: " + name)
    prepared = []
    for block, au, stem in units:
        text = (root / "lessons" / (stem + ".md")).read_text(encoding="utf-8")
        slides = list(split_slides(rewrite_links(text, captures, help_links)))
        slides.append(("Submit your work", SUBMIT))
        prepared.append((block, au, stem, slides))
    docs = out / "docs"
    assets = docs / "assets" / "pcaps"
    assets.mkdir(parents=True)
    for name in captures:
        shutil.copyfile(root / "assets" / "pcaps" / name, assets / name)
    nav = ["site_name: " + json.dumps(title), "nav:"]
    previous = None
    for block, au, stem, slides in prepared:
        if block != previous:
            nav.append("  - " + json.dumps(block) + ":")
            previous = block
        nav.append("      - " + json.dumps(au) + ":")
        for index, (label, body) in enumerate(slides, 1):
            path = f"{stem}/{index:02d}.md"
            dest = docs / path
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(body, encoding="utf-8")
            nav.append("          - " + json.dumps(label) + ": " + path)
    (out / "mkdocs.yml").write_text("\n".join(nav) + "\n", encoding="utf-8")
    (out / "course_meta.yaml").write_text(
        f"courseBaseId: {course_id}\n"
        f"courseDescription: {description}\n"
        "completionExam: false\n", encoding="utf-8")
    return sum(len(slides) for _, _, _, slides in prepared)


DNS_NEEDLES = (b"portal.training.test", b"outlook.office365.com",
               b"grimm.utelsystems.local", b"backup.training.test",
               b"orders.training.test", b"comparison.pcapng", b"WS-10")


def validate_zip(package, *, units=UNITS, captures=CAPTURES, course_id=COURSE_ID,
                 needles=DNS_NEEDLES):
    """Check the official builder's output rather than claiming LMS success."""
    with zipfile.ZipFile(package) as z:
        if z.testzip() is not None:
            raise ValueError("Corrupt ZIP")
        names = set(z.namelist())
        root = ET.fromstring(z.read("cmi5.xml"))
        def tags(parent, name):
            return [e for e in parent.iter() if e.tag.rsplit("}", 1)[-1] == name]
        courses = tags(root, "course")
        if len(courses) != 1 or courses[0].get("id") != course_id:
            raise ValueError("Unexpected course ID")
        blocks, aus = tags(root, "block"), tags(root, "au")
        if len(blocks) != len({block for block, _, _ in units}) or len(aus) != len(units):
            raise ValueError("Unexpected blocks or AU count")
        ids = set()
        for au, (_, title, _) in zip(aus, units):
            actual = tags(au, "title")[0][0].text
            if actual != title or not au.get("id") or au.get("id") in ids:
                raise ValueError("Unexpected/duplicate AU: " + str(actual))
            ids.add(au.get("id"))
            url = tags(au, "url")[0].text
            if url not in names:
                raise ValueError("Missing AU launch target: " + str(url))
            if au.get("moveOn") not in ("Completed", "CompletedOrPassed"):
                raise ValueError("Unexpected completion criteria")
        for name, digest in captures.items():
            expected = "compiled_course/blocks/_assets/pcaps/" + name
            if hashlib.sha256(z.read(expected)).hexdigest() != digest:
                raise ValueError("Packaged capture differs: " + name)
        if any("reviewer.md" in n or n.endswith(".py") for n in names if n.startswith("compiled_course/")):
            raise ValueError("Instructor-only material found in package")
        content = b"\n".join(z.read(n) for n in names
                             if n.startswith("compiled_course/blocks/") and
                             n.endswith((".md", ".json", ".yaml")))
        for needle in needles:
            if needle not in content:
                raise ValueError("Missing lesson content: " + needle.decode())
    print(f"Validated {len(aus)} AUs, {len(blocks)} blocks, launch paths and {len(captures)} pinned captures.")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)
    sub.add_parser("build").add_argument("--out", required=True, type=Path)
    sub.add_parser("validate").add_argument("package", type=Path)
    a = p.parse_args()
    try:
        if a.command == "build":
            count = build(a.out)
            print(f"Wrote {len(UNITS)} AUs, {count} slides to {a.out}")
        else:
            validate_zip(a.package)
    except (OSError, ValueError, KeyError, zipfile.BadZipFile, ET.ParseError) as exc:
        print("DNS course build/check stopped: " + str(exc), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
