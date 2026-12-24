# D1 — Native-tool reviewer guide (withhold until first submissions)

Use for [D1.1](dns-resolution-vs-connection.md), [D1.2](dns-pair-exchange.md) and [D1.3](dns-alias-addresses.md). Inspect work products and learner reasoning; do not equate Moodle completion, opening a console or reading a slide with performance.

## Instructor readiness

- D1.1: start the known [loopback DNS fixture](../lab/README.md#run-the-controlled-dns-failure-lab) and run its readiness check. Verify the learner's actual native DNS client and Wireshark permissions on the assigned VM. Capture only the assigned port and confirm DNS dissection (Decode As if necessary). Remove temporary capture/mapping state; keep the fixture source and reviewer guide outside the learner view. Windows nslookup may issue extra queries; match the assigned name.
- D1.2/1.3: stage `03-dns.pcap` unchanged. SHA256 `40fb8f26ecba79a85d6f2e5091a6fc36f392f64330ccebf599aa428a4c0b5000`. Verify Wireshark opens it, the DNS filter works, and the learner can save their own work. No internet lookup or public address probing is needed.
- The actual fixture and capture bytes have been checked in authoring; native Wireshark capture on the target VM and the learner-context deployment/lesson trial are pending. Do not mark these activities ready until the checks above succeed.

## D1.1 — Expected evidence and feedback

The actual controlled A response for portal is `192.0.2.10`; archive is `192.0.2.20`. Both return NOERROR. Frame numbers, IDs and timing depend on the live observation. Require actual request/response evidence in the learner's own PCAPNG, not a copy of the worked values. The fixture does not run an application at either documentation address. Ask: "If I showed you an authorized HTTP 503 from the actual service endpoint, what new observation would that establish, and what would it not establish?" A service responding with an error is different evidence from a DNS reply; it does not prove all functionality is healthy. This is a hypothetical feedback prompt, not a live observation.

## D1.2 — Expected evidence

Times here are UTC, 2026-08-19, hour 05:06. All requests are from 192.0.2.2 to 1.1.1.1 UDP/53; replies reverse the endpoints.

| Pair | Type | Client port | ID | Request | Reply | Elapsed |
|---|---|---:|---|---|---|---:|
| 5/6 | A | 48078 | 0xbcb5 | 31.314646 | 31.329106 | 14.460 ms |
| 7/8 | AAAA | 58573 | 0x5473 | 31.729700 | 31.761868 | 32.168 ms |
| 9/10 | A | 32796 | 0x2e50 | 32.162449 | 32.176745 | 14.296 ms |

All three replies have NOERROR. Inspect how the learner matched packets rather than merely accepted adjacent frames. Give a brief feedback question: "What if the same transaction ID appeared on a different UDP source port?" The learner should require the corresponding tuple, question and timing rather than ID alone. Accept appropriate display rounding and units, not a time difference off by orders of magnitude.

## D1.3 — Expected evidence

Frame 2: the worked CNAME and A chain is as written in the learner lesson. Frame 6: two A addresses, `104.20.23.154` and `172.66.147.243`. Frame 8: two AAAA addresses, `2606:4700:10::6814:179a` and `2606:4700:10::ac42:93f3`.

Frame 10: `outlook.office365.com → outlook.cloud.microsoft → acdcatm.outlook.mira.tm.svc.cloud.microsoft → outlook.ms-acdc.office.com → MDW-efz.ms-acdc.office.com`, then four A addresses: `52.96.164.146`, `52.96.79.50`, `52.96.164.130`, `52.96.79.146`. Case differences in names are not meaningful. See the [ATF reviewer](../atf/dns-cname-reviewer.md) for the full original record provenance. DNS has not demonstrated communication to any of those four addresses.

Ask: "Suppose you later find a connection from that client to just one of the returned IPs. What can you now say, and what remains uncertain?" Correlation supports a candidate path but does not by itself prove that the DNS reply caused the connection or establish application identity, legitimacy or user intent.

## Later practice and release

Use distinct approved data for delayed unassisted practice; record actual prior exposure and help. D1 and D2 deliberately share the DNS capture for increasingly complex guided practice. This is not independent unfamiliar transfer across the whole sequence. Do not claim a validated proficiency level until learner trials establish it. Keep reviewer materials outside the learner package.
