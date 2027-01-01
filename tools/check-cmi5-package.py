#!/usr/bin/env python3
"""Check a cmi5 ZIP before uploading it to Moodle (mod_cmi5) with RangeOS.

Reads the ZIP in place (nothing is extracted or run) and reports the problems
that most often leave a lesson without a Start button, stuck on a slide, or
with no VM: a misplaced or unparsable cmi5.xml, AU launch paths that do not
exist, RapidCMI5 player AUs missing config.json / cfg.json / RC5.yaml, a
scenario directive the player never sees, AU IDs that will not match a
RangeOS AU mapping, and hand-written AUs that skip part of the cmi5 launch.

Each finding has an ID (see docs/rangeos-moodle-lesson-build-guide.md), a
level (FAIL, WARN, INFO) and a basis:
  documented - follows from By Light's published source (mod_cmi5,
               local_rangeos, RapidCMI5 v0.28.0) or the cmi5 specification
  heuristic  - a text search that can miss or over-report

Passing this check does not prove the lesson works: the AU mapping, the
Moodle environment, learner permissions and the VM itself are checked on the
range (see the RANGE-SIDE list it prints).

Usage:
  python3 tools/check-cmi5-package.py package.zip [--json] [--show-ids]

Exit status: 0 no FAIL, 1 at least one FAIL, 2 unreadable input.
"""
from __future__ import annotations

import argparse
import json
import posixpath
import re
import sys
import xml.etree.ElementTree as ET
import zipfile

MOVE_ON = {"Passed", "Completed", "CompletedAndPassed", "CompletedOrPassed", "NotApplicable"}
LAUNCH_METHODS = {"AnyWindow", "OwnWindow"}
PLAYER_CRITERIA = {"completed", "passed", "completed-and-passed", "not-applicable"}
CRITERIA_TO_MOVEON = {"completed": "Completed", "passed": "Passed",
                      "completed-and-passed": "CompletedAndPassed",
                      "not-applicable": "NotApplicable"}
UUID_RE = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$", re.I)
DIRECTIVE_RE = re.compile(r":::scenario[^\n]*\n```json\s*(\{.*?\})\s*```\s*\n?:::", re.S)
SECRET_RE = re.compile(
    r"(?i)(password|passwd|secret|api[_-]?key|access[_-]?token|client[_-]?secret)\s*[\"']?\s*[:=]\s*[\"'][^\"'\s]{6,}")
LAUNCH_PARAMS = ("endpoint", "fetch", "actor", "registration", "activityId")


def sanitize_block(name: str) -> str:
    """RapidCMI5 generateCmi5Xml sanitizeName: lower case, non [a-z0-9] -> '_'."""
    return re.sub(r"[^a-z0-9]", "_", name.lower())


def builder_au_id(course_id: str, block_name: str, au_name: str) -> str:
    return f"{course_id}/{sanitize_block(block_name)}/{sanitize_block(au_name)}"


def local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def langstring(el) -> str:
    if el is None:
        return ""
    for child in el:
        if local(child.tag) == "langstring":
            return (child.text or "").strip()
    return (el.text or "").strip()


class Report:
    def __init__(self):
        self.items = []

    def add(self, level, code, where, message, basis="documented"):
        self.items.append({"level": level, "id": code, "where": where,
                           "message": message, "basis": basis})

    def fail(self, *a, **k):
        self.add("FAIL", *a, **k)

    def warn(self, *a, **k):
        self.add("WARN", *a, **k)

    def info(self, *a, **k):
        self.add("INFO", *a, **k)

    @property
    def failed(self):
        return any(i["level"] == "FAIL" for i in self.items)


class Package:
    def __init__(self, zf: zipfile.ZipFile):
        self.zf = zf
        self.names = {}
        for info in zf.infolist():
            if info.is_dir():
                continue
            self.names[info.filename] = info

    def has(self, path):
        return path in self.names

    def text(self, path):
        return self.zf.read(self.names[path]).decode("utf-8", errors="replace")


def resolve(base_dir, ref):
    ref = ref.split("?", 1)[0].split("#", 1)[0]
    return posixpath.normpath(posixpath.join(base_dir, ref)) if base_dir else posixpath.normpath(ref)


def parse_json(pkg, path, report, code, where):
    try:
        return json.loads(pkg.text(path))
    except ValueError as exc:
        report.fail(code, where, f"{path} is not valid JSON ({exc}).")
        return None


