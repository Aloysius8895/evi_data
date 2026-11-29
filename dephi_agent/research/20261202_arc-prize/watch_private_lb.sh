#!/usr/bin/env bash
# One check of whether Kaggle has published the ARC-AGI-3 private leaderboard.
# Run at most once an hour (normal page view, no stealth mode). Does not submit anything.
# Output: WATCH_EVENT kaggle_private_lb <text> | WATCH_NOCHANGE kaggle_private_lb | WATCH_ERROR kaggle_private_lb <reason>
# Usage: bash watch_private_lb.sh   (run from any directory)
set -u
ROOT="c:/maven/Trading/Evidence Mining/dephi_agent"
OUTDIR="$ROOT/research/20261202_arc-prize/sources/watch"
mkdir -p "$OUTDIR"
TS=$(date -u +%Y%m%dT%H%MZ)
OUT="$OUTDIR/kaggle_lb_$TS.md"
URL="https://www.kaggle.com/competitions/arc-prize-2026-arc-agi-3/leaderboard"

if ! "$ROOT/.venv/Scripts/scrapling.exe" extract fetch "$URL" "$OUT" --ai-targeted --network-idle >/dev/null 2>&1; then
  echo "WATCH_ERROR kaggle_private_lb fetch failed"; exit 1
fi
if ! grep -q "Yi-Chia Chen" "$OUT"; then
  echo "WATCH_ERROR kaggle_private_lb page has no leaderboard rows ($OUT)"; exit 1
fi
if grep -q "The private leaderboard will become available after the results are verified" "$OUT"; then
  echo "WATCH_NOCHANGE kaggle_private_lb banner still present ($TS)"; rm -f "$OUT"; exit 0
fi
# Banner gone: show the header lines and the top 3 rows for a human to read.
FIRST=$(grep -n -m1 -E "^\* 1" "$OUT" | cut -d: -f1)
echo "WATCH_EVENT kaggle_private_lb banner gone at $TS; saved $OUT"
grep -E "leaderboard is calculated|final standings|Prize (Winners|Contenders)" "$OUT"
[ -n "$FIRST" ] && sed -n "${FIRST},$((FIRST+12))p" "$OUT"
