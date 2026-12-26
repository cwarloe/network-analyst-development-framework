"""Offline HTML lessons: build into a temp folder and check (needs markdown, yaml)."""
import importlib.util
from pathlib import Path
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
try:
    import markdown  # noqa: F401
    import yaml  # noqa: F401
    HAVE = True
except ImportError:
    HAVE = False


@unittest.skipUnless(HAVE, "needs python3-markdown and python3-yaml")
class OfflineLessons(unittest.TestCase):
    def test_build_and_check(self):
        spec = importlib.util.spec_from_file_location("offline", HERE / "build-offline-lessons.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        with tempfile.TemporaryDirectory() as tmp:
            stems = mod.build(Path(tmp) / "out")
            mod.check(Path(tmp) / "out")
            for stem in ("dns-failure-lab", "calibrated-handoff-lab", "competing-explanations-lab"):
                self.assertIn(stem, stems)
            page = (Path(tmp) / "out" / "lessons" / "calibrated-handoff-lab.html").read_text()
            self.assertIn("sudo nadf-lab stage calibrated-handoff guided_practice", page)
            self.assertIn("127.0.0.1:18086", page)
            self.assertIn("00-baseline-alert", stems)
            self.assertIn("01-what-the-analyst-is-for", stems)
            self.assertIn("02-reading-a-conversation", stems)
            foundation = (Path(tmp) / "out" / "lessons" / "02-reading-a-conversation.html").read_text()
            self.assertIn("sudo nadf-lab stage reading-a-conversation independent_practice", foundation)
            self.assertNotIn("awaiting_pickup", foundation)
            reasoning = (Path(tmp) / "out" / "lessons" / "01-what-the-analyst-is-for.html").read_text()
            self.assertNotIn("sudo nadf-lab stage", reasoning)
            # Every lesson spec's sources get a page.
            for spec_path in (HERE / "ansible" / "lessons").glob("*.yml"):
                for source in yaml.safe_load(spec_path.read_text()).get("sources", []):
                    self.assertTrue((HERE.parent / source).is_file(), source)
                    self.assertIn(Path(source).stem, stems)


if __name__ == "__main__":
    unittest.main()
