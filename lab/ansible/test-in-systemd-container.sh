#!/usr/bin/env bash
# Disposable test of the nadf_dns_failure_lab role in an Ubuntu 24.04 container
# running systemd. Needs a local Docker daemon; touches nothing outside the
# containers it starts and removes. Not a RangeOS test.
set -euo pipefail
repo="$(cd "$(dirname "$0")/../.." && pwd)"
image=nadf-systemd-test
work="$(mktemp -d)"
trap 'docker rm -f nadf-test-a nadf-test-b nadf-test-c >/dev/null 2>&1 || true; docker rmi -f nadf-test-saved >/dev/null 2>&1 || true; rm -rf "$work"' EXIT

cat > "$work/Dockerfile" <<'DOCKER'
FROM ubuntu:24.04
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update -qq && apt-get install -y -qq systemd systemd-sysv python3 bind9-dnsutils curl sudo ansible-core >/dev/null \
 && apt-get clean && useradd -m -s /bin/bash learner
STOPSIGNAL SIGRTMIN+3
CMD ["/sbin/init"]
DOCKER
docker build -q -t "$image" "$work" >/dev/null

start() { docker run -d --name "$1" --privileged --cgroupns=host -v /sys/fs/cgroup:/sys/fs/cgroup:rw \
  --tmpfs /run --tmpfs /run/lock "$2" >/dev/null; sleep 6; }
play() { docker exec -w /srv/repo -e ANSIBLE_ROLES_PATH=lab/ansible/roles -e ANSIBLE_NOCOLOR=1 "$1" \
  ansible-playbook -i localhost, -c local lab/ansible/dns-failure-lab.yml \
  -e nadf_dns_failure_lab_learner_user=learner "${@:2}" | tail -3; }
learner_dig() { docker exec "$1" sudo -u learner dig @127.0.0.1 -p 1053 +time=1 +tries=1 +norecurse +noedns "$2" "$3" 2>&1 || true; }

start nadf-test-a "$image"
git -C "$repo" archive HEAD | docker exec -i nadf-test-a sh -c 'mkdir -p /srv/repo && tar -x -C /srv/repo'
echo "== clean install";  play nadf-test-a | grep -q 'failed=0' && echo ok
echo "== second run";     play nadf-test-a | grep -q 'changed=0.*failed=0' && echo ok
echo "== restart";        docker exec nadf-test-a systemctl restart nadf-dns-failure-lab
                          play nadf-test-a --tags verify | grep -q 'failed=0' && echo ok
echo "== crash recovery"; docker exec nadf-test-a sh -c 'kill -9 $(systemctl show -p MainPID --value nadf-dns-failure-lab)'
                          sleep 4; docker exec nadf-test-a systemctl is-active nadf-dns-failure-lab
echo "== reboot";         docker restart nadf-test-a >/dev/null; sleep 6
                          play nadf-test-a --tags verify | grep -q 'failed=0' && echo ok
echo "== learner queries"
for q in "portal.training.test. A" "archive.training.test. AAAA" "archive.training.test. A" \
         "missing.training.test. A" "reports.training.test. A" "backup.training.test. A" "outside.test. A"; do
  printf '%-32s ' "$q"; learner_dig nadf-test-a $q | grep -o -E 'status: [A-Z]+|timed out' | head -1
done
echo "== clear logs";     play nadf-test-a --tags clear-logs | grep -q 'failed=0' && echo ok
echo "== fresh machine from the saved disk"
docker commit nadf-test-a nadf-test-saved >/dev/null; start nadf-test-b nadf-test-saved
play nadf-test-b --tags verify | grep -q 'failed=0' && echo ok
echo "== remove";         play nadf-test-b --tags remove | grep -q 'failed=0' && echo ok
docker exec nadf-test-b sh -c '! id nadf-dnslab 2>/dev/null && ! test -e /opt/nadf/dns-failure-lab' && echo "removed"

echo "== D3.1 DNS and HTTP lab on a fresh machine"
start nadf-test-c "$image"
git -C "$repo" archive HEAD | docker exec -i nadf-test-c sh -c 'mkdir -p /srv/repo && tar -x -C /srv/repo'
play31() { docker exec -w /srv/repo -e ANSIBLE_ROLES_PATH=lab/ansible/roles -e ANSIBLE_NOCOLOR=1 nadf-test-c \
  ansible-playbook -i localhost, -c local lab/ansible/dns-http-lab.yml \
  -e nadf_dns_http_lab_learner_user=learner "$@" | tail -3; }
echo "== D3.1 clean install"; play31 | grep -q 'failed=0' && echo ok
echo "== D3.1 second run";    play31 | grep -q 'changed=0.*failed=0' && echo ok
echo "== D3.1 restart";       docker exec nadf-test-c systemctl restart nadf-dns-http-lab
                              play31 --tags verify | grep -q 'failed=0' && echo ok
echo "== D3.1 learner checks"
docker exec nadf-test-c sudo -u learner sh -c 'for n in orders catalog reports; do
  printf "%-8s dns=%s " "$n" "$(dig @127.0.0.1 -p 1053 +time=1 +tries=1 +norecurse +noedns $n.training.test. A | grep -o "status: [A-Z]*" | cut -d" " -f2)"
  curl --noproxy "*" --max-time 3 -s -o /dev/null -w "http=%{http_code}\n" --resolve "$n.training.test:18080:127.0.0.1" "http://$n.training.test:18080/health"; done'
echo "== D3.1 remove";        play31 --tags remove | grep -q 'failed=0' && echo ok
