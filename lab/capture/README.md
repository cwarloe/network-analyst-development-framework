# Generated captures from the DNS range (instructor)

This folder makes real packet captures from the [DNS range](../README.md#build-the-isolated-multi-vm-dns-range), checks that each one shows the case it is meant to teach, and derives Zeek logs and Suricata alerts from it. Keep this file, the [keys](keys/) and the code table below out of learner materials: the capture names are neutral codes, and this is where the codes are explained.

## The rule: the pcap is the source of truth

Every artifact a lesson uses comes from one capture of real traffic between real DNS, web and NTP software:

| Lesson needs | Give the learner | Made from the pcap by |
|---|---|---|
| Packet analysis in Wireshark | The pcap | nothing; it is the capture |
| Indexed logs in Security Onion | The pcap, imported | Security Onion's own Zeek and Suricata (see below) |
| Zeek logs without Security Onion | `zeek/*.log` (JSON) | `derive-logs.sh` |
| A file recovered from traffic | The pcap, or the extracted file | Wireshark *Export Objects*, or `zeek/extract_files/` |
| An alert to triage | Suricata `eve.json`, or the pcap imported with the rule enabled | `derive-logs.sh` with [the training rules](nadf-lab.rules) |

Logs and alerts are always regenerated from the pcap, never edited by hand, so the packets, the logs and the alert agree. If a lesson needs a different log, change the traffic and capture again.

## Making the captures

```bash
lab/capture/capture-dns-range.sh build/captures            # all cases, all levels (about 30 minutes)
python3 lab/capture/check-dns-range-captures.py build/captures --write-keys build/captures/keys
lab/capture/derive-logs.sh build/captures build/derived     # Zeek and Suricata output per capture
```

`capture-dns-range.sh` builds the range on disposable Ubuntu 24.04 systemd containers (the same Ansible roles as a real range), adds a web host and an NTP server, then for each case and noise level restarts the resolver, runs the workload on the workstations and captures on the containers' shared bridge, the equivalent of a SPAN port on the range switch. Checksums are computed in software so the captures pass the project's [capture gate](../validate-captures.py). `NADF_CASES`, `NADF_LEVELS` and `NADF_SECONDS_1/2/3` narrow a run.

The checker fails any capture that does not contain its case's evidence, and writes one key per capture: the case, what failed, the display filters that show it, and the counts and first frame numbers measured in that file. It runs in CI over the committed captures in [`assets/pcaps/dns-range`](../../assets/pcaps/dns-range).

### Noise levels

| Level | Window | Traffic besides the case |
|---|---|---|
| 1 | 30 s | One workstation's lookups (A, MX, SRV) and the range's own lookup timer |
| 2 | 45 s | Plus a second workstation, web visits that look a name up and then fetch from it, NTP queries to ns1, one download of a harmless sample file |
| 3 | 60 s | Plus a third workstation, failed proxy and tunnel discovery (`wpad`, `isatap`), lookups of printers that do not exist, refused reverse lookups, TXT and AAAA queries, pings, and update checks by address |

In the two outage cases the web visits never happen, because each one starts with a lookup that fails; at level 2 those captures are mostly DNS and NTP. That is part of the evidence. Level 3's NXDOMAIN noise is deliberate: in the missing-record case the misspelled name has to be told apart from ordinary failed discovery lookups.

### Case codes

| Code | Case | What failed |
|---|---|---|
| `k7` | none | Nothing; the baseline |
| `m2` | auth-down | BIND stopped on ns1: ICMP port unreachable to the resolver, then SERVFAIL |
| `q9` | blocked-path | Resolver host drops its DNS to ns1: no query reaches the wire, SERVFAIL at once |
| `t4` | lame-delegation | `branch.corp.test` delegated to an address with no DNS server: SERVFAIL only under branch |
| `w5` | missing-record | A workstation looks up `inventroy.corp.test`: NXDOMAIN among ordinary traffic |

Each window starts with a freshly restarted resolver. In auth-down and lame-delegation the first lookups get no reply while the resolver retries, and later ones get SERVFAIL; in blocked-path the drop on the resolver's own host makes every send fail at once, so clients get SERVFAIL with no silent period. Addresses are `172.30.54.0/24`: ns1 `.10`, resolver `.53`, web `.80`, workstations `.101` to `.103`. Timestamps are the capture time.

## Zeek, file extraction and alerts

`derive-logs.sh` runs Zeek 7.0.4 (the `zeek/zeek:7.0.4` image the capture CI uses) with the `local` policy plus file extraction, writing JSON logs, `files.log` with MD5 and SHA-1, and the extracted files. It runs Suricata (the host's package; 7.0.3 on Ubuntu 24.04) with only the two [training rules](nadf-lab.rules), writing `eve.json`:

- `sid 9900001` fires on the harmless sample-file download (levels 2 and 3). The file is plain text whose SHA-1 is `1d1479389087a357f69e30bc1fbbf765b6061976`; a learner can recover it from the pcap and check the hash against `files.log`.
- `sid 9900002` fires on the lookup of the misspelled `inventroy.corp.test` (missing-record).

These are training rules on harmless traffic, not detection content, and use the local SID range.

## Getting a capture into Security Onion

Documented by Security Onion 3, not yet tested with these captures:

- **Import the pcap.** Upload it in **Grid → Import node → Upload PCAP/EVTX**, or copy it to the node and run `sudo so-import-pcap /full/path/capture.pcap`. Security Onion runs its own Zeek and Suricata over it, stores the results with the original timestamps, and prints a link to them. Import one file per run to get a link for each; a file already imported is skipped unless its folder under `/nsm/import/` is removed; heavy nodes are not supported. [so-import-pcap](https://docs.securityonion.net/en/3/main/so-import-pcap/)
- **Logs only.** The documented import paths take pcap and EVTX files. No documented utility imports Zeek or Suricata logs directly, so for Security Onion the pcap is also how a logs-only lesson gets its logs; the Zeek logs here serve lessons that do not use Security Onion. [Utilities](https://docs.securityonion.net/en/3/main/utilities/)
- **An alert that fires.** Imported traffic is checked against the grid's enabled rules. To make a training rule fire, add it on the **Detections** page (blue **+**, language Suricata), or put it in the Local Rules repository under `/nsm/rules/custom-local-repos/local-Suricata`, let it deploy, then import the pcap. The documentation does not say whether a new rule is enabled when created, so check its status first. [NIDS](https://docs.securityonion.net/en/3/main/nids/)

What this project has verified is narrower: on December 3, 2026 an upload of a different DNS sample to a Security Onion 3.4.0 Import node gave searchable `zeek.dns` events at their original timestamps ([setup record](../security-onion-setup.md)). Import of these captures, and the training rules firing there, are still to be checked.

Step-by-step instructions for one capture and the two training rules, with each step marked documented, recorded or inferred, are in [SECURITY-ONION-IMPORT.md](SECURITY-ONION-IMPORT.md).

## Limits

The traffic is real, but the network is small and cleaner than a production one, even at level 3. Use these captures for discrimination practice and lesson evidence, not as a stand-in for an enterprise baseline. They were captured on local containers, not RangeOS; a range may differ in timing and ICMP handling.
