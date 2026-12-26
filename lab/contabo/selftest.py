#!/usr/bin/env python3
"""Check the whole NADF lab box and write a plain-text report to paste back.

  sudo nadf-lab selftest [--range] [--pages DIR] [--so USER@HOST] [--show-ips] [--force]

Checks, as the learner where it matters:
  box       Ubuntu version, NADF version, desktop on loopback only, listeners
  tools     Wireshark, tshark, dumpcap (a real loopback capture), tcpdump, dig,
            nslookup, curl, OpenSSL, Python
  lesson    calibrated-handoff through worked, guided (both phases) and
            independent stages, readiness, reset and the saved work; then an
            Episode 11 capture recorded on the box; the lesson is removed after
  pages     with --pages: every nadf-lab command in the HTML lessons matches a
            lesson and stage on this box
  range     with --range: the DNS range up, a lookup and a capture on the
            bridge, the auth-down case, no published ports (installs Docker
            and starts the range if it is not running; stops it again after)
  so        with --so: SSH and HTTPS reachable from the box and so-import-pcap
            present (read-only)

The lesson check needs an idle box: no lesson staged and an empty ~/work, or
--force. Its archives go to /var/lib/nadf/selftest-attempts, apart from real
learner work. The report holds no passwords or keys; addresses other than
loopback and the range's private network are masked unless --show-ips.
"""
import argparse
import datetime as dt
import ipaddress
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time

CONF = Path("/etc/nadf/lab.conf")
STATE = Path("/etc/nadf/lesson-state.json")
SELFTEST_ATTEMPTS = "/var/lib/nadf/selftest-attempts"
RANGE_NET = ipaddress.ip_network("172.30.53.0/24")
results = []


def conf():
    values = {"LEARNER": "analyst", "REPO": "/opt/nadf/repo"}
    if CONF.exists():
        for line in CONF.read_text().splitlines():
            if "=" in line:
                k, v = line.split("=", 1)
                values[k.strip()] = v.strip()
    return values


C = conf()
LEARNER, REPO = C["LEARNER"], C["REPO"]


def run(cmd, timeout=180, env=None, input=None):
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, env=env, input=input,
                       shell=isinstance(cmd, str))
    return p.returncode, (p.stdout + p.stderr).strip()


def learner(cmd, timeout=60):
    return run(["runuser", "-u", LEARNER, "--", "bash", "-c", cmd], timeout=timeout)


def lab(*args, timeout=900):
    env = dict(os.environ, NADF_LAB_EXTRA=f"-e nadf_lesson_attempts_dir={SELFTEST_ATTEMPTS}")
    return run(["nadf-lab", *args], timeout=timeout, env=env)


def record(section, name, ok, detail=""):
    state = "PASS" if ok is True else "FAIL" if ok is False else "SKIP"
    results.append((section, state, name, detail.splitlines()[0][:160] if detail else ""))
    print(f"{state:4}  {section:7} {name}{': ' + results[-1][3] if detail else ''}", flush=True)
    return ok


def first(text):
    return text.splitlines()[0] if text else ""


def box():
    record("box", "Ubuntu", True, first(run("lsb_release -ds")[1]) or first(Path("/etc/os-release").read_text()))
    rc, out = run(["git", "-C", REPO, "log", "-1", "--format=%h %cd", "--date=short"])
    record("box", "NADF version", rc == 0, out)
    rc, out = run("ss -ltnH")
    rdp = [l.split()[3] for l in out.splitlines() if l.split()[3].endswith(":3389")]
    if not rdp:
        record("box", "desktop (xrdp)", None, "not listening; bootstrap may have used --no-desktop")
    else:
        record("box", "desktop on loopback only", all(a.startswith(("127.0.0.1:", "[::1]:")) for a in rdp), " ".join(rdp))
    public = sorted({l.split()[3] for l in out.splitlines()
                     if not l.split()[3].startswith(("127.", "[::1]", "[::ffff:127."))
                     and not re.search(r":(22|53)$", l.split()[3])})
    record("box", "no listeners beyond SSH", not public, " ".join(public) or "only SSH (and local DNS)")
    rc, out = run("ufw status")
    record("box", "firewall", "Status: active" in out, first(out))


