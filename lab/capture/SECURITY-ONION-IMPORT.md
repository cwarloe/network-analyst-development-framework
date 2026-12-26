# Import a generated pcap and a lesson rule into Security Onion

Instructor-only. These steps take one generated capture,
`assets/pcaps/dns-range/dns-range-l2-w5.pcap`, and the two training rules in
`nadf-lab.rules` into a Security Onion grid, so the lesson's Zeek logs and
Suricata alerts show up in Security Onion Console (SOC) the way a student
will see them.

Every step is marked:

- **Documented**: Security Onion's own documentation says it works this way.
  Sources are listed at the end.
- **Recorded on 3.4.0**: this project did it on a Security Onion 3.4.0
  Import node on December 3, 2026, with a different DNS sample
  ([setup record](../security-onion-setup.md)).
- **Our run**: we saw it in the NADF capture kit (Zeek 7.0.4, Suricata 7.0.3
  and Wireshark's tshark 4.2.2, outside Security Onion), not on a grid.
- **Inferred**: our reasoning, not stated in the docs and not yet tried.

This capture and these rules have not been run on a grid yet. When you run it, note what
matched and what did not at the end of this file.

## Terms used below

- **SOC (Security Onion Console)**: the web interface you sign in to.
- **Grid**: SOC's page listing every node (machine) in your deployment.
- **Node types**: Setup installs a machine as one role. Pcap import works on
  an **Import** node, an **Eval** node or a **Standalone** node. It does not
  work on a **Heavy** node. *Documented.*
- **Detections**: SOC's page for managing rules. Suricata rules are called
  NIDS rules there (network intrusion detection system).
- **SID**: a Suricata rule's ID number. Our two rules use 9900001 and
  9900002, picked from a high range so they don't collide with public
  rulesets. The docs we read give no recommended custom SID range.
- **Alerts**: SOC's page for Suricata alerts.
- **MD5 / SHA-1**: short fingerprints of a file. Security Onion uses the pcap's
  MD5 to tell whether it has been imported already. The lesson uses the sample
  file's SHA-1 so students can prove they carved the right file.

## The capture used

| Item | Value |
| --- | --- |
| File | `dns-range-l2-w5.pcap` (case missing-record, noise level 2) |
| MD5 | `dfb4af0fbd2e36e9b49fd74022471788` |
| Packet times | 2026-12-24 15:45:18 to 15:46:06 UTC |
| Fault | workstations look up `inventroy.corp.test`, which does not exist |
| Sample file | `/downloads/nadf-lab-sample.txt` from `portal.corp.test` (172.30.54.80) |
| Sample file SHA-1 | `1d1479389087a357f69e30bc1fbbf765b6061976` |

All addresses are in the lab range 172.30.54.0/24 and the names are under
`corp.test`. Nothing in the capture is client or production data.

## Steps

### 1. Pick the node

Use an Import, Eval or Standalone node, not a Heavy node. *Documented.* An
Import node is the docs' quickest option, because it runs only what an import
needs. A test or lab grid is the right place: the two rules match only lab
traffic, but they are training content, not detection content.

### 2. Add the two lesson rules before you import

Add them first, because Suricata runs over the pcap once, at import time.
*Inferred:* a rule added after the import will not alert on traffic that has
already been imported. If that happens, re-import as in step 7.

You can add the rules in either of two ways. *Documented.*

**Option A, in SOC.** Do this once for each rule line in `nadf-lab.rules`.

1. Open **Detections**.
2. Click the blue **+** button between **Options** and the query bar.
3. Set **Language** to **Suricata**. License is optional.
4. Paste one rule line, from `alert` to the closing `)`.
5. Click **CREATE**.

The docs say Auto State Apply deploys the detection to the grid "within a few
minutes." *Documented.* They don't say whether a new rule starts enabled. So
open each rule and check that the **Status** slider in the upper right is on.
*Documented: the slider exists. Not documented: its starting position.*

**Option B, local rules folder.** Copy `nadf-lab.rules` into
`/nsm/rules/custom-local-repos/local-Suricata/` on the manager. The **Local
Rules** ruleset source reads that folder and is on by default. *Documented.*
New files there show up after the Suricata rules sync, which the Detections
page says happens daily. *Documented.* The docs also warn that while the file
stays on disk, every sync re-imports it and can overwrite edits made in SOC.
Use one option, not both.

Before you go on, search Detections for `NADF LAB`. Both rules should be
listed and enabled.

### 3. Check the file you are about to import

On your computer, check that the pcap is the one in the repo:

```
md5sum dns-range-l2-w5.pcap
```

`md5sum` prints the file's MD5. It should be
`dfb4af0fbd2e36e9b49fd74022471788`. On a Mac, the command is `md5`.

### 4. Import the pcap

You can upload it in SOC or import it from the command line. *Documented.*

**Upload in SOC.** This is the way the docs suggest for small files, and
this file is 81 KB.

1. Open **Grid** and expand the **Import** node (or your Eval or Standalone
   node).
2. Select **Upload PCAP/EVTX**. *Recorded on 3.4.0.* The docs place the upload
   icon in the lower left of the node's **Node Status** section.
3. Choose `dns-range-l2-w5.pcap` by itself and upload it.

SOC runs `so-import-pcap` for you. When it finishes, it shows a result link.
*Documented, and recorded on 3.4.0.* Save that link: it holds this import's
`import.id`, the tag that keeps your searches to this one capture.

**Command line.** First copy the file to the node. `scp` copies a file over
SSH; put your own user name and node name in place of the placeholders:

```
scp dns-range-l2-w5.pcap YOURUSER@YOUR-IMPORT-NODE:/tmp/
```

Then sign in to the node and run:

```
sudo so-import-pcap /tmp/dns-range-l2-w5.pcap
```

`so-import-pcap` needs the file's full path. It runs Suricata and Zeek over
the pcap, keeps the packets' original timestamps, stores the results, and
prints a link that opens them in SOC. *Documented.*

### 5. Look at the results

Open the result link from step 4. It opens **Dashboards** scoped to this
import. *Recorded on 3.4.0.* You can stay there or copy the filter to
**Hunt**, SOC's search page.

If Hunt comes up empty, it is probably using **Last 24 Hours**. The import
keeps the packets' original timestamps, so set an **absolute** range of
2026-12-24 15:45 to 15:47 UTC, converted to the time zone the console shows.
*Documented and recorded on 3.4.0.*

Searches to run in Hunt, putting the ID from your result link in place of
`<IMPORT_ID>`:

```
import.id:"<IMPORT_ID>" | groupby event.dataset
```

This lists which kinds of records the import made, such as `zeek.dns`.
Use the dataset names it shows in the searches after it. *Recorded on 3.4.0
for `zeek.dns`.*

```
import.id:"<IMPORT_ID>" AND event.dataset:zeek.dns AND dns.query.name:"inventroy.corp.test"
```

This finds the misspelled lookups. Each row's `dns.response.code_name` should
read `NXDOMAIN`, meaning the name does not exist. *Field names recorded on
3.4.0.*

The two training alerts show on the **Alerts** page. *Documented.* The alert
dataset name was not recorded on 3.4.0, so take it from the `groupby` list.

What our run of the same pcap produced is below. Security Onion runs its own
Zeek and Suricata, whose versions and scripts may differ, so expect close
counts, not identical ones.

| Where in SOC | What to look for | Our run |
| --- | --- | --- |
| Alerts | `NADF LAB training rule: lookup of misspelled inventroy name` (SID 9900002) | 6 alerts |
| Alerts | `NADF LAB training rule: sample file download` (SID 9900001) | 1 alert |
| Zeek DNS logs | query `inventroy.corp.test` with rcode `NXDOMAIN` | 6 records |
| Zeek HTTP logs | URI `/downloads/nadf-lab-sample.txt`, host `portal.corp.test`, status 200 | 1 record |
| Zeek files log | `text/plain`, SHA-1 `1d1479389087a357f69e30bc1fbbf765b6061976` | 1 record |

There are 6 NXDOMAIN records where the instructor key counts 5 answers to
workstations, because Zeek logs both legs: workstation to resolver, and
resolver to the authoritative server (`ns1`).

If both alert rows are empty but the Zeek rows are there, the rules were not
active at import time. Do steps 2 and 7 again.

### 6. Pull the sample file out, for the file-carving variant

The docs we read don't say whether Security Onion's Zeek saves this file
type. The SHA-1 in Zeek's files log is enough to check a student's answer.
For the carving itself, students download the pcap from SOC and carve the file
in Wireshark: **File > Export Objects > HTTP**, then pick
`nadf-lab-sample.txt`. They prove it with:

```
sha1sum nadf-lab-sample.txt
```

`sha1sum` prints the SHA-1, which should match the table above. On a Mac,
the command is `shasum`. *Our run: tshark's HTTP object export, which uses the same code as that
menu, gave the file with a matching SHA-1. Whether SOC's PCAP download returns
the same packets is not verified.*

### 7. Re-import or reset

`so-import-pcap` refuses a file it has already imported. It stores each
import in `/nsm/import/<MD5 of the pcap>/`. To import the same file again,
remove that folder and run step 4 again. *Documented.* For this capture, the
folder is `/nsm/import/dfb4af0fbd2e36e9b49fd74022471788/`. Removing it
deletes that import's stored results, so check the path before you run:

```
sudo rm -r /nsm/import/dfb4af0fbd2e36e9b49fd74022471788
```

When the lesson is over, turn the two rules off with the **Status** slider, or
remove the local rules file if you used option B.

## The same steps as code

[`lab/ansible/security-onion-import.yml`](../ansible/security-onion-import.yml) (role [`nadf_so_import`](../ansible/roles/nadf_so_import)) runs steps 2, 4, 5 and 7 over SSH for any dataset that lists `security_onion_import` in [`lab/ansible/datasets.yml`](../ansible/datasets.yml). This walk-through is the dataset `dns-range-missing-record-l2`:

```
ansible-playbook -i <inventory with a security_onion group> lab/ansible/security-onion-import.yml \
  -e nadf_so_dataset=dns-range-missing-record-l2
```

| Part | What it does | Status |
|---|---|---|
| Preflight | Finds `so-import-pcap` and the Local Rules folder; stops with a plain message if either is missing | Documented names and path |
| `--tags rules` | Copies the dataset's rules into `/nsm/rules/custom-local-repos/local-Suricata/` as `nadf-<file>`, then tells you to press **Detections → Options → Suricata → FULL UPDATE** and wait for "Synchronized Suricata rules successfully." | Documented folder and button; no documented command forces the sync, so this stays a click |
| `--tags import` | Copies each capture to a root-only folder and runs `so-import-pcap` once per file, printing each result link; skips a capture already imported unless `-e nadf_so_reimport=true`, which first removes its `/nsm/import/<MD5>` folder | Documented command, one-per-file links and re-import method |
| `--tags check` | Counts the expected Suricata SIDs and log strings (`security_onion_expect`) anywhere in that capture's `/nsm/import/<MD5>` folder, and fails with the likely cause if any is missing | Documented folder; its inside layout is not documented, so the check searches all of it (inferred). It does not check Elasticsearch: Hunt in step 5 does |
| `--tags remove` | Removes the training rules and the staging folder; press FULL UPDATE again afterwards | Documented folder |

A full run does all four in order. Run it once with `--tags rules`, press FULL UPDATE, then run it without tags; if the alerts are still missing, the check says to run `--tags import -e nadf_so_reimport=true`.

**Verified here** (December 26, 2026) against a stand-in node, not Security Onion: an Ubuntu 24.04 container with Zeek 7.0.4, Suricata 7 and a stand-in `so-import-pcap` that keeps each import in `/nsm/import/<MD5>` and reads the Local Rules folder only after a stand-in FULL UPDATE ([`lab/ansible/test-so-import-in-container.sh`](../ansible/test-so-import-in-container.sh)). Before the sync the check failed with 0 training alerts and named the fix; after it and a re-import, it found 1 download alert, 6 misspelled-lookup alerts and the matching Zeek entries, the same counts as step 5; a second run imported nothing; D3.3's capture imported and checked; remove left the rules folder empty.

On the lab box, `sudo nadf-lab so-import <user>@<security onion address> --dataset dns-range-missing-record-l2` runs the same playbook (add `rules`, `import`, `check` or `remove`, and `--reimport`). The box's root needs SSH access to that account on the Security Onion node, which needs `sudo`; neither has been tried. On RangeOS, `lab/rangeos/build.py --lesson when-its-suspicious` packages the role and a playbook body for the Security Onion VM; not run there either.

## The three lesson variants on a grid

- **Logs only:** import the pcap as above, then give students SOC access and
  no pcap. The Zeek logs and alerts carry the lesson.
- **File carving:** import as above, and students carve from the pcap as in
  step 6.
- **Alert firing:** the two rules show the pattern. Write a rule that matches
  only harmless lab traffic, add it in step 2, and generate the pcap with the
  capture kit so the traffic it matches is in the capture.

Security Onion's docs list pcap and EVTX importers only. We found no
documented way to load Zeek logs straight into a grid, so for a logs-only
lesson, import the pcap and let the grid make the logs. *Documented: the two
importers. Not found: a Zeek-log importer.*

## Results on a real grid

Not run yet. After a run, record here: Security Onion version, node type,
import method, the counts from step 5, and anything that differed from these
steps.

## Sources

- so-import-pcap: https://docs.securityonion.net/en/3/main/so-import-pcap/
  (the 2.4 page says the same: https://docs.securityonion.net/en/2.4/so-import-pcap.html)
- Grid upload: https://docs.securityonion.net/en/3/main/grid/
- NIDS rules and Local Rules: https://docs.securityonion.net/en/3/main/nids/
- Detections (Status slider, rule sync): https://docs.securityonion.net/en/3/main/detections/
