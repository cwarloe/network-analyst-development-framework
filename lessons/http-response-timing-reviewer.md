# Reviewer only — HTTP response timing

Hold this guide and fixture source privately until the learner submits the initial work. The goal is to reason about elapsed-time boundaries and appropriate evidence, not meet fixed stopwatch thresholds.

## Readiness and observed contrast

Start and privately verify the [loopback fixture](../lab/README.md#run-the-http-response-timing-lab). Use the assigned learner's native curl and Wireshark against the control; confirm capture permission and HTTP/TCP dissection. Ensure the server, curl and capture are on the same authorized VM and the port matches. Keep the work and source separate. A native CI capture is not a learner-context GUI trial.

Every valid endpoint is a real HTTP/1.1 200 reply with the same 18-byte body split into two writes. The service deliberately waits approximately 1.3 seconds at selected write points; these are controlled application delays, not real link latency, retransmission or throughput impairment.

| Case | Expected dominant CLI interval | Expected scoped packet timing |
|---|---|---|
| status | None (fast control) | Consecutive GET, first response and final marker |
| inventory | first minus connect | Long GET-to-first-response gap; short remaining delivery |
| receipt | total minus first | Short GET-to-first-response gap; long gap before final marker |
| archive | Both intervals | Long GET-to-first-response and first-to-final-marker gaps |

All connect times should be small relative to induced delay on the isolated healthy loopback lab. These are qualitative relations; never use the test tolerances as learner pass marks. The two short transfers can coalesce into one TCP segment or be separate. The same timestamp can be valid for first and final bytes. Reassembled HTTP fields can be reported in a later frame, so ask the learner to show the underlying byte range, not only a response-code column.

## Feedback after first attempt

For the independent receipt and inventory comparison, ask:

- Which actual frame carries the first HTTP response bytes? How do you know that it is not only a reassembled output timestamp?
- Which elapsed-time measurements are cumulative and which are intervals? Does HTTP 200 establish acceptable delivery time?
- What would distinguish application processing/streaming behavior from a network path problem when you do not control both endpoints?
- If no retransmission indicator appears, what can you say about **this observation**, and what remains unproved elsewhere?

**Release the actual controlled condition:** the instructor fixture intentionally waits before writing the inventory headers, and writes the receipt header and first body piece promptly then waits before writing the final body piece. The fixture is the source of this information; it is not inferred solely from packets. The archive waits at both points. Reveal the archive condition only after its later attempt. If the learner suggests checking server request arrival and first/last write time against the scoped capture, agree that these are the relevant additional evidence. Request the revised handoff distinguish this new fact from the original observation.

Possible first handoff: "Both requests returned 200 and established TCP quickly, but the delay accumulated in different intervals. Inventory waited for response start; receipt waited during the response body. Client packet timing corroborates those locations. The capture alone does not establish the serving process's internal cause or exclude other network issues. Ask the application owner for request processing and response-write timestamps before attributing responsibility." Require actual frame references and timings in the learner's version; do not hand out this wording prematurely.

For later transfer: the archive should produce both gaps. An explanation naming only the first-byte delay overlooks substantial evidence. Preserve the learner's original prediction and work, then release the known controlled condition and ask what a server-side comparison adds. If the archive result is already known, provide a different authorized service observation later rather than call it new transfer.

The native tool tests verify the expected byte and timing contrasts with actual curl and separately captured packets. They are instructor regression checks, not assessment criteria. No live Security Onion ingest or learner performance is claimed.
