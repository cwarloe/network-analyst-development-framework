# Investigation 07 — Reviewer companion (spoilers)

For [the learner assignment](07-outbound-investigation.md). Do not share this file before the initial handoff. The supplemental records are fictional instructional context, not actual ingested endpoint records.

## Technical evidence and boundaries

The actual Git blob for [07-suspicious.pcap](../assets/pcaps/07-suspicious.pcap) is 632c9a3a04a2c0fb98542ecd586fe6ceddda762a. Inspection of its complete PCAP records and Ethernet/IPv4 headers on 2026-12-03 found 98,389 bytes, 298 packets, first and last UTC 2026-08-19 05:50:07.693 and 05:50:52.593 (44.90 seconds). This corrects the old description of an hour and 500+ packets. Earlier native Zeek/Wireshark validation is documented in the [capture lab](../lab/README.md).

| Direct packet observation | Interpretation limit |
|---|---|
| 11 HTTP GET request lines to 198.51.100.60; 9 to .70 | Polling patterns do not prove authorization or malicious intent. |
| 40 client UDP packets to .80:53 and 40 reverse | Inspect parsed DNS records; packet counts are not indexed document counts. |
| One HTTP POST request line to .90 | Outbound request, not proof of data theft, business purpose, or receipt. |
| Initial client traffic from 192.0.2.10 | No peer population in the file; cannot establish rarity. |

### Pending live verification on Security Onion 3.4.0

Use this case's own result link and absolute range. Try the following proposed OQL searches individually and record the actual dataset names, counts, fields and pivot results.

```text
import.id:"<IMPORT_ID>" | groupby event.dataset
import.id:"<IMPORT_ID>" AND event.dataset:zeek.conn | groupby destination.ip
import.id:"<IMPORT_ID>" AND event.dataset:zeek.http | groupby destination.ip http.virtual_host
import.id:"<IMPORT_ID>" AND event.dataset:zeek.dns | groupby dns.query.type_name
import.id:"<IMPORT_ID>" AND log.id.uid:"<ZEEK_UID>"
```

Use the datasets your first search returns. Check `source.ip`, `destination.ip`, `log.id.uid` and timestamps in individual events before comparing timing or linking records. Depending on the dataset, inspect `http.method`, `http.uri`, `http.request.body.length`, `dns.query.name`, `dns.answers.name`, and directional bytes. Confirm a same-flow UID pivot and PCAP availability. See the [field mappings](field-names.md) and the [prior Zeek summaries](07-when-its-suspicious.md#start-in-the-log) for comparison. Sensor output can differ from packet counts. There is no expected Suricata alert count.

A signed binary does not establish authorization, and a shared domain does not establish a shared process. Unique DNS names do not establish an authoritative query, and counters need known semantics before they can support a claim about session age.

## Supplemental evidence — release when reasonably requested

All records below are authored fictional operational responses. They should be attributed to their source; they do not change the PCAP.

- **R1, service owner:** Endpoint Operations confirms the documented update agent uses updates.harrowmere-group.example and /hb. This supports a legitimate explanation; installation alone does not prove which process generated the observed traffic.
- **R2, peer coverage:** Network Operations cannot produce a comparable peer dataset in the current review window; its available sensor covers only WS-10 in the supplied excerpt. No prevalence estimate is defensible. Ask for an equivalent observation window and comparable workgroup.
- **R3, business owner:** Procurement reports a pilot telemetry vendor using cdn-metrics.example. The pilot covers diagnostics, not arbitrary transfers of business files; a current WS-10 enrollment list is unavailable. Vendor authorization does not establish this process or transfer was authorized.
- **R4, endpoint response:** Endpoint Operations reports the collection agent was not collecting process-to-network events during the excerpt. There is no reliable originating-process attribution. They can collect current process evidence under an approved investigation but cannot retrospectively fill the gap.
- **R5, service/vendor follow-up:** The vendor says its protocol can use periodic HTTPS/HTTP health checks and TXT acknowledgments; the request ID and server counter semantics in the capture cannot be verified by the vendor from these records. The uploaded material and receipt remain unconfirmed. The shift lead can request enrollment/configuration records and relevant application logs; escalation decisions should reflect the unresolved exposure.

Release R1–R5 in response to questions, not in a fixed sequence. If asked for unsupported evidence, say unavailable and explain what source could establish it. Never invent additional log results. Reasonable alternatives include an authorized diagnostic mechanism, unauthorized execution of otherwise legitimate software, and a concerning unauthorized channel. The case intentionally does not establish a final attribution or confirmed intrusion. Escalation for further investigation can be justified; unconditional clearance or emergency isolation requires a defensible reason beyond a shape or vendor name.

## Individual feedback

Read the initial handoff first. Ask 1–3 questions tied to actual assertions, field values or omissions. Examples: if the learner asserts recurrence proves C2, ask what legitimate process could produce similar timing; if they assert approved domain proves safety, ask what connects the observed flow to a particular authorized process; if they infer rarity, ask which peers and window were observed. If the learner has already handled these issues, do not repeat them. Distinguish missing technical knowledge, mistaken model, weak investigative strategy, tool friction and unsupported communication. Give precise corrections only after the learner has a chance to respond; request a revised handoff. Preserve first and revised work, evidence and use of assistance. Do not score or claim validated competence. Use descriptive EF1–8 evidence from [the evidence model](../docs/evidence-model.md).

For worked instruction, compare the learner's investigation against the existing Lesson 07 explanation after their first attempt. For independent work, normal references remain available but withhold case-specific hints. For delayed transfer, use the separate capture in the learner assignment, record prior exposure, and compare actual work products. The two captures are not matched difficulty and neither is authentic adversary traffic. In a live check, record query text, original time range, returned dataset names, the fields present in each expanded record, and any pivot that fails. A learner trial has yet to be run.
