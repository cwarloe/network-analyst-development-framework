#!/usr/bin/env python3
"""Build RangeOS import files for NADF labs (offline: no network, no API calls).

  python3 lab/rangeos/build.py --out build/rangeos            # every lab
  python3 lab/rangeos/build.py --out build/rangeos --lab dns-failure-lab

For each lab, writes a folder with:
  <role>.tar.gz                 Ansible role archive (its payload included in files/)
  role-variables-schema.json    JSON Schema for the role upload's variable schema
  ansible-playbook-create.json  Playbook body; replace the two placeholders
  cloud-init.yaml               Alternative: NoCloud userData for a VM specification
The dns-range folder holds one archive per role and one playbook body per VM
(auth, resolver, client), since its roles carry no payload.
For each lesson spec in lab/ansible/lessons (needs PyYAML), lesson-<name>/
holds the analyst base role, the nadf_lesson role with that lesson's spec,
dataset catalog and files, and one playbook body per stage whose parent is the
base playbook: one scenario per stage on the same base image.
For labs with a lesson, cmi5-course/: RapidCMI5 MkDocs source for the
learner exercise (one AU, no quiz), generated from the lesson so it cannot drift.
Routes and fields follow the public v0.28.0 API contract only; verify them on
a test range before relying on them.
"""
import argparse
import base64
import gzip
import hashlib
import io
import json
from pathlib import Path
import re
import sys
import tarfile

ROOT = Path(__file__).resolve().parents[2]
ROLES = ROOT / "lab" / "ansible" / "roles"
SCHEMA_URI = "https://json-schema.org/draft/2020-12/schema"


def schema(required, properties):
    return {"$schema": SCHEMA_URI, "type": "object", "required": required,
            "additionalProperties": False, "properties": properties}


LABS = {
    "dns-seed": {
        "role": "nadf_dns_seed",
        "payload": (ROOT / "assets" / "pcaps" / "03-dns.pcap", "03-dns.pcap",
                    "40fb8f26ecba79a85d6f2e5091a6fc36f392f64330ccebf599aa428a4c0b5000"),
        "playbook": "NADF DNS seed",
        "variables": {"nadf_dns_seed_destination": "/srv/nadf/DNS-Lab"},
        "elevated": False,
        "schema": schema(["nadf_dns_seed_destination"], {
            "nadf_dns_seed_destination": {"type": "string", "minLength": 1,
                                          "description": "Learner-accessible directory for 03-dns.pcap"},
            "nadf_dns_seed_owner": {"type": "string",
                                    "description": "Learner account to own the files; empty keeps the provisioning identity"},
        }),
    },
    "dns-http-lab": {
        "role": "nadf_dns_http_lab",
        "payload": [(ROOT / "lab" / "dns-http-lab.py", "dns-http-lab.py",
                     "dc1fffe9b02f266e66cfb429ed64f7111a82f17c819347fa3e41d4924a3041f1"),
                    (ROOT / "lab" / "dns-failure-lab.py", "dns-failure-lab.py",
                     "65d954b94210ba5b4a9a55030fe0aa0341d8ee38e3fcf85840c1ae87bd95cbae")],
        "playbook": "NADF D3.1 DNS and HTTP lab",
        "variables": {"nadf_dns_http_lab_dns_port": 1053, "nadf_dns_http_lab_http_port": 18080,
                      "nadf_dns_http_lab_learner_user": "REPLACE_WITH_LEARNER_ACCOUNT"},
        "elevated": True,
        "schema": schema([], {
            "nadf_dns_http_lab_dns_port": {"type": "integer", "minimum": 1024, "maximum": 65535},
            "nadf_dns_http_lab_http_port": {"type": "integer", "minimum": 1024, "maximum": 65535},
            "nadf_dns_http_lab_learner_user": {"type": "string",
                                               "description": "Learner account for the dig and curl checks; empty skips them"},
        }),
    },
    "dns-failure-lab": {
        "role": "nadf_dns_failure_lab",
        "payload": (ROOT / "lab" / "dns-failure-lab.py", "dns-failure-lab.py",
                    "65d954b94210ba5b4a9a55030fe0aa0341d8ee38e3fcf85840c1ae87bd95cbae"),
        "playbook": "NADF D2.3 DNS failure lab",
        "variables": {"nadf_dns_failure_lab_port": 1053,
                      "nadf_dns_failure_lab_learner_user": "REPLACE_WITH_LEARNER_ACCOUNT"},
        "elevated": True,
        "lesson": ROOT / "lessons" / "dns-failure-lab.md",
        "course": ("https://example.org/courses/nadf-d2-3-dns-failure-lab",
                   "D2.3 DNS failure patterns",
                   "Run real DNS queries on a prepared VM and hand off what actually failed."),
        "schema": schema([], {
            "nadf_dns_failure_lab_port": {"type": "integer", "minimum": 1024, "maximum": 65535,
                                          "description": "UDP port on 127.0.0.1 given to the learner"},
            "nadf_dns_failure_lab_learner_user": {"type": "string",
                                                  "description": "Learner account for the native dig check; empty skips it"},
        }),
    },
}


