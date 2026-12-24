#!/usr/bin/env python3
"""Stage the pinned NADF DNS capture on an authorized disposable learner VM.

No network calls, administrator privileges, package installation, or service changes.
Run as the learner or approved provisioning identity. Never overwrite learner files.
"""
import argparse
import hashlib
from pathlib import Path
import sys

NAME = "03-dns.pcap"
SHA256 = "40fb8f26ecba79a85d6f2e5091a6fc36f392f64330ccebf599aa428a4c0b5000"


def check(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError("Expected a regular capture file: " + str(path))
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != SHA256:
        raise ValueError("Capture digest mismatch: " + str(path))
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--destination", type=Path, required=True,
                        help="Authorized learner-accessible directory for the capture")
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--source", type=Path, help="Local copy of the pinned 03-dns.pcap")
    action.add_argument("--verify-only", action="store_true",
                        help="Check the staged capture without modifying anything")
    args = parser.parse_args()
    target = args.destination / NAME
    try:
        if args.verify_only:
            check(target)
        else:
            data = check(args.source)
            args.destination.mkdir(parents=True, exist_ok=True)
            if not target.exists() and not target.is_symlink():
                try:
                    with target.open("xb") as out:
                        out.write(data)
                except FileExistsError:
                    pass  # Check the existing file; never replace it.
            check(target)
        print("Capture ready: " + str(target))
        print("File integrity verified; tool access and lesson readiness still require a learner-context test.")
        return 0
    except (OSError, ValueError) as exc:
        print("DNS lab setup stopped: " + str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
