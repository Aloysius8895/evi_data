"""Stream an NBM text bulletin from NOMADS and keep only the KNYC block.

Usage: python -I fetch_nbm_text.py <YYYYMMDD> <HH> [nbe|nbs|nbx|nbh]
Example: python -I fetch_nbm_text.py 20261127 19 nbe
URL: https://nomads.ncep.noaa.gov/pub/data/nccf/com/blend/prod/blend.<YYYYMMDD>/<HH>/text/blend_<prod>tx.t<HH>z
Saves sources/nbm_<prod>_<YYYYMMDD>T<HH>z_KNYC_read<UTC>.txt with the URL and Last-Modified header on top.
Stops reading once the KNYC block has ended.
"""
import pathlib
import sys
import urllib.request
from datetime import datetime, timezone

sys.stdout.reconfigure(encoding="utf-8")
SRC = pathlib.Path(__file__).resolve().parent / "sources"
day, hh = sys.argv[1], sys.argv[2]
prod = sys.argv[3] if len(sys.argv) > 3 else "nbe"
url = f"https://nomads.ncep.noaa.gov/pub/data/nccf/com/blend/prod/blend.{day}/{hh}/text/blend_{prod}tx.t{hh}z"
req = urllib.request.Request(url, headers={"User-Agent": "research-client (weather study)"})
block, inside = [], False
with urllib.request.urlopen(req, timeout=300) as r:
    lm = r.headers.get("Last-Modified")
    for raw in r:
        line = raw.decode("ascii", "replace").rstrip("\n")
        if line.strip().startswith("KNYC "):
            inside = True
        elif inside and "GUIDANCE" in line and "KNYC" not in line:
            break  # next station header
        if inside:
            block.append(line)
read = datetime.now(timezone.utc).strftime("%Y%m%dT%H%MZ")
fn = SRC / f"nbm_{prod}_{day}T{hh}z_KNYC_read{read}.txt"
fn.write_text(f"# {url}\n# Last-Modified: {lm}\n# read {read}\n" + "\n".join(block) + "\n", encoding="utf-8")
print(fn.name)
print("\n".join(block))
