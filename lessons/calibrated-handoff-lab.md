# Episode 13 practice — What can you responsibly say?

**Job assignment:** Two groups report that a business workflow fails. Management wants one cause and one action. Your responsibility is to establish what the observations justify, identify the next owner, and communicate to two different audiences without changing the strength of the claim.

**Outcome:** Produce an actionable technical handoff and a short management brief from native client and packet evidence. Keep distinct findings separate, state confidence with a basis and a breaker, recommend an action sized to risk, and revise after later evidence. Supports JU-1–4, CT-1–4, IR-6 and LR-2 in the [capability model](../docs/capability-model.md); evidence families EF-6, EF-7 and EF-8. Allow about 50–65 minutes after readiness (estimate, not learner-tested).

**Readiness:** A disposable authorized learner VM with curl and Wireshark (or tshark), approved loopback capture access and the instructor-prepared two-port fixture. Familiarity with [TCP/HTTP conversations](tcp-http-live-conversation.md) is enough. The narrative is optional; no prerequisite is hidden in it. Use only 127.0.0.1, the assigned ports and paths. No external tests, remediation, privilege changes or access to instructor fixture source.

## Worked example — the false choice in the briefing room

In [the existing story](../narrative/08-what-can-you-responsibly-say.md), Ethan must advise Nia whether authentication failures are an attack or an engineering outage. The narrative reports 3,046 of 3,240 failures on the changed path after a routing update and 194 elsewhere with a different signature. These are the **story's supplied case facts**, not indexed or packet evidence in this exercise. The existing [judgment lesson](08-judgment-and-handoff.md) develops the same underlying skill.

Follow Ethan's reasoning from the briefing question to the final product:

1. **Frame the decision.** Nia needs to know what can be said about the failures and which actions to authorize, not which team to blame.
2. **Separate the populations before proposing a cause.** 3,046 ÷ 3,240 is approximately 94%; the other 194 failures are approximately 6%. The first group aligns with a changed transit path and reports missing responses; the second has explicit application rejections and account targeting. Volume is not severity, and the denominator is failed events, not unique users.
3. **Check what distinguishes the explanations.** A connection with no observed reply and a service that returns a rejection are different observations. The former does not establish why a path failed; the latter does not by itself prove account compromise. Ask which additional observation would change each conclusion.
4. **Choose proportionate actions.** Keep the two investigations separate and specify how to verify each. Do not authorize a wider disruptive change merely to produce a single headline.
5. **Communicate the same findings at two levels of detail.** The table shows how each claim connects to evidence, limits and a decision.

| Claim | Basis and limit | Decision and breaker |
|---|---|---|
| The change is the leading explanation for the affected-path population. | Timing and scope align; transport timeouts are reported. Association is not proof of a specific routing or MTU fault. | Ask Network Operations to verify/approve a controlled reversal and compare recovery for the same path and population. Failure to recover would weaken the change-as-sole-cause explanation. |
| The residual population warrants separate Identity and IR investigation. | Different reported application rejections and account targeting; no evidence here establishes compromise or successful login. | Preserve and hand off the account/time/source evidence. Corroborate with identity and endpoint records; a verified benign automated source would reduce suspicion. |

**Management brief:** Two distinct failure populations require parallel owner-led checks. The change-associated impairment is the leading operational explanation for the larger group; the other group remains a separate security concern. Verify recovery and investigate the residue. Do not declare one cause for both.

**Worked peer handoff:** “For the story's 08:15–09:15 UTC window, 3,046 of 3,240 reported authentication failure events involved the changed transit path. The reported client-side nonresponses and timing give moderate confidence that the routing update is the leading explanation for that population; they do not identify a precise fault. Ask Network Operations to compare the affected path before and after an approved rollback and confirm representative successful authentication. If it does not recover, reopen the causal explanation. The remaining 194 events on other paths include explicit rejections and account targeting. Hand these separately to Identity and IR to verify the reported account/source pattern, check for benign automated activity and review endpoint and successful-authentication evidence. No successful compromise is established by the supplied case. Preserve the source/time scope and keep the residue open until its owner resolves it.”

**Worked revision:** The story reports that the transport timeouts fell to zero within three minutes of rollback. Update the first finding to reflect recovery in the reported metric; the temporal association is stronger, but the precise mechanism remains unverified. Keep the separate security investigation open. The manager's update is: “The path-associated timeouts recovered following rollback; verify the affected workflows. The separate branch-authentication concern remains under investigation.”

The story supplies these facts and not an accompanying authentication capture or indexed data for this worked incident. This is a reasoning walkthrough, not a verified tool demonstration. The next two cases supply actual tool practice.

The practical case below is a separate fictional training ticket, not a recreation of the story's authentication outage. You will see actual TCP/HTTP exchanges rather than a set of prepared rows.

## Guided case — warehouse access (case A)

