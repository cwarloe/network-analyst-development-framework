# Reading a DNS exchange

The help desk at Tamarack Feed & Supply reports that a workstation could not open its inventory portal. Your first task is to determine what the DNS evidence supports.

## Evidence

These rows are synthetic examples for the pilot.

| Time | Source | Destination | Transaction | DNS detail |
| --- | --- | --- | --- | --- |
| 08:42:17.102 | 192.0.2.25 | 192.0.2.53 | 0x63a2 | Query: A inventory.tamarack.example |
| 08:42:17.118 | 192.0.2.53 | 192.0.2.25 | 0x63a2 | Response: NXDOMAIN |

Match the query and response by transaction ID, reversed endpoints, and timing. The resolver replied in 16 milliseconds and reported NXDOMAIN for the requested name from its point of view. Check the FQDN against the approved application inventory before deciding whether the name was mistyped or needs investigation. The exchange gives you evidence about name resolution. You would need separate evidence to assess the web server's health.

**Analyst note:** “At 08:42:17, resolver 192.0.2.53 returned NXDOMAIN for inventory.tamarack.example to workstation 192.0.2.25. Next, confirm the portal's expected FQDN.”
