#!/usr/bin/env bash
# Session B: poll competition markets.json every 5 min; exit with the NEW lines as soon as any new market appears
# (user 2026-11-28: new markets are the most important signal; the 3-hourly cron missed wave 2 by ~3 h).
cd "$(dirname "$0")/.." || exit 1
while true; do
  out=$(python -I scripts/check_new_markets_b.py 2>&1)
  echo "$out" | tail -1 >> tracking/watch_new_markets_b.log
  if echo "$out" | grep -q "^NEW\|Traceback\|Error"; then
    echo "$out" | tee -a tracking/watch_new_markets_b.log
    exit 0
  fi
  sleep 300
done
