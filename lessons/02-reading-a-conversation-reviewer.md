# Lesson 02 — Reviewer companion

Keep out of the learner's initial view. The revised [lesson](02-reading-a-conversation.md) uses the existing 20-frame story capture and two separate, locally generated practice recordings. They exercise the same skill without giving the independent answer during the guided case.

## Readiness

Stage `reading-a-conversation` for each of its three phases using the existing lab provisioner. Verify the story capture opens and both practice captures decode as HTTP at TCP port 18089; the fixture generates real curl requests through loopback and uses a fresh capture per stage. Do not put the fixture source, answer guide or independent capture in the worked/guided learner view. If staging fails, resolve it before giving the assignment.

## Guided case A — feedback after a draft

The health endpoint responds HTTP 200 with a ready message; the inventory stock-list request receives HTTP 503 with a temporary-unavailability message. They are separate exchanges with observed TCP establishment and application replies. A healthy endpoint does not demonstrate that the stock-list operation succeeded. The specific cause of the 503 is not proved by its body: request the service/dependency logs or a correlated health observation. A learner should cite actual stream/frame references from their own capture, not the frame numbers in the story.

Ask: “Which observation would you present to the network owner? Which would you present to the application owner? What does neither establish?” Allow the learner to revise.

## Independent case B — request-only optional help

1. Nudge: Which URI appears directly related to job 42?
2. Concept reminder: The status of the HTTP request need not equal the state of the underlying job.
3. Tool scaffold: Use the `http.request` display filter (Decode As HTTP on the lab port if necessary); select the job request, Follow TCP Stream, read the payload in the response and inspect SYN/ACK and FIN direction in the same stream.

Retain first attempt and help record.

## Independent case B — review after submission

A separate health check receives HTTP 200; GET /dispatch/jobs/42 also receives HTTP 200 but a JSON response with `"state":"awaiting_pickup"`, not proof of physical dispatch. A second unrelated health check makes it necessary to choose the relevant stream. The transport evidence demonstrates that the relevant connection established and exchanged response bytes; the HTTP response reports a job state. The status is a report from this controlled service, not independent verification of physical movement. A corresponding warehouse dispatch scan, carrier handoff record or authoritative job audit event could answer the supervisor's question.

The learner should cite actual frames, distinguish the job-state observation from the inference that dispatch has not been established, and avoid naming a specific person or blaming the network. Do not require a particular stream number, ephemeral port, packet count or prose style. After feedback, preserve the revised handoff alongside the first.

The earlier story capture itself is checkable: first GET frame 4, response 6; second GET frame 14, response 16; bare request ACKs 5 and 15; first FINs 8 and 18. The second request-to-response bytes include the error body and do not support a specific authorization configuration. Conversation duration does not identify an initiating human/process.

Neither completion of the exercise nor a successful CMI5 launch establishes proficiency. Actual learner GUI access, indexed import, and transfer to a new operational case still require verification.
