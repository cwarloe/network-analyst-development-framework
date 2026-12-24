# D3.3 reviewer guide — DNS investigation: is the pattern enough?

Withhold from the initial [D3.3 assignment](dns-independent-investigation.md). This is a DNS-focused investigation of the same real lab-generated capture used in [Investigation 07](07-outbound-investigation.md), not a replacement for that broader task or a validated assessment. If the learner has read that case/guide or previously used the capture, record this as practice.

## Native tool readiness (required)

In an approved Security Onion Import lab, import the original [07-suspicious.pcap](../assets/pcaps/07-suspicious.pcap) individually and retain its result link. Its SHA-256 is `a56beb8960bc33e8f2ced3fc45084a3ff311d6d53b705ee40852c282280f4131`. The file has 298 packets and is 98,389 bytes; use absolute UTC 2026-08-19 05:50:07–05:50:53. Use the original capture, not a modified or regenerated version.

As the intended learner, open the import in Hunt, verify actual DNS dataset and populated fields, inspect replies and a same-flow UID correlation if present, and open Wireshark on the original PCAP or approved native PCAP pivot. Use actual values/queries from this preflight; make only the import scope and tools available before initial investigation. Confirm that submission preserves the analyst's original and revised notes and packet evidence. In an individual RangeOS scenario confirm the learner can reach the analysis environment and reset without damaging others' work. If the required DNS or packet evidence is unavailable, stop and fix the environment; do not supply precomputed CSVs, simulated indexed rows or projected event counts.

Candidate Hunt checks for the instructor, using the actual returned dataset name rather than assuming it:

```text
import.id:"<IMPORT_ID>" | groupby event.dataset
import.id:"<IMPORT_ID>" AND event.dataset:zeek.dns | groupby source.ip destination.ip
import.id:"<IMPORT_ID>" AND event.dataset:zeek.dns | groupby dns.query.type_name
import.id:"<IMPORT_ID>" AND event.dataset:zeek.dns | groupby dns.query.name
import.id:"<IMPORT_ID>" AND log.id.uid:"<UID>"
```

Use the [field reference](field-names.md) and actual event fields. Preserve import scope/time on every pivot; do not supply an invented UID. These candidate searches and linked data must be executed locally on the installed Security Onion version; no new live ingest was run in this development environment.

## Direct packet observations (not indexed counts)

Independently decoded the full original Ethernet/IPv4/UDP/DNS bytes. The DNS transport is ordinary UDP/53, with client 192.0.2.10 and resolver endpoint 198.51.100.80. Forty requests and forty replies were present, and all forty request/reply pairs matched by name, transaction ID and reversed client/resolver ports. Observed query names were forty distinct 78-character names ending in cdn-metrics.example; query type TXT for all forty. All forty replies had RCODE 0 and one answer. No claim about the purpose or meaning of the queried labels is established by these values. No amount of transferred business data or attribution follows from these packet counts.

| Reference | Frame and observation |
|---|---|
| First request | 4, 05:50:07.693666 UTC, client UDP port 52441, ID 0x06fa, TXT |
| Matching reply | 7, 05:50:07.693815 UTC, resolver UDP port 53 to client port 52441, ID 0x06fa, NOERROR, one answer |
| Last request | 279, 05:50:50.635096 UTC, client UDP port 52923, ID 0x4129, TXT |
| Matching reply | 280, 05:50:50.635577 UTC, resolver UDP port 53 to client port 52923, ID 0x4129, NOERROR, one answer |

The query window is about 42.941 seconds; adjacent query gaps measured about 1.101–1.106 seconds. The DNS query count is not a count of distinct hosts. These values verify the packet observations, not how many Zeek events or Security Onion documents are produced. If learners find different indexed counts, compare scope, event semantics, ingestion and packet timestamps before explaining the discrepancy. Do not mistake NOERROR/one TXT answer for an established application connection or an address answer.

Possible Wireshark checks for a reviewer include `udp.dstport == 53 && dns.flags.response == 0 && ip.src == 192.0.2.10` and a corresponding reverse-direction response filter; inspect DNS fields and select representative frame pairs. Test those filters in the installed Wireshark preflight.

## Context after the initial handoff

Reuse relevant existing fictional operational responses R2–R5 from the [Investigation 07 reviewer companion](07-outbound-reviewer.md), only when the learner requests them. Examples: peer data unavailable in the excerpt; procurement reports a limited diagnostic vendor pilot but enrollment of this workstation is unconfirmed; no reliable process-to-network attribution for this time window. Do not turn these into invented Security Onion events, assume authorization or reveal the entire companion indiscriminately.

A defensible recommendation might be to pursue targeted context and process ownership before declaring a confirmed incident or recommending disruption solely from periodic, unique TXT lookups. The observations justify attention, but they do not identify a process, authorization, data meaning or intent; there is no operational comparison population in the source. The learner may recommend a different proportionate action if justified by available evidence and uncertainty. Explain that this short lab capture supplies a bounded pattern, not an enterprise baseline.

Review the actual initial note before offering feedback. Address only meaningful evidence gaps: wrong scope/denominator, confusion between DNS response and application transfer, unsupported attribution, neglect of plausible routine behavior, lack of a discriminating next observation, or unsupported certainty from fictional owner context. Preserve the revised note, actual tool evidence and reported assistance. Do not compute a score. Use [evidence model](../docs/evidence-model.md) as a qualitative reference.

**Validation:** this guide independently checked the source hash, 40 request/reply pairs, question type, name-length/uniqueness and query timing directly from packet bytes. Prior native Zeek/Wireshark capture validation is documented in the [capture lab](../lab/README.md). Actual indexed Hunt queries and PCAP pivot in Security Onion 3.4.0, live deployment and learner trial remain pending. Native-tool readiness is mandatory, not optional.
