"""Brazil national weekly average retail fuel prices from ANP LPC 'resumo_semanal' xlsx files (sheet BRASIL).
Run: python -I scripts/anp_weekly.py [dir]
"""
import sys,glob,openpyxl,os
sys.stdout.reconfigure(encoding='utf-8')
d=sys.argv[1] if len(sys.argv)>1 else sorted(glob.glob('sources/anp_lpc_*/'))[-1]
rows={}
for f in glob.glob(os.path.join(d,'resumo_semanal_lpc_*.xlsx')):
    wb=openpyxl.load_workbook(f,read_only=True,data_only=True); ws=wb['BRASIL']
    for r in ws.iter_rows(values_only=True):
        if r and hasattr(r[0],'year') and len(r)>6:
            # columns: DATA INICIAL, DATA FINAL, REGIAO?, PRODUTO, N postos, unidade, preco medio...
            vals=[c for c in r]
            prod=[c for c in vals if isinstance(c,str) and c.isupper() and 'R$' not in c]
            rows[(vals[0].date(),prod[-1])]=vals
prods=sorted(set(k[1] for k in rows)); weeks=sorted(set(k[0] for k in rows))
hdr=None
print('week_start', *prods, sep=' | ')
for w in weeks:
    out=[]
    for p in prods:
        v=rows.get((w,p))
        price=[c for c in v if isinstance(c,(int,float))][1] if v else None  # [n_postos, preco_medio,...]
        out.append(f'{price:.2f}' if price else '-')
    print(w, *out, sep=' | ')
