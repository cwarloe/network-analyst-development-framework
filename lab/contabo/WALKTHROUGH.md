# NADF lab box on Contabo: from ordering to first lesson

Written December 28, 2026. Step-by-step companion to the [Contabo how-to](README.md), which stays the reference.

## What you end up with

At the end you have one rented Linux server, the **lab box**, that a learner reaches from a Windows PC to work NADF lessons in Wireshark, plus the lessons as web pages in your own browser. It costs a monthly Contabo fee and nothing else; no RangeOS, Moodle or RapidCMI5.

The whole job is nine steps, about an hour of your time once Contabo has built the server:

1. Make an SSH key on your PC (5 minutes).
2. Order the server on Contabo (10 minutes, then wait for Contabo’s email).
3. Sign in as root and run the setup (about 20 minutes, mostly waiting).
4. Connect as the learner: terminal and remote desktop.
5. Run the self-test and paste the report back to Claude.
6. Follow a first lesson with its web page, then reset it.
7. Optional: the DNS range.
8. Optional: Security Onion access and capture import.
9. If something goes wrong: the troubleshooting table.

**Words used here.** Each is explained again where it first matters.

| Word | What it means here |
| --- | --- |
| VPS | Virtual private server: a rented share of a computer in Contabo’s data center that behaves like your own server. Contabo sells them as **Cloud VPS** plans. |
| IP address | The server’s internet address, four numbers like `203.0.113.25`. Contabo emails it to you. This guide writes it as `<IP>`. |
| SSH | Secure Shell: an encrypted text connection to the server. Windows 10 and 11 have it built in as the `ssh` command. |
| SSH key | A pair of files on your PC that proves who you are without typing a password. The **public** half (ends in `.pub`) goes on the server; the private half never leaves your PC. |
| PowerShell | The Windows command window. Open it from the Start menu by typing PowerShell. |
| root | The server’s administrator account. Commands that change the server run as root. |
| `sudo` | “Run this as root.” Signed in as root you can leave it off; it does no harm either way. |
| `analyst` | The learner’s account on the box. The learner never needs root. |
| Remote Desktop | Windows’ built-in app (Remote Desktop Connection) that shows another computer’s desktop. On the box it talks to a program called **xrdp**. |
| Tunnel | An SSH connection that also carries another connection inside it. The remote desktop only works through one, so it is never open to the internet. |
| Port | A numbered door on a computer for one kind of connection: 22 is SSH, 3389 is Remote Desktop. |
| Firewall (`ufw`) | The box’s door list. After setup only port 22 (SSH) is open. |
| `nadf-lab` | The one command, installed by the setup, that puts a lesson on the box, resets it and checks it. |
| pcap | A packet capture file that Wireshark opens. |
| Container | A small walled-off Linux system running inside the box. The DNS range is three of them. **Docker** is the program that runs them. |
| Security Onion | The separate monitoring server (its web page is called **SOC**) where some lessons hunt through imported captures. It is its own server, not part of the lab box. |

**How sure each step is.** Every step carries one of these marks.

- **Contabo docs**: Contabo’s own help pages say it works this way (sources at the end).
- **Verified here**: run in this project’s tests on a stand-in for a fresh Ubuntu 24.04 server (a disposable container), December 26, 2026, not on a Contabo server.
- **Inferred**: our reasoning, not yet tried.
- **Not yet run on Contabo** applies to the whole guide until your self-test report comes back.

Ordering, paying for and cancelling the server are yours. Nothing in the repository buys anything.

## 1. Make an SSH key on your PC

An SSH key lets both you (as root) and the learner (as `analyst`) sign in without passwords, and the setup copies root’s key to the learner for you. Contabo does not take a key on the order form; you add it after the first sign-in in step 3 (**Contabo docs**: “SSH keys” are added later in the Customer Panel).

In PowerShell on your PC:

```powershell
ssh-keygen -t ed25519
```

- `ed25519` is the type of key; it is short and current.
- Press Enter to accept the place it suggests, `C:\Users\<you>\.ssh\id_ed25519`.
- It asks for a passphrase: a password that protects the key file on your PC. Use one if others share the PC; you then type it at each sign-in.

This makes two files in `C:\Users\<you>\.ssh`: `id_ed25519` (private, keep it) and `id_ed25519.pub` (public, goes on the server). If `ssh-keygen` says the file exists, you already have a key; answer **n** and use it. (**Inferred** for Windows; `ssh-keygen` is part of Windows’ built-in OpenSSH.)

