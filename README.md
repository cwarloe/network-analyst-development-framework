# Network Analyst Development Framework

Training material for network analysts working in cyber defense. It teaches the reasoning — how to frame a question, weigh evidence, hold competing explanations open, and hand off a judgment someone else can act on — through network subject matter rather than alongside it.

**Read it online:** <https://cwarloe.github.io/network-analyst-development-framework/>

**All nine lessons now exist.** They are listed below and you can read them right now. None has been used by a learner yet — see the [roadmap](ROADMAP.md).

## Laboratory: bring your own analytical environment

Use a real Security Onion installation for hands-on indexed investigations: an authorized workplace training lab, a local x86-64 VM or dedicated home lab, or a personally rented cloud VM. For learners without a suitable lab, the intended fallback is a low-cost, repeatable setup using the official installation image and a few verified setup steps/scripts. That fallback has not yet been installation-tested; do not promise a price or one-command install. See the [capture lab](lab/README.md) and [official Import documentation](https://docs.securityonion.net/en/3/main/first-time-users/). Keep training data separate from production. Existing written lessons remain usable with their listed tools; the browser SOC prototype is not a prerequisite or an alternative development track.

NADF supplies the investigation packages, not a replica of the analytical environment. New development prioritizes real ingestible captures, context, tasks and feedback.

## Learn with an AI tutor

Ask an existing AI assistant with repository access to read [TUTOR.md](TUTOR.md) and tutor you. Bring a technical question, a sanitized evidence excerpt, or an investigation handoff. Start with ATF for a quick knowledge gap, or use a full investigation in a real authorized lab. If the assistant cannot retrieve files, attach the tutor instructions and relevant material. No new tutor platform is required.

## Investigate with a mentor

Start with one real-tool case: [application failures](lessons/06-application-investigation.md) or [outbound activity](lessons/07-outbound-investigation.md). Each uses a lab-generated PCAP, an open operational assignment, separately held fictional operational records, and a preserved first and revised handoff. Use the [individualized mentor](lessons/mentor.md) with a human or existing AI assistant. If you have studied the worked lesson or capture, the case is practice rather than unfamiliar transfer. Actual SO 3.2 ingestion and human learner review remain outstanding.

## Technical preparation: Analyst Technical Fluency

[Open the interactive ATF console](https://cwarloe.github.io/network-analyst-development-framework/atf/). Optional, searchable support for uneven technical knowledge: protocol mechanics, observable artifacts, normal behavior and evidence limitations. No prerequisite gate or assessment scores.

## The lessons

| | Lesson | What you do in it | Needs |
|---|---|---|---|
| 01 | **[What the analyst is for](lessons/01-what-the-analyst-is-for.md)** | Pull apart observation, interpretation, and judgment on three small cases | Nothing |
| 02 | **[Reading a conversation](lessons/02-reading-a-conversation.md)** | Narrate a real TCP+HTTP exchange from the packets, and separate "the connection worked" from "the request worked" | Capture + Wireshark |
| 03 | **[Names and expectations](lessons/03-names-and-expectations.md)** | Build a DNS baseline from real lookups, and find out how much normal looks like anomaly | Capture + Wireshark |
| 04 | **[What encryption hides](lessons/04-what-encryption-hides.md)** | Work out exactly where the visibility line falls in TLS 1.2 and TLS 1.3 | Capture + Wireshark |
| 05 | **[Vantage point and evidence](lessons/05-vantage-point-and-evidence.md)** | Build an evidence plan, and work out what your sources can't tell you | Nothing |
| 06 | **[When it breaks](lessons/06-when-it-breaks.md)** | Tell five faults apart from one user complaint, find out which aren't network problems, and meet the one that leaves no trace at all | Captures + Wireshark |
| 07 | **[When it's suspicious](lessons/07-when-its-suspicious.md)** | Argue the benign and the malicious reading of the same traffic before choosing between them | Capture + Wireshark |
| 08 | **[Judgment and handoff](lessons/08-judgment-and-handoff.md)** | Turn one analysis into a peer handoff and a manager summary | Nothing |
| 09 | **[Capstone — encrypted outbound traffic](lessons/09-capstone-encrypted-outbound-traffic/README.md)** | Work a full case, revise when new evidence lands, then transfer to an unrelated one | Nothing |

Lessons 01, 05, 08 and 09 need nothing at all — the case is supplied in the text. Lessons 02, 03, 04, 06 and 07 work against real packet captures in [`assets/pcaps/`](assets/pcaps/) and need Wireshark or `tshark`. Lesson 08 assumes 01–07, so it lands best with someone who already has some analysis or IT-ops background.

Start with **[lesson 01](lessons/01-what-the-analyst-is-for.md)**. It takes about 90 minutes and needs nothing but a text editor.

Optionally, first: **[what do you already have?](lessons/self-check.md)** — fifteen minutes, seven prompts, no score and nobody sees it. It exists because the course assumes a few things it never teaches, and because the usual way to be missing one is not knowing you are. Most gaps it finds want no action, and it says which.

New to Wireshark? A [two-minute primer](lessons/wireshark-first-look.md) before lesson 02 covers opening a capture, filtering it, and following a stream. A [second primer](lessons/wireshark-fields-primer.md) before lessons 03, 04 and 06 covers filtering on fields, adding columns, and pulling fields out with `tshark`. New to the Hunt screen? A [third primer](lessons/security-onion-groupby-primer.md) before Hunt 02 covers stacking events with `groupby` in Security Onion.

### A story running alongside

There is also a [narrative track](narrative/README.md): Ethan Mercer, a developing analyst at Harrowmere Equipment Group, mentored by Dana Shah. It teaches nothing directly; it exists to raise the question the lesson answers. **Fifteen chapters are written** (Book 1, chapters 00-09, and Book 2, chapters 10-14), starting with the [prologue](narrative/00-prologue.md), which takes ten minutes and leads into lesson 01. The track is optional and the lessons stand alone without it. See [Book 1](BOOK-1.md) for the working architecture.

The argument for it is not engagement, it is time: prose can say *"three weeks ago you told me this was fine"* and a single-incident lesson cannot, which is the gap [R005](docs/research/R005-instructional-design-review.md), [R007](docs/research/R007-nice-role-mapping.md) and [R008](docs/research/R008-longitudinal-judgment.md) all reached from different directions.

### About the captures

The captures are generated by [`lab/generate-captures.py`](lab/generate-captures.py) — real sockets, real public DNS resolvers, a real TLS stack — then rewritten into documentation address ranges. Every one is validated before it ships: **Wireshark must dissect it cleanly and Zeek must parse it into logs.** The Zeek check is the one that decides, because the target environment is Security Onion, where an analyst works in Hunt and Kibana and pivots to the packets only when the logs raise a question. A capture Zeek won't parse is invisible there, however good it looks in Wireshark. See [the lab README](lab/README.md).

The lessons show fields under the names **Security Onion actually indexes them** — `source.ip`, `connection.state`, `dns.query.name` — not the names Zeek writes. An analyst working a case never types `id.orig_h`. [`lessons/field-names.md`](lessons/field-names.md) is the mapping, taken from Security Onion's own ingest pipelines, for anyone running Zeek directly against the captures.

Two lessons declare known gaps rather than papering over them. **06** covers refused, dropped, reset, slow and fragment loss, but not packet loss or induced latency — those need traffic impairment the capture lab cannot produce without privileges. **07** uses lab-generated shapes rather than real adversary traffic; [R004](docs/research/R004-pcap-and-telemetry-sourcing.md) cleared the CIC and Stratosphere corpora for that, and it is the natural next step. Both lessons say so themselves. See the [roadmap](ROADMAP.md).

## Using this with a learner

Every lesson ends in a work product — a written assessment, a plan, a handoff — not a quiz. There are no scores, levels, or pass marks anywhere in this repository, deliberately: nothing here has been validated well enough to grade anyone.

**No lesson here has been used by anyone other than its author.** That is the single biggest gap in the project — bigger than any missing content. If you run one with someone, [`lessons/run-records.md`](lessons/run-records.md) covers which lesson to pick, how to sit in the room without wrecking the data, and what to write down.

The capstone also has a [fresh case for a later session](lessons/09-capstone-encrypted-outbound-traffic/later-case.md), with a separate review and optional supervised workplace application. Its purpose is to inspect reasoning after a delay; it has not been tried with a learner.

## The rest of the repository

- **[COURSE.md](COURSE.md)** — the nine-lesson plan and why it's ordered this way
- **[lessons/field-names.md](lessons/field-names.md)** — what each field is called in Security Onion, versus what Zeek writes
- **[ROADMAP.md](ROADMAP.md)** — what happens next
- **[docs/architecture.md](docs/architecture.md)** — the design principles the lessons follow, and the honest limits on what this project has established
- **[docs/capability-model.md](docs/capability-model.md)** and **[docs/evidence-model.md](docs/evidence-model.md)** — the vocabulary lessons refer to (OE-2, EF-1, and so on)
- **[docs/research/](docs/research/)** — the research the design rests on
- **[docs/archive/](docs/archive/)** — superseded design documents and decision records, kept for history

## License

[CC BY-NC-SA 4.0](LICENSE). Share and adapt with attribution, noncommercially, under the same terms. Commercial use requires separate permission.
