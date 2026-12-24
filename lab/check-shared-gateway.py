#!/usr/bin/env python3
"""Validate the generated gateway PCAP with native dissectors, not projected logs."""
import argparse
from collections import Counter
import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
GATEWAY = "198.51.100.40"
CLIENT, RESOLVER = "192.0.2.10", "192.0.2.53"
NAMES = {n + ".training.test" for n in ("directory", "portal", "audit", "reports", "archive")}
TLS_NAMES = {"portal.training.test", "archive.training.test"}
HTTP_RESULTS = {("directory.training.test", "/health", "200"),
                ("reports.training.test", "/quarterly", "403")}


def validator():
    spec = importlib.util.spec_from_file_location("gate", HERE / "validate-captures.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def run(args, **kwargs):
    return subprocess.run(args, check=True, capture_output=True, text=True,
                          timeout=60, **kwargs).stdout


def packets(cap):
    gate = validator()
    problems = gate.check_checksums(str(cap)) + gate.check_tshark(str(cap), ["dns", "tcp", "http", "tls"])
    assert not problems, problems

    def rows(filt, *fields):
        args = ["tshark", "-n", "-r", str(cap), "-o", "tls.keylog_file:/dev/null",
                "-Y", filt, "-T", "fields"]
        for f in fields:
            args.extend(["-e", f])
        return [tuple(line.split("\t")) for line in run(args).splitlines()]

    assert Counter(rows("dns.flags.response == 0", "dns.qry.name")) == Counter((n,) for n in NAMES)
    assert Counter(rows("dns.flags.response == 1", "dns.qry.name", "dns.a", "dns.flags.rcode")) == Counter(
        (n, GATEWAY, "0") for n in NAMES)
    req = {stream: (host, uri) for stream, host, uri in rows("http.request", "tcp.stream", "http.host", "http.request.uri")}
    resp = {stream: status for stream, status in rows("http.response", "tcp.stream", "http.response.code")}
    assert {(host, uri, resp[stream]) for stream, (host, uri) in req.items()} == HTTP_RESULTS
    assert Counter(rows("tls.handshake.type == 1", "tls.handshake.extensions_server_name")) == Counter((n,) for n in TLS_NAMES)
    assert not rows("tcp.port == 443 && http", "frame.number")
    syns = rows("tcp.flags.syn == 1 && tcp.flags.ack == 0", "ip.src", "ip.dst", "tcp.dstport")
    assert Counter(syns) == Counter({(CLIENT, GATEWAY, "80"): 2, (CLIENT, GATEWAY, "443"): 2})
    interval = rows("frame", "frame.time_epoch")
    print(f"CAPTURE_INTERVAL {interval[0][0]} {interval[-1][0]}; frames={len(interval)}")
    print("Native packets: five DNS queries/replies, four TCP initiations to one address, "
          "two clear HTTP statuses (200/403), two distinct TLS names, no readable HTTPS status.")


def zeek(cap):
    binary = validator().find_zeek()
    if not binary:
        raise RuntimeError("Zeek not installed")
    with tempfile.TemporaryDirectory() as d:
        run([binary, "-r", str(cap.resolve()), "LogAscii::use_json=T"], cwd=d)

        def logs(name):
            return [json.loads(line) for line in (Path(d) / (name + ".log")).read_text().splitlines()]

        conns = logs("conn")
        dns, http, tls = logs("dns"), logs("http"), logs("ssl")
        assert len(dns) == 5 and {r["query"] for r in dns} == NAMES, dns
        assert all(r["answers"] == [GATEWAY] and r["rcode_name"] == "NOERROR" for r in dns), dns
        assert len(http) == 2 and {(r["host"], r["uri"], str(r["status_code"])) for r in http} == HTTP_RESULTS, http
        assert len(tls) == 2 and {r["server_name"] for r in tls} == TLS_NAMES, tls
        byuid = {r["uid"]: r for r in conns}
        assert len(conns) == 9 and len(byuid) == 9, conns
        assert len({r["uid"] for r in dns + http + tls}) == 9
        for rec, ip, port in [(r, RESOLVER, 53) for r in dns] + [(r, GATEWAY, 80) for r in http] + [(r, GATEWAY, 443) for r in tls]:
            conn = byuid[rec["uid"]]
            for row in (rec, conn):
                assert row["id.orig_h"] == CLIENT and row["id.resp_h"] == ip and row["id.resp_p"] == port, row
            assert rec["id.orig_p"] == conn["id.orig_p"], (rec, conn)
        print("Native Zeek: 9 conn, 5 dns, 2 http, 2 ssl; each protocol row joins its own "
              "connection by UID and tuple. DNS and later TCP flows have different UIDs.")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("capture", type=Path)
    p.add_argument("--mode", choices=("packets", "zeek", "both"), default="both")
    a = p.parse_args()
    if a.mode in ("packets", "both"):
        packets(a.capture)
    if a.mode in ("zeek", "both"):
        zeek(a.capture)
