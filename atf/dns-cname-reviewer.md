# DNS CNAME pilot — mentor companion (spoilers)

For [the CNAME transaction exercise](dns-cname.md). Keep the contrast and independent lab answers separate from the learner until their first prediction or handoff is preserved. Use the existing [NADF mentor](../lessons/mentor.md) and [tutor instructions](../TUTOR.md); no new scoring system or simulated SOC.

## Evidence provenance and limitations

All packet values below were decoded directly from the committed `assets/pcaps/03-dns.pcap` (2,032 bytes; Git blob SHA `bd9d3f397096be8a31e069aad8b4df95888e79f0`). This file contains 16 UDP DNS frames, eight query/reply exchanges, with one observed client and resolver. Capture dates, names and addresses are historical lab traffic, not claims about current services. No application connection is present in this capture.

The 2026-12-17 pilot check retrieved the repository's bytes and decoded Ethernet/IPv4/UDP/DNS headers and answer records, including DNS name compression, directly. It did not rerun Wireshark/tshark or Zeek in the authoring environment; the capture is reused unchanged from the repository. Live Security Onion 3.4.0 import for this particular file is still pending. The field names follow [the documented mapping](../lessons/field-names.md); the projected values are expectations, not actual sensor exports. Do not promise a specific displayed row count, UID, field order, PCAP action or application connection.

## Guided contrast answer

The learner should be able to predict the request from the response, then verify it.

```text
Frame 3 — 2026-08-19 05:06:30.894459 UTC
UDP 192.0.2.2:57856 -> 1.1.1.1:53
DNS ID 0xdd00; QR=0; question en.wikipedia.org; type A
```

Frame 4 matches its tuple (reversed), transaction ID and question with QR=1 and NOERROR. The response's observed answer chain is:

- `en.wikipedia.org` CNAME `dyna.wikimedia.org` (TTL 11342 seconds).
- `dyna.wikimedia.org` A `208.80.153.224` (TTL 180 seconds).

If the client actually initiates a new connection using the returned address, look for activity from 192.0.2.2 to 208.80.153.224. Depending on application intent, transport and port may vary; DNS alone does not supply them. Neither an application connection, application/process identity nor authorization is established here. An existing connection, caching, another address or no subsequent activity may explain what a broader sensor observes.

## Independent lab expected evidence

### Packet evidence — observed

```text
Frame 9 — 2026-08-19 05:06:32.162449 UTC
UDP 192.0.2.2:32796 -> 1.1.1.1:53
DNS ID 0x2e50 (11856 decimal); QR=0; question outlook.office365.com A

Frame 10 — 2026-08-19 05:06:32.176745 UTC
UDP 1.1.1.1:53 -> 192.0.2.2:32796
DNS ID 0x2e50; QR=1; RCODE=NOERROR; same question
```

There are eight answer records, four CNAMEs followed by four A records with the same final owner. Case of DNS names is not a meaningful difference.

| Owner | Type | TTL at observation (s) | Data |
|---|---|---:|---|
| outlook.office365.com | CNAME | 289 | outlook.cloud.microsoft |
| outlook.cloud.microsoft | CNAME | 286 | acdcatm.outlook.mira.tm.svc.cloud.microsoft |
| acdcatm.outlook.mira.tm.svc.cloud.microsoft | CNAME | 60 | outlook.ms-acdc.office.com |
| outlook.ms-acdc.office.com | CNAME | 58 | MDW-efz.ms-acdc.office.com |
| MDW-efz.ms-acdc.office.com | A | 8 | 52.96.164.146 |
| MDW-efz.ms-acdc.office.com | A | 8 | 52.96.79.50 |
| MDW-efz.ms-acdc.office.com | A | 8 | 52.96.164.130 |
| MDW-efz.ms-acdc.office.com | A | 8 | 52.96.79.146 |

The client queried one A question. It received four intermediate alias records and four IPv4 address records in one answer. There is no evidence it separately queried each target or selected any specific address. The observed TTLs differ across records; the returned addresses may cease to be reusable earlier than the aliases. The capture cannot establish why particular TTLs were set.

### Expected indexed view — verify on the learner's actual import

Use `source.ip:192.0.2.2`, `source.port:32796`, `destination.ip:1.1.1.1`, `destination.port:53`, `dns.query.name:outlook.office365.com`, `dns.query.type_name:A`, `dns.response.code_name:NOERROR` and inspect answer/TTL/resolved-IP fields if present. The transaction ID may be displayed in a different representation. Four addresses are packet-derived expectations for the resolved-IP field, not promised output. The flattened answers do not prove each owner's record type; the packets do.

If a UID pivot returns a related `zeek.conn` event, its tuple should describe the exchange with the DNS resolver. A separate search for application traffic would seek connections from the client to any of the four candidate addresses around and after the observed response (with a time window fitting observation, TTLs, application behavior and sensor coverage). An example broader search pattern, not an instruction to remove the current import scope when analyzing this training capture:

```text
event.dataset:zeek.conn AND source.ip:192.0.2.2 AND
(destination.ip:52.96.164.146 OR destination.ip:52.96.79.50 OR
 destination.ip:52.96.164.130 OR destination.ip:52.96.79.146)
```

Use the appropriate authorized wider evidence source and absolute time range. This DNS-only file cannot supply a matching application flow. Even a later connection to a shared address does not by itself identify the hostname; relevant corroboration could include endpoint resolver/application records, visible TLS hostname evidence where available, or other authorized service/context records. A canonical name that differs from the original name or several short-lived addresses can reflect ordinary service infrastructure; ownership and authorization cannot be established from the name string alone.

A defensible bounded handoff might say:

> At 05:06:32 UTC in the training capture, the client queried its resolver for outlook.office365.com (frames 9–10). The matched response returned a chain of four aliases and four IPv4 addresses at the final owner, each with an observed 8-second TTL. This establishes the resolver's answer, not which address the application used. The capture contains no application traffic. I would check a broader authorized connection record around that time for the client and all four candidate addresses, then seek independent evidence tying any flow to the application before judging the destination.

The learner may use a different defensible order or phrasing. They need not reproduce this example.

## Feedback that targets the reasoning

Read their first prediction and handoff before offering the answer. If a learner asks a factual definition or is stuck on Hunt syntax, explain it directly using a different example where practical. Keep assistance visible in their own note.

| What the learner's work shows | Useful intervention |
|---|---|
| Treats the resolver address as the resolved service | Ask them to distinguish the destination of the DNS packet from the address in the answer. |
| Matches only on the transaction ID | Ask how repeated IDs across clients or ports could produce a false match; request a tuple, question and timing check. |
| Calls every answer an IP or skips the intermediate aliases | Ask them to show the owner, type and data of each record, using the packet if the indexed list is insufficient. |
| Treats all TTLs as one value | Ask them to compare the remaining TTLs of the alias and address; distinguish possible cache reuse from proof of use. |
| Claims the client connected or that a different name is malicious | Ask for the separate evidence that supports that conclusion, and a plausible normal explanation. |
| Can't find the Hunt event | Help check import scope, original absolute time, dataset and actual fields before interpreting an empty search. |
| Produces a bounded and evidence-linked note | Acknowledge the specific sound reasoning; do not invent a gap to extend the session. |

Preserve their first and revised work privately. Ask what changed and why; if prior exposure or coaching occurred, record it without grading. If running a real learner trial, use [the existing run-record guidance](../lessons/run-records.md) and do not save any personal learner data in the public repo. The current pilot has no human trial or live import validation.