## 2. Order the server on Contabo

Order a **Cloud VPS 4** with **Ubuntu 24.04** and a root password you save in your password manager; Contabo then emails the server’s address. This step spends money, so it is yours alone.

**Which plan.** The lab needs about 4 vCPU (virtual processor cores) and 8 GB of memory (RAM) for Wireshark, the desktop and the three DNS containers at once (**inferred** from local tests). On contabo.com/vps on December 28, 2026 that is:

| Plan | vCPU | RAM | Disk | Price shown |
| --- | --- | --- | --- | --- |
| Cloud VPS 4 | 4 | 8 GB | 100 GB SSD | €5.76 a month |
| Cloud VPS 6 | 6 | 12 GB | 200 GB SSD or 100 GB NVMe | €7.06 a month |

The page shows euros, and says the figure is “the effective monthly rate for a 24-month subscription including applicable taxes”, so a shorter term or a US location costs more. The checkout shows your real total before you pay.

**The order form** (**Contabo docs**, “How to order a Contabo product”): on the plan, click **Get Started**, then:

1. **Billing period**: how long you commit. A short term costs more a month but is easier to stop.
2. **Data center location**: a United States location keeps the remote desktop responsive from Boise (**inferred**).
3. **Storage type**: either works.
4. **Operating System**: **Ubuntu 24.04**. The setup is written and tested for this version only.
5. **Add-ons**: none needed. Auto Backup and Private Networking are optional extras.
6. **Server password**: the root password. Contabo says it “won’t be stored or emailed to you”, so save it in your password manager now. Without it, the only way back in is a reinstall, which erases the server.
7. Your details, a payment method, then **Order & Pay**.

**What comes back** (**Contabo docs**): once Contabo has built the server, two emails arrive at your order address (check spam if not):

- One with your **Customer Panel** login (my.contabo.com, where you manage, reinstall or cancel the server).
- One titled **“Your login data!”** with the server’s **IP address**, the username (**root** for Ubuntu), and **VNC** details. VNC is a backup screen you can reach from the Customer Panel if SSH ever stops working. The password is not in it.

Contabo’s help does not say how long the build takes.