def payloads(lab):
    """[(file name, bytes, digest)] for a lab, each checked against its pin."""
    entries = LABS[lab]["payload"]
    entries = entries if isinstance(entries, list) else [entries]
    out = []
    for path, name, digest in entries:
        data = path.read_bytes()
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError("payload digest mismatch: " + str(path))
        out.append((name, data, digest))
    return out


def payload(lab):
    return payloads(lab)[0][1]


def tar_add(tar, name, data, mode=0o644):
    info = tarfile.TarInfo(name)
    info.size, info.mode, info.mtime = len(data), mode, 0
    info.uname = info.gname = ""
    tar.addfile(info, io.BytesIO(data))


def role_archive(lab):
    role = LABS[lab]["role"]
    raw = io.BytesIO()
    with tarfile.open(fileobj=raw, mode="w", format=tarfile.USTAR_FORMAT) as tar:
        for path in sorted(p for p in (ROLES / role).rglob("*") if p.is_file()):
            rel = path.relative_to(ROLES / role).as_posix()
            if rel.startswith("files/") or "__pycache__" in path.parts:
                continue
            tar_add(tar, role + "/" + rel, path.read_bytes())
        for name, data, _ in payloads(lab):
            tar_add(tar, role + "/files/" + name, data)
    out = io.BytesIO()
    with gzip.GzipFile(fileobj=out, mode="wb", mtime=0) as gz:
        gz.write(raw.getvalue())
    return out.getvalue()


def render_role_template(text, values):
    """Render the role's simple {{ var }} templates with the given values."""
    def sub(match):
        key = match.group(1)
        if key not in values:
            raise ValueError("template variable without a value: " + key)
        return str(values[key])
    return re.sub(r"\{\{\s*([a-z0-9_]+)\s*\}\}", sub, text)


def yaml_block(text, indent):
    pad = " " * indent
    return "\n".join(pad + line if line else "" for line in text.splitlines())


def cloud_init(lab):
    data = base64.b64encode(payload(lab)).decode()
    if lab == "dns-seed":
        digest = LABS[lab]["payload"][2]
        directory = LABS[lab]["variables"]["nadf_dns_seed_destination"]
        return "\n".join([
            "#cloud-config",
            "# NADF DNS seed: writes the pinned capture once, at first boot, then checks it.",
            "write_files:",
            "  - path: " + directory + "/03-dns.pcap",
            "    encoding: b64",
            "    permissions: '0644'",
            "    owner: root:root",
            "    defer: true",
            "    content: " + data,
            "  - path: " + directory + "/03-dns.pcap.sha256",
            "    permissions: '0644'",
            "    defer: true",
            "    content: |",
            "      " + digest + "  03-dns.pcap",
            "runcmd:",
            "  - [sh, -c, 'cd " + directory + " && sha256sum -c 03-dns.pcap.sha256 > /var/log/nadf-dns-seed.log 2>&1']",
            "",
        ])
    return service_cloud_init(lab)


SERVICE_LABS = {
    # lab: (role template prefix, defaults for its unit, main script, verify args)
    "dns-failure-lab": ("nadf_dns_failure_lab", {
        "nadf_dns_failure_lab_port": 1053,
        "nadf_dns_failure_lab_install_dir": "/opt/nadf/dns-failure-lab",
        "nadf_dns_failure_lab_service_user": "nadf-dnslab"},
        "dns-failure-lab.py", "verify --port 1053", "nadf-dns-failure-lab"),
    "dns-http-lab": ("nadf_dns_http_lab", {
        "nadf_dns_http_lab_dns_port": 1053, "nadf_dns_http_lab_http_port": 18080,
        "nadf_dns_http_lab_install_dir": "/opt/nadf/dns-http-lab",
        "nadf_dns_http_lab_service_user": "nadf-dnshttp"},
        "dns-http-lab.py", "verify --dns-port 1053 --http-port 18080", "nadf-dns-http-lab"),
}


