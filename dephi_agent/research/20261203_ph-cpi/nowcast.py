"""November 2026 PH CPI component nowcast + backtest of the fuel/LPG/electricity rules on Sep->Oct 2026.
Inputs: PSA OpenSTAT leaf indices (sources/openstat_*), DOE NCR weekly pump-price monitoring (parsed by parse_doe.py),
DOE Oil Monitor cumulative adjustments (doe_oil_monitor.csv), DOE LPG adjustment notices, Meralco rate (news, Nov 13).
Writes nowcast_components.csv. Usage: python -I nowcast.py
"""
import sys, os, csv, random, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding='utf-8')
from load_cpi import cpi, MONTHS
import decomp as D
HERE = os.path.dirname(os.path.abspath(__file__))
idx, names = cpi()
A = '0 - ALL ITEMS'

# ---------- 1. threshold ----------
nov25, oct26 = idx[(A, 2025, 'Nov')], idx[(A, 2026, 'Oct')]
need_pub = None
for k in range(1380, 1400):
    I = k / 10
    if round((I / nov25 - 1) * 100 + 1e-9, 1) >= 7.8:
        need_pub = I; break
mm_pub = (need_pub / oct26 - 1) * 100
# unrounded: y/y is computed from 1-decimal indices (94/94 months reproduce), so need published Nov index >= 138.9,
# i.e. unrounded >= 138.85. Oct unrounded lies in [138.55, 138.65).
mm_lo, mm_hi = (138.85 / 138.65 - 1) * 100, (138.85 / 138.55 - 1) * 100
print(f'Nov 2025 index {nov25}, Oct 2026 index {oct26}; need Nov 2026 published index >= {need_pub} '
      f'(y/y {(need_pub/nov25-1)*100:.3f}%); m/m on published {mm_pub:+.3f}%; unrounded m/m needed {mm_lo:+.3f}..{mm_hi:+.3f}%')

# ---------- 2. fuel: DOE NCR weekly monitoring, weeks starting on Tuesdays (adjustments take effect Tuesdays) ----------
# mean of station quotes, RON91 and Diesel (from parse_doe.py output, files in sources/doe/ncr_*.pdf)
ncr_ron91 = {'2026-09-01': 74.72, '2026-09-08': 78.29, '2026-09-15': 83.17, '2026-09-22': 87.90, '2026-09-29': 86.85,
             '2026-10-06': 88.17, '2026-10-13': 88.98, '2026-10-20': 84.52, '2026-10-27': 84.20,
             '2026-11-03': 87.46, '2026-11-10': 72.27, '2026-11-17': 70.15}
ncr_dsl = {'2026-09-01': 85.90, '2026-09-08': 90.08, '2026-09-15': 93.99, '2026-09-22': 101.99, '2026-09-29': 94.84,
           '2026-10-06': 93.59, '2026-10-13': 90.82, '2026-10-20': 93.46, '2026-10-27': 94.56,
           '2026-11-03': 93.72, '2026-11-10': 89.99, '2026-11-17': 86.03}
# week of Nov 24: DOE Oil Monitor 24 Nov: -3.00 gasoline, -2.60 diesel; NCR pass-through of weekly notices ~0.85 (Sep-Nov pairs)
ncr_ron91['2026-11-24'] = round(70.15 - 0.85 * 3.00, 2)
ncr_dsl['2026-11-24'] = round(86.03 - 0.85 * 2.60, 2)
def mavg(d, ym):
    v = [x for k, x in d.items() if k.startswith(ym)]
    return sum(v) / len(v)
def pct(a, b): return (a / b - 1) * 100
g_ncr = {m: mavg(ncr_ron91, m) for m in ('2026-09', '2026-10', '2026-11')}
d_ncr = {m: mavg(ncr_dsl, m) for m in ('2026-09', '2026-10', '2026-11')}

# AONCR: PSA collects outside NCR on days 1-5 and 15-17 (PSA technical notes). Price path from DOE cumulative adjustments
# (Oil Monitor 'total net increase', step changes effective on the as-of Tuesday).
ytd_g = {'2026-08-25': 54.92, '2026-09-01': 54.62, '2026-09-08': 59.32, '2026-09-15': 65.02, '2026-09-22': 69.90, '2026-09-29': 69.66,
         '2026-10-06': 71.59, '2026-10-13': 73.15, '2026-10-20': 68.85, '2026-10-27': 68.55, '2026-11-03': 72.05,
         '2026-11-10': 55.25, '2026-11-17': 53.75, '2026-11-24': 50.75}
