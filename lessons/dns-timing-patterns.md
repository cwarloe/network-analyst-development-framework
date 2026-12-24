# D3.2 — Same count, different behavior

A teammate notices periodic DNS activity and asks whether it warrants escalation. Another teammate says nothing changed because today's query count is the same as last time.

Your job is to compare two bounded observation windows, explain what the timing actually shows and recommend the next useful evidence before attributing intent.

**Outcome:** Given two live-generated observations and a bounded question, quantify the timing of lookup patterns, compare plausible explanations, and provide a reproducible, proportionate finding. **Time:** 25–35 minutes, excluding lab deployment. **Requires:** the [live pattern lab](../lab/README.md#run-the-dns-timing-pattern-lab), an approved learner VM with Python 3 and a spreadsheet or other approved CSV analysis tool. Optional: Wireshark for packet-level confirmation. See [D2.1](dns-answer-variation.md) for DNS answer comparison. This is controlled real UDP traffic, not an adversary trace or a production baseline.

## Collect your two observations

The instructor starts the local DNS fixture on 127.0.0.1 UDP 1053 and preflights it. Three routine service names are in scope: portal.training.test., archive.training.test., and control.training.test.

Before collecting, write one prediction: if two windows have the same number of queries, must their spacing be the same?

In the VM, open the directory where the instructor staged the client script. Run:

```bash
python3 dns-pattern-lab.py collect --window reference --output reference.csv
python3 dns-pattern-lab.py collect --window comparison --output comparison.csv
```

On Windows use `py -3` instead of `python3` if available. If a different port was assigned, add `--port` with the assigned port to each command. Use new filenames rather than overwriting evidence. Each successful run takes about eight seconds and records 24 actual query attempts and their responses. If a run stops or the CSV is incomplete, preserve it and notify the instructor; do not interpret it as an absence of traffic.

Open both CSVs as separate sheets or files. The observations record client probe start time (UTC and monotonic elapsed seconds), query name/type, endpoint and observed reply. Elapsed/probe times are not packet capture timestamps; use a packet capture if the exact wire timing matters. If the instructor has approved loopback capture, use Wireshark with a bounded UDP port filter; a nonstandard port may require Decode As DNS. Start before the assigned collection, stop afterward, and retain only the assigned lab traffic.

## 1. Worked comparison: portal

Filter each file to `query_name = portal.training.test.`. Count the rows in each window and check whether each received a positive reply. Sort by numeric `probe_elapsed_s`. To calculate gaps, subtract each preceding elapsed time from the next, **within the same name and same window**. In a spreadsheet, if sorted elapsed times are in column C, enter `=C3-C2` in the row after the first observation and fill downward. Do not calculate a gap across the two files.

The prepared workload makes eight attempts for this name per window, roughly one second apart. Verify your actual results and record the observed range of gaps; OS scheduling may introduce small variation.

**Worked handoff:** "The portal comparison contains the same number of observed positive lookups as the reference and broadly similar gap timing. This is consistent with repeated scheduled lookups. It does not identify the originating process or establish malicious or benign intent. If the task is to decide whether this repeated traffic warrants escalation, I would ask for process ownership and expected job scheduling before treating timing as decisive."

The analytical move is to quantify the behavior and distinguish that observation from an explanation.

## 2. Guided comparison: archive

A teammate says regular queries for a second name are enough to identify suspicious automated communication.

Without copying the portal's values, calculate the counts and gaps for archive in both windows. Predict what comparable timing would establish about the two names' behavior and what it would not establish about intent.

Record your finding and one specific next evidence request. If needed, use the worked method. Keep the two names distinct; these probes all originate on one VM, and a name is not equivalent to a different client.

## 3. Independent investigation: control

A new request arrives: "Control's DNS volume is unchanged, so can we close the observation?"

Analyze the control name without the previous walkthrough. Select a representation that reveals its timing across both windows (for example, a scatter plot of observed elapsed seconds by window, a small gap table, or a count-by-time interval). Save the actual values, not just a screenshot.

Submit an initial handoff:

- Direct answer to the teammate, with the observation scope and exact filenames.
- Counts, reply outcomes and at least two observed timing statistics or representative gaps from each window; explain why your chosen representation is useful.
- What changed and what remained stable? A possible routine explanation and a concerning explanation that would warrant checking, without implying either is established.
- One specific next information request (such as relevant job scheduling or process history) and how its result would change your decision.
- Any missing data or help used.

After submitting, ask the reviewer for an additional operational observation. Preserve your initial handoff, revise it using the new information, and explain what remains unknown.

**Later transfer:** compare a distinct locally authorized capture or indexed DNS observation over a meaningful operational time window, with endpoint/process context and a comparable prior observation. Do not treat these two eight-second synthetic workloads as an operational baseline or repeat them as an unfamiliar case. Security Onion ingest and fields need separate live validation.

No external names, connections or data payloads are part of this exercise; all lookups are ordinary A requests to the assigned local fixture.
