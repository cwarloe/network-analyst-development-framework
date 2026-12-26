#!/usr/bin/env bash
# Local test of the nadf_so_import role against a stand-in Security Onion node:
# an Ubuntu 24.04 container with real Zeek 7.0.4 and Suricata 7, and a stand-in so-import-pcap
# that keeps each import in /nsm/import/<MD5> and uses the Local Rules folder
# only after a stand-in "FULL UPDATE". It checks the role's own steps (rules,
# import, re-import, check, remove), not Security Onion: the real command,
# Elasticsearch and SOC are not involved. Needs Docker and package downloads.
set -euo pipefail
repo="$(cd "$(dirname "$0")/../.." && pwd)"
box=nadf-so-standin image=nadf-so-standin
work="$(mktemp -d)"
trap '[ "${NADF_KEEP:-0}" = 1 ] || docker rm -f "$box" >/dev/null 2>&1 || true; rm -rf "$work"' EXIT
expect() { if grep -q -- "$1" <<<"$2"; then echo "ok: $3"; else echo "FAILED: $3"; echo "$2" | tail -30; exit 1; fi; }

cat > "$work/so-import-pcap" <<'STANDIN'
#!/bin/bash
# Stand-in for Security Onion's so-import-pcap (test only).
set -eu
for f in "$@"; do
  md5=$(md5sum "$f" | cut -c1-32); d=/nsm/import/$md5
  if [ -d "$d" ]; then echo "$f has already been imported"; continue; fi
  mkdir -p "$d/zeek" "$d/suricata"
  rules=/dev/null
  if [ -e /var/lib/standin/synced ]; then
    cat /nsm/rules/custom-local-repos/local-Suricata/*.rules > /var/lib/standin/active.rules 2>/dev/null || true
    rules=/var/lib/standin/active.rules
  fi
  (cd "$d/zeek" && zeek -C -r "$f" LogAscii::use_json=T >/dev/null)
  suricata -r "$f" -S "$rules" -k none --runmode single -l "$d/suricata" >/dev/null 2>&1
  echo "Import complete. View results: https://so.example.invalid/#/dashboards?q=import.id:$md5"
done
STANDIN
cat > "$work/Dockerfile" <<'DOCKER'
FROM ubuntu:24.04
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update -qq && apt-get install -y -qq --no-install-recommends suricata ansible-core python3 \
    libpcap0.8t64 libssl3t64 libmaxminddb0 zlib1g libkrb5-3 libzmq5 >/dev/null \
 && apt-get clean && mkdir -p /nsm/import /nsm/rules/custom-local-repos/local-Suricata /var/lib/standin
# Zeek 7.0.4 from its official (Debian) image, with the few libraries Ubuntu
# lacks kept aside for Zeek alone.
COPY --from=zeek/zeek:7.0.4 /usr/local/zeek /usr/local/zeek
COPY --from=zeek/zeek:7.0.4 /usr/lib/x86_64-linux-gnu/libnode.so.108 /usr/lib/x86_64-linux-gnu/libuv.so.1 \
     /usr/lib/x86_64-linux-gnu/libicui18n.so.72 /usr/lib/x86_64-linux-gnu/libicuuc.so.72 /usr/lib/x86_64-linux-gnu/libicudata.so.72 \
     /usr/lib/x86_64-linux-gnu/libcares.so.2 /usr/lib/x86_64-linux-gnu/libnghttp2.so.14 /usr/lib/x86_64-linux-gnu/libbrotlidec.so.1 \
     /usr/lib/x86_64-linux-gnu/libbrotlienc.so.1 /usr/lib/x86_64-linux-gnu/libbrotlicommon.so.1 /opt/zeek-deps/
RUN printf '#!/bin/sh\nLD_LIBRARY_PATH=/opt/zeek-deps exec /usr/local/zeek/bin/zeek "$@"\n' > /usr/local/bin/zeek \
 && chmod 0755 /usr/local/bin/zeek && zeek --version
COPY so-import-pcap /usr/sbin/so-import-pcap
RUN chmod 0755 /usr/sbin/so-import-pcap
CMD ["sleep", "infinity"]
DOCKER
docker build -q -t "$image" "$work" >/dev/null
docker run -d --name "$box" "$image" >/dev/null
git -C "$repo" archive HEAD | docker exec -i "$box" sh -c 'mkdir -p /srv/repo && tar -x -C /srv/repo'
(cd "$repo" && git ls-files --others --exclude-standard -z lab | tar -c --null -T -) | docker exec -i "$box" tar -x -C /srv/repo
(cd "$repo" && git diff --name-only -z HEAD -- lab | tar -c --null -T -) | docker exec -i "$box" tar -x -C /srv/repo
docker exec "$box" sh -c 'printf "[security_onion]\nso ansible_connection=local\n" > /srv/inv.ini'
play() { docker exec -w /srv/repo -e ANSIBLE_ROLES_PATH=lab/ansible/roles -e ANSIBLE_NOCOLOR=1 \
  "$box" ansible-playbook -i /srv/inv.ini lab/ansible/security-onion-import.yml "$@" 2>&1 || true; }

echo "== full run before the rules sync: rules staged, capture imported, alerts missing"
out=$(play -e nadf_so_dataset=dns-range-missing-record-l2)
expect 'FULL UPDATE' "$out" "tells you to press FULL UPDATE"
expect 'View results: https://so.example.invalid' "$out" "result link shown"
expect "'sid 9900002 0'" "$out" "no training alerts yet, as expected"
expect "log inventroy.corp.test [1-9]" "$out" "the Zeek DNS log has the misspelled name"
expect 'failed=1' "$out" "the check fails and says why"
out=$(docker exec "$box" ls /nsm/rules/custom-local-repos/local-Suricata); expect 'nadf-nadf-lab.rules' "$out" "rules in the Local Rules folder"

echo "== after the stand-in FULL UPDATE: import again, then check"
docker exec "$box" touch /var/lib/standin/synced
out=$(play -e nadf_so_dataset=dns-range-missing-record-l2 --tags import -e nadf_so_reimport=true); expect 'failed=0' "$out" "re-import"
out=$(play -e nadf_so_dataset=dns-range-missing-record-l2 --tags check); echo "$out" | grep -E "sid|log " | head -6
expect 'every expected alert and log entry is there' "$out" "check passes"; expect 'failed=0' "$out" "check run clean"

echo "== a second full run imports nothing new"
out=$(play -e nadf_so_dataset=dns-range-missing-record-l2); expect 'changed=0.*failed=0' "$out" "no change, check still passes"

echo "== a lesson stage: D3.3's capture"
out=$(play -e nadf_lesson=when-its-suspicious -e nadf_lesson_stage=independent_practice); expect 'failed=0' "$out" "07-suspicious imported and checked"
out=$(play -e nadf_lesson=when-its-suspicious -e nadf_lesson_stage=worked_example); expect 'lists no captures for Security Onion' "$out" "a stage with nothing to import is skipped"

echo "== remove"
out=$(play -e nadf_so_dataset=dns-range-missing-record-l2 --tags remove); expect 'failed=0' "$out" "remove"
out=$(docker exec "$box" sh -c 'ls /nsm/rules/custom-local-repos/local-Suricata | wc -l; ls /nsm/import | wc -l'); expect '^0' "$out" "rules removed"
echo "== all Security Onion import checks passed (stand-in node)"