**Advanced alternative** (**Contabo docs**, untried): Contabo’s API and its `cntb` command line accept a cloud-init file that runs step 3 for you at first boot. It needs API credentials from the Customer Panel and still orders a paid server. The commands are in [lab/contabo/README.md](README.md#1-get-the-server). For one box, the form above is simpler.

## 3. Sign in as root and run the setup

You put your key on the server, sign in, and run four lines that turn a bare Ubuntu server into the lab box. Replace `<IP>` with the address from the “Your login data!” email in every command.

**Put your public key on the server.** In PowerShell on your PC:

```powershell
type $env:USERPROFILE\.ssh\id_ed25519.pub | ssh root@<IP> "mkdir -p ~/.ssh && chmod 700 ~/.ssh && cat >> ~/.ssh/authorized_keys && chmod 600 ~/.ssh/authorized_keys"
```

- `type ... .pub` reads your public key; the `|` hands it to `ssh`, which adds it to root’s list of allowed keys, `authorized_keys`, on the server.
- The first time, `ssh` shows the server’s fingerprint (its own ID) and asks `Are you sure you want to continue connecting`. Type `yes`; your PC remembers the server from then on.
- It then asks for the root password from step 2. Nothing shows while you type; press Enter.

(**Inferred**: the standard OpenSSH way to add a key, not tried from Windows here. Contabo’s docs show `ssh root@<IP>` with the password as the first sign-in.)

**Sign in.**

```powershell
ssh root@<IP>
```

It should not ask for the root password now (only your key’s passphrase, if you set one). The prompt changes to `root@...#`: you are typing on the server.

**Run the setup** on the server:

```bash
apt-get update && apt-get install -y git
git clone --depth 1 https://github.com/cwarloe/network-analyst-development-framework.git /opt/nadf/repo
bash /opt/nadf/repo/lab/contabo/bootstrap.sh
passwd analyst
```

1. `apt-get` is Ubuntu’s installer; this line makes sure `git` is there.
2. `git clone` copies the NADF repository from GitHub to `/opt/nadf/repo` on the box.
3. `bootstrap.sh` is the setup script. It installs Wireshark, tshark, tcpdump, dig, nslookup, curl, OpenSSL and Python; makes the learner account `analyst` able to capture packets without root; installs the XFCE desktop with xrdp listening only inside the box; copies root’s SSH key to `analyst`; installs `nadf-lab`; and turns on the firewall with only SSH (port 22) allowed. It ends with **Lab box ready** and a short firewall table showing `OpenSSH ALLOW`. Its detailed log is `/var/log/nadf-bootstrap-ansible.log`.
4. `passwd analyst` sets the learner’s password, which the remote desktop asks for. Type it twice; nothing shows while you type.

**Verified here**, including running the script a second time, which only refreshes the repository copy. The firewall part could not be tried in a container, so it is **inferred** until your self-test checks it. Your SSH session stays open while the firewall turns on, because port 22 is allowed first.

Leave this root window open; step 5 and step 6 use it.

## 4. Connect as the learner

The learner gets two ways in: a terminal for `tshark`, `dig` and `curl`, and a full desktop for Wireshark through a tunnel. Both use the key the setup copied to `analyst`.

**Terminal only.** In a new PowerShell window:

```powershell
ssh analyst@<IP>
```

**Desktop with Wireshark.** The desktop (xrdp, port 3389) listens only inside the box, so you carry it through SSH:

```powershell
ssh -L 13389:127.0.0.1:3389 analyst@<IP>
```

- `-L 13389:127.0.0.1:3389` means: whatever your PC sends to its own port 13389 goes through this SSH connection to port 3389 on the box itself (`127.0.0.1` is the box talking to itself).
- 13389 rather than 3389 avoids a clash with Remote Desktop on your own PC.
- Leave this window open while you use the desktop; closing it closes the tunnel.

Then start **Remote Desktop Connection** on your PC (Start menu, type Remote Desktop), connect to `localhost:13389`, choose **Xorg** if a session list appears, and sign in as `analyst` with the password from `passwd analyst`. An XFCE desktop appears; Wireshark is in the Applications menu.

The learner’s folders: `~/lesson` holds the lesson’s evidence (read-only), and `~/work` is where their own notes and captures go (`~` is the home folder, `/home/analyst`).

(**Verified here**: the desktop listens on the box only, and the learner can capture. **Inferred**: the Windows side of the tunnel and Remote Desktop, not tried from a Windows PC.)

## 5. Run the self-test and paste the report back

One command checks the box the way a learner would use it and writes a short text report; pasting that report back to Claude turns this guide’s “inferred” marks into results. Run it right after setup, before you stage any lesson.

In the root window:

```bash
nadf-lab update
nadf-lab selftest --range
```

- `nadf-lab update` pulls the newest lessons and tools from GitHub onto the box.
- `nadf-lab selftest` runs the checks below. `--range` adds the DNS range, which installs Docker the first time and takes a few extra minutes (**inferred**).

| Part | What it checks |
| --- | --- |
| box | Ubuntu and NADF versions, the desktop listening inside the box only, nothing open but SSH, the firewall on |
| tools | Wireshark, tshark, dumpcap, tcpdump, dig, nslookup, curl, OpenSSL and Python work for `analyst`, and a real capture without root |
| lesson | The calibrated handoff lesson through its worked, guided and independent parts, with the learner’s work kept and archived on each change and reset, then taken off again |
| range | The DNS range up, the learner’s `dig` and capture, a broken case, nothing exposed, then stopped |

Each line of the output starts **PASS**, **FAIL** or **SKIP** (not asked for), and it ends with `Report saved to /root/nadf-selftest-<date and time>.txt`. The report has no passwords or keys, and any public address shows as `x.x.x.x`.

**Getting the report to Claude.** Either select the printed lines in the window and copy them, or fetch the file to your Desktop from a PowerShell window on your PC:

```powershell
scp "root@<IP>:/root/nadf-selftest-*.txt" $HOME\Desktop\
```

`scp` is SSH’s file copy. Then paste the text, or attach the file, in the NADF chat. Claude records the results in the Contabo how-to.

**Two optional additions**, once you have them:

- `--pages /root/lessons-html` checks every `nadf-lab` command in the lesson web pages against the box (copy them up as in step 6).
- `--so <user>@<Security Onion address>` checks the box can reach your Security Onion server; it changes nothing there (step 8).

(**Verified here**: every check passed on the stand-in, and the range checks passed on a Docker host, December 26, 2026.)

## 6. Follow a first lesson, then reset it

The lesson web page tells the learner what to do, and you run one `nadf-lab` line as root before each part so the box has that part’s evidence and services ready. The calibrated handoff lesson is a good first run.

**Get the lesson pages** (once, and again when lessons change):

1. On GitHub, open the repository, then the **Actions** tab.
2. Pick **Offline HTML lessons** on the left, click **Run workflow**, keep branch **main**, and click the green **Run workflow**.
3. When the run shows a green check (a few minutes), open it and download **nadf-offline-lessons** under **Artifacts**.
4. Right-click the zip, **Extract All**, and open `index.html` in your browser. Lessons marked **(lab box)** have `nadf-lab` commands; the `pcaps` folder beside the pages holds every capture.

To let the self-test check the pages too, copy the extracted folder to the box from PowerShell on your PC (adjust the path to where you extracted it), then run `nadf-lab selftest --pages /root/lessons-html` on the box:

```powershell
scp -r "$HOME\Downloads\nadf-offline-lessons" root@<IP>:/root/lessons-html
```

**Run the lesson.** Open the calibrated handoff page. Each part has a box “On your lab box” with its command; run it in the root window before the learner starts that part:

| When | Run as root | What it does |
| --- | --- | --- |
| Worked example | `nadf-lab stage calibrated-handoff worked_example` | A solved case to read through; no services needed |
| Guided practice | `nadf-lab stage calibrated-handoff guided_practice` | Case A: its evidence in `~/lesson` and its hidden web services running, in the “before” state |
| Midway through guided | `nadf-lab phase after` | Switches case A to “after” without touching the learner’s `~/work` |
| Any time | `nadf-lab verify` | Checks the part is ready: files in place, services answering |
| Independent practice | `nadf-lab stage calibrated-handoff independent_practice` | Case B; the learner’s guided work is archived first, and `~/work` starts empty |

The learner works as `analyst`, in the terminal or in Wireshark on the desktop, and keeps notes and captures in `~/work`. `nadf-lab status` shows what is staged; `nadf-lab list` shows every lesson and its parts.

**Reset and collect.**

```bash
nadf-lab reset
nadf-lab collect /root/attempts
nadf-lab remove
```

- `reset` archives `~/work` and starts the same part fresh, for another attempt or another learner.
- `collect` copies every archived attempt (kept in `/var/lib/nadf/attempts`) to `/root/attempts`, where you can fetch them with `scp -r`.
- `remove` takes the lesson off the box; archives stay.

Lessons without a lab-box command need nothing staged: open their captures in Wireshark on the box (`/opt/nadf/repo/assets/pcaps`) or on your PC.

(**Verified here**: the self-test runs exactly this sequence.)

## 7. Optional: the DNS range

The three-machine DNS range from the RangeOS path runs on the same box as three containers, so a learner can watch a real lookup fail. It needs no extra server.

```bash
nadf-lab range up
nadf-lab range case auth-down
nadf-lab range case none
nadf-lab range down
```

- `range up` starts the three: **ns1**, the authoritative server that holds the `corp.test` names (172.30.53.10); **rs1**, the resolver that looks names up for clients (172.30.53.53); and **ws1**, a client workstation (172.30.53.101). They sit on a private network inside the box called `nadfrange0`, 172.30.53.0/24, where the box itself is 172.30.53.1.
- `range case <name>` breaks the range one way: `auth-down`, `blocked-path`, `lame-delegation` or `missing-record`; `none` puts it back. What each looks like is in the [instructor table](../dns-range-cases.md).
- The learner, as `analyst`, runs `dig @172.30.53.53 www.corp.test` and captures on interface `nadfrange0` in Wireshark, which shows both legs: the box asking the resolver, and the resolver asking ns1.
- `range fetch` copies the resolver’s own rolling capture to `/srv/nadf/range`; `range down` stops it all.

Nothing on `nadfrange0` is published to the internet (**inferred**; the self-test checks no port is published). Unlike separate VMs there is no router between the three, so a lesson about hops or TTLs would look different. The learner is not given Docker rights, because those equal root.

(**Verified here** on a Docker host, December 26, 2026: a normal lookup answered through both legs, and `auth-down` gave the long silence the instructor table describes.)

## 8. Optional: Security Onion access and capture import

Lessons that hunt in Security Onion need a separate Security Onion server; the lab box cannot hold it, because Security Onion installs from its own ISO as a whole server. Set it up as an **Import node** (a Security Onion server that only analyzes captures you give it) by [the Security Onion setup guide](../security-onion-setup.md). Nothing below opens anything to the internet by itself; each opening is your choice.

**Letting the learner reach SOC.** Security Onion’s own firewall lets only its `analyst` host group reach SOC (its web page, ports 80 and 443). Security Onion’s docs add a browser’s address with this command on the Security Onion server, or under Administration, Configuration, firewall, hostgroups:

```bash
sudo so-firewall includehost analyst <the browser's public IP>
```

1. **The learner’s own browser (recommended for one learner).** Add the public address of the learner’s home or office network (search “what is my IP” from that network). Only that address can open SOC. This is how the December 3, 2026 setup was done, through Setup’s “Allowed IP or Subnet”.
2. **A browser on the lab box.** Add the lab box’s `<IP>` instead and install a browser on the box (`snap install firefox` as root), so SOC is opened from the box’s desktop and stays closed to home addresses. (**Inferred**; not tried.)
3. **Not recommended: an SSH tunnel through the box to SOC.** SOC may send the browser on to the address it was set up with, which breaks a tunnel. (**Inferred**, untried.)

**Getting captures into Security Onion.** Two ways, from the same capture files:

| Way | How | Status |
| --- | --- | --- |
| Upload in SOC | In SOC: **Grid**, the Import node, **Upload PCAP/EVTX**, one file at a time from the lesson pages’ `pcaps` folder | Done on Security Onion 3.4.0, December 3, 2026, with a different sample |
| From the lab box | As root on the box: `nadf-lab so-import <user>@<Security Onion address> <lesson> <part>`. It adds the lesson’s training rules, imports its captures with Security Onion’s `so-import-pcap`, and checks the expected alerts and log entries appear | Passed against a stand-in only. Needs SSH from the box to an account with `sudo` on the Security Onion server |

Before relying on the second way, run `nadf-lab selftest --so <user>@<Security Onion address>` on the box: it checks the box can reach Security Onion’s SSH and web ports and that `so-import-pcap` is there, and changes nothing. Security Onion’s firewall docs do not say whether SSH from the box is allowed by default. The full import steps, both by hand and as code, are in [the import steps](../capture/SECURITY-ONION-IMPORT.md).

## 9. If something goes wrong

| What you see | What it means and what to do |
| --- | --- |
| No “Your login data!” email | Check spam. Contabo sends it only once the server is built (**Contabo docs**). |
| `ssh` still asks for the root password after step 3 | The key did not land. Repeat the `type ... \| ssh` line and watch for an error. |
| Lost the root password | Contabo does not keep it. A reinstall from the Customer Panel sets a new one but erases the server; then repeat steps 3 to 5. |
| `WARNING: REMOTE HOST IDENTIFICATION HAS CHANGED` after a reinstall | Your PC remembers the old server. Run `ssh-keygen -R <IP>` in PowerShell, then connect again. |
| `bootstrap.sh` stops with an error | It prints the last 30 lines of `/var/log/nadf-bootstrap-ansible.log`. Paste them to Claude. Running the script again is safe. |
| Remote Desktop cannot connect to `localhost:13389` | The tunnel window from step 4 must be open and signed in. If the port is in use, pick another number in both places, such as 23389. |
| Remote Desktop shows a black screen or closes | Sign out of any other desktop session for `analyst`, then try again. Paste the self-test report to Claude if it keeps happening. |
| A self-test line says **FAIL** | Paste the whole report; each line says what it expected. |

**Stopping the cost.** The server is billed for the period you chose until you cancel it in the Customer Panel; deleting files does not stop billing. Cancelling is yours.

**Sources**, opened December 28, 2026 unless noted:

- Contabo, [How to order a Contabo product](https://contabo.freshdesk.com/en/support/solutions/articles/103000394299-how-to-order-a-contabo-product)
- Contabo, [How do I receive my server details after buying a Contabo server?](https://help.contabo.com/support/solutions/articles/103000253457-how-do-i-recieve-my-server-details-after-buying-a-contabo-server-)
- Contabo, [How do I connect to my Contabo server for the first time?](https://help.contabo.com/support/solutions/articles/103000271271-how-do-i-connect-to-my-contabo-server-)
- Contabo, [Cloud VPS plans and prices](https://contabo.com/vps)
- Contabo, [How do I install my Contabo server?](https://help.contabo.com/support/solutions/articles/103000271913-how-do-i-install-my-contabo-server-) (December 26)
- NADF repository: [Contabo how-to](README.md), [bootstrap.sh](bootstrap.sh), [delivery paths](../../docs/delivery-paths.md)
