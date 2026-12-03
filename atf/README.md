# Analyst Technical Fluency (ATF)
[Open the console](https://cwarloe.github.io/network-analyst-development-framework/atf/)

Optional preparation and ongoing reference for NADF. Start with the evidence an analyst sees **after Security Onion ingestion and Elasticsearch indexing**. Hunt and Kibana fields, search behavior, and visibility limits are the center of gravity. Native logs and packets are supporting pivots only when they explain indexed artifacts. Do not build a certification curriculum, linear course, scored quiz, system-administration course, or claim validated competence.

v0.3: 240 mapped concepts, 27 worked examples, 16 normal-behavior patterns, 8 missing-evidence scenarios with 24 possible worlds, plus TCP and KQL mini-labs. The inventory and priorities are provisional. All records are synthetic selected-field excerpts, not production exports. Zeek fields follow [NADF's version-specific mapping](../lessons/field-names.md); Suricata and endpoint integrations need deployment-specific verification. Do not enter workplace-sensitive data. Ledger is local browser storage; export for backup; no import yet.

Source: index.html embeds knowledge-map.json and atlas-labs.json for offline use. Keep copies synchronized. Test actual rendered UI at phone and desktop widths before claiming browser compatibility. Validate real sensor records before presenting examples as real. No scores; support discovery, explanation, and evidence pivots.

Next: prioritize indexed Zeek conn/dns/ssl/http and Suricata alerts; validate field mappings for the deployed Security Onion release and build more cross-document pivot exercises. Keep the technical mechanism only as deep as needed to interpret evidence. NADF lessons retain ownership of analytical judgment.

## Hunt-style workspace
[Launch the simulator](https://cwarloe.github.io/network-analyst-development-framework/atf/hunt.html). 52 synthetic indexed Zeek/Suricata records across four scenarios; field/value expansion, include/exclude/new-search pivots, columns, joint and separate groupbys, timeline, paging, and field explanations. Implements a deliberately restricted OQL-like subset in-browser, not a real Elastic engine. Source references: [Hunt](https://docs.securityonion.net/en/2.4/hunt.html), [Dashboards](https://docs.securityonion.net/en/2.4/dashboards.html), [alert fields](https://docs.securityonion.net/en/3/main/alert-data-fields/). Synthetic identifiers and abbreviated records; no PCAP or live connection. Desktop and mobile visual testing remains outstanding.


## TC3 pilot — competing explanations

[Launch the TC3 investigation pilot](https://cwarloe.github.io/network-analyst-development-framework/atf/tc3.html) · [Design blueprint](../docs/research/2026-12-03-4cid-task-class-blueprint.md)

This optional NADF learning task uses the existing Hunt simulator's mechanics with five **new synthetic** case datasets: worked, completion, guided, independent and delayed. Work through W/C/G/I, then return for D after an actual delay (suggested 7–14 days). Save the initial assessment, reveal the follow-up, save a revised handoff, then open the reviewer discussion. Export the locally stored notebook before leaving. The source contains the reveals; these are instructional affordances, not secured tests or scores. Do not enter real workplace data.

The worked case is a companion to Lesson 07, not a reproduction of its PCAP. The other cases vary context, evidence and follow-up, but share a common underlying periodic-traffic pattern; broader variation and independent complexity review are still needed. The interface is a separate pilot snapshot of the restricted Hunt engine, not a live Security Onion integration. The grouped-field missingness case reports omitted documents and does not implement Security Onion's full missing-value syntax. Technical browser/deployment, live ingest and learner tests remain outstanding; do not claim compatibility or validated competence. Preserve the existing ATF console and general Hunt simulator.