ytd_d = {'2026-08-25': 59.06, '2026-09-01': 55.26, '2026-09-08': 60.46, '2026-09-15': 64.86, '2026-09-22': 73.68, '2026-09-29': 66.13,
         '2026-10-06': 64.83, '2026-10-13': 61.83, '2026-10-20': 64.43, '2026-10-27': 65.63, '2026-11-03': 64.63,
         '2026-11-10': 60.53, '2026-11-17': 56.73, '2026-11-24': 54.13}
import datetime as dt
def level_on(ytd, day):
    ks = sorted(k for k in ytd if k <= day)
    return ytd[ks[-1]]
def phase_avg(ytd, y, m):
    days = [dt.date(y, m, d).isoformat() for d in list(range(1, 6)) + [15, 16, 17]]
    v1 = sum(level_on(ytd, x) for x in days[:5]) / 5
    v2 = sum(level_on(ytd, x) for x in days[5:]) / 3
    return (v1 + v2) / 2
g_ph = {m: phase_avg(ytd_g, 2026, m) for m in (9, 10, 11)}
d_ph = {m: phase_avg(ytd_d, 2026, m) for m in (9, 10, 11)}

leaf = lambda n, y, m: idx[(n, y, m)]
GAS, DSL, LPG, ELE = '07.2.2.2 - Gasoline (ND)', '07.2.2.1 - Diesel (ND)', '04.5.2.2 - Liquefied hydrocarbons (ND)', '04.5.1.0 - Electricity (ND)'
import json, glob
from load_cpi import load_meta
meta = load_meta('0012M4ACP22')
dd = json.load(open(sorted(glob.glob(os.path.join(HERE, 'sources', 'openstat_0012M4ACP22_cpi_ncr_aoncr_sel_read*.json')))[-1], encoding='utf-8-sig'))
reg = {}
for row in dd['data']:
    g, c, y, p = row['key']
    try: v = float(row['values'][0])
    except Exception: v = None
    reg[(g, meta['Commodity Description'][c].strip(), int(meta['Year'][y]), meta['Period'][p])] = v
def rmm(g, it, y, m, py, pm): return pct(reg[(g, it, y, m)], reg[(g, it, py, pm)])

print('\nBacktest Sep->Oct 2026 (Aug->Sep where inputs exist):')
bt = []
# NCR gasoline/diesel: Tuesday-week averages vs PSA NCR index
bt.append(('NCR gasoline Sep->Oct', pct(g_ncr['2026-10'], g_ncr['2026-09']), rmm('1', GAS, 2026, 'Oct', 2026, 'Sep')))
bt.append(('NCR diesel Sep->Oct', pct(d_ncr['2026-10'], d_ncr['2026-09']), rmm('1', DSL, 2026, 'Oct', 2026, 'Sep')))
# AONCR: phase change in pesos / price level; PSA AONCR response ratio
lvl_g = {9: 82.19, 10: 86.47}; lvl_d = {9: 93.36, 10: 93.11}
ratio = []
for (nm, ph, lv, it) in (('gasoline', g_ph, lvl_g, GAS), ('diesel', d_ph, lvl_d, DSL)):
    raw = (ph[10] - ph[9]) / lv[9] * 100
    act = rmm('2', it, 2026, 'Oct', 2026, 'Sep')
    ratio.append(act / raw)
    bt.append((f'AONCR {nm} Sep->Oct phase-days raw', raw, act))
