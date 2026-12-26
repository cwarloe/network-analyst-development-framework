# Native-tool instructor kit: DNS through layered troubleshooting

This is the **instructor-only** companion to the two generic RapidCMI5
learner packages, or a standalone teaching kit using the canonical Markdown
in `lessons/`. Do not upload this ZIP as a cmi5 activity or distribute it to
learners. It contains reviewer solutions, fixture source and readiness tests.

## Prepare the workstation

1. Extract into a new directory. From that directory run
   `sha256sum -c SHA256SUMS` on Linux. Stop if any file is missing or changed.
2. Use an authorized disposable learner VM with Python 3, native dig,
   curl, OpenSSL and Wireshark with already approved loopback capture access.
   For indexed work use a separately authorized Security Onion Import lab.
   These instructions use Linux commands; Windows readiness is not established.
3. Put the fixture scripts in the instructor-owned location, together in one
   directory. Keep instructor source, logs and the reviewer guides unavailable
   to learners. Give the learner only the AU instructions, required capture(s),
   a writable evidence folder and the public certificate or emitter where
   specified. Verify permissions as the actual learner before release.
4. Copy only the assigned PCAPs from `assets/pcaps/` into the learner's
   evidence path. For the original DNS capture, a non-overwriting staging helper
   is available (replace the example destination with the approved path):

   ```bash
   python3 lab/prepare-dns-vm.py --source assets/pcaps/03-dns.pcap --destination DNS-Lab
   python3 lab/prepare-dns-vm.py --verify-only --destination DNS-Lab
   ```

5. From the extracted kit, the instructor can run the offline native fixture
   tests with `python3 -m unittest discover -s lab -p 'test_*.py' -v`.
   These exercise loopback DNS, HTTP and TLS, not GUI access or SOC ingest.

No system DNS or trust configuration changes, external queries, service
registration or administrator access are required for the Python fixtures.

## Assign the actual environment for each AU

| AU | Stage before lesson | Reviewer guide in lessons/ |
|---|---|---|
| Episode 1 — Word in the Ticket | Written work product; no tool or capture needed | 01-what-the-analyst-is-for-reviewer.md |
| Episode 2 — Reading a Conversation | H: story capture and two fresh, separately staged HTTP captures | 02-reading-a-conversation-reviewer.md |
| D1.1 Resolution vs connection | A: DNS fixture, native dig, Wireshark | dns-foundations-reviewer.md |
| D1.2 Pair the exchange | 03-dns.pcap, Wireshark | dns-foundations-reviewer.md |
| D1.3 Names and aliases | 03-dns.pcap, Wireshark | dns-foundations-reviewer.md |
| D2.1 Answer variation | 03-dns.pcap, Wireshark | dns-answer-variation-reviewer.md |
| D2.2 First Hunt | Separate public DNS sample, authorized indexed import | dns-first-hunt-reviewer.md |
| D2.3 Failure patterns | A: DNS fixture, native dig, Wireshark | dns-failure-lab-reviewer.md |
| D3.1 DNS and HTTP | B: DNS/HTTP fixture, dig, curl, Wireshark | dns-http-troubleshooting-reviewer.md |
| D3.2 Timing patterns | A: DNS fixture plus standalone emitter, Wireshark | dns-timing-patterns-reviewer.md |
| D3.3 DNS investigation | 07-suspicious.pcap, authorized indexed import and Wireshark | dns-independent-investigation-reviewer.md |
| T1.1 TCP/HTTP | B: HTTP fixture, curl, Wireshark; 02-conversation.pcap | tcp-http-live-conversation-reviewer.md |
| T1.2 TLS visibility | C: TLS fixture, curl, Wireshark; 04-tls.pcap | tls-live-visibility-reviewer.md |
| T2.1 Layered investigation | D: Layered fixture, dig, curl, Wireshark | layered-service-investigation-reviewer.md |
| T2.2 Shared gateway | shared-gateway.pcap, authorized indexed import and Wireshark | shared-gateway-investigation-reviewer.md |
| Supplemental HTTP response timing (not a cmi5 AU) | E: HTTP timing fixture, curl, Wireshark | http-response-timing-reviewer.md |
| Episode 11 competing explanations (not a cmi5 AU) | G: Story 07-suspicious.pcap and two separately generated local captures, Wireshark or tshark | competing-explanations-lab-reviewer.md |
| Episode 13 judgment practice (not a cmi5 AU) | F: Two-stage handoff fixture, curl, Wireshark or tshark | calibrated-handoff-lab-reviewer.md |
| Supplemental capture scope (not a cmi5 AU) | B: DNS/HTTP fixture, approved tcpdump capture, dig, curl, Wireshark or tshark | capture-scope-investigation-reviewer.md |

