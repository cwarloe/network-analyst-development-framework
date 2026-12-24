#!/usr/bin/env python3
"""Programmatic RangeOS provisioning for NADF labs (By Light v0.28.0 contract).

Dry run by default: prints each request it would send (method, route, and a
body summary with no secrets) and sends nothing. Add --apply to send. Run only
inside the approved environment, against an authorized test copy, with
RANGEOS_API_BASE and RANGEOS_ACCESS_TOKEN from approved local sign-in.

  install-lab     upload a lab's role archive and create its playbook for one VM specification
  add-to-package  add a playbook (and its VM specification) to a test package
  snapshot        snapshot one deployed VM
  restore         restore one deployed VM from a named snapshot
  export          export a snapshot as a reusable disk image
  vm              start or stop one deployed VM

Responses are reduced to an allowlist; tokens, signed URLs, scripts and
variables are never printed. The routes are the published contract, not
verified local behaviour: check each result in the range.
"""
import argparse
import json
import os
from pathlib import Path
import secrets
import ssl
import sys
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlsplit
from urllib.request import HTTPRedirectHandler, HTTPSHandler, Request, build_opener

SAFE_FIELDS = ("uuid", "name", "status", "phase", "readyToUse", "ready", "complete",
               "state", "jobId", "imageName", "virtualMachineSnapshotName", "filename")
PACKAGE_UPDATE_FIELDS = (
    "ansiblePlaybooks", "containerSpecifications", "description", "ghostAgents", "ghostC2Servers",
    "ghostClients", "ghostTrafficProfiles", "internetGateways", "metadata", "name", "rangeAutoIPs",
    "rangeAutoL3Networks", "rangeBGPLinks", "rangeBGPs", "rangeCerts", "rangeConsoles",
    "rangeDNSRecords", "rangeDNSServers", "rangeDNSZones", "rangeHostNetworks", "rangeIPs",
    "rangeL3Networks", "rangeNetworks", "rangePkis", "rangeRouters", "rangeTorNets", "rangeVolumes",
    "scenarioGroups", "telemetryAgents", "trafficTracker", "vmSpecifications")


class ProvisionError(Exception):
    pass


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise ProvisionError("Unexpected redirect; verify the approved API base URL")


def seg(value):
    if not value or "/" in value:
        raise ProvisionError("Invalid identifier")
    return quote(value, safe="")


def safe(obj):
    """Allowlisted view of a response, for printing."""
    if isinstance(obj, list):
        return [safe(x) for x in obj]
    if not isinstance(obj, dict):
        return None
    out = {k: obj[k] for k in SAFE_FIELDS if isinstance(obj.get(k), (str, bool, int))}
    if isinstance(obj.get("data"), list):
        out["data"] = safe(obj["data"])
    return out


def multipart(fields, file_field, path):
    boundary = "nadf-" + secrets.token_hex(12)
    parts = []
    for key, value in fields:
        parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{key}"\r\n\r\n'.encode()
                     + value.encode() + b"\r\n")
    parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{file_field}"; '
                 f'filename="{path.name}"\r\nContent-Type: application/gzip\r\n\r\n'.encode()
                 + path.read_bytes() + b"\r\n")
    parts.append(f"--{boundary}--\r\n".encode())
    return b"".join(parts), "multipart/form-data; boundary=" + boundary


class Client:
    def __init__(self, base, token, apply, send=None, out=print):
        self.apply, self.out = apply, out
        if apply and send is None:
            parts = urlsplit(base)
            if (parts.scheme != "https" or not parts.hostname or parts.username
                    or parts.password or parts.query or parts.fragment):
                raise ProvisionError("RANGEOS_API_BASE must be an approved HTTPS base URL")
            if not token or any(c.isspace() for c in token):
                raise ProvisionError("Supply an approved bearer token via RANGEOS_ACCESS_TOKEN")
            opener = build_opener(NoRedirect(), HTTPSHandler(context=ssl.create_default_context()))

            def send(method, route, body, content_type):
                headers = {"Authorization": "Bearer " + token, "Accept": "application/json"}
                if content_type:
                    headers["Content-Type"] = content_type
                req = Request(base.rstrip("/") + route, data=body, method=method, headers=headers)
                try:
                    with opener.open(req, timeout=120) as response:
                        raw = response.read(4 * 1024 * 1024)
                        return json.loads(raw) if raw.strip() else {}
                except HTTPError as exc:
                    raise ProvisionError(f"{method} {route}: HTTP {exc.code}; check permission and API version") from None
                except (URLError, TimeoutError, ValueError):
                    raise ProvisionError(f"{method} {route}: request or JSON decoding failed") from None
        self.send = send

    def call(self, method, route, summary, body=None, content_type=None, read=False):
        """Send if applying (reads always go when applying); otherwise describe."""
        if not self.apply:
            self.out(f"[dry run] {method} {route}  {summary}")
            return None
        result = self.send(method, route, body, content_type)
        if not read:
            self.out(f"[sent] {method} {route}  -> {json.dumps(safe(result))}")
        return result


def fill(value, replacements):
    if isinstance(value, str):
        return replacements.get(value, value)
    if isinstance(value, list):
        return [fill(x, replacements) for x in value]
    if isinstance(value, dict):
        return {k: fill(v, replacements) for k, v in value.items()}
    return value


def placeholders(value):
    if isinstance(value, str):
        return {value} if value.startswith("REPLACE_WITH_") else set()
    if isinstance(value, list):
        return set().union(*(placeholders(x) for x in value)) if value else set()
    if isinstance(value, dict):
        return set().union(*(placeholders(x) for x in value.values())) if value else set()
    return set()


