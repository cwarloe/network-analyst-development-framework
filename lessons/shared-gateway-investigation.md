# One address, several services

**Shift assignment:** A service desk analyst reports that a workstation accessed five applications on a shared gateway. Their supporting evidence is five DNS answers pointing to the same IP and traffic to that address. They want to close five service tickets as "successful access." Your lead wants to know which claims the observed traffic actually supports and which require endpoint or application evidence.

The ticket context is fictional. The supplied packet capture contains real, isolated lab exchanges with packet headers mapped offline to documentation IPs and standard ports. Do not contact the documentation addresses or the training names; everything you need is in the capture.

**Outcome:** Given a scoped import, connect DNS, connection and application-layer records to their actual packet evidence, distinguish same-flow joins from cross-flow hypotheses, and communicate a defensible service-specific conclusion. Practice targets OC-2/4, OE-2/3/4, IR-2/3/5, JU-1/2, CT-1 and LR-1/2; see [capability model](../docs/capability-model.md). Allow about 45 minutes (untested estimate).

**Requires:** an authorized Security Onion 3.4.0 Import lab, Hunt and Wireshark. Know how to [work an import](security-onion-groupby-primer.md) and [compare TLS visibility](tls-live-visibility.md). Your instructor must first verify this import's actual Search/Hunt field availability; native Zeek results are not proof of live indexing.

## Starting evidence

- [shared-gateway.pcap](../assets/pcaps/shared-gateway.pcap) is a new case, separate from the DNS capstone, application-failure and live layered troubleshooting cases.
- Workstation `192.0.2.10`, assigned resolver `192.0.2.53`, service gateway `198.51.100.40`.
- Five service names: `directory.training.test`, `portal.training.test`, `audit.training.test`, `reports.training.test`, `archive.training.test`.
- Original capture interval: **2026-12-24 08:07:40.411–08:07:41.127 UTC**. Set the absolute Hunt range to 08:07:39–08:07:43 UTC to include the full exchange. This bounded client-side reconstruction does not show other hosts, historical sessions, endpoint processes or the gateway's application logs. It does not establish OS resolver selection; the lab issued explicit queries and separately addressed the services.

Import this file by itself via [Grid → Import](security-onion-groupby-primer.md#import-and-recover-the-scope), then follow its result link. Keep that exact import ID and absolute time range in every Hunt search. If the import or expected datasets are absent, stop and raise a lab readiness problem; do not replace indexed work with CSVs, synthetic rows or the reviewer's Zeek output.

## Worked case: directory

**Question:** Did the observed workstation receive a successful HTTP response from the directory service, or did it only resolve the name?

Start with an import-only query, then append `| groupby event.dataset` to discover the actual imported dataset labels. The following are proposed OQL searches using the [documented mappings](field-names.md); substitute your actual imported values, not a literal placeholder. Copy the import's original time range into Hunt.

```text
import.id:"<YOUR_IMPORT_ID>" AND dns.query.name:"directory.training.test"
```

Expand the DNS event. Record its source and resolver tuple, timestamp, question, answer and UID. The expected A answer is 198.51.100.40. This is evidence about the response, not about any later application action.

```text
import.id:"<YOUR_IMPORT_ID>" AND log.id.uid:"<DNS_UID>"
```

Find the matching DNS transport connection, if available. Same UID and endpoint/port tuple establish the same Zeek-observed flow. The DNS UID cannot be used as a join key for a different TCP connection.

```text
import.id:"<YOUR_IMPORT_ID>" AND destination.ip:"198.51.100.40" AND http.virtual_host:"directory.training.test"
```

Expand this event separately. The expected cleartext HTTP observation is `GET /health` and status 200. Record the actual HTTP UID and source port; pivot to its connection by UID. Use the original packet capture in Wireshark (or the eligible event's PCAP action). Find `dns.qry.name == "directory.training.test"` and the HTTP request using `http.host == "directory.training.test"`. Select that request and use its actual `tcp.stream` value to locate the response and transport establishment. Save the corresponding frame references.

The worked conclusion is bounded: the workstation queried the directory name and saw an address answer; a separate TCP stream to that address carried a request naming directory and a 200 HTTP response. The name, tuple and order support a relationship; no shared DNS-to-HTTP UID exists, and the 200 does not prove login or any other business operation. Replace these expected observations with your own actual indexed fields and frames.

## Guided case: portal

The ticket says an HTTPS login completed. Before examining it, predict what the packet view would contain if the TLS handshake occurred but the application outcome remained encrypted. Explain what evidence would discriminate that from a DNS-only observation.

1. Find portal's DNS record and candidate TLS event in Hunt. Try the actual `ssl.server_name` field if present; keep the import scope.
2. Use its TLS UID to look for the associated connection. Compare it with the DNS UID and the direction/ports.
3. Pivot to packets. Examine the matching ClientHello and selected version; scope later packets by stream. Look for application records without assuming you can read the HTTPS response.
4. State the strongest supported statement about portal and whether it supports closing the login ticket.

If you cannot find a TLS event in Hunt, check the import, field names and data availability with your instructor. A packet observation does not retroactively establish that the console indexed it.

## Independent transfer: audit, reports and archive

Your lead asks for a decision on the three remaining tickets. Choose your own queries and packet filters. They may all resolve to the same gateway; that is not a reliable association key by itself.

Before one consequential check, write a prediction and a credible competing explanation. For each name, determine what direct evidence supports its DNS activity, a named application connection, and application success/failure. Where evidence does not reach the claim, state what additional authorized source would be needed. Do not equate TCP completion, a TLS event, a DNS response or a document count with successful application use.

## Initial handoff and revision

Submit a short note plus evidence annex:

- For each ticket, say whether the claimed success is established, contradicted at a defined layer, or not determined from this observation. Explain the level of claim (e.g., HTTP response versus user login).
- Record import ID and UTC scope, exact queries, actual event fields, UIDs, connection tuples and packet frame/stream references for the observations used. Distinguish indexed events from packet counts and same-flow joins from cross-flow temporal/name associations.
- Identify which ticket should be investigated further and what source or owner can supply the missing evidence. No blocking, probing or changes to services are authorized.
- Record any assistance.

Preserve the original note. Request a subsequent service-desk or application observation from the reviewer, then revise the specific claim and recommendation. The follow-up is fictional and must be labeled as such, not represented as captured telemetry. If you have already seen these cases or the answer guide, mark this as practice rather than unfamiliar transfer. No learner trial or validated performance threshold is claimed.
