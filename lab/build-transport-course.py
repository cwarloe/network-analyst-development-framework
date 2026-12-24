#!/usr/bin/env python3
"""Build the four-unit portable network application troubleshooting sequence.

Uses the same canonical Markdown converter and official RapidCMI5 builder as
the DNS course. The lab services and reviewer guides remain outside the
learner player. No scenario, credential or deployment details are exported.
"""
import argparse
import importlib.util
from pathlib import Path
import sys
import xml.etree.ElementTree as ET
import zipfile

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("native_course", Path(__file__).with_name("build-dns-course.py"))
native = importlib.util.module_from_spec(spec)
spec.loader.exec_module(native)

COURSE_ID = "https://example.org/courses/nadf-network-application-native"
TITLE = "NADF Network Application Investigation"
DESCRIPTION = "Native TCP HTTP TLS and cross-layer network investigations with separate evidence review."
UNITS = (
    ("Transport and visibility", "T1.1 Live TCP and HTTP conversation", "tcp-http-live-conversation"),
    ("Transport and visibility", "T1.2 Live TLS visibility and trust", "tls-live-visibility"),
    ("Cross-layer investigation", "T2.1 Four layers one service report", "layered-service-investigation"),
    ("Cross-layer investigation", "T2.2 One address several services", "shared-gateway-investigation"),
)
CAPTURES = {
    "02-conversation.pcap": "8100fc021e7074a600bc8f482e0f920a9d4bfe31b6bda40d6569c1956a6b1ed1",
    "04-tls.pcap": "ed95460b1e3e99de04e9b6282f53cb0866c132923406864f0ea4a680c9163d50",
    "shared-gateway.pcap": "8861cb13256b20f35a0ba598eb51cf821de75af05a11ac5e9ef56e1dea4a54c5",
}
NEEDLES = (
    b"catalog.training.test", b"orders.training.test",
    b"files.training.test", b"wrong.training.test",
    b"tls.record.opaque_type", b"layered-public.pem",
    b"inventory.training.test", b"schedule.training.test",
    b"billing.training.test", b"metrics.training.test",
    b"directory.training.test", b"audit.training.test",
    b"ssl.server_name", b"log.id.uid", b"shared-gateway.pcap",
)


def build(out, root=ROOT):
    return native.build(out, root, units=UNITS, captures=CAPTURES,
                        course_id=COURSE_ID, title=TITLE, description=DESCRIPTION)


def validate_zip(package):
    native.validate_zip(package, units=UNITS, captures=CAPTURES,
                        course_id=COURSE_ID, needles=NEEDLES)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("build").add_argument("--out", required=True, type=Path)
    commands.add_parser("validate").add_argument("package", type=Path)
    args = parser.parse_args()
    try:
        if args.command == "build":
            count = build(args.out)
            print(f"Wrote {len(UNITS)} AUs, {count} slides to {args.out}")
        else:
            validate_zip(args.package)
    except (OSError, ValueError, KeyError, zipfile.BadZipFile, ET.ParseError) as exc:
        print("Transport course build/check stopped: " + str(exc), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
