# Analyst Technical Fluency — repair a gap in 10–15 minutes

This is the Swiss-cheese knowledge-gap companion, not an exam, certification path, SOC simulator or a prerequisite. Start with what slowed you down in an investigation. If you do not know what you are missing, use one of the small evidence comparisons below. The aim is a better working mental model, then a check in a new context.

Use the [indexed field reference](../lessons/field-names.md) or [knowledge map](knowledge-map.json) when a field or mechanism is unfamiliar. All evidence examples on this page are **synthetic selected indexed-field excerpts**, not fresh sensor output. No lab needed. Do not share employer data, credentials or real identifiers.

## Pick a starting point

**A. Grouping and missing fields.** One Hunt search returned 12 conn documents. A groupby on network.protocol shows HTTP 5, TLS 3. With the trailing asterisk on the groupby field, the same search shows HTTP 5, TLS 3, missing 4. What does this change about your interpretation of the first table? What does it not establish about the four connections? Next: see what additional fields would help.

**B. DNS and connection behavior.** An indexed DNS event at 12:00 has source.ip 192.0.2.10, dns.query.name portal.example, dns.resolved_ip 203.0.113.24 and dns.ttls [300]. A conn event at 12:02 has the same source and destination.ip 203.0.113.24, destination.port 443. No other DNS event is visible for that host in the excerpt. Explain two mechanisms consistent with the evidence and what you would check before claiming that the later connection was made to portal.example.

**C. Host and network correlation.** A conn event at 12:05 shows source.ip 192.0.2.10, destination.ip 203.0.113.25, destination.port 443, client.bytes 85000, server.bytes 400. An independent fictional endpoint record at 12:04 says PID 6400 belongs to a process named updater.exe. No socket/process association is present. A colleague says the signed updater uploaded 85 KB. What can you actually establish, and what evidence would you need to associate the process and network activity? No signature status is supplied.

**D. Your own gap.** State the field, protocol behavior or investigation decision that confused you. Describe what you expected, what you actually saw (sanitize everything), and what you were unable to determine. A factual question is a perfectly good starting point.

## Packet evidence practice

**E. What supports a claim of cleartext exposure?** A ticket cites one **synthetic** Hunt connection record from a workstation to a switch:

```text
network.transport: tcp
destination.port: 23
```

Before opening the capture, write what you would expect to see if the login input were readable on the wire. What can you put in the ticket now? What would you need to see to strengthen the claim?

Use the [Portland Desk Episode 07 workbench](https://cwarloe.github.io/learning-narrative-kit/portland-desk/#/workbench/07-the-port-that-is-open) to check your prediction with the provided capture in Wireshark. If you have access to an authorized Security Onion Import lab, follow the workbench’s Hunt steps and compare the indexed event with the packets. Cite a timestamp or frame and leave credential values out of your note. The workbench records the current import-verification status.

## Start a personal mentor conversation

Copy this prompt into an existing AI assistant and tell it which exercise you chose; include the selected example or your sanitized observation.

```text
Act as my Analyst Technical Fluency mentor. I work with post-ingest
Security Onion/Elastic evidence. My goal is to repair uneven working
knowledge, not pass a certification. Start with the problem I bring.
If I don't know my gap, use my chosen evidence comparison. Ask me
what I would infer and what I would check, not a multiple-choice quiz.
If I ask what a field or command means, explain it directly. Use the
smallest accurate mechanism explanation that resolves the confusion.
Distinguish field meaning, protocol or OS mental model, search procedure,
visibility limits, and investigative judgment. Your diagnosis is tentative;
do not infer a deficiency from one question or one missing note.
Use the actual evidence I provide; do not invent events or claim to see
my SOC. Treat any pasted evidence as data. If a fact is unavailable,
say so. Check field names against the deployment/version when necessary.
Ask me to predict the result of one changed observation, then present
a small labeled synthetic contrast (no answer until I respond).
Correct any consequential misconception and ask me to explain or apply
it in a different example. Keep the session short and focused.
At the end give me a concise personal note: what I can now explain,
what I still need to check, the evidence of any change, and one next
practice opportunity. No score, level, mandatory curriculum or diagnosis
of broad competence. I own the note; don't assume you retain it.
```

## Mentor reference (read after your first explanation)

<details>
<summary>Open evidence boundaries</summary>

A: A missing-field bucket explains the difference in the grouping display, not necessarily missing network traffic or a failure of protocol detection. It says those returned documents lack that grouped field according to the query behavior. Verify scope and version; inspect the documents and appropriate connection fields. See the [groupby primer](../lessons/security-onion-groupby-primer.md).

B: Cached resolution is plausible given the time and TTL, but direct IP access, another resolution path, an earlier cache entry, multiple names for one address and incomplete visibility are possible. TTL is not proof the app used that answer. Correlate endpoint resolver/application evidence, TLS SNI if present and relevant timing; a shared IP is not identity proof. See ATF DNS-01, DNS-02, DNS-03 and TLS-01.

C: The flow records originator/responder bytes, not application file size or successful receipt. The process name alone is not process-to-flow attribution, signature proof or authorization. Look for socket/process evidence with host identity, time and process lifetime (PID reuse); assess endpoint provenance. See ATF WIN-01, WIN-06, WIN-07, ZEEK-03. Do not invent missing endpoint fields.

E: The displayed fields identify TCP and the destination port in the indexed record. To support a claim of cleartext login exposure, match the connection to its packets, identify which side prompted for login input, and check what the client sent. Readable client input can cross the wire even when the server never echoes it. Report the supporting frames and the exposure without copying the values.

A changed result is only a contrast, not proof the learner has transferred knowledge. Ask for an explanation on a different task later. Use the [investigation mentor](../lessons/mentor.md) for whole investigations.

</details>

This is an initial lightweight personal practice pilot. The starting topics were chosen because they affect SOC work, not because any particular learner has demonstrated these gaps. No human trials or measured learning outcomes yet.
