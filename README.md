# Network Analyst Development Framework

Training material for network analysts working in cyber defense. It teaches the reasoning — how to frame a question, weigh evidence, hold competing explanations open, and hand off a judgment someone else can act on — through network subject matter rather than alongside it.

**Read it online:** <https://cwarloe.github.io/network-analyst-development-framework/>

**All nine lessons now exist.** They are listed below and you can read them right now. None has been used by a learner yet — see the [roadmap](ROADMAP.md).

## Laboratory: bring your own analytical environment

Use a real Security Onion installation for hands-on indexed investigations. An authorized workplace training lab, a local x86-64 VM, or a personally rented cloud VM can provide it. If you need a lab, follow the [verified Security Onion Import setup](lab/security-onion-setup.md). The Contabo trial ran Security Onion 3.4.0 and confirmed browser login, PCAP import, and searchable DNS events in Hunt. Keep training data separate from production. See the [capture lab](lab/README.md) for practice data.

Start the DNS VM-first sequence with [D1.1 — A name resolved](lessons/dns-resolution-vs-connection.md), [D1.2 — Match the exchange](lessons/dns-pair-exchange.md), and [D1.3 — Names, aliases and addresses](lessons/dns-alias-addresses.md). Use actual DNS commands and Wireshark, with [separate reviewer guidance](lessons/dns-foundations-reviewer.md). Learner-context readiness tests remain required.

For packet-tool practice before indexed investigations, [When DNS answers change (D2.1)](lessons/dns-answer-variation.md) uses the staged DNS capture, with worked, guided and independent practice and a separate [instructor guide](lessons/dns-answer-variation-reviewer.md).

