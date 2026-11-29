"""EIA Lower-48 weekly storage change vs CPC population-weighted HDD.

Re-run after refreshing inputs:
  1. python -I scripts/refresh_inputs.py      (downloads newest EIA history, CPC observed HDD, CPC 7-day forecast)
  2. python -I scripts/model.py [--kind Population|UtilityGas] [--fcst <forecast file>]

Week definition: EIA-912 stocks are "as of 9:00 a.m. CST Friday", so the net change for the week ending
Friday F covers gas days Fri F-7 .. Thu F-1. HDD window = calendar days F-7 .. F-1 (7 days).
Fit sample: weeks ending Nov 13 - Dec 24, 2010-2025. Features: const, weekly HDD, (year-2018).
Outputs: prints a summary and writes model_output.csv (one row per input / result, with source).
"""
import sys, os, csv, glob, math, argparse, datetime as dt
sys.stdout.reconfigure(encoding='utf-8')
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(here)
sys.path.insert(0, here)
from cpc import read_cpc, load_obs

TARGET = dt.date(2026, 12, 4)
THRESH = -50.0          # Yes if net change <= -50 Bcf
OFFS = range(-7, 0)      # Fri..Thu

ap = argparse.ArgumentParser()
ap.add_argument('--kind', default='Population')
ap.add_argument('--fcst', default=None, help='CPC 7-day forecast file; default newest sources/cpc_fcst/latest_<kind>.Heating_read*.txt')
ap.add_argument('--out', default=os.path.join(root, 'model_output.csv'))
a = ap.parse_args()

stor = {dt.date.fromisoformat(r['week_ending']): float(r['net_change_bcf'])
        for r in csv.DictReader(open(os.path.join(root, 'data_weekly_l48.csv'))) if r['net_change_bcf']}
hdd = load_obs(os.path.join(root, 'sources'), a.kind)

def wsum(d, src=hdd):
    days = [d + dt.timedelta(k) for k in OFFS]
    return sum(src[x] for x in days) if all(x in src for x in days) else None

def inwin(d):
    return (d.month == 11 and d.day >= 13) or (d.month == 12 and d.day <= 24)

def feats(d, h):
    return [1.0, h, d.year - 2018]

rows = [(d, v, wsum(d)) for d, v in sorted(stor.items()) if inwin(d) and 2010 <= d.year <= 2025 and wsum(d) is not None]
X = np.array([feats(d, h) for d, v, h in rows]); Y = np.array([v for d, v, h in rows])
b, *_ = np.linalg.lstsq(X, Y, rcond=None)
res = Y - X @ b
rmse_in = float(np.sqrt((res ** 2).mean()))

# Leave-one-year-out, scored on weeks ending Nov 27 - Dec 11 (the weeks around the target), actual HDD
loo = []
for y in sorted({d.year for d, _, _ in rows}):
    tr = [i for i, (d, _, _) in enumerate(rows) if d.year != y]
    te = [i for i, (d, _, _) in enumerate(rows) if d.year == y and ((d.month == 11 and d.day >= 27) or (d.month == 12 and d.day <= 11))]
    if not te: continue
    bb, *_ = np.linalg.lstsq(X[tr], Y[tr], rcond=None)
    for i in te:
        loo.append((rows[i][0], Y[i], float(X[i] @ bb), Y[i] - float(X[i] @ bb)))
rmse_loo = float(np.sqrt(np.mean([e[3] ** 2 for e in loo])))

# Forecast HDD error by number of observed days, from archived CPC 7-day forecasts
arch = os.path.join(root, 'sources', 'cpc_fcst', 'archive')
hddP = load_obs(os.path.join(root, 'sources'), 'Population')   # archive holds Population-weighted forecasts only
def wsumP(d):
    days = [d + dt.timedelta(k) for k in OFFS]
    return sum(hddP[x] for x in days) if all(x in hddP for x in days) else None
