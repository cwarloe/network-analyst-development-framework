# Live TLS lab — reviewer guide

For [the live TLS visibility lab](tls-live-visibility.md). Withhold until the learner submits a first handoff.

## Readiness and boundaries

- Start the [local TLS fixture](../lab/README.md#run-the-live-tls-visibility-lab) and use its public certificate to verify both listeners. Stage only the public cert and lesson; instructor-owned private keys are temporary, not learner data. No system trust changes, disabling verification or external connections.
- Verify the actual learner's native curl accepts the assigned cert for `files.training.test` and rejects `wrong.training.test`. Check Wireshark capture permission, correct loopback interface/port, Decode As TLS, and absence of configured session-key decryption. Windows native client behavior and the learner GUI need a separate check.
- Actual ephemeral ports, frame numbers, certificate serial, validity dates, cipher selection and packet segmentation can vary. Do not grade against hard-coded frame counts.
- This is a controlled full handshake, with no ECH or session resumption between the separate curl invocations. Do not generalize visible SNI or certificate visibility to all TLS traffic.

## Evidence and reasoning

Both correct-name requests should return actual HTTPS 200 after scoped validation. The endpoint validates the exact fresh self-signed lab cert by explicit file, not via general system trust. The TLS 1.2 capture should show clear Certificate message(s); TLS 1.3 selects `0x0304` via the ServerHello supported_versions extension with legacy field `0x0303`, and its Certificate message is not readable without keys. Both should show the ordinary SNI `files.training.test`, TCP endpoint and timing evidence and opaque records. The HTTP status is a native endpoint observation, not a passive packet field.

The wrong-host test requests an identity not present in the certificate's SAN, and curl should reject verification (locally tested libcurl/OpenSSL exit code 60). The exact message and exit behavior depend on the installed backend and must be preflighted. A clear ClientHello with wrong SNI may be visible, but the client-side trust error is endpoint evidence; the precise encrypted alert or decision may not be readable. Do not require a specific alert value, nor encourage bypass. If the learner sees a different error, inspect their actual command, certificate path, name and capture before interpreting.

## Feedback and transfer

After the first submission, tell the learner the instructor fixture indeed uses one fresh certificate on both ports. Ask whether that changes their conclusion about what the passive sensor can establish. Then ask what observation would discriminate certificate expiry, wrong identity and missing trust anchor on an operational client. Appropriate examples include its native validation error, assigned identity, certificate chain/trust configuration under authorization, and the service owner's corresponding TLS logs.

Use a different approved capture for later transfer; if the learner already studied Lesson 04's packet record, acknowledge familiarity instead of treating it as unfamiliar performance. Do not mark player completion, a successful curl response or a fixture readiness check as mastery.