def tools():
    checks = [
        ("Wireshark (desktop)", "dpkg-query -W -f='${Version}' wireshark"),
        ("tshark", "tshark --version"), ("dumpcap", "dumpcap --version"),
        ("tcpdump", "tcpdump --version"), ("dig", "dig -v"), ("nslookup", "nslookup -version"),
        ("curl", "curl --version"), ("OpenSSL", "openssl version"), ("Python", "python3 --version"),
    ]
    for name, cmd in checks:
        rc, out = learner(cmd)
        ok = rc == 0 or (name == "nslookup" and "nslookup" in out)
        record("tools", name, ok, first(out))
    rc, out = learner("""set -eu; d=$(mktemp -d); dumpcap -q -i lo -f icmp -c 4 -a duration:10 -w "$d/c.pcapng" 2>/dev/null & p=$!
      sleep 1; ping -c 3 -i 0.3 127.0.0.1 >/dev/null; wait $p
      tshark -n -r "$d/c.pcapng" -Y icmp | wc -l; rm -rf "$d" """, timeout=30)
    record("tools", "learner captures without root", rc == 0 and out.strip().isdigit() and int(out.strip()) >= 2,
           f"{out.strip()} ICMP packets on lo")


def curl(port, path):
    rc, out = learner(f"curl -q --noproxy '*' --max-time 3 --http1.1 -s -o /dev/null -w '%{{http_code}}' http://127.0.0.1:{port}/{path}")
    return out.strip()[-3:]


def archives():
    p = Path(SELFTEST_ATTEMPTS)
    return sorted(p.glob("*.tar.gz")) if p.exists() else []


def lesson(force):
    work = Path(f"/home/{LEARNER}/work")
    busy = STATE.exists() or (work.exists() and any(work.iterdir()))
    if busy and not force:
        record("lesson", "lesson cycle", None, "a lesson is staged or ~/work has files; run again with --force, "
               "which archives that work first")
        return
    L = "calibrated-handoff"
    rc, out = lab("stage", L, "worked_example")
    record("lesson", "worked_example staged and ready", rc == 0 and "Ready:" in out, out)
    rc, out = lab("stage", L, "guided_practice")
    record("lesson", "guided_practice staged and ready", rc == 0 and "Ready:" in out, out)
    codes = (curl(18086, "work"), curl(18087, "work"), curl(18087, "control"))
    record("lesson", "guided, phase before: learner's curl", codes == ("000", "403", "200"), " ".join(codes))
    learner("echo 'selftest note' > ~/work/selftest-note.md")
    rc, out = lab("phase", "after")
    codes = (curl(18086, "work"), curl(18087, "work"))
    record("lesson", "guided, phase after: learner's curl", rc == 0 and codes == ("200", "403"), " ".join(codes))
    rc, out = learner("cat ~/work/selftest-note.md")
    record("lesson", "work kept across the phase change", "selftest note" in out)
    before = archives()
    rc, out = lab("stage", L, "independent_practice")
    record("lesson", "independent_practice staged and ready", rc == 0 and "Ready:" in out, out)
    new = [a for a in archives() if a not in before]
    has_note = bool(new) and "selftest-note.md" in run(["tar", "-tzf", str(new[-1])])[1]
    record("lesson", "guided work archived before the stage change", has_note, new[-1].name if new else "no archive")
    rc, out = learner("ls -A ~/work | wc -l")
    record("lesson", "work folder emptied for the new stage", out.strip() == "0")
    record("lesson", "independent, phase before: learner's curl", (curl(18086, "work"), curl(18087, "work")) == ("503", "403"))
    rc, out = learner("""set -eu; f=$(mktemp -u /tmp/selftest-XXXX.pcapng)
      dumpcap -q -i lo -f 'tcp port 18086 or tcp port 18087' -a duration:5 -w "$f" 2>/dev/null & p=$!; sleep 1
      for u in 18086/work 18087/work 18087/control; do curl -q --noproxy '*' --max-time 3 -s -o /dev/null http://127.0.0.1:$u || true; done
      wait $p; tshark -n -r "$f" -d tcp.port==18086,http -d tcp.port==18087,http -Y http.response.code -T fields -e http.response.code | sort | tr '\\n' ' '
      rm -f "$f" """, timeout=30)
    record("lesson", "learner's capture shows the HTTP responses", "503" in out and "403" in out and "200" in out, out)
    learner("echo 'second attempt' > ~/work/attempt.md")
    before = archives()
    rc, out = lab("reset")
    new = [a for a in archives() if a not in before]
    record("lesson", "reset archives the attempt", rc == 0 and bool(new) and
           "attempt.md" in run(["tar", "-tzf", str(new[-1])])[1], new[-1].name if new else out)
    rc, out = lab("verify")
    record("lesson", "verify", rc == 0 and "Ready:" in out, out)
    rc, out = lab("stage", "competing-explanations", "guided_practice")
    rc2, n = learner("tshark -n -r ~/lesson/comparison-a.pcap -d tcp.port==18088,http -Y http.request | wc -l")
    record("lesson", "Episode 11 capture recorded on the box", rc == 0 and n.strip() == "7", f"{n.strip()} HTTP requests")
    rc, out = lab("remove")
    record("lesson", "lesson removed afterwards", rc == 0 and not STATE.exists())


