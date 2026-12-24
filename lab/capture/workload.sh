#!/bin/sh
# NADF capture workload for one workstation. Ordinary traffic only, all inside
# the isolated range: DNS lookups, and at higher levels web requests, NTP
# queries, pings and the lookups real networks are full of.
#   workload.sh <level 1-3> <seconds> <resolver> <ns1> <web> <role: primary|extra>
level=$1 seconds=$2 resolver=$3 ns1=$4 web=$5 role=$6
end=$(( $(date +%s) + seconds ))
zone=corp.test
r() { echo $(( $(od -An -N2 -tu2 /dev/urandom) % $1 )); }
q() { dig @"$resolver" +time=2 +tries=1 +noall +answer "$1.$zone." "${2:-A}" 2>/dev/null; }
round=0
while [ "$(date +%s)" -lt "$end" ]; do
  round=$((round + 1))
  if [ "$role" = primary ]; then
    q portal; q files; q mail MX; q app.branch; q _ldap._tcp SRV
  else
    q inventory; q www; q files; q portal AAAA
  fi
  if [ "$level" -ge 2 ]; then
    # A browser-like visit: look the name up, then fetch from the address it gave.
    addr=$(dig @"$resolver" +time=2 +tries=1 +short portal.$zone. A 2>/dev/null | tail -1)
    if [ -n "$addr" ]; then
      curl -s -o /dev/null --max-time 3 -H "Host: portal.$zone" "http://$addr/" || true
      [ $((round % 3)) -eq 0 ] && curl -s -o /dev/null --max-time 3 -H "Host: portal.$zone" "http://$addr/news.html" || true
      [ "$role" = extra ] && [ "$round" -eq 2 ] && \
        curl -s -o /dev/null --max-time 3 -H "Host: portal.$zone" "http://$addr/downloads/nadf-lab-sample.txt" || true
    fi
    [ $((round % 4)) -eq 1 ] && chronyd -Q -t 3 "server $ns1 iburst maxsamples 1" >/dev/null 2>&1 || true
  fi
  if [ "$level" -ge 3 ]; then
    # Background a real network carries: proxy and tunnel discovery that
    # fails, reverse lookups the resolver refuses, TXT and AAAA, pings.
    q wpad; q isatap
    [ "$(r 3)" -eq 0 ] && q "printer$(r 9)"
    dig @"$resolver" +time=2 +tries=1 +noall -x "$web" >/dev/null 2>&1 || true
    q files TXT; q mail AAAA
    ping -c 1 -W 1 "$web" >/dev/null 2>&1 || true
    curl -s -o /dev/null --max-time 3 "http://$web/updates/manifest.json" || true
  fi
  sleep $(( 3 + $(r 4) ))
done