ferr = {L: [] for L in range(0, 7)}
for d in sorted(stor):
    if not (2014 <= d.year <= 2025 and ((d.month == 11 and d.day >= 20) or (d.month == 12 and d.day <= 18))): continue
    act = wsumP(d)
    if act is None: continue
    start = d - dt.timedelta(7)
    for L in range(0, 6):
        fn = os.path.join(arch, (start + dt.timedelta(L)).strftime('%Y%m%d') + '_Population.Heating.txt')
        if not os.path.exists(fn): continue
        fc = read_cpc(fn)
        days = [start + dt.timedelta(k) for k in range(7)]
        est = 0.0; ok = True
        for k, x in enumerate(days):
            if k < L: est += hddP[x]
            elif x in fc: est += fc[x]
            else: ok = False
        if ok: ferr[L].append(est - act)
fsd = {L: (float(np.std(v, ddof=1)) if len(v) > 2 else None, float(np.mean(v)) if v else None, len(v)) for L, v in ferr.items()}

# Current estimate for TARGET
start = TARGET - dt.timedelta(7)
days = [start + dt.timedelta(k) for k in range(7)]
import re as _re
def issue_of(path):
    m = _re.search(r'Issued (\d{4})UTC (\d{8})', open(path, encoding='utf-8', errors='replace').readline())
    return dt.datetime.strptime(m.group(2) + m.group(1), '%Y%m%d%H%M') if m else None
if a.fcst:
    cands = [a.fcst]
else:
    cands = glob.glob(os.path.join(root, 'sources', 'cpc_fcst', f'latest_{a.kind}.Heating_read*.txt'))
    if a.kind == 'Population':
        cands += glob.glob(os.path.join(root, 'sources', 'cpc_fcst', 'issues2026', '*_Population.Heating.txt'))
issues = {}
for pth in cands:
    iss = issue_of(pth)
    if iss and iss not in issues: issues[iss] = pth
fpath = issues[max(issues)] if issues else None
issue = f'Issued {max(issues):%H%MUTC %Y%m%d}' if issues else None
parts = []; est = 0.0; nobs = 0
for x in days:
    if x in hdd:
        parts.append((x, hdd[x], 'observed', 'CPC daily_data 2026')); est += hdd[x]; nobs += 1
        continue
    got = None
    for iss in sorted(issues, reverse=True):          # newest issue that covers the day
        fcx = read_cpc(issues[iss])
        if x in fcx: got = (fcx[x], iss); break
    if got:
        parts.append((x, got[0], 'forecast', f'CPC 7-day forecast issued {got[1]:%H%MUTC %Y-%m-%d}')); est += got[0]
    else:
        parts.append((x, None, 'missing', ''))
missing = [p for p in parts if p[1] is None]
bias = (fsd[min(nobs, 5)][1] or 0.0) if nobs < 7 else 0.0
if a.kind != 'Population': bias = 0.0   # bias measured in Population units only
est_raw = est; est = est_raw - bias        # forecasts ran warm (est - actual < 0) in 2014-2025, so add back
pred = float(np.array(feats(TARGET, est)) @ b)
hdd_needed = (THRESH - b[0] - b[2] * (TARGET.year - 2018)) / b[1]
L = min(nobs, 5)
sd_f = fsd[L][0] if fsd[L][0] is not None else fsd[0][0]
sd_tot = math.sqrt(rmse_loo ** 2 + (b[1] * (sd_f if nobs < 7 else 0.0)) ** 2)
z = (THRESH - pred) / sd_tot
p_yes = 0.5 * (1 + math.erf(z / math.sqrt(2)))

# Variant B: add the previous week's residual (week ending F-7) from the base model, two-stage, LOYO-scored
def base_pred(d, h, bb): return float(np.array(feats(d, h)) @ bb)
def prev_res(d, bb):
    p = d - dt.timedelta(7)
    if p in stor and wsum(p) is not None: return stor[p] - base_pred(p, wsum(p), bb)
    return None
