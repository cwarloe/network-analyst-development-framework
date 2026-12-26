#!/usr/bin/env bash
# Local stand-in for a fresh Contabo Ubuntu 24.04 VPS: runs bootstrap.sh in a
# disposable systemd container, then the nadf-lab commands a learner session
# uses. Needs Docker and package downloads. Not a Contabo test: no Contabo
# image, cloud-init datasource, public network or firewall is involved.
#   lab/contabo/test-box-in-container.sh            # uses the current commit
set -euo pipefail
repo="$(cd "$(dirname "$0")/../.." && pwd)"
box=nadf-box-test image=nadf-box-test
work="$(mktemp -d)"
# NADF_KEEP=1 leaves the container running for inspection.
trap '[ "${NADF_KEEP:-0}" = 1 ] || docker rm -f "$box" >/dev/null 2>&1 || true; rm -rf "$work"' EXIT
expect() { if grep -q -- "$1" <<<"$2"; then echo "ok: $3"; else echo "FAILED: $3"; echo "$2"; exit 1; fi; }

cat > "$work/Dockerfile" <<'DOCKER'
FROM ubuntu:24.04
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update -qq && apt-get install -y -qq systemd systemd-sysv sudo cloud-init iproute2 >/dev/null && apt-get clean \
 && install -d -m 0700 /root/.ssh && echo "ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAITestKeyOnlyForTheLocalStandIn test@example" > /root/.ssh/authorized_keys
STOPSIGNAL SIGRTMIN+3
CMD ["/sbin/init"]
DOCKER
docker build -q -t "$image" "$work" >/dev/null
docker run -d --name "$box" --privileged --cgroupns=host -v /sys/fs/cgroup:/sys/fs/cgroup:rw \
  --tmpfs /run --tmpfs /run/lock "$image" >/dev/null; sleep 6

echo "== cloud-init file passes cloud-init's own schema check"
docker cp "$repo/lab/contabo/cloud-init.yaml" "$box:/tmp/cloud-init.yaml"
out=$(docker exec "$box" cloud-init schema --config-file /tmp/cloud-init.yaml 2>&1); expect 'Valid' "$out" "cloud-init schema"

echo "== bootstrap from a copy of this commit (stands in for the GitHub clone)"
git -C "$repo" clone -q --bare "$repo" "$work/nadf.git"
docker cp "$work/nadf.git" "$box:/srv/nadf.git"
ref=$(git -C "$repo" rev-parse --abbrev-ref HEAD)
run_boot() { docker exec "$box" bash -c "apt-get update -qq && apt-get install -y -qq git >/dev/null && \
  git clone -q /srv/nadf.git /tmp/src -b $ref 2>/dev/null || true; bash /tmp/src/lab/contabo/bootstrap.sh --repo-url /srv/nadf.git --ref $ref"; }
out=$(run_boot 2>&1); echo "$out" | tail -8
expect 'Lab box ready' "$out" "bootstrap finished"
expect 'failed=0' "$out" "analyst workstation role passed"
expect "copied root's authorized keys" "$out" "learner gets the same SSH key"
out=$(run_boot 2>&1); expect 'changed=0.*failed=0' "$out" "second bootstrap changes nothing in the workstation role"

echo "== remote desktop listens on loopback only"
for _ in 1 2 3 4 5; do out=$(docker exec "$box" ss -ltn); grep -q '127.0.0.1:3389' <<<"$out" && break; sleep 2; done
expect '127.0.0.1:3389' "$out" "xrdp on 127.0.0.1:3389"
if grep -qE '(0\.0\.0\.0|\*|\[::\]):3389' <<<"$out"; then echo "FAILED: xrdp reachable from outside"; exit 1; else echo "ok: not on a public address"; fi
out=$(docker exec "$box" cat /home/analyst/.xsession); expect 'xfce4-session' "$out" "learner desktop session"
out=$(docker exec "$box" grep -c '^port=-1' /etc/xrdp/xrdp.ini); expect '^[1-9]' "$out" "session ports in xrdp.ini left alone"

echo "== nadf-lab as the instructor"
out=$(docker exec "$box" nadf-lab list); expect 'calibrated-handoff' "$out" "lessons listed"; expect 'competing-explanations' "$out" "Episode 11 listed"
out=$(docker exec "$box" nadf-lab stage calibrated-handoff guided_practice); expect 'Ready: calibrated-handoff guided_practice' "$out" "stage the handoff lab"
out=$(docker exec "$box" sudo -u analyst curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:18087/work); expect '^403$' "$out" "learner sees case A before"
docker exec "$box" sudo -u analyst sh -c 'echo first > ~/work/handoff.md'
out=$(docker exec "$box" nadf-lab phase after); expect 'phase after' "$out" "switch phase"
out=$(docker exec "$box" sudo -u analyst curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:18086/work); expect '^200$' "$out" "learner sees case A after"
out=$(docker exec "$box" nadf-lab verify); expect 'Ready:' "$out" "verify"
out=$(docker exec "$box" nadf-lab reset); expect 'archived' "$out" "reset archives the work"
out=$(docker exec "$box" nadf-lab stage competing-explanations guided_practice); expect 'Ready:' "$out" "stage Episode 11 case A"
out=$(docker exec "$box" sudo -u analyst sh -c 'tshark -n -r ~/lesson/comparison-a.pcap -d tcp.port==18088,http -Y http.request | wc -l'); expect '^7$' "$out" "learner reads the recorded capture"
out=$(docker exec "$box" nadf-lab status); expect '"stage": "guided_practice"' "$out" "status"
out=$(docker exec "$box" sudo -u analyst nadf-lab stage dns-failure-lab worked_example 2>&1 || true); expect 'Run with sudo' "$out" "learner cannot stage without sudo"
echo "== nadf-lab selftest, as you would run it on the box"
python3 "$repo/lab/build-offline-lessons.py" --out "$work/pages" >/dev/null
docker cp "$work/pages" "$box:/root/lessons-html"
docker exec "$box" nadf-lab remove >/dev/null
out=$(docker exec "$box" nadf-lab selftest --pages /root/lessons-html ${NADF_SELFTEST_RANGE:+--range} 2>&1 || true)
echo "$out" | sed -n '/^NADF lab box self-test/,$p'
fails=$(grep -E '^FAIL' <<<"$out" | grep -v 'firewall' || true)
[ -z "$fails" ] && echo "ok: selftest passes (a container cannot enable the firewall, so that line may fail here)" || { echo "FAILED: selftest"; exit 1; }
expect 'Report saved to /root/nadf-selftest-' "$out" "report written"
echo "== all lab box checks passed"
