# Live conversation lab — reviewer companion

For [the native lab](tcp-http-live-conversation.md). Keep this guide out of the initial learner view.

## Readiness

- Start the [D3.1 fixture](../lab/README.md#run-the-dns-and-http-troubleshooting-lab) on the assigned learner VM, confirm the native curl commands and test loopback capture with the chosen port. The fixture's request/status cases were validated with real curl in the DNS native-tool CI run. This does not prove the Wireshark GUI capture path.
- Stage the original `02-conversation.pcap` and verify it opens. The expected packet evidence below is documented in [Lesson 02](02-reading-a-conversation.md) and derived from the existing validated recording. If using Hunt, first perform and verify a separate import with the indicated absolute time scope and actual dataset values.
- Keep generated PCAPNGs and notes in the learner's assigned work folder. Do not compare live sequence numbers, ephemeral ports, segmentation, or frame counts to a fixed answer key. These can legitimately vary.

## Evidence expectations

Catalog: TCP establishing, an actual request to GET `/health`, the fixture's HTTP 200 response. Orders: TCP establishing, the same path, HTTP 503. A 503 response indicates an HTTP reply was observed, not an inferred specific cause. The curl command's override preserves the named host while bypassing normal DNS for this one transfer.

Look for a correct observed sequence with both directions and appropriate endpoint/port roles. On loopback both IPs are equal; source/destination ports and flags distinguish roles. Ask the learner which evidence would allow them to locate the application issue further (e.g. the corresponding service log, dependency-health observation, or service owner). A TCP acknowledgment alone cannot establish the user request was processed.

For the historical capture, the administrative request is the second conversation: client `192.0.2.10:42886`, destination `198.51.100.20:80`, `GET /api/v2/admin/users`, HTTP 403 Forbidden. Frames 11–13 establish TCP, and frames 14–20 contain the application exchange and termination. The prior native Zeek run recorded SF for both conversations, independent of the differing HTTP outcomes. Live indexed verification remains necessary; do not assign a particular UID from the old run.

Feedback question after first submission: "If the TCP trace completed normally but the HTTP status was absent from your observation, what could you establish, and what other data would you ask for?" Check that the learner does not infer success, failure or a specific application cause from TCP completion alone.

For genuine unfamiliar transfer, use a new approved capture and a different service question. Familiarity with the earlier NADF recording is not evidence of fresh independent performance.