def parse_rc5(pkg, path, report):
    raw = pkg.text(path)
    try:
        return json.loads(raw)
    except ValueError:
        pass
    try:
        import yaml  # optional; the builder writes JSON-style YAML
        return yaml.safe_load(raw)
    except ImportError:
        report.warn("R5", path, "RC5.yaml is not JSON-style and PyYAML is not installed, so its "
                    "block and AU names were not compared.", basis="heuristic")
    except Exception as exc:  # yaml.YAMLError
        report.fail("R5", path, f"RC5.yaml does not parse ({exc}); the player stops with "
                    "'Error loading RC5.yaml'.")
    return None


def check_manifest(pkg, report):
    if not pkg.has("cmi5.xml"):
        nested = [n for n in pkg.names if n.lower().endswith("/cmi5.xml")]
        hint = f" It was found at {nested[0]}: zip the folder's contents, not the folder." if nested else ""
        report.fail("P1", "cmi5.xml", "cmi5.xml is not at the root of the ZIP. Moodle's cmi5 activity "
                    "looks only there and shows no AUs, so no Start button." + hint)
        return None
    raw = pkg.text("cmi5.xml")
    if re.search(r"<\w+:(courseStructure|course|block|au)\b", raw):
        report.fail("P2", "cmi5.xml", "Elements use a namespace prefix (for example <cmi5:au>). mod_cmi5 "
                    "reads unprefixed <course>, <block> and <au> only.")
    try:
        root = ET.fromstring(raw.encode("utf-8"))
    except ET.ParseError as exc:
        report.fail("P2", "cmi5.xml", f"cmi5.xml is not well-formed XML ({exc}).")
        return None
    if local(root.tag) != "courseStructure":
        report.fail("P2", "cmi5.xml", f"Root element is <{local(root.tag)}>, not <courseStructure>.")
        return None
    course = next((c for c in root if local(c.tag) == "course"), None)
    if course is None or not course.get("id"):
        report.fail("P2", "cmi5.xml", "No <course id=...> element directly under <courseStructure>.")
        return None
    course_id = course.get("id")
    if re.search(r"/v\d+$", course_id):
        report.warn("P5", "cmi5.xml", f"Course ID ends in a version ({course_id.rsplit('/', 1)[-1]}). "
                    "AU IDs are built from the course ID, so each new version needs new RangeOS AU "
                    "mappings and starts learners over in Moodle. Keep the ID stable and version the "
                    "package file name instead.")
    aus, blocks, seen = [], [], set()

    def walk(el, block_title):
        for child in el:
            name = local(child.tag)
            if name == "block":
                bid = child.get("id") or ""
                if not bid:
                    report.fail("P3", "cmi5.xml", "A <block> has no id.")
                blocks.append(bid)
                walk(child, langstring(next((c for c in child if local(c.tag) == "title"), None)))
            elif name == "au":
                aus.append(read_au(child, block_title))

    def read_au(el, block_title):
        au = {"id": el.get("id") or "", "block": block_title,
              "title": langstring(next((c for c in el if local(c.tag) == "title"), None)),
              "url": (next((c.text for c in el if local(c.tag) == "url"), "") or "").strip(),
              "moveOn": el.get("moveOn"), "launchMethod": el.get("launchMethod"),
              "masteryScore": el.get("masteryScore"),
              "launchParameters": next((c.text for c in el if local(c.tag) == "launchParameters"), None)}
        where = f"AU '{au['title'] or au['id']}'"
        if not au["id"]:
            report.fail("P3", where, "AU has no id.")
        elif au["id"] in seen:
            report.fail("P4", where, f"AU id {au['id']} is used twice.")
        elif not re.match(r"^[a-z][a-z0-9+.-]*:", au["id"]):
            report.fail("P3", where, "AU id must be an absolute IRI (for example https://...).")
        seen.add(au["id"])
        if not au["title"]:
            report.warn("P3", where, "AU has no <title>; Moodle shows an empty row.")
        if not au["url"]:
            report.fail("P3", where, "AU has no <url>, so Moodle has nothing to launch.")
        elif not re.match(r"(?i)^https?://", au["url"]):
            target = resolve("", au["url"])
            if not pkg.has(target):
                report.fail("P3", where, f"Launch file {target} is not in the ZIP.")
        if au["moveOn"] is None:
            report.warn("P3", where, "No moveOn attribute; mod_cmi5 then uses NotApplicable, which "
                        "never waits for the learner.")
        elif au["moveOn"] not in MOVE_ON:
            report.fail("P3", where, f"moveOn '{au['moveOn']}' is not a cmi5 value.")
        if au["launchMethod"] and au["launchMethod"] not in LAUNCH_METHODS:
            report.fail("P3", where, f"launchMethod '{au['launchMethod']}' is not AnyWindow or OwnWindow.")
        if au["masteryScore"] is not None:
            try:
                score = float(au["masteryScore"])
                if not 0 <= score <= 1:
                    raise ValueError
            except ValueError:
                report.fail("P3", where, "masteryScore must be a decimal from 0 to 1.")
        if au["launchParameters"]:
            try:
                json.loads(au["launchParameters"])
            except ValueError:
                report.warn("P3", where, "launchParameters is not JSON. The RapidCMI5 player only reads "
                            "JSON launch parameters and ignores the rest.")
        return au

    walk(root, "")
    hidden = [el for el in root.iter() if local(el.tag) == "au"]
    if len(hidden) > len(aus):
        report.fail("P3", "cmi5.xml", f"{len(hidden) - len(aus)} <au> element(s) sit inside <course> or "
                    "another wrapper. Moodle reads AUs only directly under <courseStructure> or inside "
                    "<block>, so it says 'No assignable units found' and shows no Start button.")
    if not aus:
        report.fail("P3", "cmi5.xml", "No <au> elements Moodle can read, so no Start button.")
    return {"course_id": course_id, "course_title": langstring(next((c for c in course if local(c.tag) == "title"), None)),
            "aus": aus, "blocks": blocks}


