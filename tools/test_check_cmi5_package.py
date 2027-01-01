"""Offline tests for check-cmi5-package.py, using small synthetic packages.

Each broken package reproduces one way an LLM-built lesson has failed to show
its Start button or connect its VM. The good package mirrors the layout the
official RapidCMI5 v0.28.0 builder writes.
"""
import importlib.util
import io
import json
from pathlib import Path
import tempfile
import unittest
import zipfile
from contextlib import redirect_stdout

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("chk", HERE / "check-cmi5-package.py")
chk = importlib.util.module_from_spec(spec)
spec.loader.exec_module(chk)

COURSE = "https://example.org/courses/sample-lab"
UUID = "00000000-0000-4000-8000-000000000001"
PLAYER_INDEX = ('<html><head><script src="env-config.js"></script>'
                '<link rel="stylesheet" href="../../../main.abc123.css"></head><body>'
                '<script src="../../../runtime.abc123.js" type="module"></script>'
                '<script src="../../../main.abc123.js" type="module"></script></body></html>')
SCENARIO_SLIDE = ("# Start\n\n:::scenario\n```json\n"
                  + json.dumps({"uuid": UUID, "name": "Sample", "promptClass": False}, indent=2)
                  + "\n```\n:::\n")
CFG = {"locations": [{"name": "default", "url": "*",
                      "config": {"DEVOPS_API_URL": "https://api.example.test"}}]}
CUSTOM_AU = """<script>
const q=new URLSearchParams(location.search);
for (const k of ["endpoint","fetch","actor","registration","activityId"]) q.get(k);
const r=await fetch(q.get("fetch"),{method:"POST"}); const t=(await r.json())["auth-token"];
const headers={"X-Experience-API-Version":"1.0.3"};
// LMS.LaunchData contextTemplate moveon initialized completed terminated
</script>"""


def xml(aus, quote='"'):
    body = "".join(
        f'<au id="{COURSE}/lab_block/{a}" moveOn="Completed"><title><langstring lang="en-US">{t}</langstring>'
        f'</title><url>compiled_course/blocks/{d}/index.html</url></au>' for a, t, d in aus)
    return (f'<?xml version="1.0" encoding="UTF-8"?><courseStructure xmlns={quote}'
            f'https://w3id.org/xapi/profiles/cmi5/v1/CourseStructure.xsd{quote}>'
            f'<course id="{COURSE}"><title><langstring lang="en-US">Sample</langstring></title></course>'
            f'<block id="{COURSE}/lab_block"><title><langstring lang="en-US">Lab block</langstring></title>'
            f'{body}</block></courseStructure>')


def good_files():
    au = {"auName": "Live lab", "dirPath": "live-lab", "moveOnCriteria": "completed",
          "rangeosScenarioUUID": UUID, "rangeosScenarioName": "Sample", "promptClassId": False,
          "slides": [{"slideTitle": "Start", "filepath": "live-lab/01.md", "content": SCENARIO_SLIDE}]}
    rc5 = {"courseId": COURSE, "courseTitle": "Sample",
           "blocks": [{"blockName": "Lab block", "aus": [au]}]}
    return {
        "cmi5.xml": xml([("live_lab", "Live lab", "live-lab"), ("report", "Report", "report")]),
        "main.abc123.js": "", "runtime.abc123.js": "", "main.abc123.css": "",
        "compiled_course/blocks/RC5.yaml": json.dumps(rc5),
        "compiled_course/blocks/live-lab/index.html": PLAYER_INDEX,
        "compiled_course/blocks/live-lab/config.json": json.dumps(au),
        "compiled_course/blocks/live-lab/cfg.json": json.dumps(CFG),
        "compiled_course/blocks/live-lab/01.md": SCENARIO_SLIDE,
        "compiled_course/blocks/report/index.html": CUSTOM_AU,
    }


class CheckTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()

    def tearDown(self):
        self.tmp.cleanup()

    def run_check(self, files, prefix=""):
        path = Path(self.tmp.name) / "pkg.zip"
        with zipfile.ZipFile(path, "w") as z:
            for name, data in files.items():
                z.writestr(prefix + name, data)
        report, _ = chk.check(path)
        return report

    def ids(self, report, level="FAIL"):
        return {i["id"] for i in report.items if i["level"] == level}

    def test_good_package_passes(self):
        report = self.run_check(good_files())
        self.assertFalse(report.failed, report.items)
        self.assertIn("R8", self.ids(report, "INFO"))

    def test_cmi5_xml_inside_a_folder(self):
        report = self.run_check(good_files(), prefix="course/")
        self.assertIn("P1", self.ids(report))

    def test_prefixed_elements(self):
        files = good_files()
        files["cmi5.xml"] = files["cmi5.xml"].replace("<au ", "<c:au ").replace("</au>", "</c:au>").replace(
            "<courseStructure ", '<courseStructure xmlns:c="https://w3id.org/xapi/profiles/cmi5/v1/CourseStructure.xsd" ')
        self.assertIn("P2", self.ids(self.run_check(files)))

    def test_au_inside_course_element(self):
        files = good_files()
        x = files["cmi5.xml"]
        block = x[x.index("<block"):x.index("</courseStructure>")]
        x = x.replace(block, "").replace("</course>", block.replace("<block", "<blocks").replace("</block>", "</blocks>") + "</course>")
        files["cmi5.xml"] = x
        report = self.run_check(files)
        self.assertTrue(any(i["id"] == "P3" and "inside <course>" in i["message"] for i in report.items), report.items)

    def test_missing_launch_file(self):
        files = good_files()
        del files["compiled_course/blocks/report/index.html"]
        self.assertIn("P3", self.ids(self.run_check(files)))

    def test_scenario_only_in_slide(self):
        files = good_files()
        au = json.loads(files["compiled_course/blocks/live-lab/config.json"])
        del au["rangeosScenarioUUID"], au["rangeosScenarioName"]
        files["compiled_course/blocks/live-lab/config.json"] = json.dumps(au)
        self.assertIn("R7", self.ids(self.run_check(files)))

    def test_invented_scenario_uuid(self):
        files = good_files()
        bad = SCENARIO_SLIDE.replace(UUID, "palo-alto-lab-1")
        au = json.loads(files["compiled_course/blocks/live-lab/config.json"])
        au["slides"][0]["content"] = bad
        au["rangeosScenarioUUID"] = "palo-alto-lab-1"
        files["compiled_course/blocks/live-lab/config.json"] = json.dumps(au)
        files["compiled_course/blocks/live-lab/01.md"] = bad
        self.assertIn("R7", self.ids(self.run_check(files)))

    def test_directive_without_name(self):
        files = good_files()
        bad = SCENARIO_SLIDE.replace('  "name": "Sample",\n', '')
        self.assertNotEqual(bad, SCENARIO_SLIDE)
        au = json.loads(files["compiled_course/blocks/live-lab/config.json"])
        au["slides"][0]["content"] = bad
        files["compiled_course/blocks/live-lab/config.json"] = json.dumps(au)
        files["compiled_course/blocks/live-lab/01.md"] = bad
        report = self.run_check(files)
        self.assertTrue(any(i["id"] == "R7" and "lacks name" in i["message"] for i in report.items), report.items)

    def test_missing_player_files(self):
        files = good_files()
        del files["compiled_course/blocks/live-lab/cfg.json"], files["main.abc123.js"]
        failed = self.ids(self.run_check(files))
        self.assertTrue({"R2", "R4"} <= failed, failed)

    def test_uppercase_player_criteria(self):
        files = good_files()
        au = json.loads(files["compiled_course/blocks/live-lab/config.json"])
        au["moveOnCriteria"] = "Completed"
        files["compiled_course/blocks/live-lab/config.json"] = json.dumps(au)
        self.assertIn("R3", self.ids(self.run_check(files)))

    def test_custom_au_without_fetch(self):
        files = good_files()
        files["compiled_course/blocks/report/index.html"] = "<button>Complete</button>"
        failed = self.ids(self.run_check(files))
        self.assertTrue({"C1", "C2", "C3", "C4"} <= failed, failed)

    def test_renamed_au_id_warns(self):
        files = good_files()
        files["cmi5.xml"] = files["cmi5.xml"].replace("/live_lab\"", "/lab1\"")
        self.assertIn("R6", self.ids(self.run_check(files), "WARN"))

    def test_edited_md_not_rebuilt(self):
        files = good_files()
        files["compiled_course/blocks/live-lab/01.md"] = SCENARIO_SLIDE + "\nNew step.\n"
        self.assertIn("R10", self.ids(self.run_check(files), "WARN"))

    def test_cli_exit_codes(self):
        path = Path(self.tmp.name) / "pkg.zip"
        with zipfile.ZipFile(path, "w") as z:
            z.writestr("readme.txt", "no manifest")
        with redirect_stdout(io.StringIO()):
            self.assertEqual(chk.main([str(path)]), 1)
        (Path(self.tmp.name) / "not.zip").write_text("x")
        with redirect_stdout(io.StringIO()):
            self.assertEqual(chk.main([str(Path(self.tmp.name) / "not.zip")]), 2)


if __name__ == "__main__":
    unittest.main()
