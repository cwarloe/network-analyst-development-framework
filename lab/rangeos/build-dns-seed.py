#!/usr/bin/env python3
"""Build RangeOS import files for the NADF DNS seed (no network, no API calls).

Writes to --out:
  nadf_dns_seed.tar.gz          Ansible role archive (capture included in files/)
  role-variables-schema.json    JSON Schema to paste as the role's variable schema
  ansible-playbook-create.json  Body for creating the playbook; fill the two placeholders
  dns-seed-cloud-init.yaml      Alternative: NoCloud userData for a VM specification
The upload format and execution behaviour are from the public v0.28.0 API
contract only; verify them on a test range before relying on them.
"""
import argparse
import base64
import gzip
import hashlib
import io
import json
from pathlib import Path
import sys
import tarfile

ROOT = Path(__file__).resolve().parents[2]
ROLE = ROOT / "lab" / "ansible" / "roles" / "nadf_dns_seed"
PCAP = ROOT / "assets" / "pcaps" / "03-dns.pcap"
SHA256 = "40fb8f26ecba79a85d6f2e5091a6fc36f392f64330ccebf599aa428a4c0b5000"
CLOUD_INIT_DIR = "/srv/nadf/DNS-Lab"

SCHEMA = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "type": "object",
    "required": ["nadf_dns_seed_destination"],
    "additionalProperties": False,
    "properties": {
        "nadf_dns_seed_destination": {
            "type": "string", "minLength": 1,
            "description": "Learner-accessible directory for 03-dns.pcap"},
        "nadf_dns_seed_owner": {
            "type": "string",
            "description": "Learner account to own the files; empty keeps the provisioning identity"},
    },
}


def tar_add(tar, name, data, mode=0o644):
    info = tarfile.TarInfo(name)
    info.size, info.mode, info.mtime = len(data), mode, 0
    info.uname = info.gname = ""
    tar.addfile(info, io.BytesIO(data))


def build(out):
    pcap = PCAP.read_bytes()
    if hashlib.sha256(pcap).hexdigest() != SHA256:
        raise ValueError("capture digest mismatch: " + str(PCAP))
    out.mkdir(parents=True, exist_ok=True)

    raw = io.BytesIO()
    with tarfile.open(fileobj=raw, mode="w", format=tarfile.USTAR_FORMAT) as tar:
        for path in sorted(p for p in ROLE.rglob("*") if p.is_file()):
            if path.name == "03-dns.pcap" or "__pycache__" in path.parts:
                continue
            tar_add(tar, "nadf_dns_seed/" + path.relative_to(ROLE).as_posix(), path.read_bytes())
        tar_add(tar, "nadf_dns_seed/files/03-dns.pcap", pcap)
    with gzip.GzipFile(out / "nadf_dns_seed.tar.gz", "wb", mtime=0) as gz:
        gz.write(raw.getvalue())

    (out / "role-variables-schema.json").write_text(json.dumps(SCHEMA, indent=2) + "\n")
    (out / "ansible-playbook-create.json").write_text(json.dumps({
        "name": "NADF DNS seed",
        "description": "Stage the pinned NADF DNS capture for the learner",
        "parentPlaybooks": [],
        "vmSpecification": "REPLACE_WITH_TEST_VM_SPECIFICATION_UUID",
        "requiresElevatedPrivileges": False,
        "roleDetails": [{
            "ansibleRole": "REPLACE_WITH_UPLOADED_ROLE_UUID",
            "roleVariables": {"nadf_dns_seed_destination": CLOUD_INIT_DIR},
        }],
    }, indent=2) + "\n")

    b64 = base64.b64encode(pcap).decode()
    lines = [
        "#cloud-config",
        "# NADF DNS seed: writes the pinned capture once, at first boot, then checks it.",
        "write_files:",
        "  - path: " + CLOUD_INIT_DIR + "/03-dns.pcap",
        "    encoding: b64",
        "    permissions: '0644'",
        "    owner: root:root",
        "    defer: true",
        "    content: " + b64,
        "  - path: " + CLOUD_INIT_DIR + "/03-dns.pcap.sha256",
        "    permissions: '0644'",
        "    defer: true",
        "    content: |",
        "      " + SHA256 + "  03-dns.pcap",
        "runcmd:",
        "  - [sh, -c, 'cd " + CLOUD_INIT_DIR + " && sha256sum -c 03-dns.pcap.sha256 > /var/log/nadf-dns-seed.log 2>&1']",
        "",
    ]
    (out / "dns-seed-cloud-init.yaml").write_text("\n".join(lines))
    return sorted(p.name for p in out.iterdir())


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path, required=True, help="Output directory")
    args = parser.parse_args()
    try:
        for name in build(args.out):
            print(args.out / name)
    except (OSError, ValueError) as exc:
        print("Build stopped: " + str(exc), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
