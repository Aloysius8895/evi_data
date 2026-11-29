"""AEMET race-window forecast for the Valencia Marathon (Sun 2026-12-06, start 08:15 CET).

Reads AEMET's municipal forecast XML for Valencia (id 46250):
  daily  : https://www.aemet.es/xml/municipios/localidad_46250.xml      (7 days; 6-h periods on days 1-2,
                                                                         12-h on days 3-4, daily on days 5-7)
  hourly : https://www.aemet.es/xml/municipios_h/localidad_h_46250.xml  (hourly, ~3 days)
All hours in AEMET XML are local time (CET = UTC+1). Wind speeds are km/h.

Race window = local hours 08, 09, 10 (elite men finish ~10:17-10:25 local).

Usage:
  python fill_weather.py                     # fetch both XMLs, save snapshots, print summary + rule
  python fill_weather.py --daily F --hourly G # read local files instead of fetching
  python fill_weather.py --date 2026-11-27    # parse another date (for testing)

Pre-registered rule (see notes.md "Pre-registered rule"). Inputs are the forecast values for the race window.
Thresholds come from sources/valencia_history_2011_2025.csv (LEVC METAR 07-10Z means, 2019-2025):
  sub-2:03 winners came with mean wind 5.4-16.9 km/h and mean temp 7.7-15.1 C;
  the two modern-era races with mean wind >= 20 km/h (2020: 20.6, 2021: 29.6) were won in 2:03:00 and 2:05:11.
  POINTS_NO : mean wind >= 20 km/h, or any gust (racha) >= 40 km/h, or temp at 10h >= 18 C,
              or rain forecast (precip > 0 mm in window, or prob_precip >= 50 % for the 06-12/07-13 period)
  BENIGN    : mean wind <= 15 km/h, temp 10h <= 15 C, no rain   -> conditions inside the range of the
              2022-2025 sub-2:03 races (not a submission trigger by itself: it is the default prior)
  NEUTRAL   : anything else
  NO_DATA   : date not yet in the XML
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import os
import sys
import urllib.request
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
SNAP = os.path.join(HERE, "sources", "aemet_snapshots")
LOG = os.path.join(HERE, "sources", "aemet_forecast_log.csv")
URL_D = "https://www.aemet.es/xml/municipios/localidad_46250.xml"
URL_H = "https://www.aemet.es/xml/municipios_h/localidad_h_46250.xml"
RACE_DATE = "2026-12-06"
HOURS = ["08", "09", "10"]


def fetch(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (research script)"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def parse_daily(raw: bytes, date: str) -> dict | None:
    root = ET.fromstring(raw)
    out = {"elaborado": root.findtext("elaborado")}
    for dia in root.iter("dia"):
        if dia.get("fecha") != date:
            continue
        d = {"elaborado": out["elaborado"], "periods": {}}
        for el in dia:
            per = el.get("periodo", "00-24")
            if el.tag in ("prob_precipitacion", "cota_nieve_prov", "racha_max"):
                d["periods"].setdefault(per, {})[el.tag] = num(el.text)
            elif el.tag == "estado_cielo":
                d["periods"].setdefault(per, {})["cielo"] = el.get("descripcion") or None
            elif el.tag == "viento":
                d["periods"].setdefault(per, {})["viento_dir"] = el.findtext("direccion") or None
                d["periods"][per]["viento_kmh"] = num(el.findtext("velocidad"))
            elif el.tag in ("temperatura", "sens_termica", "humedad_relativa"):
                d[el.tag] = {
                    "max": num(el.findtext("maxima")),
                    "min": num(el.findtext("minima")),
                    **{f"h{x.get('hora')}": num(x.text) for x in el.findall("dato")},
                }
        # drop empty periods
        d["periods"] = {k: v for k, v in d["periods"].items() if any(val not in (None, "") for val in v.values())}
        return d
    return None


def parse_hourly(raw: bytes, date: str) -> dict | None:
    root = ET.fromstring(raw)
    for dia in root.iter("dia"):
        if dia.get("fecha") != date:
            continue
        hrs = {h: {} for h in HOURS}
        probs = {}
        for el in dia:
            per = el.get("periodo")
            if el.tag in ("prob_precipitacion", "prob_tormenta"):
                probs[f"{el.tag}_{per}"] = num(el.text)
            if per not in hrs:
                continue
            if el.tag == "viento":
                hrs[per]["viento_dir"] = el.findtext("direccion")
                hrs[per]["viento_kmh"] = num(el.findtext("velocidad"))
            elif el.tag == "estado_cielo":
                hrs[per]["cielo"] = el.get("descripcion")
            elif el.tag in ("temperatura", "sens_termica", "humedad_relativa", "precipitacion", "racha_max"):
                hrs[per][el.tag] = num(el.text)
        if not any(hrs[h] for h in HOURS):
            return None
        return {"elaborado": root.findtext("elaborado"), "hours": hrs, "probs": probs}
    return None


def mean(vals):
    v = [x for x in vals if x is not None]
    return round(sum(v) / len(v), 1) if v else None


def summarize(daily: dict | None, hourly: dict | None) -> dict:
    s = {"source": None}
    if hourly:
        h = hourly["hours"]
        s.update(
            source="hourly",
            elaborado=hourly["elaborado"],
            wind_mean_kmh=mean([h[x].get("viento_kmh") for x in HOURS]),
            gust_max_kmh=max([h[x].get("racha_max") or 0 for x in HOURS]) or None,
            temp_08=h["08"].get("temperatura"),
            temp_10=h["10"].get("temperatura"),
            rh_mean=mean([h[x].get("humedad_relativa") for x in HOURS]),
            precip_mm=sum((h[x].get("precipitacion") or 0) for x in HOURS),
            prob_precip=hourly["probs"].get("prob_precipitacion_0713"),
            wind_dirs="/".join(str(h[x].get("viento_dir")) for x in HOURS),
            sky="/".join(str(h[x].get("cielo")) for x in HOURS),
        )
    elif daily:
        p = daily["periods"]
        win = p.get("06-12") or p.get("00-12") or p.get("00-24") or {}
        t = daily.get("temperatura", {})
        s.update(
            source="daily:" + ("06-12" if "06-12" in p else "00-12" if "00-12" in p else "00-24"),
            elaborado=daily["elaborado"],
            wind_mean_kmh=win.get("viento_kmh"),
            gust_max_kmh=win.get("racha_max"),
            temp_08=None,
            temp_10=t.get("h12"),  # 12h value is the nearest published hour on days 1-2; None on days 3-7
            temp_min=t.get("min"),
            temp_max=t.get("max"),
            rh_max=daily.get("humedad_relativa", {}).get("max"),
            precip_mm=None,
            prob_precip=win.get("prob_precipitacion"),
            wind_dirs=win.get("viento_dir"),
            sky=win.get("cielo"),
        )
    return s


def rule(s: dict) -> tuple[str, list[str]]:
    if not s.get("source"):
        return "NO_DATA", ["race date not in XML yet"]
    why = []
    w, g, t10 = s.get("wind_mean_kmh"), s.get("gust_max_kmh"), s.get("temp_10")
    # On daily-only days, temp_10 is unknown; use the day max as an upper bound only for the NO test.
    t_hi = t10 if t10 is not None else None
    rain = (s.get("precip_mm") or 0) > 0 or (s.get("prob_precip") or 0) >= 50
    if w is not None and w >= 20:
        why.append(f"mean wind {w} km/h >= 20")
    if g is not None and g >= 40:
        why.append(f"gust {g} km/h >= 40")
    if t_hi is not None and t_hi >= 18:
        why.append(f"temp {t_hi} C >= 18")
    if rain:
        why.append(f"rain: precip {s.get('precip_mm')} mm, prob {s.get('prob_precip')} %")
    if why:
        return "POINTS_NO", why
    if w is not None and w <= 15 and (t10 is None or t10 <= 15):
        return "BENIGN", [f"wind {w} km/h <= 15, temp10 {t10}, no rain"]
    return "NEUTRAL", [f"wind {w}, gust {g}, temp10 {t10}"]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--daily")
    ap.add_argument("--hourly")
    ap.add_argument("--date", default=RACE_DATE)
    ap.add_argument("--no-save", action="store_true")
    a = ap.parse_args()

    now = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%MZ")
    if a.daily or a.hourly:
        raw_d = open(a.daily, "rb").read() if a.daily else None
        raw_h = open(a.hourly, "rb").read() if a.hourly else None
    else:
        raw_d, raw_h = fetch(URL_D), fetch(URL_H)
        if not a.no_save:
            os.makedirs(SNAP, exist_ok=True)
            open(os.path.join(SNAP, f"daily_{now}.xml"), "wb").write(raw_d)
            open(os.path.join(SNAP, f"hourly_{now}.xml"), "wb").write(raw_h)

    daily = parse_daily(raw_d, a.date) if raw_d else None
    hourly = parse_hourly(raw_h, a.date) if raw_h else None
    s = summarize(daily, hourly)
    verdict, why = rule(s)
    # Only "high" (hourly XML, available ~2-3 days ahead) or "medium" (daily 06-12 period, days 1-2) may be used
    # as a submission trigger; "low" (12-h or whole-day values on days 3-7) is monitoring only.
    src = s.get("source") or ""
    s["confidence"] = "high" if src == "hourly" else "medium" if src.endswith("06-12") else "low" if src else None
    out = {"read_utc": now, "date": a.date, "summary": s, "verdict": verdict, "why": why,
           "daily_raw": daily, "hourly_raw": hourly}
    print(json.dumps(out, ensure_ascii=False, indent=1))

    if not a.no_save and not (a.daily or a.hourly):
        new = not os.path.exists(LOG)
        with open(LOG, "a", newline="", encoding="utf-8") as fh:
            cols = ["read_utc", "date", "verdict", "confidence", "source", "elaborado", "wind_mean_kmh", "gust_max_kmh",
                    "temp_08", "temp_10", "precip_mm", "prob_precip", "wind_dirs", "sky", "why"]
            wr = csv.DictWriter(fh, cols, extrasaction="ignore")
            if new:
                wr.writeheader()
            wr.writerow({"read_utc": now, "date": a.date, "verdict": verdict, "why": "; ".join(why), **s})
    return 0


if __name__ == "__main__":
    sys.exit(main())
