# Hunt 05 — The Whole-Fleet Hunt Crucible (Capstone)

## At a glance

- **Part of:** [Book 2 — The Hunter's Eye](/BOOK-2.md) · Proactive Network Threat Hunting Track
- **Follows:** [Chapter 14 (Story) — The Hunter's Crucible](/narrative/14-the-hunters-crucible.md)
- **Version:** 0.1 — draft
- **Date:** 2026-08-27
- **Capability targets:** TH-1 through TH-8 (Complete Proactive Threat Hunting Loop), OE-4 (Evidence Boundary Declaration), IR-4 (Multi-Site Adversary Campaign Reconstruction)
- **Time:** about 4.0 hours
- **Workbench:** Security Onion Console (**Hunt** or **Dashboards**) for an indexed case.
- **Case data required:** 14-day multi-campus enterprise telemetry package (10M+ connection, DNS, NetFlow, and TLS sessions across Portland, Chicago, and Corporate HQ)

## Work in the console

The full fleet investigation is pending a supported, verified ingest. The material below describes the case and worked evidence for review. The [Book 2 data notes](../../BOOK-2.md#using-your-security-onion-lab) explain the limits of the repository export. For console mechanics, use [Working an import](../security-onion-groupby-primer.md).

Use Hunt or Dashboards for the supplied fleet data when it is available. Record your starting scope and choose an observable prediction before searching. Keep each pivot inside the exercise data and cite the indexed rows and coverage behind each finding. Treat the worked material below as reviewer discussion after the first attempt.

---

## The Situation: Zero Alerts, Ten Million Records

In the Book 2 Capstone, the safety nets are removed:
- **No alert fired.**
- **No ticket is assigned.**
- **No vendor threat intelligence feed points to an IP address.**

The authored case assumes 14 days of indexed multi-campus telemetry across Harrowmere Equipment Group. Operating within the data lake, an advanced cyber espionage adversary has compromised infrastructure, moved laterally across inter-site IPsec tunnels, and staged intellectual property exfiltration.

Return to the [Harrowmere site and network map](../../assets/harrowmere-network-map.svg) used in Hunt 01. The locations and subnet ranges are unchanged. The map provides orientation only; establish any connection, sensor vantage point, or campaign path from the telemetry itself.

Your mission is to independently execute the 6-phase **Proactive Hunt Loop**:
1. Formulate falsifiable hypotheses for each phase of the attack lifecycle.
2. Investigate the scoped evidence in Security Onion Hunt.
3. Isolate the statistical anomalies (long-tail stacking, delta-time jitter, Shannon entropy).
4. Uncover the adversary's complete multi-stage operational chain.
5. Author an **Adversary Campaign Dossier**.
6. Deliver production-ready **Detection Engineering Rules** (Sigma & Elastic format) to defend the enterprise permanently.

---

## 1. The 3-Stage Adversary Campaign Architecture

```text
[ Chicago Manufacturing ]
  Workstation 10.120.32.14
          │
          ├─► C2 Egress: 198.51.100.84:443
          │   (5-min interval ± 15% jitter, CV = 0.08, JA4 Go)
          │
          ▼ (Lateral Movement across WAN IPsec Tunnel)
[ Portland Warehouse ]
  Repository Server 10.110.16.5
  (Living off the Land: SMB ADMIN$ pipes, staged CAD archives)
          │
          ▼ (Strict Egress Deny-All Firewall Bypassed)
[ Corporate Recursive DNS Resolvers ]
  10.100.1.10 / 10.100.1.11
          │
          └─► Covert DNS Exfiltration: data-sync-telemetry[.]net
              (142,890 TXT queries, Shannon Entropy 4.86 bits)
```

---

## 2. Capstone Performance Deliverable 1: Adversary Campaign Dossier

Complete the formal 4-part **Adversary Campaign Dossier**:

| Phase | Observed Footprint | Mathematical Proof | Environmental Impact | Operational Disposition |
|---|---|---|---|---|
| **Phase 1: Command & Control** | `10.120.32.14` $\rightarrow$ `198.51.100.84:443` | Mean $\mu = 300.2\text{s}$, $\sigma = 24.1\text{s}$, $CV = 0.08$; JA4: `t13d1516h2_...` | Compromised engineering terminal in Chicago manufacturing. | **Immediate Endpoint Isolation & Memory Preservation** |
| **Phase 2: Lateral Movement** | `10.120.32.14` $\rightarrow$ `10.110.16.5` (SMB 445 / RPC 135) | 22 East-West wide-area sessions over IPsec; native Windows network pipes (`ADMIN$`) | Compromised documentation repository in Portland warehouse; staged CAD archives. | **Service Account Credential Revocation** |
| **Phase 3: Data Exfiltration** | `10.110.16.5` $\rightarrow$ `data-sync-telemetry[.]net` via recursive DNS | 142,890 queries; label length = 62 chars; Shannon entropy $H = 4.86\text{ bits/symbol}$ | Bypassed strict egress firewall rules by tunneling ciphertext through corporate resolvers. | **RPZ DNS Sinkholing & Upstream Null-Route** |

---

## 3. Capstone Performance Deliverable 2: Detection Engineering Rules

To close the loop, write three production-ready Sigma and Elastic Detection rules:

### Rule 1: Automated Jittered Beacon Detection (Elastic ES|QL)
```sql
FROM so-zeek-conn-*
| WHERE destination.port == 443 AND network.direction == "egress"
| STATS 
    event_count = COUNT(*),
    avg_duration = AVG(duration),
    min_time = MIN(@timestamp),
    max_time = MAX(@timestamp)
  BY source.ip, destination.ip, tls.client.ja4
| EVAL duration_span_sec = TO_DOUBLE(DATE_DIFF("seconds", min_time, max_time))
| EVAL interval_sec = duration_span_sec / event_count
| WHERE event_count > 50 AND interval_sec BETWEEN 40 AND 600
| LIMIT 20
```

### Rule 2: High-Entropy DNS Tunneling Detection (Sigma Rule Format)
```yaml
title: High-Entropy DNS Subdomain Tunneling
id: 8c34f19b-7e12-4a52-b331-50e3b97f0a12
status: production
description: Detects outbound DNS TXT queries with label lengths exceeding 50 characters and high character entropy.
logsource:
    category: dns
    product: zeek
detection:
    selection:
        qtype_name: 'TXT'
    filter_length:
        query|re: '^[a-zA-Z0-9]{50,}\..*'
    condition: selection and filter_length
fields:
    - id.orig_h
    - query
    - qtype_name
falsepositives:
    - Anti-spam reputation lookups (DKIM/SPF)
    - Cloud security vendor telemetry agents
level: high
```

---

<div class="bridge-card">
  <div class="bridge-label">Curriculum Completion</div>
  <div class="bridge-title">Congratulations — Book 2 Complete!</div>
  <p class="bridge-desc">You have successfully mastered the proactive threat hunting track: hypothesis testing, outlier stacking, beacon jitter analysis, domain clustering, and detection engineering. Return to the curriculum overview or review the master glossary.</p>
  <a href="#/BOOK-2" class="bridge-btn">Return to Book 2 Architecture →</a>
</div>