# Aug->Sep AONCR (phase days need Aug 1-17 levels: 28 Jul 56.72 / 4 Aug 56.02 / 11 Aug 51.32 for gasoline; 57.75/57.15/52.85 diesel)
ytd_g.update({'2026-07-28': 56.72, '2026-08-04': 56.02, '2026-08-11': 51.32, '2026-08-18': 53.82})
ytd_d.update({'2026-07-28': 57.75, '2026-08-04': 57.15, '2026-08-11': 52.85, '2026-08-18': 56.75})
for (nm, ytd, lv, it) in (('gasoline', ytd_g, 75.0, GAS), ('diesel', ytd_d, 88.0, DSL)):
    raw = (phase_avg(ytd, 2026, 9) - phase_avg(ytd, 2026, 8)) / lv * 100
    act = rmm('2', it, 2026, 'Sep', 2026, 'Aug')
    ratio.append(act / raw)
    bt.append((f'AONCR {nm} Aug->Sep phase-days raw (level approx)', raw, act))
k_aon = sum(ratio) / len(ratio)
# LPG NCR: Petron Gasul 11kg, DOE NCR LPG monitoring Sep 1-7 = 1291, Oct 1-8 = 1430
bt.append(('NCR LPG Sep->Oct (Gasul 11kg 1291->1430)', pct(1430, 1291), rmm('1', LPG, 2026, 'Oct', 2026, 'Sep')))
# Electricity NCR: Meralco Oct +P0.32/kWh to P15.0615
bt.append(('NCR electricity Sep->Oct (Meralco +0.32 to 15.0615)', pct(15.0615, 15.0615 - 0.32), rmm('1', ELE, 2026, 'Oct', 2026, 'Sep')))
for b in bt: print(f'  {b[0]:55s} model {b[1]:+6.2f}%  PSA {b[2]:+6.2f}%')
print(f'  AONCR response ratio (PSA / phase-day change), 4 pairs: {[round(r,2) for r in ratio]} mean {k_aon:.2f}')

# ---------- 3. November estimates ----------
s = {'gas': 0.129, 'dsl': 0.241, 'lpg': 0.219, 'ele': 0.245}  # implied NCR shares (regional.py)
gas_ncr = pct(g_ncr['2026-11'], g_ncr['2026-10'])
dsl_ncr = pct(d_ncr['2026-11'], d_ncr['2026-10'])
gas_aon_raw = (g_ph[11] - g_ph[10]) / 86.47 * 100
dsl_aon_raw = (d_ph[11] - d_ph[10]) / 93.11 * 100
est = {}
for case, k in (('low_passthrough', k_aon), ('full_passthrough', 1.0)):
    gas = s['gas'] * gas_ncr + (1 - s['gas']) * gas_aon_raw * k
    dsl = s['dsl'] * dsl_ncr + (1 - s['dsl']) * dsl_aon_raw * k
    est[case] = (gas, dsl)
# LPG: Petron Gasul 11kg path: Oct 1-26 1430, Oct 27 -50 -> 1380, Nov 3 +41 -> 1427 (DOE NCR Nov 3-10 monitoring), Nov 12 -44 -> 1383
oct_l = (26 * 1430 + 5 * 1380) / 31
nov_l = (2 * 1380 + 9 * 1427 + 19 * 1383) / 30
lpg_ncr = pct(nov_l, oct_l)
lpg_aon = pct(((2 * 1380 + 3 * 1427) / 5 + 1383) / 2, 1430)
lpg = s['lpg'] * lpg_ncr + (1 - s['lpg']) * lpg_aon
# electricity: Meralco Nov +0.4895 to 15.5510 (Tribune 2026-11-13); AONCR assumed +1.0..+2.0 (2026 monthly mean ~+1.5)
ele_ncr = pct(15.5510, 15.0615)
ele = {'lo': s['ele'] * ele_ncr + (1 - s['ele']) * 1.0, 'hi': s['ele'] * ele_ncr + (1 - s['ele']) * 2.0}

# effective weights (share of Oct 2026 basket value)
ew = D.effw(2026, 'Oct')
print('\nNovember 2026 component estimates (m/m % -> contribution pp):')
rows = []
def add(item, mm, w, note):
    c = mm * w / 100
    rows.append({'item': item, 'mm_pct': round(mm, 3), 'eff_weight_pct': round(w, 3), 'contrib_pp': round(c, 3), 'note': note})
    print(f'  {item:40s} {mm:+7.2f}% x {w:5.3f} = {c:+.3f} pp  {note}')
