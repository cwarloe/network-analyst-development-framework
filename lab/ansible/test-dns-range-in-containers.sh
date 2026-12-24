#!/usr/bin/env bash
# Disposable test of the NADF DNS range (dns-range.yml) on three Ubuntu 24.04
# systemd containers on a private Docker network. Needs a local Docker daemon
# and package-mirror access from the containers. Not a RangeOS test.
set -euo pipefail
repo="$(cd "$(dirname "$0")/../.." && pwd)"
image=nadf-systemd-test net=nadf-dns-range-test
nodes=("ns1 172.30.53.10" "rs1 172.30.53.53" "ws1 172.30.53.101")
work="$(mktemp -d)"
cleanup() { for n in "${nodes[@]}"; do docker rm -f "nadf-${n%% *}" >/dev/null 2>&1 || true; done
            docker network rm "$net" >/dev/null 2>&1 || true; rm -rf "$work"; }
# NADF_KEEP=1 leaves the containers running for inspection; NADF_CASES picks cases.
[ "${NADF_KEEP:-0}" = 1 ] || trap cleanup EXIT
cases=${NADF_CASES:-"auth-down blocked-path lame-delegation missing-record none"}

cat > "$work/Dockerfile" <<'DOCKER'
FROM ubuntu:24.04
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update -qq && apt-get install -y -qq systemd systemd-sysv python3 bind9-dnsutils sudo ansible-core >/dev/null \
 && apt-get clean && useradd -m -s /bin/bash learner && useradd -m -s /bin/bash analyst
STOPSIGNAL SIGRTMIN+3
CMD ["/sbin/init"]
DOCKER
docker build -q -t "$image" "$work" >/dev/null
docker network create --subnet 172.30.53.0/24 "$net" >/dev/null
sed 's/ansible_host=[0-9.]*/ansible_connection=local/' "$repo/lab/ansible/inventories/dns-range.example.ini" > "$work/inv.ini"
for n in "${nodes[@]}"; do
  name=${n%% *} ip=${n##* }
  docker run -d --name "nadf-$name" --hostname "$name" --network "$net" --ip "$ip" --privileged --cgroupns=host \
    -v /sys/fs/cgroup:/sys/fs/cgroup:rw --tmpfs /run --tmpfs /run/lock "$image" >/dev/null
done
sleep 6
for n in "${nodes[@]}"; do
  name=${n%% *}
  git -C "$repo" archive HEAD | docker exec -i "nadf-$name" sh -c 'mkdir -p /srv/repo && tar -x -C /srv/repo'
  docker cp "$work/inv.ini" "nadf-$name:/srv/inv.ini"
done

play() { docker exec -w /srv/repo -e ANSIBLE_ROLES_PATH=lab/ansible/roles -e ANSIBLE_NOCOLOR=1 "nadf-$1" \
  ansible-playbook -i /srv/inv.ini --limit "$1" lab/ansible/dns-range.yml "${@:2}" | grep -E 'fatal|failed:|ok=' ; }
range() { for n in ns1 rs1 ws1; do play "$n" "$@"; done; }

echo "== build (baseline)"; range
echo "== second run";       range
for fault in $cases; do
  echo "== case $fault"; range -e nadf_dns_fault="$fault"
done
echo "== reboot all, then readiness"
for n in ns1 rs1 ws1; do docker restart "nadf-$n" >/dev/null; done; sleep 10
range --tags verify
echo "== negative control: readiness for the wrong case must fail"
if docker exec -w /srv/repo -e ANSIBLE_ROLES_PATH=lab/ansible/roles nadf-ws1 ansible-playbook -i /srv/inv.ini \
     --limit ws1 lab/ansible/dns-range.yml --tags verify -e nadf_dns_fault=lame-delegation \
     -e nadf_dns_verify_retries=0 >/dev/null 2>&1; then
  echo "FAIL: readiness passed for the wrong case"; exit 1
else
  echo "ok (failed as expected)"
fi
echo "== analyst reads the capture"
docker exec nadf-rs1 sh -c 'f=$(ls -t /var/lib/nadf/pcap/*.pcap | head -1); sudo -u analyst tcpdump -nr "$f" 2>/dev/null | head -4'
