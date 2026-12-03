# Investigation 06 — One application, several failures?

**Harrowmere Equipment Group | Portland | Service desk escalation**

Finance reports that its application is unreliable. Some users say it hangs; others get an immediate error; others report a slow response. The service desk wants to assign one network incident. The shift lead asks for an evidence-based handoff that identifies what can and cannot be attributed to the network, and whether separate investigations are needed.

## Initial evidence

- [06-failures.pcap](../assets/pcaps/06-failures.pcap), real lab-generated traffic from a client observation point, not a production capture.
- Managed workstation 192.0.2.10; one short excerpt from its attempts to reach application services. No server-side view, user-action correlation, change record or monitoring history is supplied.
- Fictional business constraint: preserve finance operations; no configuration changes or containment are authorized.

Import only into an authorized training Security Onion installation using [the supported import workflow](https://docs.securityonion.net/en/3/main/so-import-pcap/). Use the import's result or original UTC capture interval 2026-08-19 05:42:19–05:42:37. Establish the available datasets and scope. Do not assume one packet equals one event, one connection equals one user complaint, or an absent response proves a firewall drop.

## Investigate

Start in Hunt, not a predetermined list of queries. Identify which observations distinguish the attempts. For at least one contested explanation, write what you expect to observe before the next check. Inspect actual indexed data, record the query and event references, and revise the explanation. Pivot to packets when a timing or sequencing claim requires them. Distinguish connection completion from application success.

Your first handoff should enable a shift lead to route next work. State observed behavior, possible explanations, limitations, next evidence and likely owner or owners without inventing service ownership. Record why a particular check matters. No prescribed output format or mandatory search sequence.

Request additional context through a reviewer using the [reviewer companion (spoilers)](06-application-reviewer.md). Save your first assessment before receiving individualized feedback. Use the [NADF mentor](mentor.md) or a human; preserve changes and why they were made. A mentor may answer tool questions without telling you the case solution.

Afterward, compare against [Lesson 06](06-when-it-breaks.md) as supportive information. If you already worked that lesson or the same capture, treat this as practice and not novel transfer. If you use this as initial practice, choose [Investigation 07](07-outbound-investigation.md) as a different problem; do not use 06 again as an unseen delayed transfer. The worked lesson's example counts and field names must be checked against your own actual ingest.

This is a small whole-task pilot; it does not establish workplace competence. The capture was previously validated with Zeek/Wireshark; its packet headers were reinspected 2026-12-03. No real Security Onion 3.2 ingest or learner trial for the package has been completed.
