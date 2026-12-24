#!/usr/bin/env python3
"""Check generated DNS range captures against what each case must show.

The pcap is the source of truth: this reads it with tshark and fails if a
capture does not contain the evidence its case is supposed to teach. With
--write-keys it also writes one instructor key per capture: the case, what
failed, the display filters that show it, and the counts and first frames
measured in that file. Keys are instructor material; keep them from learners.

    python3 lab/capture/check-dns-range-captures.py assets/pcaps/dns-range [--write-keys DIR]
"""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys

NS1, RS, WEB = "172.30.54.10", "172.30.54.53", "172.30.54.80"
CLIENTS = {"172.30.54.101", "172.30.54.102", "172.30.54.103"}
LAME = "172.30.54.101"
CODES = {"k7": "none", "m2": "auth-down", "q9": "blocked-path", "t4": "lame-delegation",
         "w5": "missing-record"}
FIELDS = ["frame.number", "frame.protocols", "ip.src", "ip.dst", "udp.srcport", "udp.dstport",
          "dns.id", "dns.flags.response", "dns.flags.rcode", "dns.qry.name", "dns.count.auth_rr", "dns.count.answers", "dns.flags.authoritative",
          "icmp.type", "icmp.code", "http.request.uri"]

CASE_TEXT = {
    "none": ("Nothing failed. Ordinary lookups, answered.",
             "dns.flags.rcode == 2  (expect none)"),
    "auth-down": ("The authoritative server ns1 is not running DNS. The resolver's queries to it get ICMP "
                  "port unreachable, so clients get no reply while it retries, then SERVFAIL for every corp.test name.",
                  f"icmp.type == 3 && icmp.code == 3 && ip.src == {NS1};  dns.flags.rcode == 2"),
    "blocked-path": ("The resolver's own DNS traffic to ns1 is dropped on the resolver host. No query to ns1 "
                     "reaches the wire; the local drop makes each send fail at once, so clients get SERVFAIL "
                     "immediately rather than silence. ns1 itself is fine.",
                     f"ip.src == {RS} && ip.dst == {NS1} && dns  (expect none);  dns.flags.rcode == 2"),
    "lame-delegation": ("branch.corp.test is delegated to an address with no DNS server. Only names under "
                        "branch fail; ns1 answers with the referral and the delegated address returns ICMP port unreachable.",
                        f'dns.qry.name contains "branch" && dns.flags.rcode == 2;  icmp.type == 3 && ip.src == {LAME}'),
    "missing-record": ("A workstation application looks up a misspelled name, inventroy.corp.test, which does "
                       "not exist. Everything else is healthy.",
                       'dns.qry.name == "inventroy.corp.test" && dns.flags.rcode == 3'),
}


def rows(pcap):
    cmd = ["tshark", "-r", str(pcap), "-T", "fields", "-E", "separator=\t", "-E", "occurrence=f"]
    for f in FIELDS:
        cmd += ["-e", f]
    out = subprocess.run(cmd, capture_output=True, text=True, check=True).stdout
    for line in out.splitlines():
        yield dict(zip(FIELDS, line.split("\t")))


def facts(pcap):
    f = {"servfail_names": set(), "nxdomain_names": set(), "rcodes": {}, "first": {}}
    counts = dict.fromkeys(["client_queries", "client_unanswered", "rs_to_ns1", "ns1_answers",
                            "ns1_referrals", "rs_to_lame", "icmp_unreach_ns1", "icmp_unreach_lame",
                            "http_requests", "sample_downloads", "ntp", "icmp_echo", "inventroy_queries", "wpad_queries"], 0)
    asked = {}
    for r in rows(pcap):
        n, src, dst = int(r["frame.number"]), r["ip.src"], r["ip.dst"]
        protos = r["frame.protocols"].split(":")
        mark = lambda key: f["first"].setdefault(key, n)
        if "icmp" in protos and r["icmp.type"] == "3" and r["icmp.code"] == "3" and dst == RS:
            if src == NS1:
                counts["icmp_unreach_ns1"] += 1; mark("icmp_unreach_ns1")
            if src == LAME:
                counts["icmp_unreach_lame"] += 1; mark("icmp_unreach_lame")
            continue
        if "icmp" in protos and r["icmp.type"] in ("0", "8"):
            counts["icmp_echo"] += 1
        if "ntp" in protos:
            counts["ntp"] += 1
        if r["http.request.uri"]:
            counts["http_requests"] += 1
            if "nadf-lab-sample" in r["http.request.uri"]:
                counts["sample_downloads"] += 1; mark("sample_download")
        if "dns" not in protos:
            continue
        name, resp = r["dns.qry.name"], r["dns.flags.response"] in ("1", "True")
        if src in CLIENTS and dst == RS and not resp:
            counts["client_queries"] += 1
            asked[(src, r["udp.srcport"], r["dns.id"])] = n
            if name == "inventroy.corp.test":
                counts["inventroy_queries"] += 1
            if name == "wpad.corp.test":
                counts["wpad_queries"] += 1
        elif src == RS and dst in CLIENTS and resp:
            asked.pop((dst, r["udp.dstport"], r["dns.id"]), None)
            code = r["dns.flags.rcode"]
            f["rcodes"][code] = f["rcodes"].get(code, 0) + 1
            if code == "2":
                f["servfail_names"].add(name); mark("servfail")
            if code == "3":
                f["nxdomain_names"].add(name)
                if name == "inventroy.corp.test":
                    mark("inventroy_nxdomain")
        elif src == RS and dst == NS1 and not resp:
            counts["rs_to_ns1"] += 1
        elif src == NS1 and dst == RS and resp:
            counts["ns1_answers"] += 1
            referral = (r["dns.count.answers"] == "0" and r["dns.count.auth_rr"] not in ("", "0")
                        and r["dns.flags.authoritative"] in ("0", "False"))
            if name.endswith("branch.corp.test") and referral:
                counts["ns1_referrals"] += 1; mark("ns1_referral")
        elif src == RS and dst == LAME and not resp:
            counts["rs_to_lame"] += 1; mark("rs_to_lame")
    counts["client_unanswered"] = len(asked)
    if asked:
        f["first"]["client_unanswered"] = min(asked.values())
    f.update(counts)
    return f