def service_cloud_init(lab):
    role, defaults, main, verify_args, service = SERVICE_LABS[lab]
    unit = render_role_template((ROLES / role / "templates" / "service.j2").read_text(), defaults)
    d = defaults[role + "_install_dir"]
    user = defaults[role + "_service_user"]
    files = payloads(lab)
    write = []
    for name, data, _ in files:
        write += [f"  - path: {d}/{name}", "    encoding: b64", "    permissions: '0640'",
                  "    owner: root:root", "    content: " + base64.b64encode(data).decode()]
    setup = [
        "#!/bin/sh",
        f"# {LABS[lab]['playbook']} setup. Repeatable; changes only this fixture.",
        "set -eu",
        f"id {user} >/dev/null 2>&1 || useradd --system --no-create-home --shell /usr/sbin/nologin {user}",
        *[f"echo '{digest}  {d}/{name}' | sha256sum -c --quiet" for name, _, digest in files],
        f"chown -R root:{user} {d}",
        f"chmod 0750 {d}",
        *[f"chmod 0640 {d}/{name}" for name, _, _ in files],
        "systemctl daemon-reload",
        f"systemctl enable --now {service}.service",
        "for i in $(seq 1 30); do",
        f"  python3 -I {d}/{main} {verify_args} && exit 0",
        "  sleep 3",
        "done",
        "exit 1",
    ]
    return "\n".join([
        "#cloud-config",
        f"# {LABS[lab]['playbook']}: installs the loopback-only fixture as a service",
        f"# at first boot, starts it and runs its readiness check. Log: /var/log/{service}.log",
        "write_files:",
        *write,
        f"  - path: /etc/systemd/system/{service}.service",
        "    permissions: '0644'",
        "    owner: root:root",
        "    content: |",
        yaml_block(unit, 6),
        f"  - path: /usr/local/sbin/{service}-setup",
        "    permissions: '0700'",
        "    owner: root:root",
        "    content: |",
        yaml_block("\n".join(setup), 6),
        "runcmd:",
        f"  - [sh, -c, '/usr/local/sbin/{service}-setup > /var/log/{service}.log 2>&1']",
        "",
    ])


LINK = re.compile(r"\[([^\]]+)\]\((?!https?://)[^)]+\)")
SUBMIT = """# Submit your handoff

Write the incident handoff from the independent investigation in the course's
separate handoff activity, not in this player. Include the commands you ran, the
response evidence, your answer to the outage claim and the help you used.

Keep your first handoff. After your reviewer adds the server-side observation,
write a revision that says what changed and what is still unknown. Nothing in
this module scores the investigation.
"""


def cmi5_course(lab, folder):
    """Split the lesson at its level-2 headings into RapidCMI5 slides."""
    base_id, title, description = LABS[lab]["course"]
    text = LINK.sub(r"\1", LABS[lab]["lesson"].read_text())
    parts = re.split(r"(?m)^## ", text)
    slides = [("Task", parts[0].strip())]
    for part in parts[1:]:
        heading, _, body = part.partition("\n")
        slides.append((heading.strip(), "# " + heading.strip() + "\n" + body.strip()))
    slides.append(("Submit your handoff", SUBMIT.strip()))
    course = folder / "cmi5-course"
    (course / "docs").mkdir(parents=True, exist_ok=True)
    nav = []
    for number, (label, body) in enumerate(slides, 1):
        name = f"{number:02d}.md"
        (course / "docs" / name).write_text(body + "\n")
        nav.append(f"          - {json.dumps(label)}: {name}")
    (course / "mkdocs.yml").write_text("\n".join([
        "site_name: " + json.dumps("NADF " + title),
        "nav:",
        "  - Network Analysis:",
        "      - " + json.dumps(title) + ":",
        *nav, ""]))
    (course / "course_meta.yaml").write_text(
        "courseBaseId: " + base_id + "\ncourseDescription: " + json.dumps(description) + "\n")
    (course / "course_meta.local.example.yaml").write_text("\n".join([
        "# Copy to course_meta.local.yaml INSIDE the approved environment and fill in",
        "# the scenario. Never commit or send the filled copy outside that boundary.",
        "courseBaseId: " + base_id,
        "courseDescription: " + json.dumps(description),
        "scenarioOverride:",
        "  uuid: REPLACE_WITH_AUTHORIZED_TEST_SCENARIO_UUID",
        "  name: REPLACE_WITH_SCENARIO_NAME",
        ""]))


