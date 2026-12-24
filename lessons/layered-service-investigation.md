# Four layers, one service report

**Your assignment:** The training service desk has reported intermittent-looking HTTPS failures. They want to know which owner should investigate each service, not simply whether the page opens. You have a known-good control and four independent service tickets. The reports are fictional; your packet and command evidence is real traffic from the assigned lab.

**Outcome:** Independently isolate the earliest demonstrated barrier in a DNS → TCP → TLS → HTTP exchange, distinguish a later-layer check from a restored end-to-end connection, and communicate an evidence-bounded next action. This is practice toward OC-2/4, OE-2/3, IR-2/3/5, JU-1/2, CT-1 and LR-1/2 in the [capability model](../docs/capability-model.md). No score or mastery claim.

**Prerequisites:** [DNS/HTTP troubleshooting](dns-http-troubleshooting.md), [TCP/HTTP conversation](tcp-http-live-conversation.md) and [TLS visibility and trust](tls-live-visibility.md). Allow roughly 45–60 minutes; this is a planning estimate, not tested pacing.

## The service inventory

Your instructor has staged a public certificate named `layered-public.pem` in your working directory and started an isolated fixture on the same learner VM. Use a Linux terminal with `dig` and `curl`, and Wireshark with approved capture access. Your scope is **127.0.0.1 only**. The private key, service configuration and verification script are instructor material; do not inspect them during the investigation.

All five services should return an A record for 127.0.0.1 and a verified HTTPS 200 from `/health`. The assigned DNS service is UDP 1153 (not the OS resolver). All service names end in `training.test`.

| Service | HTTPS port | Initial report |
|---|---:|---|
| dispatch.training.test | 18453 | Control: expected healthy |
| inventory.training.test | 18453 | Health check unavailable |
| schedule.training.test | 18454 | Health check unavailable |
| billing.training.test | 18453 | Health check unavailable |
| metrics.training.test | 18453 | Health check unavailable |

If using custom ports supplied by your instructor, substitute them consistently. If you cannot access the same loopback interface, certificate or approved capture permission, report a lab readiness issue; do not change network/security settings or try public endpoints.

## Worked comparison: dispatch

Before opening the tools, predict: what should a DNS answer, TCP establishment, TLS verification and HTTP response each establish? What would a good DNS answer *not* establish?

1. In Wireshark open the loopback interface (usually **lo** on Linux). Set capture filter `host 127.0.0.1 and (udp port 1153 or tcp port 18453 or tcp port 18454)` before beginning. Start the capture.
2. In the terminal send one direct query:

   ```sh
   dig @127.0.0.1 -p 1153 dispatch.training.test. A +time=1 +tries=1 +norecurse +noedns
   ```

   Read the status, question, answer and returned address. This is **not** the operating system's default DNS resolution.
3. Test the named HTTPS endpoint, explicitly supplying the lab address and public certificate:

   ```sh
   curl -q --noproxy '*' --max-time 5 --cacert ./layered-public.pem --resolve dispatch.training.test:18453:127.0.0.1 -v https://dispatch.training.test:18453/health
   echo "curl exit: $?"
   ```

   `--resolve` makes a temporary per-command address substitution; the URL still supplies the TLS identity and HTTP Host. `--cacert` supplies trust for this request, not the system trust store. Do not use `-k` / `--insecure`. The `-q` first option prevents local curl configuration from affecting the test. `--noproxy '*'` avoids proxy routing.
4. Stop and save the bounded capture. On custom ports, Wireshark may not automatically recognize the protocols: select a relevant packet, **Analyze → Decode As**, and set UDP port 1153 to DNS and TCP port 18453 to TLS. Do not decode port 18454 as TLS merely because inventory says it should carry HTTPS.
5. Use `dns.qry.name == "dispatch.training.test"` to find the query/reply. Use `tcp.port == 18453`, then select the connection and apply `tcp.stream == N` with the actual stream number. Find SYN, SYN/ACK, ACK, ClientHello, ServerHello and encrypted records. Inspect the ClientHello server-name extension. The terminal should report a verified HTTPS response, expected 200. The capture without session secrets does not independently show that HTTP result.

A good handoff from this control is limited: the lab DNS service returned the expected address, and a separately addressed connection established TCP and verified HTTPS for dispatch. It does **not** prove a normal OS-resolved application request succeeded. Record your own actual frames and output in place of the expected observations.

## Guided investigation: inventory

The service desk asks whether the application owner should be paged. Before each command, write what observation would make you change your mind.

- Compare the named DNS answer with the inventory. What uncertainty remains if the answer is absent?
- Decide whether a bounded, explicit-address HTTPS check is useful and why. Use the inventory only, not another address obtained elsewhere.
- Save the DNS frames and the separate HTTPS stream. Distinguish the path your command actually used from the user-reported path.
- In one paragraph, recommend an owner and next check. Say what you still cannot conclude about normal end-to-end access.

If stuck, revisit the dispatch reasoning and DNS/HTTP lesson. Do not read the instructor solution yet.

## Independent transfer: three tickets

Investigate schedule, billing and metrics without a prescribed command sequence. Choose checks that discriminate competing explanations; each ticket has a separate cause in this fixture. Capture one bounded file per ticket to avoid confusing streams. The inventory gives the only permitted destination and ports.

Use the control if your tool behaves unexpectedly. A zero curl exit alone does not establish HTTP 200 (the command above does not use `--fail`); a nonzero exit alone does not identify a fault. Use the actual error and packets. When a TLS identity check fails, distinguish transport establishment from peer authentication. Do not infer an HTTP result beyond the trust failure. After an HTTP response, distinguish the returned status from proof of a specific backend cause.

For each ticket submit:

- Initial hypothesis, a credible alternative and a predicted discriminating observation.
- Exact commands/results and capture filename, frame numbers, stream ID, timestamp and observation vantage. Record “not observed” rather than inventing a frame.
- A short causal explanation: earliest supported layer, confirmed healthy layers, untested layers, and whether any bypass changes the claim.
- One proportionate handoff: likely owner, evidence-backed confidence and next authorized check. Do not restart or reconfigure anything.

Close with a ranked recommendation for which owners should investigate, not a severity ranking based on port or error count.

## Revise after feedback

Submit the first assessment and captures before viewing the reviewer guide. Your reviewer will provide a **fictional follow-up observation** after the initial handoff; it is not an observed packet or indexed event. Preserve the first version, explain whether the new information changes scope or confidence, and provide a revised recommendation. Record any assistance received.

If you previously saw the fixtures or reviewer answers, label this as practice, not unfamiliar transfer. Native Security Onion correlation is a separate future exercise: this same-host loopback capture does not prove a remote sensor saw or indexed these packets. No simulated SOC or exported table is required.