rowsB = [(d, v, h, prev_res(d, b)) for d, v, h in rows]
rowsB = [r for r in rowsB if r[3] is not None]
XB = np.array([feats(d, h) + [pr] for d, v, h, pr in rowsB]); YB = np.array([r[1] for r in rowsB])
bB, *_ = np.linalg.lstsq(XB, YB, rcond=None)
looB = []
for y in sorted({r[0].year for r in rowsB}):
    tr = [i for i, r in enumerate(rowsB) if r[0].year != y]
    te = [i for i, r in enumerate(rowsB) if r[0].year == y and ((r[0].month == 11 and r[0].day >= 27) or (r[0].month == 12 and r[0].day <= 11))]
    if not te: continue
    trd = [(rows[k][0], rows[k][1], rows[k][2]) for k in range(len(rows)) if rows[k][0].year != y]
    b0, *_ = np.linalg.lstsq(np.array([feats(d, h) for d, v, h in trd]), np.array([v for d, v, h in trd]), rcond=None)
    Xt = np.array([feats(r[0], r[2]) + [prev_res(r[0], b0)] for r in rowsB]);
    bb, *_ = np.linalg.lstsq(Xt[tr], YB[tr], rcond=None)
    for i in te: looB.append(YB[i] - float(Xt[i] @ bb))
rmse_looB = float(np.sqrt(np.mean(np.square(looB))))
pr_now = prev_res(TARGET, b)
predB = float(np.array(feats(TARGET, est) + [pr_now]) @ bB) if pr_now is not None else None
sdB = math.sqrt(rmse_looB ** 2 + (bB[1] * (sd_f if nobs < 7 else 0.0)) ** 2)
pB = 0.5 * (1 + math.erf(((THRESH - predB) / sdB) / math.sqrt(2))) if predB is not None else None
# Empirical analog count: in-window weeks with HDD within +-10 of the current estimate
an = [(d, v, h) for d, v, h in rows if abs(h - est) <= 10]
an_hits = [x for x in an if x[1] <= THRESH]

print(f'kind={a.kind}  fit n={len(Y)}  coef const={b[0]:.2f} hdd={b[1]:.3f} trend={b[2]:.2f}  rmse_in={rmse_in:.1f}  rmse_LOYO(Nov27-Dec11)={rmse_loo:.1f} (n={len(loo)})')
print('forecast HDD error (est-actual) by observed days L: ' + ', '.join(f'L{k}: sd={v[0]:.1f} bias={v[1]:+.1f} n={v[2]}' for k, v in fsd.items() if v[0] is not None))
print(f'forecast file: {fpath}\n  {issue}')
for x, v, s_, src_ in parts: print(f'  {x}  {v}  {s_}  {src_}')
if missing: print('WARNING missing days:', [str(p[0]) for p in missing])
print(f'window HDD (Nov27-Dec3) raw = {est_raw:.0f}, bias-corrected = {est:.1f}  (observed days {nobs}, bias {bias:+.1f})')
emp = float(np.mean([e[3] <= THRESH - pred for e in loo]))
print(f'empirical P from LOYO residuals: share of residuals <= {THRESH - pred:.1f} = {emp:.3f}')
print(f'HDD needed for a 50 Bcf withdrawal = {hdd_needed:.1f}')
print(f'predicted net change = {pred:.1f} Bcf; sd = {sd_tot:.1f}; P(withdrawal >= 50) = {p_yes:.3f}')
print(f'variant B fit: prev-week residual coef {bB[3]:.3f}, LOYO rmse {rmse_looB:.1f} (n={len(looB)}); active once the week ending Nov 27 is published')
if predB is not None:
    print(f'variant B (+ prev-week residual {pr_now:+.1f}, coef {bB[3]:.2f}, LOYO rmse {rmse_looB:.1f}): pred {predB:.1f}; P = {pB:.3f}')
