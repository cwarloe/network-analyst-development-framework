#!/usr/bin/env bash
# The NADF DNS range (lab/ansible/dns-range.yml) on one box: the authoritative
# server ns1, the resolver rs1 (with its rolling capture) and the workstation
# ws1 run as three systemd containers on a private Docker bridge, nadfrange0,
# 172.30.53.0/24. The box itself is 172.30.53.1 on that bridge, so the learner
# can query the resolver with dig and capture on nadfrange0 in Wireshark.
#   dns-range-one-box.sh up | case <name> | verify | fetch | down
# Cases: none auth-down blocked-path lame-delegation missing-record
# (instructor-only expectations: lab/dns-range-cases.md).
set -euo pipefail
conf=/etc/nadf/lab.conf; [ -r "$conf" ] && . "$conf"
REPO=${REPO:-/opt/nadf/repo} LEARNER=${LEARNER:-analyst}
image=nadf-range-node net=nadf-range bridge=nadfrange0
nodes=("ns1 172.30.53.10" "rs1 172.30.53.53" "ws1 172.30.53.101")
out=/srv/nadf/range

play() {
  local inv; inv=$(mktemp)
  sed 's/ansible_host=[0-9.]*/ansible_connection=local/' "$REPO/lab/ansible/inventories/dns-range.example.ini" > "$inv"
  for n in ns1 rs1 ws1; do
    docker cp "$inv" "nadf-range-$n:/srv/inv.ini"
    docker exec -w /srv/repo -e ANSIBLE_ROLES_PATH=lab/ansible/roles -e ANSIBLE_NOCOLOR=1 "nadf-range-$n" \
      ansible-playbook -i /srv/inv.ini --limit "$n" lab/ansible/dns-range.yml "$@" > "/var/log/nadf-range-$n.log" 2>&1 \
      || { tail -20 "/var/log/nadf-range-$n.log"; rm -f "$inv"; exit 1; }
    printf '%-4s %s\n' "$n" "$(grep '^localhost\|^'"$n" "/var/log/nadf-range-$n.log" | tail -1 | tr -s ' ')"
  done
  rm -f "$inv"
}
copy_repo() { for n in ns1 rs1 ws1; do
  git -C "$REPO" archive HEAD | docker exec -i "nadf-range-$n" sh -c 'rm -rf /srv/repo && mkdir -p /srv/repo && tar -x -C /srv/repo'; done; }

case ${1:-} in
  up)
    command -v docker >/dev/null || { apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq docker.io >/dev/null; }
    systemctl enable -q --now docker 2>/dev/null || true
    work=$(mktemp -d)
    cat > "$work/Dockerfile" <<'DOCKER'
FROM ubuntu:24.04
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update -qq && apt-get install -y -qq systemd systemd-sysv python3 bind9-dnsutils sudo ansible-core >/dev/null \
 && apt-get clean && useradd -m -s /bin/bash analyst
STOPSIGNAL SIGRTMIN+3
CMD ["/sbin/init"]
DOCKER
    docker build -q -t "$image" "$work" >/dev/null; rm -rf "$work"
    docker network inspect "$net" >/dev/null 2>&1 || docker network create --subnet 172.30.53.0/24 \
      -o com.docker.network.bridge.name="$bridge" "$net" >/dev/null
    for n in "${nodes[@]}"; do
      name=${n%% *} ip=${n##* }
      docker inspect "nadf-range-$name" >/dev/null 2>&1 && continue
      docker run -d --name "nadf-range-$name" --hostname "$name" --network "$net" --ip "$ip" --restart unless-stopped \
        --privileged --cgroupns=host -v /sys/fs/cgroup:/sys/fs/cgroup:rw --tmpfs /run --tmpfs /run/lock "$image" >/dev/null
    done
    sleep 6; copy_repo; play -e nadf_dns_fault=none
    echo "Range up. From this box: dig @172.30.53.53 www.corp.test ; capture on interface $bridge." ;;
  case)
    [ $# -eq 2 ] || { echo "usage: nadf-lab range case <none|auth-down|blocked-path|lame-delegation|missing-record>" >&2; exit 2; }
    play -e "nadf_dns_fault=$2" ;;
  verify)
    case_now=$(docker exec nadf-range-rs1 cat /etc/nadf/dns-range-case 2>/dev/null || echo none)
    play --tags verify -e "nadf_dns_fault=$case_now" ;;
  fetch)
    install -d -m 0750 -o root -g "$LEARNER" "$out"
    f=$(docker exec nadf-range-rs1 sh -c 'ls -t /var/lib/nadf/pcap/*.pcap | head -1')
    docker cp "nadf-range-rs1:$f" "$out/"
    chown root:"$LEARNER" "$out/$(basename "$f")"; chmod 0640 "$out/$(basename "$f")"
    echo "Resolver capture copied to $out/$(basename "$f")" ;;
  down)
    for n in ns1 rs1 ws1; do docker rm -f "nadf-range-$n" >/dev/null 2>&1 || true; done
    docker network rm "$net" >/dev/null 2>&1 || true
    echo "Range removed." ;;
  *) sed -n '2,10p' "$0" | sed 's/^# \{0,1\}//'; exit 2 ;;
esac
