"""Portable transport course source and ZIP contract; no test LMS access."""
import hashlib
import importlib.util
from pathlib import Path
import tempfile
import unittest
import xml.etree.ElementTree as ET
import zipfile

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("transport_course", HERE / "build-transport-course.py")
course = importlib.util.module_from_spec(spec)
spec.loader.exec_module(course)


class SourceTests(unittest.TestCase):
    def test_canonical_content_and_assets(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "transport"
            self.assertEqual(course.build(out), len(list((out / "docs").rglob("*.md"))))
            nav = (out / "mkdocs.yml").read_text()
            sources = []
            for block, title, stem in course.UNITS:
                self.assertEqual(nav.count('"' + title + '":'), 1)
                slides = sorted((out / "docs" / stem).glob("*.md"))
                self.assertIn("Save and submit your work", slides[-1].read_text())
                for slide in slides:
                    raw = slide.read_text()
                    sources.append(raw)
                    self.assertIn(str(slide.relative_to(out / "docs")), nav)
                    for _, link in course.native.LINK.findall(raw):
                        if not link.startswith("https://"):
                            self.assertTrue((slide.parent / link).is_file(), link)
                        self.assertNotIn("reviewer", link)
                        self.assertNotIn("lab/README", link)
            joined = "\n".join(sources)
            for needle in course.NEEDLES:
                self.assertIn(needle.decode(), joined)
            self.assertIn('--resolve "catalog.training.test:18080:127.0.0.1"', joined)
            self.assertIn("tls.record.opaque_type == 23", joined)
            self.assertIn("dig @127.0.0.1 -p 1153 dispatch.training.test.", joined)
            self.assertIn('log.id.uid:"<DNS_UID>"', joined)
            self.assertIn("2026-12-24 08:07:40.411", joined)
            self.assertNotIn("scenarioOverride", joined)
            # No fixture source, private certificate key, review solutions or projected SOC data.
            for name, digest in course.CAPTURES.items():
                p = out / "docs/assets/pcaps" / name
                self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(), digest)
                self.assertIn(f"../assets/pcaps/{name}", joined)
            self.assertFalse(list(out.rglob("*.py")))
            self.assertFalse(list(out.rglob("*reviewer*")))
            self.assertFalse(list(out.rglob("*.pem")))
            self.assertFalse(list(out.rglob("*.csv")))
            meta = (out / "course_meta.yaml").read_text()
            self.assertIn(course.COURSE_ID, meta)
            self.assertNotEqual(course.COURSE_ID, course.native.COURSE_ID)
            self.assertIn("completionExam: false", meta)
            self.assertNotIn("scenarioOverride", meta)
            with self.assertRaises(ValueError):
                course.build(out)

    def test_source_reproducible(self):
        with tempfile.TemporaryDirectory() as tmp:
            a, b = Path(tmp) / "a", Path(tmp) / "b"
            course.build(a)
            course.build(b)
            files = sorted(p.relative_to(a) for p in a.rglob("*") if p.is_file())
            self.assertEqual(files, sorted(p.relative_to(b) for p in b.rglob("*") if p.is_file()))
            for p in files:
                self.assertEqual((a / p).read_bytes(), (b / p).read_bytes())

    def test_zip_validator_rejects_corrupt_or_incomplete_artifacts(self):
        # A minimal manifest-shaped fixture exercises negative checks; CI
        # separately validates the real official builder's resulting ZIP.
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "invalid.zip"
            root = ET.Element("courseStructure")
            ET.SubElement(root, "course", id=course.COURSE_ID)
            for block in dict.fromkeys(b for b, _, _ in course.UNITS):
                parent = ET.SubElement(root, "block")
                for i, (b, title, stem) in enumerate(course.UNITS):
                    if b != block:
                        continue
                    au = ET.SubElement(parent, "au", id=f"au-{i}", moveOn="Completed")
                    ET.SubElement(ET.SubElement(au, "title"), "langstring").text = title
                    ET.SubElement(au, "url").text = f"{stem}/index.html"
            with zipfile.ZipFile(path, "w") as z:
                z.writestr("cmi5.xml", ET.tostring(root))
            with self.assertRaisesRegex(ValueError, "Missing AU launch target"):
                course.validate_zip(path)


if __name__ == "__main__":
    unittest.main()