For D2.2, obtain the [Wireshark DNS sample](https://wiki.wireshark.org/uploads/__moin_import__/attachments/SampleCaptures/dns.cap)
through the approved source process; it is deliberately not redistributed
in this kit. Follow the canonical first-Hunt lesson and
[import guide](../lessons/security-onion-groupby-primer.md) for the assigned
scope. For D3.3 and T2.2, preflight the actual import ID, time range, fields,
and pivots as described in the learner and reviewer material. A successful
offline Zeek parse is not evidence of successful indexing.

## Start and verify live fixtures

Run each serve command in a private instructor terminal that remains active;
run its check in a separate terminal. All fixtures use IPv4 loopback only.
If an assigned port is busy, do not terminate unrelated processes. Stop only
your own fixture with Ctrl+C, or coordinate another approved high port and
update learner instructions and capture filters accordingly.

**A — DNS (D1.1, D2.3, D3.2), UDP 1053**

```bash
python3 lab/dns-failure-lab.py serve
# Separate terminal:
python3 lab/dns-failure-lab.py verify
```

For D3.2 additionally run `python3 lab/dns-pattern-lab.py verify` before
capture. Give the learner only the standalone `dns-pattern-lab.py` launcher,
not the private DNS server script. In the learner terminal:
```bash
python3 dns-pattern-lab.py emit --window reference
python3 dns-pattern-lab.py emit --window comparison
```
Capture each workload separately using the lesson's actual Wireshark capture
filter. The launcher generates traffic, not an analysis dataset. Do not
inspect its schedule before making the initial finding.

**B — DNS/HTTP (D3.1, T1.1), UDP 1053 and TCP 18080**

Stop your A fixture before starting B; both use the same DNS port.

```bash
python3 lab/dns-http-lab.py serve
# Separate terminal:
python3 lab/dns-http-lab.py verify
```

**C — TLS visibility (T1.2), TCP 18442 and 18443**

Use a fresh public certificate path whose parent already exists and is
learner-readable. Replace the example path in both commands and the learner
instructions. The fixture refuses an existing certificate path.

```bash
python3 lab/tls-visibility-lab.py serve --cert /approved/learner/lab-cert.pem
# Separate terminal:
python3 lab/tls-visibility-lab.py verify --cert /approved/learner/lab-cert.pem
```

**D — Layered investigation (T2.1), UDP 1153 and TCP 18453/18454**

```bash
python3 lab/layered-service-lab.py serve --cert /approved/learner/layered-public.pem
# Separate terminal:
python3 lab/layered-service-lab.py verify --cert /approved/learner/layered-public.pem
```

The TLS fixtures generate temporary private keys, not learner materials.
Use only the supplied public certificate with the scoped CLI trust option
in the lesson; never bypass verification or modify system trust. Use a fresh
certificate path on subsequent launches and preserve learner evidence.

**E — HTTP response timing (supplemental), TCP 18081**

```bash
python3 lab/http-timing-lab.py serve
# Separate terminal:
python3 lab/http-timing-lab.py verify
```

Share only the [learner lesson](../lessons/http-response-timing.md), not the
fixture source or private readiness output. Preflight capture access and
the healthy control. The fixture delays application writes; it does not
implement packet loss or induced path latency.

**F — Calibrated handoff (supplemental), TCP 18086/18087**

Follow the [instructor procedure](../lessons/calibrated-handoff-lab-reviewer.md) for separate before/after stages and cases A and B; do not reveal later evidence until the first dual-audience handoff is saved. No changes to actual network configuration are made.

**G — Competing explanations (supplemental)**

Follow the [reviewer procedure](../lessons/competing-explanations-lab-reviewer.md) to stage the story PCAP and generate (or download from native regression CI) two distinct practice captures. Share only case A for guided practice; reserve case B for independent work. Keep fixture source and key instructor-side. The new practice recordings contain benign local HTTP traffic, not enterprise or endpoint logs.

**H — Reading a conversation (Book 1, Episode 2), TCP 18089**

Use the full repository's `reading-a-conversation` stage manifest on either
delivery path. The worked stage provides 02-conversation.pcap; the guided
and independent stages record separate native loopback workloads. For a
standalone instructor-kit test, run
`python3 -m unittest discover -s lab -p test_conversation_practice.py -v`;
on an authorized Linux capture host, run `python3 lab/check-conversation-native.py`.
The latter checks packets in a temporary directory; the provisioner creates
the actual learner copies. Keep the independent recording and guide out of
the guided stage.

## Release and review

- Check the native commands and required packet/event views in the actual
  learner context. Do not count instructor readiness as a learner result.
- Require the initial evidence-backed work product (native captures, exact
  filters, command results or event references, claim and uncertainty).
- Give the associated reviewer material only after initial submission.
  Preserve the first attempt, review, and revised finding separately.
- A transfer task needs unfamiliar evidence, not a replay of the worked case.
  If the required fresh evidence or indexed lab is unavailable, record the
  blocker rather than substitute a CSV or simulated console.
- cmi5 completion is navigation/completion evidence, not an analytical grade.

