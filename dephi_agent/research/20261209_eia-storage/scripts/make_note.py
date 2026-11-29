"""Build the draft note + CSV for the EIA storage market from model_output.csv.

  python -I scripts/refresh_inputs.py && python -I scripts/model.py && python -I scripts/make_note.py

Gate: writes submissions/20261128_eia-storage/note.txt ONLY when the window estimate uses at least one input
published after market open (2026-11-27 16:28 UTC): a CPC forecast issued 0000 UTC 2026-11-28 or later, or an
observed CPC day >= 2026-11-27. Otherwise prints NOT READY and exits 3. The note still goes to evidence-reviewer.
"""
import sys, os, csv, json, shutil, re, datetime as dt
sys.stdout.reconfigure(encoding='utf-8')
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(here)
proj = os.path.dirname(os.path.dirname(root))   # dephi_agent
sub = os.path.join(proj, 'submissions', '20261128_eia-storage')
rows = list(csv.DictReader(open(os.path.join(root, 'model_output.csv'), encoding='utf-8')))
def get(section, item):
    for r in rows:
        if r['section'] == section and r['item'] == item: return r
    raise KeyError(item)
inp = [r for r in rows if r['section'] == 'input' and r['item'].startswith('CONUS')]
issues = sorted({m.group(1) for r in inp for m in [re.search(r'issued 0000UTC (\d{4}-\d{2}-\d{2})', r['source'])] if m})
obs = [r for r in inp if '(observed)' in r['item']]
newest = issues[-1] if issues else None
post_open = (newest is not None and newest >= '2026-11-28') or any(r['period'] >= '2026-11-27' for r in obs)
PREVIEW = '--preview' in sys.argv   # print text only, never writes to submissions/
if not post_open and not PREVIEW:
    print(f'NOT READY: newest forecast issue {newest}, observed days {[r["period"] for r in obs]} -> no post-open input yet'); sys.exit(3)
if any('(missing)' in r['item'] for r in inp):
    print('NOT READY: a window day has no forecast or observation'); sys.exit(3)

log = [json.loads(l) for l in open(os.path.join(root, 'sources', 'read_log.jsonl'), encoding='utf-8')]
fl = [l for l in log if 'daily_forecasts_7day/latest/Population' in l['url']]
lm = fl[-1]['last_modified'] if fl else 'unknown'; rd = fl[-1]['read_utc'] if fl else 'unknown'
ol = [l for l in log if 'daily_data/2026/Population' in l['url']]
olm = ol[-1]['last_modified'] if ol else 'unknown'
y, m, d = newest.split('-')
furl = f'https://ftp.cpc.ncep.noaa.gov/htdocs/degree_days/weighted/daily_forecasts_7day/{y}/{m}/{d}/Population.Heating.txt'
raw = float(get('input', 'window HDD sum (raw)')['value']); bc = float(get('input', 'window HDD sum (bias-corrected)')['value'])
c0 = float(get('model', 'const')['value']); c1 = float(get('model', 'HDD coefficient')['value']); c2 = float(get('model', 'year trend')['value'])
rmse = float(get('model', 'rmse leave-one-year-out')['value']); fsd = get('model', 'forecast HDD error sd')['value']
need = float(get('result', 'HDD needed for -50 Bcf')['value']); pred = float(get('result', 'predicted net change')['value'])
sd = float(get('result', 'predictive sd')['value']); p = float(get('result', 'P(withdrawal >= 50 Bcf)')['value'])
pe = float(get('result', 'P empirical (LOYO residuals)')['value'])
na = int(float(get('result', 'analog weeks HDD within +-10')['value'])); nh = int(float(get('result', 'analog weeks with withdrawal >= 50')['value']))
day_txt = ', '.join(f"{r['period'][5:]} {float(r['value']):.0f}{'(obs)' if '(observed)' in r['item'] else ''}" for r in inp)
fc_days = [r for r in inp if f'issued 0000UTC {newest}' in r['source']]
fc_sum = sum(float(r['value']) for r in fc_days)

note = f"""1) Fact: The NOAA Climate Prediction Center 7-day population-weighted heating degree day (HDD) forecast for the contiguous U.S., issued 0000 UTC {newest} (file Last-Modified {lm}), gives {fc_sum:.0f} HDD for {fc_days[0]['period']} to {fc_days[-1]['period']}. With the other days of the EIA report week ending Dec 4 (gas days Fri Nov 27 to Thu Dec 3), the week totals {raw:.0f} HDD ({day_txt}). A regression of EIA weekly Lower 48 net changes on the same CPC HDD series (2010-2025, part 4) puts a 50 Bcf withdrawal at about {need:.0f} HDD and this week at a {-pred:.0f} Bcf withdrawal.

2) Source: CPC forecast file {furl} (read {rd}); CPC observed daily HDD https://ftp.cpc.ncep.noaa.gov/htdocs/degree_days/weighted/daily_data/2026/Population.Heating.txt (Last-Modified {olm}); EIA weekly Lower 48 working gas, series NW2_EPG0_SWO_R48_BCF, https://www.eia.gov/dnav/ng/hist/nw2_epg0_swo_r48_bcfw.htm. EIA's methodology page states Form EIA-912 stocks are as of 9:00 a.m. CST Friday, so the Dec 4 week covers Nov 27 to Dec 3.

3) Relevance: Yes requires the 2026-12-10 report to show a Lower 48 net withdrawal of 50 Bcf or more for the week ending Dec 4. The HDD total is below the level that has produced 50 Bcf, which points to No.

4) Working (computed): OLS on 96 EIA weeks ending Nov 13 to Dec 24, 2010-2025: net change = {c0:.2f} {c1:+.3f} x HDD {c2:+.2f} x (year - 2018). Leave-one-year-out RMSE {rmse:.1f} Bcf on the 34 weeks ending Nov 27 to Dec 11. CPC archived 7-day forecasts for the same weeks (2014-2025) came in {bc - raw:.1f} HDD below the observed totals on average (sd {float(fsd):.1f} HDD); adding that back gives {bc:.1f} HDD. Estimate {pred:.1f} Bcf, sd {sd:.1f}; P(withdrawal >= 50) = {p:.2f} (normal), {pe:.2f} (share of leave-one-year-out errors). Of {na} weeks within 10 HDD of {bc:.0f}, {nh} had a withdrawal of 50 Bcf or more. Daily inputs, coefficients, analog weeks and backtest rows are in the attached CSV.
"""
if PREVIEW:
    print('PREVIEW ONLY (gate ' + ('open' if post_open else 'closed: pre-open inputs') + ')' + chr(10) + note + f'chars: {len(note)}'); sys.exit(0)
os.makedirs(sub, exist_ok=True)
open(os.path.join(sub, 'note.txt'), 'w', encoding='utf-8').write(note)
shutil.copy(os.path.join(root, 'model_output.csv'), os.path.join(sub, 'eia_storage_hdd_model.csv'))
print(note); print(f'chars: {len(note)}  -> {sub}')
