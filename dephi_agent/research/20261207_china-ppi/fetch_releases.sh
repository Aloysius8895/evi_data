#!/usr/bin/env bash
# Download NBS release pages listed in release_index.csv whose title matches a pattern.
# One request at a time, skip files already downloaded and complete (contain </html>).
# Usage: bash fetch_releases.sh <lang zh|en> <title grep pattern> <out dir> <file prefix>
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"; HERE_W="$(cygpath -w "$HERE")"
lang="$1"; pat="$2"; out="$3"; prefix="$4"
mkdir -p "$out"
python -I -c "
import csv,sys,re
sys.stdout.reconfigure(encoding='utf-8')
for r in csv.DictReader(open(r'$HERE_W\release_index.csv',encoding='utf-8')):
    if r['lang']=='$lang' and re.search(r'''$pat''', r['title']):
        print(r['url'])
" | tr -d '\r' | while read -r url; do
  f="$out/${prefix}_$(basename "$url")"
  if [ -s "$f" ] && grep -q "</html>" "$f"; then continue; fi
  for try in 1 2 3; do
    curl -s -4 --compressed --max-time 180 -A "Mozilla/5.0" -o "$f" -w "$(basename "$f") %{http_code} %{size_download} %{time_total}\n" "$url"
    if grep -q "</html>" "$f"; then break; fi
    echo "incomplete, retry $try"
  done
done
echo done
