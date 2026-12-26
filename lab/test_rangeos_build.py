"""Offline checks for lab/rangeos/build.py (no API, no VM)."""
import base64
import hashlib
import importlib.util
import json
from pathlib import Path
import tarfile
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("build", HERE / "rangeos" / "build.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

try:
    import yaml
except ImportError:  # CI has no PyYAML; the text checks below still run.
    yaml = None


class BuildTests(unittest.TestCase):
    def test_outputs_per_lab(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            mod.build(out)
            for lab, info in mod.LABS.items():
                folder = out / lab
                role = info["role"]
                expected = ["ansible-playbook-create.json", "cloud-init.yaml",
                            role + ".tar.gz", "role-variables-schema.json"]
                if "lesson" in info:
                    expected.append("cmi5-course")
                self.assertEqual(sorted(p.name for p in folder.iterdir()), sorted(expected))
                with tarfile.open(folder / (role + ".tar.gz")) as tar:
                    members = tar.getnames()
                    for name, _, digest in mod.payloads(lab):
                        data = tar.extractfile(role + "/files/" + name).read()
                        self.assertEqual(hashlib.sha256(data).hexdigest(), digest)
                self.assertIn(role + "/tasks/main.yml", members)
                self.assertTrue(all(m.startswith(role + "/") for m in members))
                body = json.loads((folder / "ansible-playbook-create.json").read_text())
                self.assertTrue({"name", "parentPlaybooks", "roleDetails"} <= set(body))
                cloud = (folder / "cloud-init.yaml").read_text()
                self.assertTrue(cloud.startswith("#cloud-config\n"))
                blobs = [l.split("content: ", 1)[1] for l in cloud.splitlines()
                         if l.startswith("    content: ") and not l.endswith("|")]
                digests = {hashlib.sha256(base64.b64decode(b)).hexdigest() for b in blobs}
                self.assertEqual(digests, {d for _, _, d in mod.payloads(lab)})
                if yaml:
                    self.assertIn("write_files", yaml.safe_load(cloud))

    def test_cmi5_course_from_lesson(self):
        with tempfile.TemporaryDirectory() as tmp:
            mod.build(Path(tmp), ["dns-failure-lab"])
            course = Path(tmp) / "dns-failure-lab" / "cmi5-course"
            nav = (course / "mkdocs.yml").read_text()
            slides = sorted((course / "docs").iterdir())
            self.assertEqual(len(slides), 5)
            for slide in slides:
                self.assertIn(slide.name, nav)
                body = slide.read_text()
                self.assertNotRegex(body, r"\]\((?!https?://)")  # no repo-relative links
                self.assertNotIn("Expected evidence", body)  # reviewer guide stays out
            self.assertIn("dig @127.0.0.1 -p 1053", (course / "docs" / "02.md").read_text())
            self.assertNotIn("scenarioOverride", (course / "course_meta.yaml").read_text())
            self.assertIn("REPLACE_WITH_AUTHORIZED_TEST_SCENARIO_UUID",
                          (course / "course_meta.local.example.yaml").read_text())

    def test_failure_lab_unit_matches_role_template(self):
        cloud = mod.cloud_init("dns-failure-lab")
        self.assertIn("ExecStart=/usr/bin/python3 -I /opt/nadf/dns-failure-lab/dns-failure-lab.py serve --port 1053", cloud)
        self.assertNotIn("{{", cloud)

    def test_dns_range(self):
        with tempfile.TemporaryDirectory() as tmp:
            names = mod.build_range(Path(tmp))
            self.assertEqual(len([n for n in names if n.endswith(".tar.gz")]), len(mod.RANGE_ROLES))
            for node, roles in mod.RANGE_NODES.items():
                body = json.loads((Path(tmp) / "dns-range" / f"ansible-playbook-{node}.json").read_text())
                self.assertEqual(len(body["roleDetails"]), len(roles))
                fault = body["roleDetails"][-1]["roleVariables"]
                self.assertEqual(fault["nadf_dns_node"], node)
            with tarfile.open(Path(tmp) / "dns-range" / "roles" / "nadf_dns_fault.tar.gz") as tar:
                self.assertIn("nadf_dns_fault/tasks/verify.yml", tar.getnames())

    def test_role_pins_match_builder(self):
        """A fixture edit must update both pins, or CI fails here first."""
        import re as _re
        roles = Path(mod.ROLES)
        failure = (roles / "nadf_dns_failure_lab" / "defaults" / "main.yml").read_text()
        http = (roles / "nadf_dns_http_lab" / "defaults" / "main.yml").read_text()
        for name, _, digest in mod.payloads("dns-failure-lab"):
            self.assertIn(digest, failure, name)
        for name, _, digest in mod.payloads("dns-http-lab"):
            self.assertRegex(http, _re.escape(name) + r": " + digest)

    @unittest.skipIf(yaml is None, "lesson specs need PyYAML")
    def test_every_lesson_spec_builds(self):
        """Each spec names known datasets whose files exist, and packs them."""
        with tempfile.TemporaryDirectory() as tmp:
            for name in mod.lesson_names():
                spec, used = mod.load_lesson(name)
                mod.build_lesson(Path(tmp), name)
                folder = Path(tmp) / ("lesson-" + name)
                with tarfile.open(folder / "nadf_lesson.tar.gz") as tar:
                    members = set(tar.getnames())
                self.assertIn(f"nadf_lesson/files/lab/ansible/lessons/{name}.yml", members)
                for rel in mod.lesson_files(used):
                    self.assertIn("nadf_lesson/files/" + rel, members)
                stages = [s for s in mod.STAGES if s in spec]
                for stage in stages:
                    body = json.loads((folder / f"ansible-playbook-{stage}.json").read_text())
                    self.assertEqual(body["roleDetails"][0]["roleVariables"]["nadf_lesson_stage"], stage)
                    self.assertEqual(body["parentPlaybooks"], ["REPLACE_WITH_ANALYST_WORKSTATION_PLAYBOOK_UUID"])
                so_stages = [s for s in stages if used[spec[s]["dataset"]].get("security_onion_import")]
                self.assertEqual((folder / "nadf_so_import.tar.gz").exists(), bool(so_stages))
                for stage in so_stages:
                    self.assertTrue((folder / f"ansible-playbook-security-onion-{stage}.json").exists())
                lesson_schema = json.loads((folder / "role-variables-schema-lesson.json").read_text())
                self.assertEqual(lesson_schema["properties"]["nadf_lesson_stage"]["enum"], stages)

    @unittest.skipIf(yaml is None, "lesson specs need PyYAML")
    def test_every_dataset_file_exists(self):
        catalog = yaml.safe_load((HERE / "ansible" / "datasets.yml").read_text())
        for name, data in catalog.items():
            for rel in mod.lesson_files({name: data or {}}):
                self.assertTrue((HERE.parent / rel).is_file(), f"{name}: {rel}")
            for sid in (data or {}).get("security_onion_expect", {}).get("alerts", []):
                rules = "".join((HERE.parent / r).read_text() for r in data.get("security_onion_rules", []))
                self.assertIn(f"sid:{sid};", rules, f"{name}: no rule for SID {sid}")

    @unittest.skipIf(yaml is None, "lesson specs need PyYAML")
    def test_handoff_spec_matches_lesson_ports(self):
        _, used = mod.load_lesson("calibrated-handoff")
        lesson = (HERE.parent / "lessons" / "calibrated-handoff-lab.md").read_text()
        for ds in used.values():
            for svc in ds.get("services", []):
                for port in ("18086", "18087"):
                    self.assertIn(port, svc["argv"])
                    self.assertIn("127.0.0.1:" + port, lesson)

    def test_reproducible(self):
        with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
            mod.build(Path(a)); mod.build(Path(b))
            for path in Path(a).rglob("*"):
                if path.is_file():
                    self.assertEqual(path.read_bytes(), (Path(b) / path.relative_to(a)).read_bytes())


if __name__ == "__main__":
    unittest.main()
