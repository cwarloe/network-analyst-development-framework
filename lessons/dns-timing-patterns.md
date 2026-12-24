# D3.2 — Same count, different behavior

A teammate notices periodic DNS activity and asks whether it warrants escalation. Another teammate says nothing changed because today's query count is the same as last time.

Your job is to compare two bounded observation windows, explain what the packet timing actually shows and recommend the next useful evidence before attributing intent.

**Outcome:** Given an analyst VM and two induced DNS workloads, capture actual packets in Wireshark, quantify the timing of lookup patterns, compare plausible explanations and provide a reproducible finding. **Time:** 25–35 minutes, excluding lab deployment. **Requires:** Wireshark with authorized loopback packet-capture access, and the [live pattern lab](../lab/README.md#run-the-dns-timing-pattern-lab). The instructor stages the Python traffic launcher and verifies its endpoint; Python generates traffic, not evidence for analysis. See [D2.1](dns-answer-variation.md) for DNS answer comparison. This is controlled real UDP traffic, not an adversary trace or a production baseline.

## Capture the two observation windows in Wireshark

The instructor starts the local DNS fixture on 127.0.0.1 UDP 1053, then preflights it. Three service names are in scope: portal.training.test., archive.training.test. and control.training.test. Use the actual high port assigned by the instructor.

Before capture, write one prediction: if two windows have the same number of queries, must their spacing be the same?

1. Start Wireshark on the approved loopback capture interface (`lo` on Linux or the loopback traffic capture adapter provided by Npcap on Windows). Use the **capture filter** `udp port 1053 and host 127.0.0.1`. Do not capture other network interfaces or unrelated traffic.
2. In the lab terminal, trigger the reference workload:

   ```bash
   python3 dns-pattern-lab.py emit --window reference
   ```

   On Windows use `py -3` if available. Add `--port` with the actual assigned port if it differs.
3. When the launcher reports completion (roughly eight seconds), stop capture. Save the full capture as `reference.pcapng` in your work directory. Use a new filename if one already exists.
4. Start a fresh capture using the same interface and capture filter. In the terminal run:

   ```bash
   python3 dns-pattern-lab.py emit --window comparison
   ```

5. Stop capture and save the full file as `comparison.pcapng`. If either collection fails, stop, save partial evidence separately and report the blocker. Do not treat missing packets as absence of network activity without first checking capture scope.

Open the captures in Wireshark. Because the fixture uses a nonstandard port, select an appropriate UDP packet and use **Analyze → Decode As** to specify DNS for UDP port 1053 if Wireshark has not already decoded it. Apply the same decoding to both captures. After decoding, apply this **display filter** (update port if assigned differently):

```text
udp.dstport == 1053 && dns.flags.response == 0
```

Each complete capture should show 24 matching DNS requests. The launcher's completion is not proof of capture completeness; verify the displayed count in the Wireshark status bar. Check replies with `udp.srcport == 1053 && dns.flags.response == 1`. Investigate count differences or missing replies before comparing timing; keep both full capture files. Restore the temporary Decode As setting when finished.

## 1. Worked comparison: portal

In each saved capture, apply the request-only filter:

```text
udp.dstport == 1053 && dns.flags.response == 0 && dns.qry.name == "portal.training.test"
```

Count the displayed queries. To compare gap timing directly in Wireshark:

- Ensure the packets are sorted by ascending frame number and no time-reference packets are pinned.
- Choose **View → Time Display Format → Seconds Since Previous Displayed Packet**. With this filter, each time after the first is the measured gap since the preceding displayed query for the same name. Do not use the gap on the first displayed row.
- Record the actual number of requests and representative gaps with their frame numbers. To check replies, use the corresponding name filter with `udp.srcport == 1053 && dns.flags.response == 1`. Inspect questions, transaction IDs, UDP ports and answer records to verify corresponding replies.
- Return to the request-only filter before interpreting the displayed-packet gaps.

The prepared workload sends eight requests for this name per window, roughly one second apart. Compare against your actual packet times and note any variance.

**Worked handoff:** "The portal captures show the same number of requests in both windows and broadly similar gaps. This is consistent with scheduled lookups. The packets do not identify the originating process or establish malicious or benign intent. I would ask for process ownership and expected job scheduling before using timing as a reason to escalate."

The analytical move is to quantify the behavior and distinguish that observation from an explanation.

## 2. Guided comparison: archive

A teammate says regular queries for a second name are enough to identify suspicious automated communication.

Use the native Wireshark display filter and time setting to compare archive in both captures. Before inspecting, predict what comparable timing might establish about the behavior and what it would not establish about intent. Inspect the response evidence separately.

Save your finding and one specific next evidence request. If needed, adapt the worked filter with the new name. Both names were queried on one VM; the names are not separate client identities.

## 3. Independent investigation: control

A new request arrives: "Control's DNS volume is unchanged, so can we close the observation?"

Analyze the control name in both captures without the worked sequence in front of you. Choose an appropriate filter, compare query counts and gap timing, and inspect the replies. Use Wireshark to support the finding; an I/O Graph with an appropriate request-only display filter and short interval can be useful, but is not required if direct packet gaps answer the question.

Submit the original PCAPNG captures and an initial handoff:

- Direct answer to the teammate, the observation scope and capture filenames.
- Exact display filter, request counts, matched response evidence, and at least two observed gap values or statistics from each window. Cite frame numbers.
- What changed and what remained stable? A possible routine explanation and a concerning explanation that warrants checking, without implying either was established.
- One specific next information request (such as relevant job scheduling or endpoint process history) and how its result would change your decision.
- Any missing capture evidence or help used.

After submitting, ask the reviewer for an additional operational observation. Preserve the original handoff and captures; revise the handoff using the new information and explain what remains unknown.

## Later transfer in Security Onion

For an independent unfamiliar case, use a separate, locally prepared DNS investigation in **Security Onion Hunt** covering a meaningful operational time range and a comparable reference period. Use indexed events for grouping/query timing and pivot to native packet evidence where needed. The single-VM loopback fixture above is not visible automatically to a remote sensor, and its nonstandard DNS port/link type must not be assumed to ingest as DNS. The instructor must provide a verified import or standard-port sensor-visible traffic from a separate authorized lab and confirm actual indexed field names and scoped queries before assigning that task. Do not replace missing indexed evidence with a CSV or simulated console.

Native tool references: [Wireshark loopback capture](https://wiki.wireshark.org/CaptureSetup/loopback), [time display settings](https://www.wireshark.org/docs/wsug_html_chunked/ChUseViewMenuSection), [Decode As](https://www.wireshark.org/docs/wsug_html_chunked/ChCustProtocolDissectionSection), [DNS display filters](https://www.wireshark.org/docs/dfref/d/dns.html).