# The multi-VM DNS range: several payload-free roles, one playbook per VM.
RANGE_ROLES = ["nadf_dns_authoritative", "nadf_dns_resolver", "nadf_dns_sensor",
               "nadf_dns_client", "nadf_dns_fault"]
RANGE_NODES = {
    "auth": ["nadf_dns_authoritative", "nadf_dns_fault"],
    "resolver": ["nadf_dns_resolver", "nadf_dns_sensor", "nadf_dns_fault"],
    "client": ["nadf_dns_client", "nadf_dns_fault"],
}
RANGE_VARS = {
    "nadf_dns_lab_cidr": "REPLACE_WITH_RANGE_CIDR",
    "nadf_dns_hosts": {"auth": "REPLACE_WITH_AUTH_IP", "resolver": "REPLACE_WITH_RESOLVER_IP",
                       "web": "REPLACE_WITH_SERVICE_IP", "lame_target": "REPLACE_WITH_CLIENT_IP"},
    "nadf_dns_fault": "none",
}


def plain_role_archive(role):
    raw = io.BytesIO()
    with tarfile.open(fileobj=raw, mode="w", format=tarfile.USTAR_FORMAT) as tar:
        for path in sorted(p for p in (ROLES / role).rglob("*") if p.is_file()):
            if "__pycache__" in path.parts:
                continue
            tar_add(tar, role + "/" + path.relative_to(ROLES / role).as_posix(), path.read_bytes())
    out = io.BytesIO()
    with gzip.GzipFile(fileobj=out, mode="wb", mtime=0) as gz:
        gz.write(raw.getvalue())
    return out.getvalue()


def build_range(out):
    folder = out / "dns-range"
    (folder / "roles").mkdir(parents=True, exist_ok=True)
    for role in RANGE_ROLES:
        (folder / "roles" / (role + ".tar.gz")).write_bytes(plain_role_archive(role))
    for node, roles in RANGE_NODES.items():
        details = []
        for role in roles:
            variables = dict(RANGE_VARS)
            if role == "nadf_dns_fault":
                variables["nadf_dns_node"] = node
            if role == "nadf_dns_sensor":
                variables["nadf_dns_sensor_analysts"] = ["REPLACE_WITH_ANALYST_ACCOUNT"]
            details.append({"ansibleRole": "REPLACE_WITH_" + role.upper() + "_UUID",
                            "roleVariables": variables})
        (folder / ("ansible-playbook-" + node + ".json")).write_text(json.dumps({
            "name": "NADF DNS range " + node,
            "parentPlaybooks": [],
            "vmSpecification": "REPLACE_WITH_" + node.upper() + "_VM_SPECIFICATION_UUID",
            "requiresElevatedPrivileges": True,
            "roleDetails": details,
        }, indent=2) + "\n")
    return sorted(str(p.relative_to(out)) for p in folder.rglob("*") if p.is_file())


LESSONS = ROOT / "lab" / "ansible" / "lessons"
STAGES = ("worked_example", "guided_practice", "independent_practice")


def lesson_names():
    return sorted(p.stem for p in LESSONS.glob("*.yml"))


