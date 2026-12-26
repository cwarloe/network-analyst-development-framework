# Lesson 01 — Reviewer companion

Use after the learner saves a first attempt at [Lesson 01](01-what-the-analyst-is-for.md). This is feedback, not a scoring rubric or a unique required verdict.

## Guided case B

B1 and B5 establish reports, not latency or causation. B2's peak cannot exclude localized loss, queueing or another impaired path; B3's average cannot establish that CPU caused the reported delay. B4 is absence in a particular ticket queue, not a measurement proving other offices were unaffected.

A defensible question is whether measured client-to-service transaction latency during the affected window changes with network path conditions, server processing, or client update state. A matched affected/unaffected transaction trace with transport timing and request/response timing can prioritize the next check; normal RTT alone does not eliminate all network causes. The application owner needs a bounded finding, not a declaration of blame.

Ask the learner: what specific observation would make your chosen explanation less plausible? What did the metric not measure? Then have them add a revised handoff without overwriting the first.

## Independent case C — optional help

Offer only the requested level; record support.

1. Nudge: Where did the word “tunneling” enter the case?
2. Concept: A pattern repeated over a limited retention window can be normal or persistent unwanted behavior. A source IP does not identify a service process.
3. Scaffold: Select two evidence IDs for a factual sentence, two possible interpretations for the same evidence, then a targeted request that could discriminate them. Keep authorization and intent unverified unless the supplied evidence establishes them.

## Independent case C — example review after submission

C1 and C3 support recurring domain-query activity within retention. C2 is a description of apparent randomness, not an entropy measurement or payload decode. C4 is an inventory assertion; C5 shows the limit of recorded interactive login. Neither a recurring pattern nor the lack of interactive logins proves benign or malicious purpose.

A proportionate position pending corroboration: recurring DNS behavior is documented; the ticket's tunneling claim is not established. Request approved vendor/application evidence about the expected lookup pattern and compare the source process and named destination with that expected behavior; if evidence indicates unauthorized activity or policy requires immediate action, escalate through the applicable procedure. Other bounded and justified next checks are acceptable.

Feedback should identify one unsupported inference and one actionable evidence request. Preserve the learner's initial and revised assessment and note any assistance. Do not infer job proficiency from this single written exercise.
