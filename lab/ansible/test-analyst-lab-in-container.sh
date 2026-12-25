#!/usr/bin/env bash
# Disposable test of the reusable analyst lab (nadf_analyst_base + nadf_lesson)
# in Ubuntu 24.04 containers running systemd. Needs a local Docker daemon and
# package downloads; touches nothing outside the containers it starts and
# removes. Every check runs the learner's own tools as the learner. Not a
# RangeOS test: no RangeOS API, console, snapshot or Windows guest is involved.
set -euo pipefail
repo="$(cd "$(dirname "$0")/../.." && pwd)"
image=nadf-analyst-test
work="$(mktemp -d)"
trap 'docker rm -f nadf-analyst-a nadf-analyst-b >/dev/null 2>&1 || true; docker rmi -f nadf-analyst-base >/dev/null 2>&1 || true; rm -rf "$work"' EXIT

cat > "$work/Dockerfile" <<'DOCKER'
FROM ubuntu:24.04
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update -qq && apt-get install -y -qq systemd systemd-sysv python3 sudo ansible-core >/dev/null && apt-get clean
STOPSIGNAL SIGRTMIN+3
CMD ["/sbin/init"]
DOCKER
docker build -q -t "$image" "$work" >/dev/null

start() { docker run -d --name "$1" --privileged --cgroupns=host -v /sys/fs/cgroup:/sys/fs/cgroup:rw \
  --tmpfs /run --tmpfs /run/lock "$2" >/dev/null; sleep 6; }
copy_repo() { git -C "$repo" archive HEAD | docker exec -i "$1" sh -c 'rm -rf /srv/repo && mkdir -p /srv/repo && tar -x -C /srv/repo'
  # Include files not committed yet, so the test runs on the working tree.
  (cd "$repo" && git ls-files --others --exclude-standard -z lab assets | tar -c --null -T -) | docker exec -i "$1" tar -x -C /srv/repo
  (cd "$repo" && git diff --name-only -z HEAD -- lab assets | tar -c --null -T -) | docker exec -i "$1" tar -x -C /srv/repo; }
play() { local box=$1; shift
  docker exec -w /srv/repo -e ANSIBLE_ROLES_PATH=lab/ansible/roles -e ANSIBLE_NOCOLOR=1 "$box" \
    ansible-playbook -i localhost, -c local lab/ansible/analyst-lab.yml "$@" > "$work/last.log" 2>&1 || { tail -40 "$work/last.log" >&2; return 1; }
  grep -E '^localhost' "$work/last.log"; }
expect() { if grep -q "$1" <<<"$2"; then echo "ok: $3"; else echo "FAILED: $3"; echo "$2"; exit 1; fi; }
learner() { docker exec "$box" sudo -u analyst -H bash -c "$1" "${@:2}"; }

