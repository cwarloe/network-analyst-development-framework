#!/usr/bin/env bash
# Turns one fresh Ubuntu 24.04 server (a Contabo Cloud VPS, or any similar
# machine you are authorized to change) into the NADF lab box: the analyst
# workstation tools, a learner account, an optional desktop reached through an
# SSH tunnel, the nadf-lab command, and SSH-only inbound traffic.
# Run as root. Safe to run again; it updates the repository copy each time.
#
#   bash bootstrap.sh [--learner analyst] [--ref main] [--no-desktop]
#                     [--keys-from root] [--no-firewall]
set -euo pipefail
learner=analyst ref=main desktop=1 firewall=1 keys_from=""
repo_url=https://github.com/cwarloe/network-analyst-development-framework.git
repo=/opt/nadf/repo
while [ $# -gt 0 ]; do
  case $1 in
    --learner) learner=$2; shift ;;
    --ref) ref=$2; shift ;;
    --repo-url) repo_url=$2; shift ;;
    --no-desktop) desktop=0 ;;
    --no-firewall) firewall=0 ;;
    --keys-from) keys_from=$2; shift ;;
    *) echo "unknown option $1" >&2; exit 2 ;;
  esac; shift
done
[ "$(id -u)" = 0 ] || { echo "Run as root (sudo bash bootstrap.sh)." >&2; exit 1; }
[[ $learner =~ ^[a-z_][a-z0-9_-]*$ ]] || { echo "Bad learner name." >&2; exit 2; }
. /etc/os-release
[ "$ID" = ubuntu ] || { echo "This script supports Ubuntu (tested on 24.04)." >&2; exit 1; }
[ "$VERSION_ID" = 24.04 ] || echo "Note: tested on Ubuntu 24.04; this is $VERSION_ID." >&2
export DEBIAN_FRONTEND=noninteractive

echo "== packages for provisioning"
apt-get update -qq
apt-get install -y -qq git ansible-core ufw >/dev/null

echo "== repository copy in $repo ($ref)"
if [ -d "$repo/.git" ]; then
  git -C "$repo" fetch -q --depth 1 origin "$ref"
  git -C "$repo" checkout -q -B "$ref" FETCH_HEAD
else
  mkdir -p "$(dirname "$repo")"
  git clone -q --depth 1 --branch "$ref" "$repo_url" "$repo"
fi
chmod 0755 /opt/nadf

echo "== analyst workstation (Wireshark, tshark, tcpdump, dig, curl, OpenSSL, Python)"
gui=$([ "$desktop" = 1 ] && echo true || echo false)
ANSIBLE_ROLES_PATH="$repo/lab/ansible/roles" ANSIBLE_NOCOLOR=1 ansible-playbook -i localhost, -c local \
  "$repo/lab/ansible/analyst-lab.yml" --tags base \
  -e "nadf_analyst_user=$learner" -e "nadf_analyst_gui=$gui" > /var/log/nadf-bootstrap-ansible.log 2>&1 \
  || { tail -30 /var/log/nadf-bootstrap-ansible.log; exit 1; }
grep '^localhost' /var/log/nadf-bootstrap-ansible.log

if [ "$desktop" = 1 ]; then
  echo "== desktop for Wireshark: XFCE with xrdp, listening on 127.0.0.1 only"
  apt-get install -y -qq xfce4 xfce4-terminal xrdp dbus-x11 >/dev/null
  # Only reachable through an SSH tunnel, never straight from the internet.
  # Change only the listener in [Globals], the first port= line.
  sed -i -E '0,/^port=/s|^port=.*|port=tcp://127.0.0.1:3389|' /etc/xrdp/xrdp.ini
  adduser xrdp ssl-cert >/dev/null 2>&1 || true
  echo xfce4-session > "/home/$learner/.xsession"
  chown "$learner:$learner" "/home/$learner/.xsession"
  systemctl enable -q xrdp
  systemctl restart xrdp
fi

echo "== SSH key for $learner"
if [ -z "$keys_from" ]; then
  if [ -s /root/.ssh/authorized_keys ]; then keys_from=root
  elif [ -s /home/admin/.ssh/authorized_keys ]; then keys_from=admin; fi
fi
if [ -n "$keys_from" ]; then
  src=$(getent passwd "$keys_from" | cut -d: -f6)/.ssh/authorized_keys
  if [ -s "$src" ]; then
    install -d -m 0700 -o "$learner" -g "$learner" "/home/$learner/.ssh"
    install -m 0600 -o "$learner" -g "$learner" "$src" "/home/$learner/.ssh/authorized_keys"
    echo "copied $keys_from's authorized keys"
  fi
else
  echo "no authorized keys found to copy; sign in as root and use 'sudo -iu $learner', or add a key later"
fi

echo "== nadf-lab command"
install -m 0755 "$repo/lab/contabo/nadf-lab" /usr/local/sbin/nadf-lab
install -d -m 0755 /etc/nadf
printf 'LEARNER=%s\nREPO=%s\nREF=%s\n' "$learner" "$repo" "$ref" > /etc/nadf/lab.conf

if [ "$firewall" = 1 ]; then
  echo "== firewall: allow SSH in, nothing else"
  rule=OpenSSH; ufw app info OpenSSH >/dev/null 2>&1 || rule=22/tcp
  if ufw allow "$rule" >/dev/null && ufw --force enable >/dev/null; then ufw status | head -5
  else echo "ufw could not be enabled here; check inbound rules yourself" >&2; fi
fi

cat <<NEXT

Lab box ready.
  Set the learner's password once (for the remote desktop sign-in):  passwd $learner
  Stage a lesson:   sudo nadf-lab stage calibrated-handoff guided_practice
  See all lessons:  nadf-lab list
NEXT
