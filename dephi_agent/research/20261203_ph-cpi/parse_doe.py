"""Parse DOE Oil Monitor PDFs (weekly adjustment + YTD net change) and DOE NCR weekly pump-price
monitoring PDFs (brand quotes by city, summary range and common price). Writes doe_weekly.csv."""
import sys, os, re, glob, csv
import pypdf
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, 'sources', 'doe')
MON = {'January':1,'February':2,'March':3,'April':4,'May':5,'June':6,'July':7,'August':8,'September':9,'October':10,'November':11,'December':12}

def oil_monitors():
    rows = []
    for f in glob.glob(os.path.join(D, 'Oil_Monitor*.pdf')):
        r = pypdf.PdfReader(f)
        t = re.sub(r'\s+', ' ', ' '.join(p.extract_text() for p in r.pages))
        m = re.search(r'As of (\d{1,2}) (\w+) 2026', t)
        day, mon = int(m.group(1)), MON[m.group(2)]
        ytd = {}
        for prod in ('gasoline', 'diesel', 'kerosene'):
            mm = re.search(r'P\s?(\d+\.\d+)/liter for ' + prod, t)
            ytd[prod] = float(mm.group(1)) if mm else None
        sign = re.search(r'total net (increase|decrease)', t)
        mv = re.search(r'The (\d+)\w\w price movement', t)
        rows.append({'asof': f'2026-{mon:02d}-{day:02d}', 'movement_no': int(mv.group(1)) if mv else None,
                     'net': sign.group(1) if sign else None, **{f'ytd_{k}': v for k, v in ytd.items()},
                     'pdf_created': str(r.metadata.get('/CreationDate')), 'file': os.path.basename(f)})
    rows.sort(key=lambda x: x['asof'])
    return rows

PRODS = ['RON 100', 'RON 97', 'RON 95', 'RON 91', 'DIESEL PLUS', 'DIESEL', 'KEROSENE']
def ncr_monitoring():
    out = []
    for f in glob.glob(os.path.join(D, 'ncr_*.pdf')):
        r = pypdf.PdfReader(f)
        quotes = {p: [] for p in PRODS}
        summ = {}
        week = None
        for pg in r.pages:
            t = pg.extract_text(extraction_mode='layout')
            for line in t.split('\n'):
                m = re.search(r'for the week of ([A-Za-z]+ \d+\s*(?:-|to)\s*(?:[A-Za-z]+ )?\d+, 2026)', line, flags=re.I)
                if m: week = m.group(1)
                ms = re.search(r'(Gasoline \(RON97/100\)|Gasoline \(RON95\)|Gasoline \(RON91\)|Diesel Plus|Diesel|Kerosene)\s+(\d+\.\d+)\s+(\d+\.\d+)\s+(\d+\.\d+|#N/A)?', line)
                if ms and 'RON 9' not in line:
                    summ[ms.group(1)] = (float(ms.group(2)), float(ms.group(3)), ms.group(4))
                    continue
                for p in PRODS:
                    mp = re.search(r'(?:^|\s)' + p + r'\s', line)
                    if mp:
                        rest = line[mp.end():]
                        # cut off the overall-range part "min - max common"
                        mr = re.search(r'(\d+\.\d+)\s*-\s*(\d+\.\d+)', rest)
                        body = rest[:mr.start()] if mr else rest
                        nums = [float(x) for x in re.findall(r'\d+\.\d+', body)]
                        # brand quotes come as (min,max) pairs
                        mids = [(nums[i] + nums[i+1]) / 2 for i in range(0, len(nums) - 1, 2)]
                        quotes[p].extend(mids)
                        break
        out.append({'file': os.path.basename(f), 'week': week, 'pdf_created': str(r.metadata.get('/CreationDate')),
                    **{f'mean_{p}': (sum(v)/len(v) if v else None) for p, v in quotes.items()},
                    **{f'n_{p}': len(v) for p, v in quotes.items()},
                    **{f'median_{p}': (sorted(v)[len(v)//2] if v else None) for p, v in quotes.items()},
                    'summary': summ})
    return out

if __name__ == '__main__':
    om = oil_monitors()
    print('Oil monitors:')
    prev = None
    for r in om:
        d = {k: (round(r[f'ytd_{k}'] - prev[f'ytd_{k}'], 2) if prev else None) for k in ('gasoline','diesel','kerosene')}
        print(r['asof'], r['movement_no'], r['net'], r['ytd_gasoline'], r['ytd_diesel'], r['ytd_kerosene'], 'wk chg', d, r['pdf_created'])
        prev = r
    with open(os.path.join(HERE, 'doe_oil_monitor.csv'), 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, fieldnames=list(om[0].keys())); w.writeheader(); w.writerows(om)
    print('NCR monitoring:')
    nm = ncr_monitoring()
    for r in sorted(nm, key=lambda x: x['file']):
        print(r['file'][:60], '|', r['week'], '|', r['pdf_created'])
        print('    means', {p: (round(r[f'mean_{p}'], 2) if r[f'mean_{p}'] else None, r[f'n_{p}']) for p in ('RON 95','RON 91','DIESEL','KEROSENE')})
        print('    summary', r['summary'])