# The handoff lesson's three curls inside a learner loopback capture; prints
# port and HTTP code per response, and the primary port's refusals (RST).
handoff_capture() { learner '
  set -eu; f=~/work/$1.pcapng
  dumpcap -q -i lo -f "host 127.0.0.1 and (tcp port 18086 or tcp port 18087)" -a duration:5 -w "$f" 2>/dev/null & pid=$!; sleep 1
  for u in 18086/work 18087/work 18087/control; do
    curl -q --noproxy "*" --max-time 3 --http1.1 -sS -o /dev/null -w "curl $u %{http_code}\n" http://127.0.0.1:$u 2>/dev/null || true; done
  wait $pid
  tshark -n -r "$f" -d tcp.port==18086,http -d tcp.port==18087,http -Y http.response.code -T fields -e tcp.srcport -e http.response.code | sort | uniq -c | tr -s " \t" " " | sed "s/^ /packets /"
  echo "rst $(tshark -n -r "$f" -Y "tcp.srcport == 18086 && tcp.flags.reset == 1" | wc -l)"' _ "$1"; }

box=nadf-analyst-a
start "$box" "$image"; copy_repo "$box"

echo "== base workstation and calibrated-handoff guided practice (phase before)"
out=$(play "$box" -e nadf_lesson=calibrated-handoff -e nadf_lesson_stage=guided_practice); expect 'failed=0' "$out" "clean install"
out=$(play "$box" -e nadf_lesson=calibrated-handoff -e nadf_lesson_stage=guided_practice); expect 'changed=0.*failed=0' "$out" "second run changes nothing"
learner 'for t in tshark dumpcap tcpdump dig nslookup curl openssl python3 traceroute mtr nc; do command -v $t >/dev/null || echo "missing $t"; done; echo tools-checked'
out=$(handoff_capture a-before); echo "$out"
expect 'packets 1 18087 403' "$out" "case A before: labels 403 in the learner's capture"
expect 'packets 1 18087 200' "$out" "case A before: control 200"
expect 'curl 18086/work 000' "$out" "case A before: receiving refused (curl 000)"
expect 'rst [1-9]' "$out" "case A before: refusal seen as TCP RST"
learner 'echo "first handoff" > ~/work/handoff-v1.md'

echo "== switch to phase after: the learner's work stays"
out=$(play "$box" -e nadf_lesson=calibrated-handoff -e nadf_lesson_stage=guided_practice -e nadf_lesson_phase=after); expect 'failed=0' "$out" "phase switch"
out=$(handoff_capture a-after); expect 'packets 1 18086 200' "$out" "case A after: receiving 200"
out=$(learner 'ls ~/work'); expect 'handoff-v1.md' "$out" "work kept across the phase change"

echo "== stage change to independent practice: work archived, then cleared"
out=$(play "$box" -e nadf_lesson=calibrated-handoff -e nadf_lesson_stage=independent_practice); expect 'failed=0' "$out" "stage switch"
out=$(docker exec "$box" sh -c 'ls /var/lib/nadf/attempts; tar -tzf /var/lib/nadf/attempts/*guided_practice-after.tar.gz'); expect 'handoff-v1.md' "$out" "archive holds the guided work"
out=$(learner 'ls -A ~/work | wc -l; cat /var/lib/nadf/attempts/* 2>&1 | head -1'); expect '^0' "$out" "work folder empty"; expect 'Permission denied' "$out" "archives hidden from the learner"
out=$(handoff_capture b-before); expect 'packets 1 18086 503' "$out" "case B before: release 503"
expect 'packets 1 18087 403' "$out" "case B before: delivery 403"
out=$(learner 'cat /opt/nadf/lesson/handoff-lab.py 2>&1 | head -1'); expect 'Permission denied' "$out" "fixture source hidden"

echo "== reset: a new attempt at the same stage"
learner 'echo "second attempt" > ~/work/attempt.md'
out=$(play "$box" -e nadf_lesson=calibrated-handoff -e nadf_lesson_stage=independent_practice --tags reset); expect 'failed=0' "$out" "reset"
out=$(docker exec "$box" sh -c 'tar -tzf $(ls -1 /var/lib/nadf/attempts/*independent_practice-before.tar.gz | tail -1)'); expect 'attempt.md' "$out" "reset archived the attempt"

echo "== worked example: story facts only, nothing staged, no fixture"
out=$(play "$box" -e nadf_lesson=calibrated-handoff -e nadf_lesson_stage=worked_example); expect 'failed=0' "$out" "worked example"
out=$(docker exec "$box" sh -c 'ls /etc/systemd/system | grep -c nadf-lesson- || true'); expect '^0' "$out" "previous fixture removed"

echo "== D2.3 DNS failure lab: the learner's dig"
out=$(play "$box" -e nadf_lesson=dns-failure-lab -e nadf_lesson_stage=guided_practice); expect 'failed=0' "$out" "D2.3 staged"
learner 'for q in "portal.training.test. A" "archive.training.test. AAAA" "missing.training.test. A" "reports.training.test. A" "backup.training.test. A"; do
  printf "%-30s %s\n" "$q" "$(dig @127.0.0.1 -p 1053 +time=1 +tries=1 +norecurse +noedns $q 2>&1 | grep -o -E "status: [A-Z]+|timed out" | head -1)"; done'

echo "== D3.1 DNS and HTTP lab: the learner's dig and curl"
out=$(play "$box" -e nadf_lesson=dns-http-troubleshooting -e nadf_lesson_stage=worked_example); expect 'failed=0' "$out" "D3.1 staged"
learner 'for n in orders catalog reports; do
  printf "%-8s dns=%s " $n "$(dig @127.0.0.1 -p 1053 +time=1 +tries=1 +norecurse +noedns $n.training.test. A | grep -o "status: [A-Z]*" | cut -d" " -f2)"
  curl --noproxy "*" --max-time 3 -s -o /dev/null -w "http=%{http_code}\n" --resolve "$n.training.test:18080:127.0.0.1" "http://$n.training.test:18080/health"; done'

echo "== D3.2 timing lab: the learner captures one emitter window"
out=$(play "$box" -e nadf_lesson=dns-timing-patterns -e nadf_lesson_stage=worked_example); expect 'failed=0' "$out" "D3.2 staged"
out=$(learner 'set -eu; f=~/work/reference.pcapng
  dumpcap -q -i lo -f "udp port 1053 and host 127.0.0.1" -a duration:14 -w "$f" 2>/dev/null & pid=$!; sleep 1
  python3 -I ~/lesson/dns-pattern-lab.py emit --window reference >/dev/null; wait $pid
  echo "queries $(tshark -n -r "$f" -d udp.port==1053,dns -Y "udp.dstport == 1053 && dns.flags.response == 0" | wc -l)"
  echo "replies $(tshark -n -r "$f" -d udp.port==1053,dns -Y "udp.srcport == 1053 && dns.flags.response == 1" | wc -l)"')
echo "$out"; expect 'queries 24' "$out" "24 queries in the learner's capture"; expect 'replies 24' "$out" "24 replies"

echo "== lesson 07 capture: the learner's tshark on the staged file"
out=$(play "$box" -e nadf_lesson=when-its-suspicious -e nadf_lesson_stage=worked_example); expect 'failed=0' "$out" "07 staged"
out=$(learner 'sha256sum ~/lesson/07-suspicious.pcap | cut -c1-64
  echo "txt $(tshark -n -r ~/lesson/07-suspicious.pcap -Y "dns.flags.response == 0 && dns.qry.type == 16" | wc -l)"
  echo "large $(tshark -n -r ~/lesson/07-suspicious.pcap -q -z conv,tcp | grep -c 198.51.100.90)"
  echo x > ~/lesson/new 2>&1 || echo "staged evidence is read-only"')
echo "$out"; expect 'a56beb8960bc33e8f2ced3fc45084a3ff311d6d53b705ee40852c282280f4131' "$out" "capture is the pinned file"
expect 'txt 40' "$out" "40 TXT queries, as the lesson reports"; expect 'read-only' "$out" "learner cannot change the evidence"

echo "== competing explanations: practice captures recorded on the machine from genuine traffic"
explain() { learner 'f=~/lesson/comparison-$1.pcap
  tshark -n -r "$f" -d tcp.port==18088,http -Y http.request -T fields -e http.request.method -e http.host -e http.request.uri | sort | uniq -c | tr -s " \t" " "
  echo "post $(tshark -n -r "$f" -d tcp.port==18088,http -Y "http.response && http.response_for.uri contains report" -T fields -e http.response.code)"
  echo "first $(tshark -n -r "$f" -c 1 -T fields -e frame.time_epoch)"' _ "$1"; }
out=$(play "$box" -e nadf_lesson=competing-explanations -e nadf_lesson_stage=guided_practice); expect 'failed=0' "$out" "case A recorded"
out=$(play "$box" -e nadf_lesson=competing-explanations -e nadf_lesson_stage=guided_practice); expect 'changed=0.*failed=0' "$out" "second run keeps the same capture"
a1=$(explain a); echo "$a1"
expect '3 GET pulse.diag.training.test /check' "$a1" "case A: 3 checks"; expect '1 POST docs.warehouse.training.test /report' "$a1" "case A: report from another name"
expect 'post 202' "$a1" "case A: report answered 202"
out=$(play "$box" -e nadf_lesson=competing-explanations -e nadf_lesson_stage=guided_practice --tags reset); expect 'failed=0' "$out" "reset"
a2=$(explain a); [ "$(grep first <<<"$a1")" != "$(grep first <<<"$a2")" ] && echo "ok: a reset records a fresh capture" || { echo "FAILED: same capture after reset"; exit 1; }
out=$(play "$box" -e nadf_lesson=competing-explanations -e nadf_lesson_stage=independent_practice); expect 'failed=0' "$out" "case B recorded"
out=$(explain b); expect '1 POST sync.facility.training.test /report' "$out" "case B: report under the polling name"; expect 'post 403' "$out" "case B: report refused 403"

echo "== verify, reboot, verify"
out=$(play "$box" -e nadf_lesson=competing-explanations -e nadf_lesson_stage=independent_practice --tags verify); expect "failed=0" "$out" "readiness"
docker restart "$box" >/dev/null; sleep 6
out=$(play "$box" -e nadf_lesson=dns-failure-lab -e nadf_lesson_stage=guided_practice); expect 'failed=0' "$out" "fixture lesson after reboot"
docker restart "$box" >/dev/null; sleep 6
out=$(play "$box" -e nadf_lesson=dns-failure-lab -e nadf_lesson_stage=guided_practice --tags verify); expect 'failed=0' "$out" "fixture back after a second reboot"

echo "== collect, then remove"
out=$(play "$box" -e nadf_lesson=dns-failure-lab --tags collect -e nadf_lesson_collect_dir=/root/collected); expect 'failed=0' "$out" "collect"
docker exec "$box" sh -c 'ls /root/collected/localhost | wc -l | sed "s/^/archives collected: /"'
out=$(play "$box" -e nadf_lesson=dns-failure-lab --tags remove); expect 'failed=0' "$out" "remove"
out=$(docker exec "$box" sh -c '! ls /etc/systemd/system/nadf-lesson-* 2>/dev/null && ! test -e /srv/nadf/lesson && ! id nadf-lesson 2>/dev/null && ls /var/lib/nadf/attempts | wc -l'); expect '^[1-9]' "$out" "lesson removed, archives kept"

echo "== a fresh VM from the saved base image gets a lesson with no package install"
docker commit "$box" nadf-analyst-base >/dev/null
box=nadf-analyst-b; start "$box" nadf-analyst-base
out=$(play "$box" -e nadf_analyst_apt_update=false -e nadf_lesson=calibrated-handoff -e nadf_lesson_stage=guided_practice); expect 'failed=0' "$out" "lesson on the saved image"
out=$(handoff_capture fresh); expect 'packets 1 18087 200' "$out" "learner capture works on the saved image"
echo "== the packaged RangeOS role archive works on its own (no repository on the VM)"
python3 "$repo/lab/rangeos/build.py" --out "$work/build" --lesson when-its-suspicious >/dev/null
docker exec "$box" mkdir -p /tmp/pkg/roles
for r in nadf_analyst_base nadf_lesson; do docker exec -i "$box" tar -xz -C /tmp/pkg/roles < "$work/build/lesson-when-its-suspicious/$r.tar.gz"; done
docker exec -i "$box" sh -c 'cat > /tmp/pkg/stage.yml' <<'PLAY'
- hosts: all
  become: true
  roles:
    - {role: nadf_analyst_base, nadf_analyst_apt_update: false}
    - {role: nadf_lesson, nadf_lesson: when-its-suspicious, nadf_lesson_stage: independent_practice}
PLAY
out=$(docker exec -w /tmp/pkg -e ANSIBLE_ROLES_PATH=/tmp/pkg/roles -e ANSIBLE_NOCOLOR=1 "$box" ansible-playbook -i localhost, -c local stage.yml 2>&1 | grep '^localhost'); expect 'failed=0' "$out" "packaged roles stage the lesson"
out=$(learner 'ls ~/lesson'); expect '07-suspicious.pcap' "$out" "capture staged from the archive"
echo "== all analyst lab checks passed"