def pages(folder):
    if not folder:
        record("pages", "HTML commands", None, "copy the lessons-html folder to the box and pass --pages <folder>")
        return
    import yaml
    specs = {}
    for f in Path(REPO, "lab/ansible/lessons").glob("*.yml"):
        s = yaml.safe_load(f.read_text())
        specs[s["lesson"]] = s
    seen, bad = set(), []
    for page in Path(folder).rglob("*.html"):
        for lesson_name, stage in re.findall(r"nadf-lab stage ([a-z0-9-]+) ([a-z_]+)", page.read_text(errors="replace")):
            seen.add((lesson_name, stage))
            if lesson_name not in specs or stage not in specs[lesson_name]:
                bad.append(f"{page.name}: {lesson_name} {stage}")
    record("pages", f"{len(seen)} distinct nadf-lab commands match this box", bool(seen) and not bad,
           "; ".join(bad[:5]) or f"{len(specs)} lesson specs on the box")


def range_check(enabled):
    if not enabled:
        record("range", "DNS range", None, "run with --range to check it (installs Docker if missing)")
        return
    rc, out = run("docker ps --format '{{.Names}}' 2>/dev/null")
    started = "nadf-range-rs1" not in out
    if started:
        rc, out = run(["nadf-lab", "range", "up"], timeout=1800)
        record("range", "range up", rc == 0, out.splitlines()[-1] if out else "")
        if rc:
            return
    rc, out = learner("dig @172.30.53.53 +time=3 +tries=1 +short www.corp.test")
    record("range", "learner's dig through the resolver", rc == 0 and "172.30.53." in out, out.replace("\n", " "))
    rc, out = learner("""set -eu; f=$(mktemp -u /tmp/range-XXXX.pcapng)
      dumpcap -q -i nadfrange0 -f 'udp port 53' -a duration:6 -w "$f" 2>/dev/null & p=$!; sleep 1
      dig @172.30.53.53 +time=2 +tries=1 +short mail.corp.test >/dev/null || true; wait $p
      tshark -n -r "$f" -T fields -e ip.src -e ip.dst | sort -u | wc -l; rm -f "$f" """, timeout=30)
    record("range", "learner captures both lookup legs on nadfrange0", out.strip().isdigit() and int(out.strip()) >= 4,
           f"{out.strip()} distinct source/destination pairs")
    rc, out = run(["nadf-lab", "range", "case", "auth-down"], timeout=600)
    rc2, out2 = learner("dig @172.30.53.53 +time=4 +tries=1 www.corp.test 2>&1 | grep -oE 'status: [A-Z]+|timed out' | head -1")
    record("range", "auth-down: the first lookup gets no answer", rc == 0 and "timed out" in out2, out2)
    rc, out = run(["nadf-lab", "range", "case", "none"], timeout=600)
    record("range", "back to the healthy case", rc == 0)
    rc, out = run("docker ps --filter name=nadf-range --format '{{.Names}} {{.Ports}}'")
    published = [l for l in out.splitlines() if len(l.split()) > 1]
    record("range", "no container port published", rc == 0 and not published, "; ".join(published) or "none")
    rc, out = run("docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' nadf-range-ns1 nadf-range-rs1 nadf-range-ws1")
    ips = out.split()
    record("range", "containers only on the private range network",
           len(ips) == 3 and all(ipaddress.ip_address(i) in RANGE_NET for i in ips), " ".join(ips))
    if started:
        rc, out = run(["nadf-lab", "range", "down"])
        record("range", "range stopped again", rc == 0)


