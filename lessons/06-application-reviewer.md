# Investigation 06 — Reviewer companion (spoilers)

Use with [the application-failure assignment](06-application-investigation.md). Do not share before an initial handoff; respond to learner evidence requests without inventing missing records. Supplemental business records below are fictional.

## Evidence boundary

The Git blob 94211bda4b5a5e7a5a8e7a58841381f75381c0e3 contains 3,147 bytes, 28 Ethernet packets, UTC 2026-08-19 05:42:19.741–05:42:36.940. Header inspection found traffic to 198.51.100.20/.30/.40/.50; the last two include HTTP request lines. The capture does not contain other clients or server-side logs. Prior Zeek/Wireshark validation is documented in the [capture lab](../lab/README.md); no fresh ingest was run. [Lesson 06](06-when-it-breaks.md) describes prior expected Zeek observations (S0, REJ, RSTR, SF); verify counts and fields on the learner's deployment rather than require fixed counts.

- S0: SYN observed, no response at this vantage. Filtering, unreachable endpoint, asymmetric capture, or missing visibility remain possible.
- REJ: rejection observed, not proof of which device or policy generated it.
- RSTR: responder reset after establishment; distinguish direction and timing from underlying cause.
- SF: connection terminated normally; not proof of application success. A long duration is not a network-latency measurement. Compare request/response timing with transport timing in packets when necessary.

No single root cause or definitive owner follows from connection state alone.

## Operational responses (fictional)

- **R1, Service Desk:** Reports span several finance functions, but the ticket does not associate individual user actions with captured flows. It is not safe to map a complaint to a destination by guesswork.
- **R2, Application Operations:** An inventory associates .20 and .30 with two application service endpoints and .40/.50 with report/export services. This names a follow-up team, not proof that it caused any observed fault.
- **R3, Network Operations:** No server-side capture or relevant firewall decision logs are available for this excerpt. A coordinated client/server capture and path/policy review can be requested.
- **R4, Application Operations:** No process or request-correlated application logs survive for the excerpt. A new instrumented test can compare server handling time with observed transport timing.

Release the appropriate record when the learner asks for context. If they ask for a log that does not exist, explain what source and vantage would establish it. Do not add a diagnosis or resolve the case for them.

## Feedback

Use [mentor guidance](mentor.md). If the learner assigns every symptom to a firewall, ask what response-bearing connections establish and what they do not. If they equate SF with a successful business transaction, ask what additional application evidence would establish that outcome. If they call a slow connection network delay, ask what timestamps would distinguish network transit from server processing. If they already distinguish observed transport, application result and root cause, acknowledge the work and ask only about a remaining material gap. Accept defensible alternative routing and uncertainty; no scores.

Preserve first handoff, evidence cited, feedback and revision. A specific correction or successful new prediction is observable; learning transfer requires a different task, not agreement with the reviewer.
