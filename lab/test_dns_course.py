"""Regression tests for the portable DNS course source (no lab deployment)."""
import hashlib
import importlib.util
from pathlib import Path
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("dns_course", HERE / "build-dns-course.py")
course = importlib.util.module_from_spec(spec)
spec.loader.exec_module(course)


class SourceTests(unittest.TestCase):
    def test_source_has_nine_aus_and_pinned_captures(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "course"
            count = course.build(out)
            nav = (out / "mkdocs.yml").read_text()
            slides = sorted((out / "docs").rglob("*.md"))
            self.assertEqual(count, len(slides))
            self.assertEqual(len(course.UNITS), 9)
            self.assertEqual(len(set(block for block, _, _ in course.UNITS)), 3)
            for _, title, stem in course.UNITS:
                self.assertEqual(nav.count('"' + title + '":'), 1)
                self.assertIn("Save and submit your work", (out / "docs" / stem / sorted(
                    p.name for p in slides if p.parent.name == stem)[-1]).read_text())
            for p in slides:
                self.assertIn(str(p.relative_to(out / "docs")), nav)
                text = p.read_text()
                for _, url in course.LINK.findall(text):
                    if not url.startswith("https://"):
                        self.assertTrue((p.parent / url).is_file(), url)
                    self.assertNotIn("reviewer", url)
                    self.assertNotIn("lab/README", url)
                self.assertNotIn("scenarioOverride", text)
            for name, digest in course.CAPTURES.items():
                data = (out / "docs/assets/pcaps" / name).read_bytes()
                self.assertEqual(hashlib.sha256(data).hexdigest(), digest)
            self.assertNotIn("scenarioOverride", (out / "course_meta.yaml").read_text())
            self.assertIn("completionExam: false", (out / "course_meta.yaml").read_text())
            self.assertFalse(list(out.rglob("*.py")))
            with self.assertRaises(ValueError):
                course.build(out)

    def test_reproducible_and_preserves_commands(self):
        with tempfile.TemporaryDirectory() as tmp:
            a, b = Path(tmp) / "a", Path(tmp) / "b"
            course.build(a); course.build(b)
            for p in a.rglob("*"):
                if p.is_file():
                    self.assertEqual(p.read_bytes(), (b / p.relative_to(a)).read_bytes())
            http = "\n".join(p.read_text() for p in (a / "docs/dns-http-troubleshooting").glob("*.md"))
            self.assertIn('--resolve "orders.training.test:18080:127.0.0.1"', http)
            timing = "\n".join(p.read_text() for p in (a / "docs/dns-timing-patterns").glob("*.md"))
            self.assertIn('python3 dns-pattern-lab.py emit --window comparison', timing)
            self.assertIn("udp.dstport == 1053 && dns.flags.response == 0", timing)

    def test_heading_in_code_fence_is_not_a_slide(self):
        text = "# Task\n\n## Work\n\n```bash\n## comment\n```\n\n## Done\n"
        slides = list(course.split_slides(text))
        self.assertEqual([s[0] for s in slides], ["Assignment", "Work", "Done"])
        self.assertIn("## comment", slides[1][1])
        with self.assertRaises(ValueError):
            list(course.split_slides("```\n## unfinished"))

    def test_instructor_and_cross_course_links_are_not_exported(self):
        value = course.rewrite_links("[reviewer guide](dns-first-hunt-reviewer.md) "
                                     "[setup](../lab/README.md#setup) "
                                     "[capture](../assets/pcaps/03-dns.pcap)")
        self.assertEqual(value, "reviewer guide setup [capture](../assets/pcaps/03-dns.pcap)")


if __name__ == "__main__":
    unittest.main()