def so(target):
    if not target:
        record("so", "Security Onion", None, "run with --so <user>@<address> to check reachability (read-only)")
        return
    host = target.split("@")[-1]
    for port in (22, 443):
        rc, _ = run(["nc", "-z", "-w", "5", host, str(port)])
        record("so", f"TCP {port} reachable from the box", rc == 0)
    rc, out = run(["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=8", "-o", "StrictHostKeyChecking=accept-new",
                   target, "command -v so-import-pcap"], timeout=30)
    record("so", "SSH from the box and so-import-pcap present", rc == 0 and "so-import-pcap" in out,
           out if rc else first(out))


def mask(text, show):
    if show:
        return text
    def repl(m):
        try:
            ip = ipaddress.ip_address(m.group(0))
        except ValueError:
            return m.group(0)
        return m.group(0) if (ip.is_loopback or ip in RANGE_NET) else "x.x.x.x"
    return re.sub(r"\b\d{1,3}(?:\.\d{1,3}){3}\b", repl, text)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--range", action="store_true")
    p.add_argument("--pages", type=Path)
    p.add_argument("--so")
    p.add_argument("--show-ips", action="store_true")
    p.add_argument("--force", action="store_true")
    a = p.parse_args()
    if os.geteuid() != 0:
        sys.exit("Run with sudo: sudo nadf-lab selftest")
    started = dt.datetime.now(dt.timezone.utc)
    steps = (("box", box), ("tools", tools), ("lesson", lambda: lesson(a.force)), ("pages", lambda: pages(a.pages)),
             ("range", lambda: range_check(a.range)), ("so", lambda: so(a.so)))
    for name, step in steps:
        try:
            step()
        except Exception as exc:  # keep going; report the step that broke
            record(name, "unexpected error", False, f"{type(exc).__name__}: {exc}")
    counts = {s: sum(1 for r in results if r[1] == s) for s in ("PASS", "FAIL", "SKIP")}
    lines = [f"NADF lab box self-test, {started:%Y-%m-%d %H:%M} UTC",
             f"{counts['PASS']} passed, {counts['FAIL']} failed, {counts['SKIP']} skipped", ""]
    lines += [f"{s:4}  {sec:7} {name}{': ' + d if d else ''}" for sec, s, name, d in results]
    report = mask("\n".join(lines) + "\n", a.show_ips)
    out = Path(f"/root/nadf-selftest-{started:%Y%m%dT%H%M%SZ}.txt")
    out.write_text(report)
    os.chmod(out, 0o600)
    print("\n" + report + f"\nReport saved to {out}. Paste it back as it is.")
    return 1 if counts["FAIL"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