def check(case, level, f):
    problems = []
    need = lambda cond, text: problems.append(text) if not cond else None
    corp = {n for n in f["servfail_names"] if n.endswith("corp.test")}
    need(f["client_queries"] > 0, "no client DNS queries")
    if level >= 2:
        need(f["ntp"] > 0, "level 2+ noise (NTP) missing")
        # Web visits start with a lookup, so in the two outage cases they never happen.
        if case not in ("auth-down", "blocked-path"):
            need(f["http_requests"] > 0, "level 2+ noise (web visits) missing")
    if level >= 3:
        need(f["icmp_echo"] > 0 and f["wpad_queries"] > 0, "level 3 noise (ping, wpad lookups) missing")
    if case in ("none", "missing-record"):
        need(not corp, f"unexpected SERVFAIL for {sorted(corp)}")
        need(f["ns1_answers"] > 0, "no authoritative answers from ns1")
    if case == "auth-down":
        need(corp, "no SERVFAIL"); need(f["icmp_unreach_ns1"] > 0, "no ICMP unreachable from ns1")
        need(f["ns1_answers"] == 0, "ns1 answered DNS")
    if case == "blocked-path":
        need(corp, "no SERVFAIL"); need(f["rs_to_ns1"] == 0, "resolver queries to ns1 reached the wire")
        need(f["icmp_unreach_ns1"] == 0, "ICMP from ns1 present")
    if case == "lame-delegation":
        need(corp and all("branch" in n for n in corp), f"SERVFAIL not limited to branch: {sorted(corp)}")
        need(f["ns1_referrals"] > 0, "no referral for branch from ns1")
        need(f["icmp_unreach_lame"] > 0 or f["rs_to_lame"] > 0, "no queries to the delegated address")
    if case == "missing-record":
        need("inventroy.corp.test" in f["nxdomain_names"], "no NXDOMAIN for inventroy.corp.test")
    return problems


def key(pcap, case, level, f):
    what, filters = CASE_TEXT[case]
    return {
        "capture": pcap.name, "case": case, "noise_level": level,
        "what_failed": what, "display_filters": filters,
        "counts": {k: f[k] for k in ("client_queries", "client_unanswered", "rs_to_ns1", "ns1_answers",
                                     "ns1_referrals", "rs_to_lame", "icmp_unreach_ns1", "icmp_unreach_lame",
                                     "http_requests", "sample_downloads", "ntp", "icmp_echo")},
        "resolver_rcodes_to_clients": {{"0": "NOERROR", "2": "SERVFAIL", "3": "NXDOMAIN", "5": "REFUSED"}.get(k, k): v
                                       for k, v in sorted(f["rcodes"].items())},
        "servfail_names": sorted(f["servfail_names"]), "nxdomain_names": sorted(f["nxdomain_names"]),
        "first_frames": f["first"],
        "addresses": {"ns1": NS1, "resolver": RS, "web": WEB, "workstations": sorted(CLIENTS)},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--write-keys", type=Path)
    args = parser.parse_args()
    caps = sorted(args.directory.glob("dns-range-l*-*.pcap"))
    if not caps:
        sys.exit("no dns-range captures in " + str(args.directory))
    failed = False
    for pcap in caps:
        m = re.fullmatch(r"dns-range-l([123])-([a-z0-9]+)\.pcap", pcap.name)
        if not m or m.group(2) not in CODES:
            print(f"{pcap.name}: unknown name"); failed = True; continue
        level, case = int(m.group(1)), CODES[m.group(2)]
        f = facts(pcap)
        problems = check(case, level, f)
        failed |= bool(problems)
        print(f"{'FAIL' if problems else 'ok  '}  {pcap.name}  ({case}, level {level}): "
              f"{f['client_queries']} client queries, {f['client_unanswered']} unanswered, "
              f"SERVFAIL {f['rcodes'].get('2', 0)}, NXDOMAIN {f['rcodes'].get('3', 0)}")
        for p in problems:
            print("      - " + p)
        if args.write_keys:
            args.write_keys.mkdir(parents=True, exist_ok=True)
            (args.write_keys / (pcap.stem + ".key.json")).write_text(
                json.dumps(key(pcap, case, level, f), indent=2) + "\n")
    print("FAILED" if failed else "all captures show their case")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
