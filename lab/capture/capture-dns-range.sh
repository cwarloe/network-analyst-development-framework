#!/usr/bin/env bash
# Capture real pcaps from the NADF DNS range on disposable local containers:
# a baseline and each fault case, at three noise levels. The capture point is
# the containers' shared bridge, like a SPAN port on the range switch.
# Needs a local Docker daemon, tcpdump on the host, and package-mirror access
# from the containers. Touches nothing outside the containers and network it
# makes and removes. Not a RangeOS run.
#   lab/capture/capture-dns-range.sh <output dir>
# Environment: NADF_CASES (default: all six), NADF_LEVELS (default: 1 2 3),
# NADF_SECONDS_1/2/3 (default 30/45/60).
# File names use a neutral code per case so a learner cannot read the answer
# from the name; lab/capture/README.md (instructor) maps codes to cases.
set -euo pipefail
out="$(mkdir -p "$1" && cd "$1" && pwd)"
repo="$(cd "$(dirname "$0")/../.." && pwd)"
image=nadf-capture-node net=nadf-capture bridge=nadfcap0
cases=${NADF_CASES:-"none auth-down blocked-path lame-delegation missing-record"}
levels=${NADF_LEVELS:-"1 2 3"}
declare -A seconds=([1]=${NADF_SECONDS_1:-30} [2]=${NADF_SECONDS_2:-45} [3]=${NADF_SECONDS_3:-60})
declare -A code=([none]=k7 [auth-down]=m2 [blocked-path]=q9 [lame-delegation]=t4 [missing-record]=w5)
declare -A ip=([ns1]=172.30.54.10 [rs1]=172.30.54.53 [web]=172.30.54.80 \
               [ws1]=172.30.54.101 [ws2]=172.30.54.102 [ws3]=172.30.54.103)
nodes=(ns1 rs1 web ws1 ws2 ws3)
work="$(mktemp -d)"
cleanup() { for n in "${nodes[@]}"; do docker rm -f "nadf-cap-$n" >/dev/null 2>&1 || true; done
            docker network rm "$net" >/dev/null 2>&1 || true; rm -rf "$work"; }
trap cleanup EXIT

cat > "$work/Dockerfile" <<'DOCKER'
FROM ubuntu:24.04
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update -qq && apt-get install -y -qq systemd systemd-sysv python3 bind9-dnsutils curl chrony \
      iputils-ping ethtool sudo ansible-core >/dev/null && apt-get clean \
 && systemctl disable chrony >/dev/null 2>&1 || true
STOPSIGNAL SIGRTMIN+3
CMD ["/sbin/init"]
DOCKER
docker build -q -t "$image" "$work" >/dev/null
docker network create --subnet 172.30.54.0/24 -o com.docker.network.bridge.name="$bridge" "$net" >/dev/null
for n in "${nodes[@]}"; do
  docker run -d --name "nadf-cap-$n" --hostname "$n" --network "$net" --ip "${ip[$n]}" --privileged \
    --cgroupns=host -v /sys/fs/cgroup:/sys/fs/cgroup:rw --tmpfs /run --tmpfs /run/lock "$image" >/dev/null
done
sleep 6
# Compute checksums in the kernel, not the virtual NIC, so the captured packets
# carry real checksums (the project's capture gate checks them).
for n in "${nodes[@]}"; do docker exec "nadf-cap-$n" ethtool -K eth0 tx off >/dev/null; done

cat > "$work/inv.ini" <<INV
[auth]
ns1 ansible_connection=local
[resolver]
rs1 ansible_connection=local
[client]
ws1 ansible_connection=local
ws2 ansible_connection=local
ws3 ansible_connection=local
[all:vars]
nadf_dns_lab_cidr=172.30.54.0/24
nadf_dns_hosts={"auth": "${ip[ns1]}", "resolver": "${ip[rs1]}", "web": "${ip[web]}", "lame_target": "${ip[ws1]}"}
nadf_dns_sensor_analysts=[]
INV
for n in "${nodes[@]}"; do
  git -C "$repo" archive HEAD | docker exec -i "nadf-cap-$n" sh -c 'mkdir -p /srv/repo && tar -x -C /srv/repo'
  docker cp "$work/inv.ini" "nadf-cap-$n:/srv/inv.ini"
done

play() { docker exec -w /srv/repo -e ANSIBLE_ROLES_PATH=lab/ansible/roles -e ANSIBLE_NOCOLOR=1 "nadf-cap-$1" \
  ansible-playbook -i /srv/inv.ini --limit "$1" lab/ansible/dns-range.yml "${@:2}" | grep -E 'fatal|failed:|ok=' ; }
range() { for n in ns1 rs1 ws1 ws2 ws3; do play "$n" "$@"; done; }

echo "== build the range"
range -e nadf_dns_fault=none
# Noise services outside the range roles: a web host and an NTP server on ns1.
docker exec nadf-cap-web sh /srv/repo/lab/capture/web-content.sh
docker exec -d nadf-cap-web python3 -m http.server 80 --directory /srv/www
docker exec nadf-cap-ns1 sh -c 'printf "allow 172.30.54.0/24\nlocal stratum 8\n" > /etc/chrony/conf.d/nadf.conf
  echo "DAEMON_OPTS=\"-F 1 -x\"" > /etc/default/chrony; systemctl enable --now chrony >/dev/null 2>&1; systemctl restart chrony'
# Only ws1 keeps the range's own lookup timer; ws2 and ws3 run just the workload.
for n in ws2 ws3; do docker exec nadf-cap-$n systemctl stop nadf-dns-lookups.timer; done

for case in $cases; do
  echo "== case $case"; range -e nadf_dns_fault="$case"
  for level in $levels; do
    file="$out/dns-range-l$level-${code[$case]}.pcap"
    rm -f "$file"
    tcpdump -i "$bridge" -U -s 0 -w "$file" not port 22 2>/dev/null & cap=$!
    sleep 1
    # Each window starts with a fresh resolver, as at the start of an outage.
    docker exec nadf-cap-rs1 systemctl restart unbound
    workers="ws1"; [ "$level" -ge 2 ] && workers="ws1 ws2"; [ "$level" -ge 3 ] && workers="ws1 ws2 ws3"
    for w in $workers; do
      role=extra; [ "$w" = ws1 ] && role=primary
      docker exec -d nadf-cap-$w sh /srv/repo/lab/capture/workload.sh "$level" "${seconds[$level]}" \
        "${ip[rs1]}" "${ip[ns1]}" "${ip[web]}" "$role"
    done
    sleep "${seconds[$level]}"; sleep 4
    kill "$cap"; wait "$cap" 2>/dev/null || true
    echo "   $(basename "$file"): $(tcpdump -r "$file" 2>/dev/null | wc -l) packets"
  done
done
echo "== restore the baseline"; range -e nadf_dns_fault=none >/dev/null || echo "   (baseline restore reported a problem; the captures above are unaffected)"