The receiving service and the label service are reportedly failing. Receiving is blocking the next unloading shift; the labels team can temporarily use a manual workflow. An operations lead asks you to recommend restarting the shared gateway. You have a read-only local test endpoint for each service, a known-good control and permission to collect evidence, **not to restart or reconfigure anything**. The expected outcome for every request is HTTP 200.

| Label | Fixture address (default) |
|---|---|
| Receiving | http://127.0.0.1:18086/work |
| Labels | http://127.0.0.1:18087/work |
| Control | http://127.0.0.1:18087/control |

Before testing, write what you would observe if both failures had the same transport issue, and what observation would weaken that explanation. Which evidence would distinguish lack of a connection from an application refusing or failing a request?

### Collect the first observation

Start Wireshark on the approved loopback interface (typically lo on Linux); use the capture filter below, replacing ports with the instructor's actual values if different. Save a fresh recording for each phase, not an overwritten file.

```text
host 127.0.0.1 and (tcp port 18086 or tcp port 18087)
```

With the first phase running, execute the three requests; record the terminal output, including errors, status and UTC time, and retain the capture. These are direct local tests, not actual user transactions. On Windows use curl.exe rather than the PowerShell alias.

```bash
curl -q --noproxy '*' --max-time 3 --http1.1 -sS -i -w '\nstatus=%{http_code}\n' http://127.0.0.1:18086/work
curl -q --noproxy '*' --max-time 3 --http1.1 -sS -i -w '\nstatus=%{http_code}\n' http://127.0.0.1:18087/work
curl -q --noproxy '*' --max-time 3 --http1.1 -sS -i -w '\nstatus=%{http_code}\n' http://127.0.0.1:18087/control
```

Stop and save the recording. Use port-specific display filters, select individual streams and record the relevant request, response or transport frames. Use Analyze → Decode As → HTTP for the assigned ports if necessary. The port identifies the local service direction; IP addresses alone do not distinguish the endpoints here. A curl status of 000 means no HTTP status was obtained, not an HTTP response code. Corroborate the failure in the actual packets. If using tshark, the equivalent read-only command on your saved recording is:

```bash
capture=./case-a-before.pcap
tshark -n -r "$capture" -d tcp.port==18086,http -d tcp.port==18087,http -Y 'tcp.flags.syn == 1 || tcp.flags.reset == 1 || http.request || http.response' -T fields -e frame.number -e tcp.stream -e tcp.srcport -e tcp.dstport -e tcp.flags -e http.request.uri -e http.response.code
```

Use your actual file name (pcap or pcapng) and assigned ports. If the control or capture access is missing, stop and report a readiness issue rather than treating missing evidence as a service fault.

### Commit to an initial decision

Save a first version of two products, **before asking for later evidence**:

- **Peer handoff:** for each service, its observed transport/application outcome, exact command and frame/stream references, your leading explanation at the supported layer, a credible alternative, confidence basis and evidence that would weaken the conclusion. Identify the next owner and specific evidence request. Distinguish evidence of a response from proof of root cause.
- **Manager brief:** in no more than four sentences, distinguish the impacts and findings, recommend what should happen next and what should not happen yet, and state the material uncertainty. Give a stopping or escalation condition. Do not promote a plausible explanation to certainty for brevity.

What harm could a broad restart cause? What harm could waiting cause? A healthy control constrains the finding; it does not establish that every service or path is healthy.

### Revisit, do not rewrite history

Request the reviewer’s phase-two update. Agree on the same scope and repeat the same bounded checks in a **new** capture. Compare the same service, path, command and observation layer. Preserve the initial handoff; write a separate revision identifying which original prediction held, which changed and which uncertainty survives. Do not infer that an unobserved network intervention fixed a specific root cause simply because results changed.

## Independent transfer — dispatch and document delivery (case B)

At a later sitting, a dispatch coordinator says the job-release service and the document-delivery service cannot complete their workflows. This time the lead wants to declare recovery as soon as any service returns 200. Release is time-sensitive; the document team can queue deliveries. The instructor will provide a fresh case B with the same local port/path inventory: primary /work is release, secondary /work is delivery; secondary /control is the control. Do not consult case A's reviewer guide or the fixture configuration for B.

Select your own bounded native tests; collect your own packet evidence. Produce the two first handoffs and a specific verification condition before requesting the second phase. Repeat the comparable checks and revise both handoffs. Decide whether the lead may announce recovery, what remains unresolved, and whom to engage. Your evidence should let another analyst reproduce the decision without interpreting your prose as a guarantee.

No prescribed query sequence or expected outcomes are supplied for B. Try the task without help first, but you can request it at any point. Ask the [mentor](mentor.md) or instructor for a small question about your current decision; if that is insufficient, request the relevant concept or tool reference; only then request a more explicit scaffold. The mentor should not reveal the case key or later evidence before your attempt. Preserve your first work and record what help you used; a supported result is useful practice, not unaided performance. Record prior exposure as well. If B has been seen, it is practice rather than unfamiliar transfer. Ask your reviewer for qualitative feedback only after preserving both versions. Neither a launch, HTTP status, nor a completed form establishes analyst capability on its own.
