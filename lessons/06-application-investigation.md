# Investigation 06 — One application, several failures?

**Harrowmere Equipment Group | Portland | Service desk escalation**

Finance has rolled out an updated client. Four tickets reached the queue during the morning login rush. Network Engineering reports healthy core links and low datacenter latency. Application Operations reports healthy service containers and points to socket errors. The service desk wants one network incident. Advise the shift lead whether the evidence supports one incident, what can be attributed to the network, and where each follow-up belongs.

## Initial evidence

| Service from the rollout | Destination | What the ticket reports |
|---|---|---|
| User account directory | `198.51.100.30` | Immediate connection error |
| Transaction processing gateway | `198.51.100.20` | Hangs until it times out |
| Financial data export API | `198.51.100.50` | Slow response |
| Quarterly reporting repository | `198.51.100.40` | Part of the report appears, then it crashes |

- [06-failures.pcap](../assets/pcaps/06-failures.pcap) is a short lab-generated capture from the client side of workstation `192.0.2.10`. It has no server-side view or correlation to specific user actions. Treat the symptom reports as leads.
- Preserve finance operations. Your assignment is analysis and handoff.

## Investigate in Hunt

Import this capture by itself in your authorized lab using [Working an import](security-onion-groupby-primer.md). From the result link, keep the `import.id` filter and the absolute range covering **2026-08-19 05:42:19–05:42:37 UTC**. Start with the datasets and rows your import actually provides. [First Hunt](dns-first-hunt.md) is available if you need help operating the console.

Choose which observations would distinguish the attempts. Before at least one consequential check, state what you expect to see and what result would change your explanation. Record the query, event references and any revision. Pivot to a related row or PCAP when the indexed summary leaves a timing or sequence question open.

## Hand off the first assessment

Give the shift lead observed behavior, possible explanations, evidence limits and the next check and likely owner for each unresolved question. Preserve the first version before receiving feedback. Ask for operational records through the reviewer and explain what each could resolve. Save a revision and why you made it.

Use a human or the [NADF mentor](mentor.md). The [reviewer companion](06-application-reviewer.md) holds the available supplemental records and case discussion. For a worked debrief, read [Lesson 06](06-when-it-breaks.md) after your first attempt. If the capture is already familiar, use it as practice. [Investigation 07](07-outbound-investigation.md) presents a different decision.

The packet evidence has been checked. The indexed fields, exact searches and results for this capture are **pending live verification on Security Onion 3.4.0**. Record what your own import returns.
