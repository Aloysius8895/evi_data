#!/usr/bin/env bash
# Poll the NBS English press-release list every 5 minutes for the November 21-30, 2026 ten-day release.
# Start on 2026-12-04 from 01:20 UTC (expected 01:30 UTC = 09:30 Beijing). Stops when found, or at 12:00 UTC.
# When found: saves the page to sources/nbs_en_xun_2026-11-late_retrieved20261204.html, prints the URL and the
# UTC time the page was saved (use that as --read-utc), then exits.
# Usage: bash poll_late_nov.sh
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
LIST="https://www.stats.gov.cn/english/PressRelease/"
OUT="$HERE/sources/nbs_en_xun_2026-11-late_retrieved20261204.html"
TMP="$HERE/sources/lists_en/poll_en_index.html"
while true; do
  now=$(date -u "+%Y-%m-%d %H:%M")
  if [[ "$now" > "2026-12-04 12:00" ]]; then echo "$now UTC: stop, not found by 12:00 UTC"; exit 1; fi
  curl -s -4 --compressed --max-time 120 -A "Mozilla/5.0" -o "$TMP" "$LIST" || true
  rel=$(grep -o -E 'href="\.?/?[0-9]{6}/t[0-9]{8}_[0-9]+\.html"[^>]*>[^<]*November 21-30, 2026' "$TMP" 2>/dev/null \
        | head -n 1 | grep -o -E '[0-9]{6}/t[0-9]{8}_[0-9]+\.html')
  if [ -n "$rel" ]; then
    url="$LIST$rel"
    for try in 1 2 3; do
      curl -s -4 --compressed --max-time 180 -A "Mozilla/5.0" -o "$OUT" "$url"
      grep -q "</html>" "$OUT" && break
    done
    saved=$(date -u "+%Y-%m-%d %H:%M")
    echo "FOUND $url saved $saved UTC -> $OUT"
    exit 0
  fi
  echo "$now UTC: not yet"
  sleep 300
done
