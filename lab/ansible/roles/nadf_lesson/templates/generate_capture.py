#!/usr/bin/env python3
# Managed by the NADF nadf_lesson role. Records genuine loopback traffic for a
# lesson stage: starts the fixture as the fixture account, captures with
# dumpcap, runs the fixture's workload, then installs the capture read-only
# for the learner. Run as root by the role; takes one JSON argument.
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import tempfile
import time

job = json.loads(sys.argv[1])
fixture = Path(job["fixture_dir"])
out = Path(job["out"])
if out.exists() and out.stat().st_size > 0:
    print("present")
    sys.exit(0)


def as_fixture(argv):
    return ["runuser", "-u", job["service_user"], "--", "/usr/bin/python3", "-I", str(fixture / argv[0])] + argv[1:]


with tempfile.TemporaryDirectory() as scratch:
    server = subprocess.Popen(as_fixture(job["serve"]), stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                              text=True, cwd=fixture)
    capture = None
    try:
        deadline = time.monotonic() + 15
        line = ""
        while job["ready"] not in line:
            if server.poll() is not None or time.monotonic() > deadline:
                raise SystemExit("fixture did not become ready: " + line)
            line = server.stdout.readline()
        raw = Path(scratch) / "capture.pcap"
        capture = subprocess.Popen(["dumpcap", "-q", "-P", "-i", "lo", "-f", job["filter"], "-w", str(raw)],
                                   stderr=subprocess.PIPE, text=True)
        deadline = time.monotonic() + 10
        while not raw.exists():
            if capture.poll() is not None or time.monotonic() > deadline:
                raise SystemExit("capture did not start: " + (capture.stderr.read() if capture.stderr else ""))
            time.sleep(0.1)
        time.sleep(0.5)
        subprocess.run(as_fixture(job["emit"]), check=True, timeout=120, cwd=fixture,
                       stdout=subprocess.DEVNULL)
        time.sleep(1)
        capture.send_signal(signal.SIGINT)
        capture.wait(timeout=10)
        if raw.stat().st_size <= 24:
            raise SystemExit("capture holds no packets")
        tmp = out.with_name("." + out.name + ".tmp")
        shutil.copyfile(raw, tmp)
        shutil.chown(tmp, "root", job["group"])
        os.chmod(tmp, 0o640)
        os.replace(tmp, out)
    finally:
        if capture and capture.poll() is None:
            capture.kill()
        if server.poll() is None:
            server.terminate()
            try:
                server.wait(timeout=5)
            except subprocess.TimeoutExpired:
                server.kill()
print("generated")
