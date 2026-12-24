# Reviewer only — Evidence scope

Hold this guide separately until the learner submits their first handoff. Confirm the approved same-VM fixture, dig, curl, capture permissions, Wireshark or tshark, and an empty writable evidence folder. Both capture processes must report readiness before each workload. Use a new filename for every attempt; stop only the learner's capture processes. No machine settings need changing.

## Expected real observations

| Workload | DNS response | Direct HTTP response |
|---|---|---|
| catalog (worked) | NOERROR, one A record | HTTP 200 |
| orders (guided) | NOERROR, one A record | HTTP 503 |
| reports (independent) | NXDOMAIN | HTTP 200 |

The HTTP requests deliberately specify the destination with curl --resolve, so the DNS query and HTTP connection are separate controlled observations. A 200 demonstrates only the response to that direct request; it does not prove normal client name resolution or every application function.

In the worked and guided captures, the DNS-only acquisition filter excludes all TCP 18080 packets; clearing display filters cannot recover them. The broad capture includes both. In the independent case the HTTP-only capture excludes UDP 1053; it contains the HTTP exchange but not the negative DNS response. The broad capture can corroborate both. Verify actual packet references rather than exact frame counts, which can vary.

## Feedback

Ask the learner to demonstrate the difference between the two files with the same display filter and with it cleared. Ask what the acquisition filter allowed, which packets are actually retained and why a zero result is not equivalent to absence of communication. Distinguish a broad packet view from universal visibility; both recordings use one local interface and short bounded windows.

For the independent ticket, ask whether the learner distinguished normal DNS resolution from the explicit address override, and whether the 200 response is evidence that the negative DNS result was false. It is not. Release the instructor explanation only after the first handoff: the fixture is intentionally configured with independent DNS and HTTP behavior. Ask for a revised finding which separates this new configuration evidence from the native observations.

No model response should be graded by a predetermined frame count or completion time. If the learner already knows the reports outcome from D3.1, this is independent practice in capture scope and evidence planning, not an unfamiliar service outcome. Provide another authorized capture-scope case before claiming unfamiliar transfer. Native CI is an infrastructure regression, not a learner trial or evidence of indexed Security Onion access.