def install_lab(client, lab_dir, vm_spec, cpe, values):
    """Upload the lab folder's role archive and create its playbook."""
    archives = sorted(lab_dir.glob("*.tar.gz"))
    body_file = lab_dir / "ansible-playbook-create.json"
    if len(archives) != 1 or not body_file.is_file():
        raise ProvisionError("Expected one role archive and ansible-playbook-create.json in " + str(lab_dir))
    schema_file = lab_dir / "role-variables-schema.json"
    role_name = archives[0].name[:-len(".tar.gz")]
    fields = [("name", role_name), ("systemCpeUuids", cpe)]
    if schema_file.is_file():
        fields.append(("roleVariablesSchema", schema_file.read_text()))
    payload, ctype = multipart(fields, "file", archives[0])
    role = client.call("POST", "/v1/provisioning-service/ansible-role",
                       f"upload {archives[0].name} ({len(payload)} bytes) as role {role_name}",
                       payload, ctype)
    role_id = role.get("uuid") if isinstance(role, dict) else "<new role uuid>"
    body = json.loads(body_file.read_text())
    body = fill(body, {"REPLACE_WITH_UPLOADED_ROLE_UUID": role_id,
                       "REPLACE_WITH_TEST_VM_SPECIFICATION_UUID": vm_spec, **values})
    left = placeholders(body)
    if left and client.apply:
        raise ProvisionError("Unfilled placeholders: " + ", ".join(sorted(left)) + " (pass --set NAME=VALUE)")
    data = json.dumps(body).encode()
    note = f"create playbook {body.get('name')!r} for VM specification {vm_spec}"
    if left:
        note += "; still needs --set for " + ", ".join(sorted(left))
    return client.call("POST", "/v1/provisioning-service/ansible-playbook", note, data, "application/json")


def add_to_package(client, package, playbook, vm_spec):
    route = "/v1/content/range/packages/" + seg(package)
    current = client.call("GET", route, "read the test package", read=True)
    if current is None:
        client.out(f"[dry run] PUT {route}  add playbook {playbook}"
                   + (f" and VM specification {vm_spec}" if vm_spec else "") + ", keeping every other field")
        return None
    update = {k: current[k] for k in PACKAGE_UPDATE_FIELDS if k in current}
    for key, value in (("ansiblePlaybooks", playbook), ("vmSpecifications", vm_spec)):
        if value:
            items = list(update.get(key) or [])
            if value not in items:
                items.append(value)
            update[key] = items
    return client.call("PUT", route, "update the test package", json.dumps(update).encode(), "application/json")


def scenario_route(args):
    return f"/v1/manage/range/{seg(args.range)}/scenarios/{seg(args.scenario)}"


def main(argv=None, client=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--apply", action="store_true", help="Send the requests (default: dry run)")
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("install-lab")
    p.add_argument("--lab-dir", type=Path, required=True, help="One lab folder from lab/rangeos/build.py")
    p.add_argument("--vm-spec", required=True, help="UUID of the authorized test VM specification")
    p.add_argument("--cpe", required=True, help="UUID of the CPE entry for the guest OS")
    p.add_argument("--set", action="append", default=[], metavar="NAME=VALUE",
                   help="Fill a placeholder, e.g. REPLACE_WITH_LEARNER_ACCOUNT=learner")
    p = sub.add_parser("add-to-package")
    p.add_argument("--package", required=True)
    p.add_argument("--playbook", required=True)
    p.add_argument("--vm-spec")
    for name in ("snapshot", "restore", "export", "vm"):
        p = sub.add_parser(name)
        p.add_argument("--range", required=True)
        p.add_argument("--scenario", required=True, help="Deployed scenario ID, as --deployed --local-details shows")
        if name != "export":
            p.add_argument("--vm", required=True, help="Range VM ID")
        if name in ("restore", "export"):
            p.add_argument("--snapshot", required=True)
        if name == "export":
            p.add_argument("--image", required=True, help="New image name, without .qcow2")
        if name == "vm":
            p.add_argument("action", choices=("start", "stop"))
    args = parser.parse_args(argv)
    try:
        if client is None:
            client = Client(os.environ.get("RANGEOS_API_BASE", ""),
                            os.environ.get("RANGEOS_ACCESS_TOKEN", ""), args.apply)
        if args.command == "install-lab":
            values = dict(x.split("=", 1) for x in args.set if "=" in x)
            install_lab(client, args.lab_dir, args.vm_spec, args.cpe, values)
        elif args.command == "add-to-package":
            add_to_package(client, args.package, args.playbook, args.vm_spec)
        elif args.command == "snapshot":
            client.call("POST", scenario_route(args) + "/virtual-machine-snapshots/" + seg(args.vm),
                        "snapshot this VM (background job)")
        elif args.command == "restore":
            client.call("POST", f"{scenario_route(args)}/{seg(args.vm)}/virtual-machine-restores/{seg(args.snapshot)}",
                        "restore this VM from the snapshot")
        elif args.command == "export":
            if args.image.endswith(".qcow2"):
                raise ProvisionError("Give the image name without .qcow2")
            body = json.dumps({"virtualMachineSnapshotName": args.snapshot, "imageName": args.image}).encode()
            client.call("POST", scenario_route(args) + "/range-vm-exports",
                        f"export snapshot {args.snapshot} as image {args.image}", body, "application/json")
        elif args.command == "vm":
            client.call("POST", f"{scenario_route(args)}/range-vms/{seg(args.vm)}/{args.action}",
                        args.action + " this VM")
        if not client.apply:
            print("Dry run only. Nothing was sent. Add --apply to send these requests.")
    except (ProvisionError, OSError, ValueError) as exc:
        print("Provisioning stopped: " + str(exc), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
