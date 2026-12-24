# Reviewer only — one address, several services

Use with [the learner assignment](shared-gateway-investigation.md). Keep this companion and the fixture's source/validation output away from the learner until their first handoff is preserved.

## What the real capture supports

All five names have NOERROR and the same A answer, 198.51.100.40, from the assigned resolver. Native Zeek and tshark separately check the protocol observations below; these are not asserted Search/Hunt event counts until the corresponding local import has been checked.

| Name | Further captured observation | Appropriate bounded conclusion |
|---|---|---|
| directory | HTTP GET /health, 200 | Successful observed HTTP health request; no evidence of login |
| portal | TLS ClientHello SNI portal.training.test, encrypted stream | TCP/TLS exchange naming portal; no readable HTTPS status or login outcome |
| audit | DNS response only; no matching named HTTP or TLS stream | Lookup observed; no evidence establishing application access within this excerpt |
| reports | HTTP GET /quarterly, 403 | Service returned a refusal to that request; no evidence why authorization failed or whether another attempt worked |
| archive | TLS ClientHello SNI archive.training.test, encrypted stream | Named TLS communication observed; no readable download status or body |

Native Zeek produces 5 DNS, 2 HTTP, 2 SSL and 9 connection rows. Each application/protocol row maps to its own conn row by UID and endpoint/port tuple. Those UIDs are assigned by Zeek and may differ across runs. DNS and TCP UIDs are different; do not require a UID join between them. The resolver flows and service flows differ by destination address and transport/port. The names and times are corroborating evidence, not proof of application process causation (the controlled workload sent explicit lookups and connected separately). The gateway IP alone cannot differentiate services. In the fixture, the two protected HTTPS responses were 200, but that truth is not visible as HTTP status in the capture; do not accept it as a learner's independently observed evidence.

## Instructor readiness in Security Onion

Use an approved disposable Import environment with the committed PCAP. Import only the assigned file; keep its result link and original UTC interval. Verify the import-only query and group by `event.dataset`, then expand a representative DNS, HTTP, SSL and conn row. Compare actual indexed field names using [field mappings](field-names.md). Search each protocol row's exact `log.id.uid` in the same import and confirm the connection tuple. Test the original capture in Wireshark and eligible PCAP action if available. Verify all five names and the two clear HTTP statuses. If the local pipeline omits necessary fields or rows, resolve the blocker before assigning the integrated exercise; do not manufacture indexed evidence. Native packet and Zeek verification does not establish live Security Onion ingestion.

## Dialogue after the first note

- If the learner counts five DNS responses as five opened applications, ask which named HTTP/TLS streams they could actually locate and whether an address is unique to one name.
- If they try to correlate a DNS UID with an HTTP/TLS UID, ask which endpoint tuple that UID represents and what a different source port or transport means for the join.
- If they infer the login or download from a completed encrypted stream, ask what part of the capture shows application content, then what relevant endpoint or server observation could test the claim.
- If they claim the 403 establishes a firewall block, ask whether an actual HTTP response returned. The packet establishes the response, not a particular credential, application configuration or policy cause.
- If they claim audit was never accessed, ask what the bounded observation says about activity outside its time window or another path.

After initial submission, provide this fictional application-team follow-up:

> An application owner reports that the archive gateway accepted a session, but the download worker rejected the requested object. They have not yet supplied a request identifier or timestamp.

Ask whether it changes the confidence in the original conclusion, and what would be required to associate it with the captured connection. A defensible revision treats the report as relevant but uncorrelated, seeks a matching time, request/session identifier and endpoint observation, and avoids treating either encrypted packet bytes or the report alone as proof of a particular download outcome. Do not invent a log or ask the learner to execute an endpoint probe. Preserve both notes, evidence references and assistance. Qualitative feedback, not a score or a certification decision.
