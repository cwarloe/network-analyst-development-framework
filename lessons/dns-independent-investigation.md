# D3.3 — DNS investigation: is the pattern enough?

**Shift assignment:** The network review queue has flagged unusual name lookups associated with WS-10. A teammate suggests immediately classifying the behavior as malicious and disrupting the host's network access.

Your shift lead wants an evidence-bounded recommendation. Determine what the DNS data actually shows, whether it establishes the proposed conclusion, and what further evidence would change your recommendation. Do not alter the host or contact any of the domains in the capture.

**Outcome:** Given an unfamiliar, bounded dataset, perform a real Security Onion investigation, correlate with actual packet evidence, derive and test competing explanations, and deliver a concise, reproducible recommendation. **Time:** 35–50 minutes, excluding deployment. **Requires:** an authorized Security Onion 3.4.0 Import environment (Hunt), Wireshark for packet pivots, and the [supplied capture](../assets/pcaps/07-suspicious.pcap). This is a DNS-focused task using the same lab-generated capture as Investigation 07; if you have already investigated it or seen its answer key, classify this as practice, not unfamiliar transfer. The surrounding assignment is fictional; there is no claimed captured intrusion.

## Your starting evidence

- WS-10 is the assigned training workstation, source IP 192.0.2.10.
- The instructor has imported the supplied capture on its own and provided the result link. It spans **2026-08-19 05:50:07–05:50:53 UTC**.
- The source is a short client-side observation, not a complete work shift, peer comparison or enterprise baseline. No originating-process attribution is supplied.
- The aim is to inform a decision, not to use the word "malicious" as a substitute for explaining evidence.

## Investigate

Open the actual Security Onion console in your assigned training environment. In Hunt, retain the assigned import scope and absolute capture time range in every search. Establish the available event datasets before narrowing to DNS. If you cannot find this import or its DNS records, stop and report the blocker; the instructor must resolve a missing import or field mapping before you proceed. Do not substitute static logs or a CSV.

Choose an investigation path. Before a consequential query, write what at least two plausible explanations would predict and what would discriminate between them.

Your shift lead needs enough evidence to understand:

- Which client/resolver conversation and observed period does the finding concern?
- What query types, returned response states, repeated/unique names and timing do you observe? What exactly are you counting: events, queries, packets, or distinct names?
- What is stable and what varies? Is the available scope sufficient to establish rarity, intent or behavior outside the excerpt?
- What packet evidence confirms at least one representative DNS exchange? Can you correlate to the same-flow connection record where available? Preserve the actual UID and field values; do not assume the correlation exists.
- What plausible alternative fits the observations and what additional evidence would distinguish it? Is disruption of the host supported on this evidence alone?

Use Hunt's native grouping, event expansion and searches to gather evidence. Pivot to the native packet view or use the supplied PCAP in Wireshark to confirm a specific exchange. Use only the evidence you actually observe; do not interpret a grouped document count as a packet count or a missing field as a value of zero.

Optional tool support: [First Hunt](dns-first-hunt.md), [import and grouping guide](security-onion-groupby-primer.md), and [field names](field-names.md). These guides show the workflow, not the answer. Record any help used.

## Initial handoff

Submit a short analyst note to the shift lead before requesting the instructor companion:

1. Decision question and recommended action now.
2. Evidence annex: import ID, actual time scope, reproducible Hunt queries, dataset, event references/UIDs and relevant fields. Include packet references from Wireshark and briefly explain the relationship to the indexed events.
3. Describe the observed pattern with explicit numerators, denominators/units and limitations. Separate direct observations from interpretations.
4. At least two plausible explanations and the result of a discriminating check.
5. What remains unknown, what additional observation you request, who can provide it, and what would change the decision.
6. Any use of assistance.

After the initial handoff, ask the reviewer for a relevant operational record or further observation; explain why you need it. Preserve the original note. Submit a revised assessment that identifies the changed claim and the reason for revision. Do not carry out host isolation or probe external names.

## Later transfer

In a later session, investigate a different, previously unseen authorized DNS case using Security Onion and actual packet evidence. The instructor must preflight the import, tool access and evidence availability. If you have seen the case before, record that fact; it is further practice rather than independent transfer.

**Delivery note:** the underlying packet observations have been verified from the supplied PCAP; indexed Hunt data in the actual installed environment must be preflighted before release. No learner trial or proficiency score is claimed.
