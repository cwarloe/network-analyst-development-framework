#!/usr/bin/env bash
# Derive Zeek logs (JSON, with file hashes and extracted files) and Suricata
# eve.json from generated captures. The pcap stays the source of truth; these
# are regenerated, never edited. Zeek runs in the zeek/zeek:7.0.4 image the
# capture CI uses; Suricata runs from the host's package with only the NADF
# training rules.
#   lab/capture/derive-logs.sh <pcap dir> <output dir>
set -euo pipefail
pcaps="$(cd "$1" && pwd)"; out="$(mkdir -p "$2" && cd "$2" && pwd)"
here="$(cd "$(dirname "$0")" && pwd)"
for pcap in "$pcaps"/*.pcap; do
  name=$(basename "$pcap" .pcap); dest="$out/$name"
  rm -rf "$dest"; mkdir -p "$dest/zeek" "$dest/suricata"
  docker run --rm -v "$pcaps:/in:ro" -v "$dest/zeek:/out" -w /out zeek/zeek:7.0.4 \
    zeek -C -r "/in/$name.pcap" local frameworks/files/extract-all-files \
    LogAscii::use_json=T FileExtract::prefix=/out/extract_files/ >/dev/null
  suricata -r "$pcap" -S "$here/nadf-lab.rules" -l "$dest/suricata" -k none --runmode single \
    >/dev/null 2>&1
  rm -f "$dest/suricata/suricata.log" "$dest/suricata/stats.log"
  alerts=$(grep -c '"event_type":"alert"' "$dest/suricata/eve.json" 2>/dev/null || true)
  echo "$name: $(ls "$dest/zeek" | grep -c '\.log$') zeek logs, ${alerts:-0} suricata alerts"
done