def load_lesson(name):
    """(spec, {dataset name: dataset}) for a lesson, checked against the catalog."""
    import yaml  # only lesson builds need it
    spec = yaml.safe_load((LESSONS / (name + ".yml")).read_text())
    catalog = yaml.safe_load((ROOT / "lab" / "ansible" / "datasets.yml").read_text())
    if spec.get("lesson") != name:
        raise ValueError(f"{name}.yml: lesson field must be {name}")
    used = {}
    for stage in STAGES:
        if stage not in spec:
            continue
        ds = spec[stage].get("dataset")
        if ds not in catalog:
            raise ValueError(f"{name}.yml: {stage} names unknown dataset {ds}")
        used[ds] = catalog[ds] or {}
    if not used:
        raise ValueError(f"{name}.yml: no stage")
    for ds, data in used.items():
        for rel in lesson_files({ds: data}):
            if not (ROOT / rel).is_file():
                raise ValueError(f"dataset {ds}: missing file {rel}")
        for svc in data.get("services", []):
            if svc["argv"][0] not in {Path(f).name for f in svc["files"]}:
                raise ValueError(f"dataset {ds}: {svc['name']} argv[0] is not one of its files")
        for gen in data.get("generated_pcaps", []):
            names = {Path(f).name for f in gen["files"]}
            if gen["serve"][0] not in names or gen["emit"][0] not in names:
                raise ValueError(f"dataset {ds}: {gen['file']} serve/emit must run one of its files")
    return spec, used


def lesson_files(datasets):
    files = []
    for data in datasets.values():
        files += data.get("pcaps", []) + data.get("learner_files", [])
        files += data.get("security_onion_import", []) + data.get("security_onion_rules", [])
        for svc in data.get("services", []) + data.get("generated_pcaps", []):
            files += svc["files"]
    return sorted(set(files))


def lesson_role_archive(name, role="nadf_lesson"):
    """A role with the lesson's spec, the catalog and the files it names under files/."""
    _, used = load_lesson(name)
    extra = [("lab/ansible/lessons/" + name + ".yml", (LESSONS / (name + ".yml")).read_bytes()),
             ("lab/ansible/datasets.yml", (ROOT / "lab" / "ansible" / "datasets.yml").read_bytes())]
    extra += [(rel, (ROOT / rel).read_bytes()) for rel in lesson_files(used)]
    raw = io.BytesIO()
    with tarfile.open(fileobj=raw, mode="w", format=tarfile.USTAR_FORMAT) as tar:
        for path in sorted(p for p in (ROLES / role).rglob("*") if p.is_file()):
            if "__pycache__" not in path.parts:
                tar_add(tar, role + "/" + path.relative_to(ROLES / role).as_posix(), path.read_bytes())
        for rel, data in extra:
            tar_add(tar, role + "/files/" + rel, data)
    out = io.BytesIO()
    with gzip.GzipFile(fileobj=out, mode="wb", mtime=0) as gz:
        gz.write(raw.getvalue())
    return out.getvalue()


