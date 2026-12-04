# Set up a Security Onion Import lab

On December 3, 2026, we installed Security Onion 3.4.0 on a fresh Contabo Cloud VPS 6, signed in to the web console over HTTPS, and imported the Wireshark DNS sample. Hunt returned **19 `zeek.dns` events** at their original timestamps. Grouping by `dns.query.name` populated Basic Metrics and Group Metrics.

If you already have an authorized Security Onion training lab, start at [Verify the first import](#verify-the-first-import). A local x86-64 VM is another option. Import mode supports this exercise with one interface and has a published minimum of two CPU cores, 4 GB RAM and 100 GB storage. [Security Onion hardware requirements](https://docs.securityonion.net/en/3/main/hardware/).

## Prepare the VPS and ISO

1. The tested Contabo configuration used **Cloud VPS 6**, six vCPUs, 12 GB RAM, a **200 GB SSD**, a **one-month term**, and **25 GB Custom Images Storage**. The checkout showed $10.49/month on that run. Check the current term, renewal and total before ordering. [Contabo VPS pricing](https://contabo.com/en-us/pricing/).
2. Download a supported Security Onion ISO and compare its SHA-256 to the publisher's value. The 3.4.0 ISO used in the trial was about 12.1 GiB. In Contabo, open **Images → Add Custom Image**, provide the official direct ISO URL, set the OS type to **Linux**, name the image, and wait for **Downloaded**. The same form is available from the custom-image selector in the install dialog. [Security Onion download and verification](https://docs.securityonion.net/en/3/main/download/) · [Contabo custom images](https://docs.contabo.com/docs/servers-hosting/images/).
3. On the fresh VPS, open **Reinstall → Advanced/Custom Image Installation → Custom Image**, select the downloaded ISO, and choose **Install**. Contabo labels the action **Reinstall** even on a new, uninstalled VPS. This action erases the disk. [Contabo installation instructions](https://help.contabo.com/en/support/solutions/articles/103000271913-how-do-i-reinstall-my-contabo-server-).
4. Open **VNC Control** in the VPS details. Enable it if needed, use **Set password** to create a separate VNC password, and copy the VNC endpoint after starting the ISO boot. In a local TigerVNC Viewer, enter `VNC_IP::PORT` with two colons. Use the VNC password when prompted. Contabo shows the VNC IP and port in its panel. [Contabo VNC guide](https://help.contabo.com/en/support/solutions/articles/103000407800-how-to-connect-to-your-server-using-vnc) · [TigerVNC viewer syntax](https://tigervnc.org/doc/vncviewer.html).
5. In VNC, boot the Security Onion installer and create your Linux admin account. Complete the OS install, reboot when prompted, and log in with the Linux account. If the ISO boot menu returns, eject the ISO or boot from the installed disk. [Security Onion ISO installation](https://docs.securityonion.net/en/3/main/installation/).

## Run the Security Onion Setup wizard

Setup normally starts on the first Linux login. If you exit to the shell, restart the wizard from your home directory:

```bash
cd ~
sudo SecurityOnion/setup/so-setup iso
```

In Contabo, find the management IPv4, netmask and gateway under **Network Services → IP Assignment → Included IPs**. Hover over the information icon beside the VPS address. Convert the netmask to a prefix if the wizard asks for CIDR. For example, `255.255.128.0` is `/17`. On the computer that will access the web console, check your public IPv4. On Windows, `curl.exe -4 https://api.ipify.org` prints it. [Contabo IP assignment details](https://help.contabo.com/en/support/solutions/articles/103000342389-how-can-i-check-the-ip-address-of-my-server-and-configuration-details-in-the-customer-control-panel-).

| Wizard prompt | Setting used |
|---|---|
| Continue Setup | **Yes**, then **Install** |
| Deployment type and internet access | **IMPORT**, then **Standard** when asked **Standard** or **Airgap** |
| License and hostname | Review the license and accept to continue. Choose a hostname such as `so-lab`. |
| Management interface and addressing | Select the VPS Ethernet interface and **Static**. Use the Contabo management IPv4 with its assigned prefix and gateway. |
| DNS and search domain | The defaults `8.8.8.8`, `8.8.4.4` and `searchdomain.local` worked in the trial. Use your lab's settings as appropriate. |
| Docker IP range and internet connection | Keep the Docker range default unless it overlaps a network the lab uses. Choose **Direct** for a connection without a proxy. |
| Security Onion Console account | Provide an email address and a separate web-console password. |
| Console access method | Choose **IP address** and use the VPS management IPv4 if asked. |
| Allowed IP or Subnet | Use the public IPv4 of the computer's internet connection with `/32` for one address. The wizard uses this as the source allowlist for the analyst's browser. |
| Review | Check the values, select **Yes**, and wait for Setup to finish. |

See the vendor's [Import walkthrough](https://docs.securityonion.net/en/3/main/first-time-users/) and [firewall guide](https://docs.securityonion.net/en/3/main/firewall/). The browser connects to the VPS management IP over **HTTPS on TCP 443**. If you use a Contabo network firewall, restrict inbound 443 to the same authorized source.

## Verify the first import

1. When Setup finishes, open `https://VPS_MANAGEMENT_IP` from the allowed computer and sign in with the console account. In **Grid**, expand your node and check **Process Status**, **Connection Status** and **Elasticsearch Status**. If the console times out during setup, check progress in VNC. From a Linux shell, `sudo so-status -i` checks installation and service status. The setup log is `/root/sosetup.log`. [Service status](https://docs.securityonion.net/en/3/main/so-status/) · [Setup logs](https://docs.securityonion.net/en/3/main/help/).
2. Download [Wireshark's `dns.cap`](https://wiki.wireshark.org/uploads/__moin_import__/attachments/SampleCaptures/dns.cap). It's a libpcap file, so rename it to `dns.pcap` if the upload picker expects that extension. In **Grid**, expand the node and select **Upload PCAP/EVTX**. Upload the capture, then follow the completion link to the imported events. [Wireshark sample catalog](https://wiki.wireshark.org/SampleCaptures) · [Security Onion Grid import](https://docs.securityonion.net/en/3/main/grid/).
3. If you start in **Hunt** directly, set an absolute range from **March 30, 2005 at 00:00 UTC** to **March 31, 2005 at 00:00 UTC**. The import keeps the capture timestamps. Run:

   ```text
   event.dataset:zeek.dns | groupby dns.query.name
   ```

4. Expand **Basic Metrics** to view the charts. **Group Metrics** shows counts by name. Under **Events**, click the arrow at the far left of a row to see indexed fields such as `dns.query.name`, `dns.response.code_name`, `source.ip` and `destination.ip`. The trial returned 19 DNS events, including three lookups each for `google.com` and `www.netbsd.org`. [Security Onion queries and metrics](https://docs.securityonion.net/en/3/main/dashboards/).

This run verified ISO boot, Import setup, HTTPS login, DNS ingest and Hunt aggregation on one lab. The next technical trial is to import the [NADF application-failures capture](README.md#from-augmented-soc-to-actual-indexed-evidence) and verify its indexed fields.