def check_player_au(pkg, report, manifest, au, au_dir, index_html):
    where = f"AU '{au['title']}'"
    refs = re.findall(r"""<(?:script|link)[^>]+(?:src|href)=["']([^"']+)["']""", index_html)
    for ref in refs:
        if re.match(r"(?i)^(https?:)?//", ref):
            report.warn("S2", where, f"index.html loads {ref} from another site; a closed range "
                        "network may not reach it.", basis="heuristic")
            continue
        if ref == "env-config.js":
            continue  # the official player references it and runs without it
        target = resolve(au_dir, ref)
        if not pkg.has(target):
            report.fail("R2", where, f"index.html loads {target}, which is not in the ZIP; the player "
                        "page stays blank.")
    cfg_path = posixpath.join(au_dir, "config.json")
    if not pkg.has(cfg_path):
        report.fail("R3", where, f"{cfg_path} is missing; the player stops with 'Error loading config.json'.")
        return
    cfg = parse_json(pkg, cfg_path, report, "R3", where)
    if not isinstance(cfg, dict):
        return
    for field in ("auName", "dirPath"):
        if not isinstance(cfg.get(field), str):
            report.fail("R3", where, f"config.json needs a string '{field}'.")
    slides = cfg.get("slides")
    if not isinstance(slides, list) or not slides:
        report.fail("R3", where, "config.json needs a non-empty 'slides' list.")
        slides = []
    for i, s in enumerate(slides, 1):
        if not isinstance(s, dict) or not isinstance(s.get("slideTitle"), str) or not isinstance(s.get("filepath"), str):
            report.fail("R3", where, f"Slide {i} in config.json needs slideTitle and filepath strings.")
    if isinstance(cfg.get("dirPath"), str) and posixpath.basename(au_dir) != cfg["dirPath"].strip("/").split("/")[-1]:
        report.warn("R3", where, f"config.json dirPath '{cfg['dirPath']}' does not match the AU folder "
                    f"'{posixpath.basename(au_dir)}'.")
    crit = cfg.get("moveOnCriteria")
    if crit is not None and crit not in PLAYER_CRITERIA:
        report.fail("R3", where, f"moveOnCriteria '{crit}' is not one of {sorted(PLAYER_CRITERIA)} "
                    "(lower case); the player rejects config.json.")
    if crit in CRITERIA_TO_MOVEON and au["moveOn"] and CRITERIA_TO_MOVEON[crit] != au["moveOn"]:
        report.warn("R9", where, f"cmi5.xml moveOn is {au['moveOn']} but config.json moveOnCriteria is "
                    f"{crit}. Moodle goes by cmi5.xml.")
    if au["moveOn"] in ("Passed", "CompletedAndPassed"):
        text = json.dumps(slides)
        if ":::quiz" not in text and ":::scenario" not in text and ":::ctf" not in text:
            report.warn("R9", where, f"moveOn {au['moveOn']} needs a passed statement, but no quiz, CTF "
                        "or scenario slide was found to send one. Learners can never finish.",
                        basis="heuristic")
    # Player runtime config.
    rt_path = posixpath.join(au_dir, "cfg.json")
    if not pkg.has(rt_path):
        report.fail("R4", where, f"{rt_path} is missing; the player cannot find the RangeOS API for "
                    "the scenario.")
    else:
        rt = parse_json(pkg, rt_path, report, "R4", where)
        if isinstance(rt, dict):
            locs = rt.get("locations")
            if not isinstance(locs, list) or not locs:
                report.fail("R4", where, "cfg.json has no 'locations' list.")
            elif not any(isinstance(l, dict) and l.get("name") == "default" for l in locs):
                report.fail("R4", where, "cfg.json has no location named 'default'; the player falls "
                            "back to it when the Moodle address matches no other entry.")
            else:
                for loc in locs:
                    if isinstance(loc, dict) and isinstance(loc.get("config"), dict) \
                            and "DEVOPS_API_URL" not in loc["config"]:
                        report.warn("R4", where, f"cfg.json location '{loc.get('name')}' has no DEVOPS_API_URL.")
    rc5_path = posixpath.join(posixpath.dirname(au_dir), "RC5.yaml")
    rc5 = None
    if not pkg.has(rc5_path):
        report.fail("R5", where, f"{rc5_path} is missing (the player reads ../RC5.yaml).")
    else:
        rc5 = parse_rc5(pkg, rc5_path, report)
    # AU ID consistency with the builder, which is what RangeOS AU mappings are keyed on.
    block_name = au["block"]
    if isinstance(rc5, dict):
        for b in rc5.get("blocks") or []:
            for a in b.get("aus") or []:
                if a.get("dirPath") == cfg.get("dirPath"):
                    block_name = b.get("blockName", block_name)
        if rc5.get("courseId") and rc5["courseId"] != manifest["course_id"]:
            report.fail("R6", where, "RC5.yaml courseId differs from the cmi5.xml course id.")
    if isinstance(cfg.get("auName"), str) and block_name:
        expected = builder_au_id(manifest["course_id"], block_name, cfg["auName"])
        if expected != au["id"]:
            report.warn("R6", where, "The AU id in cmi5.xml is not the one the RapidCMI5 builder would "
                        f"make ({expected}). Mappings made by the editor or builder will not match it.")
    # Scenario wiring.
    directives = []
    for s in slides:
        content = s.get("content") if isinstance(s, dict) else None
        if isinstance(content, str) and ":::scenario" in content:
            found = DIRECTIVE_RE.findall(content)
            if not found:
                report.fail("R7", where, f"Slide '{s.get('slideTitle')}' has :::scenario but not in the "
                            "form :::scenario / ```json {...} ``` / :::.")
            directives.extend(found)
    teams = any(isinstance(s, dict) and ":::consoles" in (s.get("content") or "") for s in slides)
    top_uuid, top_name = cfg.get("rangeosScenarioUUID"), cfg.get("rangeosScenarioName")
    if directives:
        if len(directives) > 1:
            report.fail("R7", where, f"{len(directives)} scenario directives in one AU; use one.")
        try:
            data = json.loads(directives[0])
        except ValueError:
            data = None
            report.fail("R7", where, "The scenario directive's JSON does not parse.")
        if isinstance(data, dict):
            missing = [k for k in ("uuid", "name") if not isinstance(data.get(k), str) or not data[k]]
            if missing:
                report.fail("R7", where, "The scenario directive lacks " + " and ".join(missing)
                            + ". The builder drops a directive without both, so the AU gets no scenario.")
            crit_d = data.get("moveOnCriteria")
            if crit_d is not None and crit_d not in PLAYER_CRITERIA:
                report.fail("R7", where, f"The scenario directive's moveOnCriteria '{crit_d}' is not lower case "
                            "completed, passed, completed-and-passed or not-applicable.")
            if data.get("uuid") and not UUID_RE.match(str(data["uuid"])):
                report.fail("R7", where, "The scenario uuid is not a UUID; do not invent one, pick it "
                            "in the editor's scenario selector.")
            if not top_uuid and not top_name:
                report.fail("R7", where, "A slide has a scenario, but config.json has no top-level "
                            "rangeosScenarioUUID or rangeosScenarioName. The player decides from those "
                            "fields, so it never requests a VM and no console button appears.")
            elif data.get("uuid") and top_uuid and data["uuid"] != top_uuid:
                report.fail("R7", where, "config.json rangeosScenarioUUID differs from the slide's "
                            "scenario uuid.")
            if data.get("promptClass") != cfg.get("promptClassId", False) and "promptClass" in data:
                report.warn("R7", where, "promptClass in the slide and promptClassId in config.json differ.")
        if teams:
            report.fail("R7", where, "This AU mixes an individual :::scenario with team :::consoles; use one mode.")
    elif top_uuid or top_name:
        report.warn("R7", where, "config.json names a scenario but no slide shows it; learners get no "
                    "scenario panel to follow.")
    if top_uuid or top_name or directives:
        report.info("R8", where, "Needs a RangeOS AU mapping for exactly this AU id before it can start a VM: "
                    + au["id"])
    # Slide files versus config.json.
    for s in slides:
        if not isinstance(s, dict) or not isinstance(s.get("filepath"), str):
            continue
        md = posixpath.join(posixpath.dirname(au_dir), s["filepath"])
        if pkg.has(md) and isinstance(s.get("content"), str):
            if pkg.text(md).strip() != s["content"].strip():
                report.warn("R10", where, f"{md} differs from the slide text in config.json. The player "
                            "shows config.json; edit the source and rebuild instead.")