def build_lesson(out, name):
    spec, used = load_lesson(name)
    folder = out / ("lesson-" + name)
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "nadf_analyst_base.tar.gz").write_bytes(plain_role_archive("nadf_analyst_base"))
    (folder / "nadf_lesson.tar.gz").write_bytes(lesson_role_archive(name))
    stages = [s for s in STAGES if s in spec]
    phases = sorted({p for d in used.values() for p in d.get("phases", [])})
    (folder / "role-variables-schema-base.json").write_text(json.dumps(schema([], {
        "nadf_analyst_user": {"type": "string", "minLength": 1, "description": "Learner account"},
        "nadf_analyst_create_user": {"type": "boolean"},
        "nadf_analyst_apt_update": {"type": "boolean", "description": "False on images with no package mirror"},
        "nadf_analyst_gui": {"type": "boolean", "description": "Install the Wireshark desktop app"},
        "nadf_analyst_security_onion_url": {"type": "string", "description": "Security Onion Console address; no credentials"},
    }), indent=2) + "\n")
    (folder / "role-variables-schema-lesson.json").write_text(json.dumps(schema(
        ["nadf_lesson", "nadf_lesson_stage"], {
            "nadf_lesson": {"type": "string", "enum": [name]},
            "nadf_lesson_stage": {"type": "string", "enum": stages},
            "nadf_lesson_phase": {"type": "string", "enum": [""] + phases},
            "nadf_analyst_user": {"type": "string", "minLength": 1},
        }), indent=2) + "\n")
    (folder / "ansible-playbook-base.json").write_text(json.dumps({
        "name": "NADF analyst workstation",
        "parentPlaybooks": [],
        "vmSpecification": "REPLACE_WITH_ANALYST_VM_SPECIFICATION_UUID",
        "requiresElevatedPrivileges": True,
        "roleDetails": [{"ansibleRole": "REPLACE_WITH_NADF_ANALYST_BASE_ROLE_UUID",
                         "roleVariables": {"nadf_analyst_user": "REPLACE_WITH_LEARNER_ACCOUNT",
                                           "nadf_analyst_gui": True}}],
    }, indent=2) + "\n")
    so_stages = [s for s in stages if used[spec[s]["dataset"]].get("security_onion_import")]
    if so_stages:
        (folder / "nadf_so_import.tar.gz").write_bytes(lesson_role_archive(name, "nadf_so_import"))
    for stage in so_stages:
        (folder / ("ansible-playbook-security-onion-" + stage + ".json")).write_text(json.dumps({
            "name": f"NADF {name} {stage.replace('_', ' ')} Security Onion import",
            "parentPlaybooks": [],
            "vmSpecification": "REPLACE_WITH_SECURITY_ONION_VM_SPECIFICATION_UUID",
            "requiresElevatedPrivileges": True,
            "roleDetails": [{"ansibleRole": "REPLACE_WITH_NADF_SO_IMPORT_ROLE_UUID",
                             "roleVariables": {"nadf_lesson": name, "nadf_lesson_stage": stage}}],
        }, indent=2) + "\n")
    for stage in stages:
        (folder / ("ansible-playbook-" + stage + ".json")).write_text(json.dumps({
            "name": f"NADF {name} {stage.replace('_', ' ')}",
            "parentPlaybooks": ["REPLACE_WITH_ANALYST_WORKSTATION_PLAYBOOK_UUID"],
            "vmSpecification": "REPLACE_WITH_ANALYST_VM_SPECIFICATION_UUID",
            "requiresElevatedPrivileges": True,
            "roleDetails": [{"ansibleRole": "REPLACE_WITH_NADF_LESSON_ROLE_UUID",
                             "roleVariables": {"nadf_lesson": name, "nadf_lesson_stage": stage,
                                               "nadf_analyst_user": "REPLACE_WITH_LEARNER_ACCOUNT"}}],
        }, indent=2) + "\n")
    return sorted(str(p.relative_to(out)) for p in folder.rglob("*") if p.is_file())


def build(out, labs=None):
    written = []
    for lab in sorted(LABS) if labs is None else labs:
        spec = LABS[lab]
        folder = out / lab
        folder.mkdir(parents=True, exist_ok=True)
        (folder / (spec["role"] + ".tar.gz")).write_bytes(role_archive(lab))
        (folder / "role-variables-schema.json").write_text(json.dumps(spec["schema"], indent=2) + "\n")
        (folder / "ansible-playbook-create.json").write_text(json.dumps({
            "name": spec["playbook"],
            "parentPlaybooks": [],
            "vmSpecification": "REPLACE_WITH_TEST_VM_SPECIFICATION_UUID",
            "requiresElevatedPrivileges": spec["elevated"],
            "roleDetails": [{"ansibleRole": "REPLACE_WITH_UPLOADED_ROLE_UUID",
                             "roleVariables": spec["variables"]}],
        }, indent=2) + "\n")
        (folder / "cloud-init.yaml").write_text(cloud_init(lab))
        if "lesson" in spec:
            cmi5_course(lab, folder)
        written += sorted(str(p.relative_to(out)) for p in folder.rglob("*") if p.is_file())
    return written


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path, required=True, help="Output directory")
    parser.add_argument("--lab", choices=sorted(LABS) + ["dns-range"], action="append",
                        help="Build only this lab (repeatable)")
    parser.add_argument("--lesson", choices=lesson_names(), action="append",
                        help="Build only this lesson spec (repeatable)")
    args = parser.parse_args()
    try:
        everything = not args.lab and not args.lesson
        labs = sorted(LABS) + ["dns-range"] if everything else (args.lab or [])
        names = build(args.out, [x for x in labs if x in LABS])
        if "dns-range" in labs:
            names += build_range(args.out)
        for lesson in (lesson_names() if everything else args.lesson or []):
            names += build_lesson(args.out, lesson)
        for name in names:
            print(args.out / name)
    except ImportError:
        print("Build stopped: lesson specs need PyYAML (python3 -m pip install pyyaml)", file=sys.stderr)
        return 1
    except (OSError, ValueError, KeyError) as exc:
        print("Build stopped: " + str(exc), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
