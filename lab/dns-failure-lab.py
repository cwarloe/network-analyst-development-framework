#!/usr/bin/env python3
"""NADF controlled DNS fault fixture. Real UDP DNS on loopback only.
Not a recursive resolver or a production DNS server. No external traffic.
Start: python3 dns-failure-lab.py serve
Check: python3 dns-failure-lab.py verify (in a separate instructor terminal)
Stop: Ctrl+C in the serving terminal.
"""
import argparse
from datetime import datetime, timezone
import ipaddress
import re
import secrets
import socket
import struct
import sys

HOST = "127.0.0.1"
DEFAULT_PORT = 1053
ZONE = "training.test."
A, AAAA, SOA = 1, 28, 6
RECORDS = {
    "portal." + ZONE: "192.0.2.10",
    "archive." + ZONE: "192.0.2.20",
    "control." + ZONE: "192.0.2.30",
}
FAIL = {"reports." + ZONE}
SILENT = {"backup." + ZONE}
# For the narrow instructor fixture: names absent from RECORDS/FAIL/SILENT
# within the zone are deliberately absent, not forwarded.


def wire_name(name):
    return b"".join(bytes([len(p)]) + p.encode("ascii")
                    for p in name.rstrip(".").split(".") if p) + b"\0"


def read_question(packet):
    if len(packet) < 17:
        raise ValueError("short DNS message")
    ident, flags, qd, an, ns, ar = struct.unpack_from("!6H", packet)
    if flags & 0x8000 or flags & 0x7800 or qd != 1 or an or ns:
        raise ValueError("unsupported DNS query")
    labels, offset = [], 12
    while True:
        if offset >= len(packet) or offset > 267:
            raise ValueError("invalid DNS name")
        count = packet[offset]
        offset += 1
        if count == 0:
            break
        if count > 63 or offset + count > len(packet):
            raise ValueError("unsupported DNS question encoding")
        label = packet[offset:offset + count].decode("ascii").lower()
        if not re.fullmatch(r"[a-z0-9_-]+", label):
            raise ValueError("unsupported lab label")
        labels.append(label)
        offset += count
    if offset + 4 > len(packet):
        raise ValueError("truncated question")
    qtype, qclass = struct.unpack_from("!2H", packet, offset)
    return ident, flags, ".".join(labels) + ".", qtype, qclass, packet[12:offset + 4]


def rr(owner, kind, ttl, data):
    return owner + struct.pack("!HHIH", kind, 1, ttl, len(data)) + data


def authority_soa():
    data = (wire_name("ns." + ZONE) + wire_name("hostmaster." + ZONE)
            + struct.pack("!5I", 1, 60, 60, 3600, 30))
    return rr(wire_name(ZONE), SOA, 30, data)


def reply(packet):
    ident, flags, name, kind, qclass, question = read_question(packet)
    answer, authority, code, aa = [], [], 0, False
    in_zone = name == ZONE or name.endswith("." + ZONE)
    if qclass != 1 or not in_zone:
        code = 5  # REFUSED, no recursion or forwarding
    elif name in SILENT:
        return None, name, kind, "intentionally no reply"
    elif name in FAIL:
        code = 2  # SERVFAIL, deliberate fault fixture
    else:
        aa = True
        if name in RECORDS and kind == A:
            answer.append(rr(b"\xc0\x0c", A, 60, ipaddress.IPv4Address(RECORDS[name]).packed))
        elif name == ZONE and kind == SOA:
            answer.append(authority_soa())
        elif name in RECORDS or name == ZONE:
            authority.append(authority_soa())  # NOERROR / no requested type
        else:
            code = 3  # NXDOMAIN
            authority.append(authority_soa())
    response_flags = 0x8000 | (flags & 0x0100) | (0x0400 if aa else 0) | code
    header = struct.pack("!6H", ident, response_flags, 1, len(answer), len(authority), 0)
    return header + question + b"".join(answer + authority), name, kind, f"rcode={code} answers={len(answer)}"


def serve(port):
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as server:
        if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
            server.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        server.bind((HOST, port))
        print(f"Controlled DNS fixture ready on UDP {HOST}:{port}; Ctrl+C to stop.", flush=True)
        while True:
            packet, peer = server.recvfrom(4096)
            try:
                response, name, kind, outcome = reply(packet)
            except (ValueError, UnicodeError, struct.error):
                continue  # reject malformed or unsupported traffic without a response
            if response is not None:
                server.sendto(response, peer)
            # Instructor evidence only; do not expose this terminal before handoff.
            print(f"{datetime.now(timezone.utc).isoformat()} {peer[0]}:{peer[1]} q={name} type={kind} {outcome}", flush=True)


def query(port, name, kind):
    ident = secrets.randbits(16)
    question = wire_name(name) + struct.pack("!2H", kind, 1)
    request = struct.pack("!6H", ident, 0, 1, 0, 0, 0) + question
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as client:
        client.settimeout(1.0)
        client.connect((HOST, port))
        client.send(request)
        try:
            response = client.recv(4096)
        except socket.timeout:
            return None
    if len(response) < 12 + len(question):
        raise ValueError("short response")
    qid, flags, qd, an, ns, ar = struct.unpack_from("!6H", response)
    if (qid != ident or not flags & 0x8000 or qd != 1
            or response[12:12+len(question)] != question):
        raise ValueError("unexpected DNS reply")
    return flags & 15, an, ns, response[12+len(question):]


def verify(port):
    # These expectations verify the environment, not a learner's performance.
    cases = [
        ("portal." + ZONE, A, (0, 1, 0)),
        ("archive." + ZONE, AAAA, (0, 0, 1)),
        ("archive." + ZONE, A, (0, 1, 0)),
        ("missing." + ZONE, A, (3, 0, 1)),
        ("reports." + ZONE, A, (2, 0, 0)),
        ("backup." + ZONE, A, None),
        ("control." + ZONE, A, (0, 1, 0)),
        ("outside.test.", A, (5, 0, 0)),
    ]
    for name, kind, expected in cases:
        result = query(port, name, kind)
        actual = result[:3] if result else None
        if actual != expected:
            raise ValueError(f"{name} type {kind}: expected {expected}, received {actual}")
        if result and result[1] == 1:
            address_rr = rr(b"\xc0\x0c", A, 60, ipaddress.IPv4Address(RECORDS[name]).packed)
            if result[3] != address_rr:
                raise ValueError("address record differs from expected")
        if result and result[2] == 1 and result[3] != authority_soa():
            raise ValueError("negative authority record differs from expected")
        print(f"Ready: {name} type {kind} -> {actual if actual else 'no UDP reply observed'}")
    print("Fixture readiness verified. Native learner tool and VM access still need their own test.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("serve", "verify"))
    parser.add_argument("--port", type=int, default=DEFAULT_PORT)
    args = parser.parse_args()
    if not 1024 <= args.port <= 65535:
        parser.error("use an unprivileged UDP port (1024–65535)")
    try:
        if args.action == "serve":
            serve(args.port)
        else:
            verify(args.port)
    except KeyboardInterrupt:
        return 0
    except (OSError, ValueError, struct.error) as exc:
        print("DNS fixture stopped: " + str(exc), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
