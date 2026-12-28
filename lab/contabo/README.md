# One lab box, without RangeOS or Moodle

The second way to run NADF lessons: one rented Linux server as the lab box, and the lessons as HTML pages you follow in your own browser. Nothing here needs RangeOS, RapidCMI5 or Moodle.

Each step below is marked:

- **Contabo docs**: Contabo's own documentation says it works this way. Sources are at the end.
- **Verified here**: run in this project's tests on a stand-in for a fresh Ubuntu 24.04 server (a disposable systemd container, December 26, 2026), not on a Contabo server.
- **Inferred**: our reasoning, not yet tried.

Ordering, paying for and cancelling the server are yours. Nothing in this repository creates a paid server.

For every step in order, from ordering the server to the first lesson, with each term explained, follow [the walkthrough](WALKTHROUGH.md).

## What you get

| Piece | What it is |
|---|---|
| The lab box | One Ubuntu 24.04 server with Wireshark, tshark, tcpdump, dig, nslookup, curl, OpenSSL and Python; a learner account `analyst` that can capture packets without root; an XFCE desktop for Wireshark, reached only through an SSH tunnel; SSH as the only open inbound port. **Verified here** except the firewall, which a container cannot enable. |
| `nadf-lab` | The one command that sets up a lesson on the box: `sudo nadf-lab stage <lesson> <stage>`, then `phase`, `verify`, `reset`, `status`, `collect`, `remove`, `update`. Same roles as the RangeOS path ([analyst lab](../README.md#build-the-reusable-analyst-lab)). **Verified here.** |
| HTML lessons | One page per lesson, built from the same lesson files and slide split as the Moodle packages, with the `nadf-lab` command shown on each worked, guided and independent part. Your notes stay in the browser and download as a Markdown file. Build them with the **Offline HTML lessons** workflow (below). |
| The DNS range | The three-machine DNS range folded onto the box as three containers (`sudo nadf-lab range up`). **Verified here** on a Docker host. |

## 1. Get the server

**Size (inferred).** The tools, the desktop and the DNS range fit easily in 4 vCPU and 8 GB RAM. Any current Contabo Cloud VPS of about that size will do. Choose **Ubuntu 24.04**.

**Option A: the customer control panel (Contabo docs).** In my.contabo.com, open **Servers & Hosting**, then **VPS**. For your server choose **Install** (or **Reinstall**, which erases the disk), **Standard installation**, then **Ubuntu 24.04**, set the root password or SSH key, and **Install**. Then do step 2. Contabo's help article for this does not mention cloud-init, so this path runs the setup by hand in step 2.

**Option B: the Contabo API or the `cntb` command line (Contabo docs).** Contabo documents cloud-init user data on create and reinstall through its API, "at least on our default / standard images". [`cloud-init.yaml`](cloud-init.yaml) clones this repository and runs the setup for you, so step 2 happens on its own; check `/var/log/nadf-bootstrap.log` after first boot. With `cntb`:

```bash
cntb config set-credentials --oauth2-clientid=<ClientId> --oauth2-client-secret=<ClientSecret> \
  --oauth2-user=<API user> --oauth2-password=<API password>
cntb get images                       # note the Ubuntu 24.04 imageId
cntb create instance --imageId <Ubuntu 24.04 imageId> --productId <plan> --region <region> \
  --sshKeys <secret id of your SSH key> --userData "$(cat lab/contabo/cloud-init.yaml)"
```

`cntb create instance` orders a paid server. The four credentials come from the Contabo Customer Control Panel; keep them out of this repository. For a reinstall, the API's `PUT /v1/compute/instances/{instanceId}` takes the same `userData`; run `cntb help` for the matching `cntb` command. The cloud-init file passed cloud-init's own schema check here; it has not been run on a Contabo server (**inferred** that it behaves the same).

## 2. Set up the box (Option A only)

Sign in as root from Windows PowerShell (Windows 10 and 11 include `ssh`), then:

```bash
apt-get update && apt-get install -y git
git clone --depth 1 https://github.com/cwarloe/network-analyst-development-framework.git /opt/nadf/repo
bash /opt/nadf/repo/lab/contabo/bootstrap.sh
passwd analyst
```

[`bootstrap.sh`](bootstrap.sh) installs the tools and desktop, copies root's SSH key to `analyst`, installs `nadf-lab`, and allows only SSH in with `ufw`. `--no-desktop` skips the desktop; `--learner <name>` picks another account name. Running it again updates the repository copy and changes nothing else. `passwd analyst` sets the password the remote desktop asks for. **Verified here**, including a second run.

## 3. Connect from Windows

The desktop listens on the box's own loopback only, so reach it through SSH (**inferred** for the Windows side; the loopback listener is **verified here**):

```powershell
ssh -L 13389:127.0.0.1:3389 analyst@<server address>
```

Leave that window open, start **Remote Desktop Connection**, connect to `localhost:13389`, choose **Xorg** if asked, and sign in as `analyst`. Port 13389 avoids a clash with Remote Desktop on your own PC. For work without the desktop, `ssh analyst@<server address>` gives the learner's terminal with `tshark`, `dig` and `curl`.

## 4. Follow a lesson

1. On GitHub, **Actions → Offline HTML lessons → Run workflow**. Download the artifact, use **Extract All** once, and open `index.html`. The `pcaps` folder beside the pages holds every capture the lessons link.
2. Lessons marked **(lab box)** have a spec in [`lab/ansible/lessons`](../ansible/lessons). Each worked, guided and independent part shows its command; run it as root on the box before that part, for example `sudo nadf-lab stage calibrated-handoff guided_practice`. `sudo nadf-lab phase after` switches a before/after case without losing the learner's work.
3. The learner works as `analyst`: evidence in `~/lesson` (read-only), their own files in `~/work`. Every stage change or `reset` archives `~/work` to `/var/lib/nadf/attempts/` first; `sudo nadf-lab collect /root/attempts` gathers the archives.
4. Lessons without a spec need no services: open their captures in Wireshark on the box (`/opt/nadf/repo/assets/pcaps`) or on your PC.

`nadf-lab list` shows every lesson and its stages. `sudo nadf-lab update` pulls the newest lessons and tools onto the box.

## 5. The DNS range on the same box

```bash
sudo nadf-lab range up                 # ns1, rs1, ws1 as containers on bridge nadfrange0
sudo nadf-lab range case auth-down     # or blocked-path, lame-delegation, missing-record, none
sudo nadf-lab range fetch              # copy the resolver's rolling capture to /srv/nadf/range
sudo nadf-lab range down
```

On a separate range each machine is its own VM. Here (**verified here** on a Docker host, December 26, 2026):

- The three servers are containers sharing the box's kernel, on one private bridge, `nadfrange0`, 172.30.53.0/24. No container port is published, so nothing on the bridge should be reachable from the internet (**inferred**).
- The box itself is 172.30.53.1 on that bridge. The learner queries the resolver from the box (`dig @172.30.53.53 www.corp.test`) and captures on `nadfrange0`, which shows both legs: box to resolver, and resolver to the authoritative server. In the trial, a baseline lookup answered through both legs, and `auth-down` gave the long silence the [instructor table](../dns-range-cases.md) describes.
- There is no router between the machines, so a lesson that depends on hops or TTLs would look different.
- `range up` installs Docker. Membership in the `docker` group is equivalent to root, so the learner account is not added to it.

## Security Onion

Security Onion is installed from its own ISO as a whole server, so it does not share this box. Lessons that use Hunt need a separate Import node, set up as in [the Security Onion setup guide](../security-onion-setup.md) (also on Contabo). Nothing below opens anything to the internet by itself; each opening is a step you choose.

**Getting captures into it.** Two ways, from the same captures:

| Way | How | Status |
|---|---|---|
| Upload in SOC | Grid, the Import node, **Upload PCAP/EVTX**, one file at a time, from the `pcaps` folder of the HTML lessons | Recorded on Security Onion 3.4.0, December 3, 2026, with a different sample |
| From the box over SSH | `sudo nadf-lab so-import <user>@<security onion address> <lesson> <stage>` (or `--dataset <name>`): stages the lesson's training rules, imports with `so-import-pcap`, checks the result ([details](../capture/SECURITY-ONION-IMPORT.md#the-same-steps-as-code)) | Passed against a stand-in node only. Needs SSH from the box to an account with `sudo` on the node; whether Security Onion's firewall allows SSH from the box is not in its firewall docs, so check it with the self-test's `--so` option |

**Letting the learner use SOC.** Security Onion's firewall lets only its `analyst` host group reach SOC on ports 80 and 443, and its docs add a browser's address with `sudo so-firewall includehost analyst <IP ADDRESS>` on the node, or under Administration, Configuration, firewall, hostgroups (**Security Onion docs**). The choices:

1. **The learner's own browser (recommended for one learner).** Add the learner's own public address to `analyst`. Only that address can reach SOC; nothing else changes. This is how the December 3 setup was done, through Setup's "Allowed IP or Subnet".
2. **A browser on the lab box.** Add the lab box's address to `analyst` and install a browser on the box (for example `sudo snap install firefox`), so SOC is reached from the box's desktop. Keeps SOC closed to home addresses; the browser install has not been tried here (**inferred**).
3. **Not recommended: an SSH port forward through the box to SOC.** SOC may send the browser to the address it was set up with, which a forward would break (**inferred**, untried).

## 6. Check the whole box and send back the report

One command checks what the learner needs, as the learner, and writes a short plain-text report:

```bash
sudo nadf-lab selftest
sudo nadf-lab selftest --range --pages /root/lessons-html --so <user>@<security onion address>
```

| Part | What it checks |
|---|---|
| box | Ubuntu and NADF versions, the desktop listening on loopback only, no other listener besides SSH, the firewall |
| tools | Wireshark, tshark, dumpcap, tcpdump, dig, nslookup, curl, OpenSSL and Python run for the learner, and a real loopback capture without root |
| lesson | The calibrated handoff through worked, guided (before and after) and independent stages with the learner's own `curl` and capture, the work kept across a phase change and archived before a stage change and a reset, readiness, then an Episode 11 capture recorded on the box; the lesson is removed afterwards |
| pages | With `--pages`: every `nadf-lab` command in the HTML lessons (copy the extracted `lessons-html` folder to the box, for example with `scp -r`) names a lesson and stage this box has |
| range | With `--range`: the DNS range up, the learner's `dig` and a capture of both lookup legs on `nadfrange0`, the auth-down case, no published ports, then the range stopped again if the check started it. Installs Docker if it is missing |
| so | With `--so`: SSH and HTTPS reachable from the box and `so-import-pcap` present; read-only |

The lesson check needs an idle box (no lesson staged, empty `~/work`); `--force` runs it anyway and archives that work first. Its own archives go to `/var/lib/nadf/selftest-attempts`. The report is saved under `/root` and printed; it holds no passwords or keys, and public addresses show as `x.x.x.x` unless you add `--show-ips`. **Verified here** in the stand-in container (box, tools, lesson and pages: all passed) and on a Docker host (range: all passed), December 26, 2026.

## Results on Contabo

Not yet run on Contabo. Paste the self-test report back and its results go here.

## A Windows box instead (proposed)

Contabo sells Windows Server VPS plans with Windows Server Standard 2016 to 2025 preinstalled, a monthly licence fee that grows with server size, Remote Desktop for two administrators, and no bring-your-own licence; the plans start at Cloud VPS 4 (**Contabo docs**). On such a box, run [`Install-NadfAnalyst.ps1`](../windows/Install-NadfAnalyst.ps1) as administrator, and install Npcap once by hand (its free edition has no silent install). There is no `nadf-lab` on Windows: start a lesson's fixture yourself with `py -3` as [lab/README.md](../README.md) describes for each lab. Expect Remote Desktop to be open to the internet on a new Windows server, and limit it to your own address (**inferred**). None of this has been run on Windows here.

## Sources

- Contabo, [How do I install my Contabo server?](https://help.contabo.com/support/solutions/articles/103000271913-how-do-i-install-my-contabo-server-)
- Contabo, [API reference](https://api.contabo.com/) (create and reinstall bodies, `userData`, sign-in)
- Contabo, [cntb on GitHub](https://github.com/contabo/cntb)
- Contabo, [What is cloud-init](https://contabo.com/blog/what-is-cloud-init)
- Contabo, [Windows Server licence on a VPS](https://contabo.com/blog/windows-server-license-vps/)
