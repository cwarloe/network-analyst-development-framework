# D3.1 reviewer guide — Where did the request fail?

Keep this away from the initial [learner exercise](dns-http-troubleshooting.md). The lab is a controlled fault fixture, with real UDP DNS and actual HTTP exchanges. It is not an incident reconstruction or a full DNS/web stack.

## Prepare and preflight

Stage [dns-http-lab.py](../lab/dns-http-lab.py) and [dns-failure-lab.py](../lab/dns-failure-lab.py) together in an approved disposable VM with Python 3 and a usable DNS client plus curl. Run [serve and verify](../lab/README.md#run-the-dns-and-http-troubleshooting-lab) from the instructor/provisioning identity; test the learner commands as the learner. Keep the source and log terminal separate from the learner's initial task if supported. If it must be visible, treat the activity as non-secured practice. The source uses only reserved training names, IPv4 loopback and unprivileged ports. It does not configure the normal resolver or run a new system service. Keep learner work outside reusable snapshots; restart the fixture after deployment and verify fresh state. Do not stop unrelated services if a port is in use.

## Evidence checked on the development host

The test sent real UDP DNS queries and real HTTP requests, including curl for all three health endpoints. Native dig/nslookup were unavailable. The DNS response tuple below is (RCODE, answer count, authority count); HTTP is the result of explicitly connecting to 127.0.0.1 with the requested hostname.

| Service | DNS | Direct HTTP GET /health |
|---|---|---|
| Orders | NOERROR (0, 1, 0), A 127.0.0.1 TTL 60 | 503 Service Unavailable |
| Catalog | NOERROR (0, 1, 0), A 127.0.0.1 TTL 60 | 200 OK |
| Reports | NXDOMAIN (3, 0, 1), SOA authority record | 200 OK |

The address and health-status behaviors are deliberately configured independently. HTTP testing with curl's `--resolve` option intentionally overrides name resolution for one specific hostname/port. It is not proof of normal end-to-end name-based access.

### Worked Orders

The name lookup returns the expected address, and the HTTP check gets a response reporting unavailability. Request service-side evidence rather than infer overload or maintenance from 503. This is an HTTP response from the specified endpoint, not proof of a particular internal cause.

### Guided Catalog

The expected address and an actual successful response to the health endpoint were observed now. This neither proves the earlier report false nor guarantees other operations work. Ask for time-scoped client or service logs from when the earlier symptom occurred if the decision requires them.

### Independent Reports

The assigned DNS endpoint returns NXDOMAIN for the required name. The address-override request, which retains the intended HTTP hostname, returns 200. The ordinary name resolution dependency fails at this observation point, while the service's tested path answers when reached directly. A restart is not supported by this evidence alone. Check the expected DNS record and the relevant resolver/zone state; do not claim that the entire application is healthy or claim a missing DNS record caused every user's experience.

## Reveal evidence after the initial handoff

Provide actual selected lines from the instructor log matching the learner's test times/names (source port when available). Do not make up a log. Compare endpoint-side received questions, reply outcome and HTTP request status with the learner's client-side evidence. Then disclose the exercise configuration only if helpful: the fixture's Reports name is absent from its DNS record mapping even though its HTTP service response is 200; Orders returns 503 deliberately.

Ask the learner whether this strengthens their initial recommendation or changes it, and why. In a real environment the next step would be to check approved DNS zone configuration and change history or service dependency logs. The fixture intentionally does not reproduce the real operational root cause, only the observable distinction.

Review traceability, discrimination between hypotheses, evidence limits, next observation and revision. Preserve first and revised products. Do not award a score or infer mastery from the configured results. This is one controlled local investigation; a different unknown case with separate client/server/sensor observations is needed for later transfer.

**Validation:** Linux development host: all three independent DNS/HTTP pairs passed; repeated with native curl HTTP commands, duplicate bind rejected and readiness failed when stopped; stop/relaunch succeeded. Windows, native DNS clients, RangeOS/Contabo deployment, actual packet capture and Security Onion ingest remain untested. No learner trial.