def check_custom_au(pkg, report, au, html):
    where = f"AU '{au['title']}'"
    report.info("C0", where, "Hand-written AU (not the RapidCMI5 player). Its cmi5 code was checked "
                "by text search only.", basis="heuristic")
    missing = [p for p in LAUNCH_PARAMS if p not in html]
    if missing:
        report.fail("C1", where, "Does not read launch parameter(s): " + ", ".join(missing), basis="heuristic")
    if not re.search(r"fetch\s*\([^)]*fetch[^)]*\)", html) or "POST" not in html:
        report.fail("C2", where, "No POST to the 'fetch' URL found; the AU cannot get its auth token.",
                    basis="heuristic")
    if "auth-token" not in html:
        report.fail("C2", where, "Does not read 'auth-token' from the fetch response.", basis="heuristic")
    if "LMS.LaunchData" not in html:
        report.fail("C3", where, "Does not read the LMS.LaunchData state document (contextTemplate, "
                    "launchMode, moveOn).", basis="heuristic")
    if "X-Experience-API-Version" not in html:
        report.fail("C3", where, "No X-Experience-API-Version header; the LRS refuses the requests.",
                    basis="heuristic")
    for verb in ("initialized", "terminated"):
        if verb not in html:
            report.fail("C4", where, f"Never sends '{verb}'.", basis="heuristic")
    if au["moveOn"] in ("Completed", "CompletedAndPassed", "CompletedOrPassed") and "completed" not in html:
        report.fail("C4", where, "moveOn needs 'completed' but the AU never sends it.", basis="heuristic")
    if au["moveOn"] in ("Passed", "CompletedAndPassed") and "passed" not in html:
        report.fail("C4", where, "moveOn needs 'passed' but the AU never sends it.", basis="heuristic")
    if "contextTemplate" not in html:
        report.fail("C4", where, "Statements do not use contextTemplate from LMS.LaunchData (session ID).",
                    basis="heuristic")
    if "moveon" not in html.lower():
        report.warn("C4", where, "No moveon category found for completed/passed statements.", basis="heuristic")