for case in est:
    add(f'gasoline ({case})', est[case][0], ew['gasoline'], f'NCR {gas_ncr:+.2f}%, AONCR raw {gas_aon_raw:+.2f}% x {k_aon if case=="low_passthrough" else 1.0:.2f}')
    add(f'diesel ({case})', est[case][1], ew['diesel'], f'NCR {dsl_ncr:+.2f}%, AONCR raw {dsl_aon_raw:+.2f}%')
add('LPG', lpg, ew['LPG'], f'NCR {lpg_ncr:+.2f}%, AONCR {lpg_aon:+.2f}% (Gasul 11kg path)')
add('electricity (AONCR +1.0%)', ele['lo'], ew['electricity'], f'NCR Meralco {ele_ncr:+.2f}%')
add('electricity (AONCR +2.0%)', ele['hi'], ew['electricity'], f'NCR Meralco {ele_ncr:+.2f}%')
energy_lo = sum(est['full_passthrough']) * 0  # placeholder
c = lambda x, w: x * w / 100
energy = {
    'mild': c(est['low_passthrough'][0], ew['gasoline']) + c(est['low_passthrough'][1], ew['diesel']) + c(lpg, ew['LPG']) + c(ele['hi'], ew['electricity']),
    'strong': c(est['full_passthrough'][0], ew['gasoline']) + c(est['full_passthrough'][1], ew['diesel']) + c(lpg, ew['LPG']) + c(ele['lo'], ew['electricity']),
}
print(f'  energy total (fuel+LPG+electricity): mild {energy["mild"]:+.3f} pp, strong {energy["strong"]:+.3f} pp; fares assumed 0')

# ---------- 4. non-energy history ----------
hist = []
for y in range(2018, 2026):
    cc = D.contrib(y, 'Nov')
    food = sum(cc[g] for g in ('rice+corn', 'meat', 'fish', 'veg', 'fruit', 'other food+bev'))
    core = cc['rent'] + cc['restaurants'] + cc['rest']
    hist.append((y, food, core))
c26 = []
for m in MONTHS[:10]:
    cc = D.contrib(2026, m)
    food = sum(cc[g] for g in ('rice+corn', 'meat', 'fish', 'veg', 'fruit', 'other food+bev'))
    core = cc['rent'] + cc['restaurants'] + cc['rest']
    c26.append((m, food, core))
print('\nNovember food / non-food-core contributions (pp):', [(y, round(f, 2), round(k, 2)) for y, f, k in hist])
print('2026 food / non-food-core contributions (pp):', [(m, round(f, 2), round(k, 2)) for m, f, k in c26])
core26 = sum(k for _, _, k in c26) / len(c26)
print(f'2026 mean non-food core {core26:+.3f} pp')

# ---------- 5. Monte Carlo ----------
random.seed(1)
N = 200000
def run(food_mu, food_sd, core_mu=None):
    core_mu = core26 if core_mu is None else core_mu
    hit = 0
    for _ in range(N):
        e = random.uniform(energy['strong'], energy['mild'])
        core = random.gauss(core_mu, 0.05)
        food = random.gauss(food_mu, food_sd)
        mm = e + core + food
        octu = random.uniform(138.55, 138.65)
        nov = octu * (1 + mm / 100)
        if round(nov + 1e-9, 1) >= need_pub: hit += 1
    return hit / N
for mu, sd, lab in ((0.0, 0.25, 'food flat (BSP: favourable supply)'), (0.15, 0.30, 'food = median Nov 2018-25'),
                    (-0.15, 0.25, 'food falls like Oct')):
    print(f'  P(Yes) {lab:40s}: {run(mu, sd):.2f}')
core_jo = sum(k for m, _, k in c26 if m in ('Jul', 'Aug', 'Sep', 'Oct')) / 4
print(f'  Jul-Oct 2026 mean non-food core {core_jo:+.3f} pp')
for mu, sd, cm, lab in ((0.0, 0.15, core26, 'PSA situationer-informed food 0+/-0.15, core Jan-Oct'),
                        (0.0, 0.15, core_jo, 'PSA situationer-informed food 0+/-0.15, core Jul-Oct')):
    print(f'  P(Yes) {lab:55s}: {run(mu, sd, cm):.2f}')
with open(os.path.join(HERE, 'nowcast_components.csv'), 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