print(f'analogs (HDD within +-10 of {est:.0f}): n={len(an)}, withdrawals >= 50: {len(an_hits)}; largest withdrawal {min(an, key=lambda r: r[1]) if an else None}')

with open(a.out, 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f)
    w.writerow(['section', 'item', 'period', 'value', 'unit', 'source'])
    for x, v, s_, src_ in parts:
        w.writerow(['input', f'CONUS {a.kind}-weighted HDD ({s_})', x.isoformat(), v, 'HDD', src_ + f' ({a.kind}.Heating.txt)'])
    w.writerow(['input', 'window HDD sum (raw)', f'{days[0]}..{days[-1]}', round(est_raw, 1), 'HDD', 'sum of rows above'])
    w.writerow(['input', 'window HDD sum (bias-corrected)', f'{days[0]}..{days[-1]}', round(est, 1), 'HDD', f'raw minus mean forecast error {bias:+.2f} (CPC archive 2014-2025)'])
    w.writerow(['model', 'const', 'fit 2010-2025 weeks ending Nov13-Dec24', round(b[0], 3), 'Bcf', 'OLS on EIA dnav NW2_EPG0_SWO_R48_BCF changes vs CPC HDD'])
    w.writerow(['model', 'HDD coefficient', '', round(b[1], 4), 'Bcf per HDD', 'same'])
    w.writerow(['model', 'year trend', '', round(b[2], 3), 'Bcf per year', 'same'])
    w.writerow(['model', 'rmse leave-one-year-out', 'weeks ending Nov27-Dec11', round(rmse_loo, 2), 'Bcf', f'n={len(loo)}'])
    w.writerow(['model', 'forecast HDD error sd', f'{nobs} observed days', round(sd_f, 2) if nobs < 7 else 0, 'HDD', 'CPC archived 7-day forecasts 2014-2025'])
    w.writerow(['result', 'HDD needed for -50 Bcf', '', round(hdd_needed, 1), 'HDD', 'const + trend + coef*HDD = -50'])
    w.writerow(['result', 'predicted net change', 'week ending 2026-12-04', round(pred, 1), 'Bcf', 'model'])
    w.writerow(['result', 'predictive sd', '', round(sd_tot, 1), 'Bcf', 'sqrt(rmse_loo^2 + (coef*sd_hdd)^2)'])
    w.writerow(['result', 'P(withdrawal >= 50 Bcf)', '', round(p_yes, 3), 'prob', 'normal approx'])
    w.writerow(['result', 'P empirical (LOYO residuals)', '', round(emp, 3), 'prob', 'share of 34 LOYO residuals <= -50 - pred'])
    if predB is not None:
        w.writerow(['result', 'variant B pred (adds previous-week residual)', 'week ending 2026-12-04', round(predB, 1), 'Bcf', f'prev residual {pr_now:+.1f}, coef {bB[3]:.3f}, LOYO rmse {rmse_looB:.1f}'])
        w.writerow(['result', 'variant B P(withdrawal >= 50 Bcf)', '', round(pB, 3), 'prob', 'normal approx'])
    w.writerow(['result', 'analog weeks HDD within +-10', f'{est - 10:.0f}..{est + 10:.0f}', len(an), 'weeks', 'weeks ending Nov13-Dec24 2010-2025'])
    w.writerow(['result', 'analog weeks with withdrawal >= 50', '', len(an_hits), 'weeks', 'same'])
    for d, v, h in sorted(an, key=lambda r: r[2]):
        w.writerow(['analog', 'week ending | net change | HDD', d.isoformat(), f'{v:.0f}|{h:.0f}', 'Bcf|HDD', 'EIA dnav + CPC daily_data'])
    for d, y, p, e in loo:
        w.writerow(['backtest', 'LOYO actual|pred|err', d.isoformat(), f'{y:.0f}|{p:.1f}|{e:.1f}', 'Bcf', 'model refit without that year'])
print('wrote', a.out)