def check(path, show_ids=False):
    report = Report()
    try:
        zf = zipfile.ZipFile(path)
    except (zipfile.BadZipFile, OSError) as exc:
        report.fail("P0", str(path), f"Not a readable ZIP ({exc}).")
        return report, None
    with zf:
        pkg = Package(zf)
        bad = [n for n in pkg.names if n.startswith("/") or ".." in n.split("/") or "\\" in n]
        if bad:
            report.fail("P0", "ZIP", f"{len(bad)} entries have absolute, backslash or '..' paths.")
        inner = [n for n in pkg.names if n.lower().endswith(".zip")]
        if inner and not pkg.has("cmi5.xml"):
            report.fail("P1", "ZIP", f"This looks like an outer download wrapper holding {inner[0]}; "
                        "upload the inner cmi5 ZIP.")
        manifest = check_manifest(pkg, report)
        if manifest:
            if pkg.has("player-manifest.json"):
                try:
                    pm = json.loads(pkg.text("player-manifest.json"))
                    report.info("R12", "player-manifest.json", f"RapidCMI5 player {pm.get('playerVersion')}.")
                except ValueError:
                    pass
            if pkg.has("UCC_Schema.json"):
                try:
                    ucc = json.loads(pkg.text("UCC_Schema.json"))
                    ids = {a.get("id") for a in ucc.get("aus", [])}
                    if ids != {a["id"] for a in manifest["aus"]}:
                        report.warn("R11", "UCC_Schema.json", "Its AU IDs do not match cmi5.xml. It was "
                                    "copied from another build, so the package was probably assembled "
                                    "by hand; rebuild with the official builder.")
                except ValueError:
                    report.warn("R11", "UCC_Schema.json", "Not valid JSON.")
            for au in manifest["aus"]:
                url = au["url"]
                if not url or re.match(r"(?i)^https?://", url):
                    continue
                target = resolve("", url)
                if not pkg.has(target):
                    continue
                html = pkg.text(target)
                au_dir = posixpath.dirname(target)
                if re.search(r"main\.[0-9a-f]+\.js", html):
                    check_player_au(pkg, report, manifest, au, au_dir, html)
                else:
                    check_custom_au(pkg, report, au, html)
        for name in pkg.names:
            if name.endswith((".json", ".md", ".html", ".yaml", ".yml", ".txt")) and not name.startswith("3rdparty") \
                    and pkg.names[name].file_size < 2_000_000:
                if SECRET_RE.search(pkg.text(name)):
                    report.warn("S1", name, "Looks like it holds a password, key or token; keep secrets "
                                "out of packages.", basis="heuristic")
    if manifest and show_ids:
        for au in manifest["aus"]:
            report.info("ID", f"AU '{au['title']}'", au["id"])
    return report, manifest