For live DNS protocol practice, [What actually failed? (D2.3)](lessons/dns-failure-lab.md) uses a [loopback fault fixture](lab/README.md#run-the-controlled-dns-failure-lab) with real DNS queries, controlled failures and a separate instructor debrief.

For independent troubleshooting, [Where did the request fail? (D3.1)](lessons/dns-http-troubleshooting.md) combines live DNS and HTTP checks in a [controlled loopback lab](lab/README.md#run-the-dns-and-http-troubleshooting-lab).

[Same count, different behavior (D3.2)](lessons/dns-timing-patterns.md) uses Wireshark to capture and analyze two [live-generated DNS traffic windows](lab/README.md#run-the-dns-timing-pattern-lab) and distinguish observed timing from claims about intent.

[D3.3 — DNS investigation: is the pattern enough?](lessons/dns-independent-investigation.md) is the DNS capstone, using actual Security Onion Hunt and Wireshark on an existing approved lab capture. The local native-tool preflight is required before assigning it.

**Two delivery paths:** every lab lesson runs either on RangeOS with Moodle (cmi5) or, with neither, as HTML lesson pages plus one lab server such as a Contabo VPS. Both build from the same lessons; see [Two ways to deliver a lesson](docs/delivery-paths.md).

**Moodle delivery:** the [portable DNS course build](.github/workflows/rapidcmi5-dns-course.yml) generates one cmi5 ZIP with all nine DNS AUs from the canonical lessons, without a RangeOS dependency. See [building and testing the package](lab/README.md#build-the-portable-dns-cmi5-course). The learner's real tools, lab services and submitted work remain separate from the cmi5 player.

Continue with the [live TCP/HTTP conversation lab](lessons/tcp-http-live-conversation.md) to capture actual successful and unsuccessful application requests and distinguish the transport from the application layer.

Continue into [live TLS visibility and trust](lessons/tls-live-visibility.md), comparing real TLS 1.2/1.3 captures and verified HTTPS endpoint observations before analyzing a wrong-host certificate error.

Apply those skills to [Four layers, one service report](lessons/layered-service-investigation.md): a live DNS/TCP/TLS/HTTP investigation with distinct service tickets, real loopback packets and a separate reviewer-led revision.

Investigate [One address, several services](lessons/shared-gateway-investigation.md) in Hunt and Wireshark: distinguish DNS answers, same-flow UID correlation, shared-address HTTP/TLS evidence and unobserved application outcomes. The new [capture](assets/pcaps/shared-gateway.pcap) passed native packet/Zeek validation; preflight the local Security Onion import before use.

For supplemental live timing practice, [The request worked; why did it take so long?](lessons/http-response-timing.md) compares native curl timings with Wireshark payload intervals for real HTTP responses. It is separate from the four-AU package and distinguishes a delay before first response bytes from a delay during response delivery.

For practical evidence planning, [Evidence scope: when a packet search returns nothing](lessons/capture-scope-investigation.md) uses simultaneous restricted and broader loopback captures to distinguish acquisition scope from display filters and evidence absence.

**Moodle delivery for transport and application analysis:** [the four-AU portable network application course](.github/workflows/rapidcmi5-transport-course.yml) compiles these four follow-on labs using the pinned official RapidCMI5 builder. See the [upload and lab staging instructions](lab/README.md#build-the-portable-network-application-cmi5-course). The LMS is the instructional guide; the native tools and separate work submissions remain the learning environment.

NADF supplies the investigation packages. [Working an import](lessons/security-onion-groupby-primer.md) covers Grid, import scope, grouping, individual events and packet pivots.

## Learn with an AI tutor

Ask an existing AI assistant with repository access to read [TUTOR.md](TUTOR.md) and tutor you. Bring a technical question, a sanitized evidence excerpt, or an investigation handoff. Start with ATF for a quick knowledge gap, or use a full investigation in a real authorized lab. If the assistant cannot retrieve files, attach the tutor instructions and relevant material. No new tutor platform is required.

## Investigate with a mentor

New to Hunt? Start with [First Hunt — follow a DNS error](lessons/dns-first-hunt.md), a short investigation using the same DNS sample as the setup guide. Group the events, inspect a DNS response, and link it to its Zeek connection record.

Start with one real-tool case: [application failures](lessons/06-application-investigation.md) or [outbound activity](lessons/07-outbound-investigation.md). Each uses a lab-generated PCAP, an open operational assignment, separately held fictional operational records, and a preserved first and revised handoff. Use the [individualized mentor](lessons/mentor.md) with a human or existing AI assistant. If you have studied the worked lesson or capture, the case is practice rather than unfamiliar transfer. The case captures have been inspected at packet level. Their indexed results in 3.4.0 and a learner trial are pending. Read Ethan’s chapter or the worked debrief after your first handoff if you want an independent attempt.

## Technical preparation: Analyst Technical Fluency

[Analyst Technical Fluency gap repair](atf/gap-repair.md) offers quick help with protocol behavior, operating systems and indexed evidence.

## The lessons

| | Lesson | What you do in it | Needs |
|---|---|---|---|
| 01 | **[What the analyst is for](lessons/01-what-the-analyst-is-for.md)** | Pull apart observation, interpretation, and judgment on three small cases | Nothing |
| 02 | **[Reading a conversation](lessons/02-reading-a-conversation.md)** | Narrate a real TCP+HTTP exchange from the packets, and separate "the connection worked" from "the request worked" | Security Onion + packet tools |
| 03 | **[Names and expectations](lessons/03-names-and-expectations.md)** | Build a DNS baseline from real lookups, and find out how much normal looks like anomaly | Security Onion + packet tools |
| 04 | **[What encryption hides](lessons/04-what-encryption-hides.md)** | Work out exactly where the visibility line falls in TLS 1.2 and TLS 1.3 | Security Onion + packet tools |
| 05 | **[Vantage point and evidence](lessons/05-vantage-point-and-evidence.md)** | Build an evidence plan, and work out what your sources can't tell you | Nothing |
| 06 | **[Investigation 06](lessons/06-application-investigation.md)** | Investigate the finance rollout failures, then use [the debrief](lessons/06-when-it-breaks.md) for the fragmentation exercise | Security Onion + packet tools |
| 07 | **[Investigation 07](lessons/07-outbound-investigation.md)** | Weigh competing explanations for outbound traffic, then consult [the debrief](lessons/07-when-its-suspicious.md) | Security Onion + packet tools |
| 08 | **[Judgment and handoff](lessons/08-judgment-and-handoff.md)** | Turn one analysis into a peer handoff and a manager summary | Nothing |
| 09 | **[Capstone — encrypted outbound traffic](lessons/09-capstone-encrypted-outbound-traffic/README.md)** | Work a full case, revise when new evidence lands, then transfer to an unrelated one | Nothing |

Lessons 01, 05, 08 and 09 supply the case in the text. The capture-based lessons use Hunt or Dashboards and pivot to packets when needed. Use Wireshark or `tshark` for detailed packet dissection.

Start with **[lesson 01](lessons/01-what-the-analyst-is-for.md)**. It takes about 90 minutes and needs nothing but a text editor.

Optionally, first: **[what do you already have?](lessons/self-check.md)** — fifteen minutes, seven prompts, no score and nobody sees it. It exists because the course assumes a few things it never teaches, and because the usual way to be missing one is not knowing you are. Most gaps it finds want no action, and it says which.

New to Wireshark? A [two-minute primer](lessons/wireshark-first-look.md) before lesson 02 covers opening a capture, filtering it, and following a stream. A [second primer](lessons/wireshark-fields-primer.md) before lessons 03, 04 and 06 covers filtering on fields, adding columns, and pulling fields out with `tshark`.

### A story running alongside

There is also a [narrative track](narrative/README.md): Ethan Mercer, a developing analyst at Harrowmere Equipment Group, mentored by Dana Shah. It teaches nothing directly; it exists to raise the question the lesson answers. **Fifteen chapters are written** (Book 1, chapters 00-09, and Book 2, chapters 10-14), starting with the [prologue](narrative/00-prologue.md), which takes ten minutes and leads into lesson 01. The track is optional and the lessons stand alone without it. See [Book 1](BOOK-1.md) for the working architecture.

The argument for it is not engagement, it is time: prose can say *"three weeks ago you told me this was fine"* and a single-incident lesson cannot, which is the gap [R005](docs/research/R005-instructional-design-review.md), [R007](docs/research/R007-nice-role-mapping.md) and [R008](docs/research/R008-longitudinal-judgment.md) all reached from different directions.

### About the captures

The captures are generated by [`lab/generate-captures.py`](lab/generate-captures.py) — real sockets, real public DNS resolvers, a real TLS stack — then rewritten into documentation address ranges. Every one is validated before it ships: **Wireshark must dissect it cleanly and Zeek must parse it into logs.** The Zeek check is the one that decides, because the target environment is Security Onion, where an analyst works in Hunt and Dashboards and pivots to the packets only when the logs raise a question. A capture Zeek won't parse is invisible there, however good it looks in Wireshark. See [the lab README](lab/README.md).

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

