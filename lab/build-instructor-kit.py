#!/usr/bin/env python3
"""Create a deterministic instructor-only bundle of native-tool lesson assets."""
import argparse
import hashlib
import importlib.util
from pathlib import Path
import re
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("transport", Path(__file__).with_name("build-transport-course.py"))
transport = importlib.util.module_from_spec(spec)
spec.loader.exec_module(transport)
native = transport.native

FIXTURES = (
    "prepare-dns-vm.py", "dns-failure-lab.py", "dns-http-lab.py",
    "dns-pattern-lab.py", "tls-visibility-lab.py", "layered-service-lab.py",
    "test_dns_live_labs.py", "test_tls_visibility_lab.py", "test_layered_service_lab.py",
    "http-timing-lab.py", "test_http_timing_lab.py",
    "handoff-lab.py", "test_handoff_lab.py", "check-handoff-native.py",
    "explanation-lab.py", "test_explanation_lab.py", "check-explanation-native.py",
    "conversation-practice.py", "test_conversation_practice.py", "check-conversation-native.py",
)
REVIEWERS = (
    "dns-foundations", "dns-answer-variation", "dns-first-hunt", "dns-failure-lab",
    "dns-http-troubleshooting", "dns-timing-patterns", "dns-independent-investigation",
    "tcp-http-live-conversation", "tls-live-visibility", "layered-service-investigation",
    "shared-gateway-investigation", "http-response-timing", "capture-scope-investigation",
    "calibrated-handoff-lab", "competing-explanations-lab",
    "01-what-the-analyst-is-for", "02-reading-a-conversation",
)
CAPTURES = {**native.CAPTURES, **transport.CAPTURES}
FILES = (
    "LICENSE", "lab/instructor-kit.md",
    *("lab/" + item for item in FIXTURES),
    *("lessons/" + unit[2] + ".md" for unit in native.UNITS + transport.UNITS),
    "lessons/http-response-timing.md", "lessons/capture-scope-investigation.md",
    "lessons/calibrated-handoff-lab.md", "lessons/competing-explanations-lab.md",
    "lessons/00-baseline-alert.md", "lessons/01-what-the-analyst-is-for.md", "lessons/02-reading-a-conversation.md",
    *("lessons/" + item + "-reviewer.md" for item in REVIEWERS),
    *("lessons/" + item for item in native.HELP),
    *("assets/pcaps/" + item for item in CAPTURES),
)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def build(out, revision, root=ROOT):
    if not re.fullmatch(r"[0-9a-f]{40}", revision):
        raise ValueError("Supply a full lowercase Git commit SHA")
    if out.exists() or out.is_symlink():
        raise FileExistsError(out)
    files = {}
    for name in FILES:
        path = root / name
        if path.is_symlink() or not path.is_file() or not path.resolve().is_relative_to(root.resolve()):
            raise ValueError("Missing or unsafe kit source: " + name)
        data = path.read_bytes()
        if name.startswith("assets/pcaps/") and digest(data) != CAPTURES[path.name]:
            raise ValueError("Capture digest mismatch: " + name)
        files[name] = data
    files["README.md"] = (
        "# NADF Native-tool instructor kit\n\n"
        "**Instructor only: contains solutions. Not a Moodle cmi5 package.**\n\n"
        "Start with [the instructor guide](lab/instructor-kit.md). "
        "All lesson and reviewer files are unmodified canonical Markdown. "
        "Links to resources not shipped in this subset refer to the full "
        f"[repository at this revision](https://github.com/cwarloe/network-analyst-development-framework/tree/{revision}). "
        "The kit does not install software or connect to a range.\n\n"
        f"Source commit: `{revision}`\n"
    ).encode()
    files["SHA256SUMS"] = "".join(f"{digest(data)}  {name}\n" for name, data in sorted(files.items())).encode()
    out.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out, "x", compression=zipfile.ZIP_DEFLATED) as archive:
        for name, data in sorted(files.items()):
            info = zipfile.ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, data)
    print(f"Wrote {len(files)} files (13 AUs + 7 supplemental activities, 17 reviewer guides, 5 captures): {out}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--revision", required=True)
    args = parser.parse_args()
    try:
        build(args.out, args.revision)
    except (OSError, ValueError) as exc:
        print(f"Instructor kit stopped: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

