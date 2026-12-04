# Investigation 06 — Reviewer companion (spoilers)

Use with [the application-failure assignment](06-application-investigation.md). Do not share before an initial handoff; respond to learner evidence requests without inventing missing records. Supplemental business records below are fictional.

## Evidence boundary

The committed capture contains 28 Ethernet packets, UTC 2026-08-19 05:42:19.741–05:42:36.940. The client-side trace shows four distinct transport outcomes:

| Destination | Packet evidence | What remains open |
|---|---|---|
| `198.51.100.20` | Eight SYNs and no observed reply | Where the attempt or reply was lost, or whether the return path was outside the capture |
| `198.51.100.30` | SYN followed by RST/ACK | Which device made the rejection and why |
| `198.51.100.40` | Established TCP, HTTP request and response bytes, then a reset from the responder direction | Why the session aborted and what was delivered to the application |
| `198.51.100.50` | Established TCP, prompt request ACK, then roughly four seconds before the HTTP response | What happened during the wait and whether the business operation succeeded |

### Pending live verification on Security Onion 3.4.0

Use the case's own Grid result, keep its `import.id` and original absolute range, and record the actual results. These are proposed OQL checks. The 3.4.0 field mappings and returned values for this import still need a console run.

```text
import.id:"<IMPORT_ID>" | groupby event.dataset
import.id:"<IMPORT_ID>" AND event.dataset:zeek.conn | groupby destination.ip connection.state
import.id:"<IMPORT_ID>" AND log.id.uid:"<ZEEK_UID>"
```

Use the dataset names the first query shows. Expand representative connection rows and record `source.ip`, `destination.ip`, `destination.port`, `connection.state`, `connection.history` and `log.id.uid` if present. Test the UID pivot from an eligible connection to an application row and the PCAP action for the timing claim. [Prior Zeek results](06-when-it-breaks.md#start-in-the-log) give S0, REJ, RSTR and SF as comparisons. Those are sensor-level expectations, and a retry count or count by state may differ from the packet count. There is no expected alert count.

## Operational responses (fictional)

- **R1, Service Desk:** The four tickets identify affected services, but none ties an individual user action to a captured flow. Use the service labels to route questions and the capture to describe observed behavior.
- **R2, Application Operations:** The rollout service map in the assignment is current. Operations can arrange service-side checks with each owner. Service ownership alone does not identify responsibility for a fault.
- **R3, Network Operations:** No server-side capture or relevant firewall decision logs are available for this excerpt. A coordinated client/server capture and path/policy review can be requested.
- **R4, Application Operations:** No process or request-correlated application logs survive for the excerpt. A new instrumented test can compare server handling time with observed transport timing.

Release the relevant record when requested. Label its source and explain what missing evidence could establish.

## Feedback

Use [mentor guidance](mentor.md). If the learner assigns every symptom to a firewall, ask what response-bearing connections establish and what they do not. If they equate SF with a successful business transaction, ask what additional application evidence would establish that outcome. If they call a slow connection network delay, ask what timestamps would distinguish network transit from server processing. If a socket error is their basis for blaming the path, ask which host or application log could tie the observed flow to the reported error. If they already distinguish transport, application result and root cause, ask only about a remaining material gap. Accept defensible alternative routing and uncertainty; no scores.

Preserve first handoff, evidence cited, feedback and revision. A specific correction or successful new prediction is observable; learning transfer requires a different task, not agreement with the reviewer.