RANGE_SIDE = [
    "M1 The cmi5 activity has the RangeOS environment selected (it sets the launch profile that gives "
    "the player its RangeOS API and Keycloak addresses; cfg.json is only the fallback).",
    "M2 A RangeOS AU mapping exists for each scenario AU's exact id, in that environment, pointing at a "
    "published scenario the learner's group can use.",
    "M3 Test as a learner account with the Student role. mod/cmi5:launch is given to students only, so "
    "a teacher or manager account sees no Start button.",
    "M4 Use a fresh registration (new learner or reset attempt) after every package change.",
    "M5 If class mode is on, a class with ready seats exists for the class id the learner types.",
    "M6 Scenario reaches Ready, the console button appears, the console opens, the task works, and "
    "the learner can return, finish and see the status in Moodle.",
]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("package")
    ap.add_argument("--json", action="store_true", help="print the findings as JSON")
    ap.add_argument("--show-ids", action="store_true", help="list each AU id (needed for AU mappings)")
    args = ap.parse_args(argv)
    report, manifest = check(args.package, args.show_ids)
    if args.json:
        print(json.dumps({"pass": not report.failed, "findings": report.items,
                          "range_side": RANGE_SIDE}, indent=2))
    else:
        order = {"FAIL": 0, "WARN": 1, "INFO": 2}
        for item in sorted(report.items, key=lambda i: order[i["level"]]):
            basis = "" if item["basis"] == "documented" else f" ({item['basis']})"
            print(f"{item['level']:4} {item['id']:4} {item['where']}: {item['message']}{basis}")
        counts = {k: sum(1 for i in report.items if i["level"] == k) for k in order}
        print(f"\nResult: {'FAIL' if report.failed else 'PASS'} "
              f"({counts['FAIL']} fail, {counts['WARN']} warn, {counts['INFO']} info)")
        print("\nRANGE-SIDE checks this tool cannot make:")
        for line in RANGE_SIDE:
            print("  " + line)
    if report.items and report.items[0]["id"] == "P0" and manifest is None and report.failed \
            and "Not a readable ZIP" in report.items[0]["message"]:
        return 2
    return 1 if report.failed else 0


if __name__ == "__main__":
    sys.exit(main())
