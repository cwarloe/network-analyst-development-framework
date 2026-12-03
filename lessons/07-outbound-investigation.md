# Investigation 07 — Outbound activity review

**Harrowmere Equipment Group | Portland | SOC shift assignment**

A weekly review flags unusual outbound activity from a managed workstation. A colleague recommends isolation because the activity appears repetitive. No user outage is reported. The shift lead asks you to establish what the evidence supports, decide whether intervention is justified, and identify what would change that decision. You can investigate and recommend, not execute containment.

## Initial evidence

- [07-suspicious.pcap](../assets/pcaps/07-suspicious.pcap): real lab-generated socket traffic, not a captured intrusion. The surrounding business records are fictional.
- Asset record: WS-10, address 192.0.2.10, managed Portland workstation. No initiating process is supplied.
- Collection note: short client-side capture; not a complete shift or enterprise-wide view. Other hosts, historical prevalence and endpoint evidence are not initially available.
- Business constraint: unnecessary interruption disrupts work; uncertainty is not permission to ignore a material risk.

Use your authorized Security Onion lab, not production. Download the capture and import using the supported [PCAP import](https://docs.securityonion.net/en/3/main/so-import-pcap/) workflow. Start with the import result or original UTC interval **2026-08-19 05:50:07–05:50:53**. Verify indexed evidence and scope before drawing conclusions; isolate this import from other captures. Do not contact the documentation addresses or domains. No actual workplace data is needed.

## Your assignment

Start in Hunt or Dashboards. Determine which evidence matters rather than following a prescribed search sequence. Inspect packets only when indexed evidence cannot answer a question. Alerts depend on the deployed rules; no alert is not clearance.

Keep your first assessment and searches. In your own note format:

- State observations and their scope, citing exact field values, queries and event references.
- Hold materially different plausible explanations open; do not force one explanation onto all traffic.
- Before a consequential check, record what each explanation predicts and what would discriminate between them. Record the result and revise your explanation. A wrong prediction is useful.
- Recommend a proportionate next action, state uncertainty, and identify the next evidence requests and their owners.

Give your handoff to a reviewer. Ask for operational records you need, explaining what each would establish. The reviewer has a [separate companion](07-outbound-reviewer.md) with fictional supplemental evidence and technical boundaries. Do not open it before your initial work; it contains spoilers. An AI reviewer can use it if a human reviewer is unavailable. Use the [portable NADF investigation mentor](mentor.md) to start a session; it needs your actual work, not a quiz or simulator. The reviewer should respond to your actual work, not prescribe a path or reveal answers prematurely.

After new evidence arrives, preserve a revised handoff and explain why your recommendation changed or did not. Respond to specific reviewer feedback with a further revision if useful. Keep the original.

Normal references are available: [ATF](../atf/README.md), [indexed field mappings](field-names.md), [groupby primer](security-onion-groupby-primer.md) (contains worked results from these captures; use a generic syntax explanation from the mentor instead before an unseen attempt), [Hunt documentation](https://docs.securityonion.net/en/3/main/hunt/). Note help used; no scores or mandatory query checklist.

## Transfer

On another day, investigate the separate [06-failures.pcap](../assets/pcaps/06-failures.pcap), original UTC interval 2026-08-19 05:42:19–05:42:37. Finance users report intermittent application failures. A colleague wants to route everything to Network Engineering. Determine whether a single explanation fits the evidence, who should investigate next, and what evidence is missing. Preserve a first handoff before reading the worked lesson. If either capture is already familiar, treat this as practice rather than novel transfer.

Compare reasoning and communication, not speed or scores. These cases have not been calibrated for equal difficulty. Existing PCAP validation is documented in the [capture lab](../lab/README.md); actual Security Onion 3.2 ingestion and learner trials for this package remain unverified.
