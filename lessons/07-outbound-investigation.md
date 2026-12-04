# Investigation 07 — Outbound activity review

**Harrowmere Equipment Group | Portland | SOC shift assignment**

The morning shift flagged WS-10 during a weekly review. The ticket reads:

> WS-10 exhibits recurring periodic outbound connections on an exact 4-second timer to external IP `198.51.100.60`. Jitter is under 1.5%. Pattern is characteristic of malware command-and-control beaconing. Recommend immediate host isolation.

Advise the shift lead whether to act on the recommendation and what evidence would change your decision. The ticket gives you the previous analyst's claim. Your assignment is to investigate and recommend.

## Initial evidence

- [07-suspicious.pcap](../assets/pcaps/07-suspicious.pcap): real lab-generated socket traffic, not a captured intrusion. The surrounding business records are fictional.
- Asset record: WS-10, address 192.0.2.10, managed Portland workstation. No initiating process is supplied.
- Collection note: short client-side capture; not a complete shift or enterprise-wide view. Other hosts, historical prevalence and endpoint evidence are not initially available.
- Business constraint: unnecessary interruption disrupts work; uncertainty is not permission to ignore a material risk.

In your authorized lab, [import this capture by itself](security-onion-groupby-primer.md#import-and-recover-the-scope). Open its result in **Dashboards** or carry its scope into **Hunt**. Keep `import.id` and the absolute range covering **2026-08-19 05:50:07–05:50:53 UTC**. Use the supplied capture as your network evidence.

## Your assignment

Decide what to query first and which evidence would help resolve the isolation decision. Expand individual events to confirm what a grouped pattern represents. Pivot to related evidence or packets if a claim requires it. A quiet Alerts view depends on the rules and coverage in this lab.

Keep your first assessment and searches. In your own note format:

- State observations and their scope, citing exact field values, queries and event references.
- Hold materially different plausible explanations open; do not force one explanation onto all traffic.
- Before a consequential check, record what each explanation predicts and what would discriminate between them. Record the result and revise your explanation. A wrong prediction is useful.
- Recommend a proportionate next action, state uncertainty, and identify the next evidence requests and their owners.

Give your handoff to a reviewer. Ask for operational records you need, explaining what each would establish. The reviewer has a [separate companion](07-outbound-reviewer.md) with fictional supplemental evidence and technical boundaries. Do not open it before your initial work; it contains spoilers. An AI reviewer can use it if a human reviewer is unavailable. Use the [portable NADF investigation mentor](mentor.md) to start a session; bring your searches and first handoff. The reviewer uses the evidence you found and holds the worked explanation until after your attempt.

After new evidence arrives, preserve a revised handoff and explain why your recommendation changed or did not. Respond to specific reviewer feedback with a further revision if useful. Keep the original.

Use [ATF gap repair](../atf/gap-repair.md), the [indexed field reference](field-names.md), or the [import and grouping guide](security-onion-groupby-primer.md) as needed. Record which help you used. Use [Lesson 07](07-when-its-suspicious.md) as a worked debrief after your attempt.

## Transfer

On another day, try [Investigation 06](06-application-investigation.md) if you have not previously seen its capture or worked lesson. Compare the reasoning and handoffs. If the evidence is already familiar, use the case for practice.

The packet evidence has been checked. The indexed fields, exact searches and results for this capture are **pending live verification on Security Onion 3.4.0**. Record what your own import returns.
