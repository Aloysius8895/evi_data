"""Re-fetch the post-open indicators for the Brazil Nov-2026 IPCA >= 0.35% market and print their state.

Run from research/20261210_brazil-ipca/:
    python -I scripts/update_sources.py            # fetch + print status
    python -I scripts/update_sources.py --grid     # also run decision_grid.py with whatever is published

Fetches (saved under sources/ with a UTC timestamp):
  - BCB Focus daily medians for IPCA 11/2026 (Olinda OData; new days appear on Mondays)
  - Fipe IPC latest quadrissemana (JSON endpoint behind fipe.org.br/pt-br/indices/ipc/)
  - FGV IBRE news list (portalibre.fgv.br/noticias) -> IPC-S November close / December Q1 pages
  - ANP weekly fuel survey page (list of resumo_semanal files)
Prints ERROR and exits 2 if any fetch fails, so a failure never looks like "no change".
"""
import sys, os, json, re, html, time, datetime, urllib.request, urllib.parse, subprocess

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(HERE, 'sources')
UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)', 'X-Requested-With': 'XMLHttpRequest'}
TS = datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%MZ')
errors = []


def get(url, binary=False):
    # curl instead of urllib: portalibre.fgv.br fails the TLS handshake with Python's default ssl settings
    cmd = ['curl', '-s', '-S', '-L', '--fail', '-m', '90', '-A', UA['User-Agent'], '-H', 'X-Requested-With: XMLHttpRequest', url]
    p = subprocess.run(cmd, capture_output=True)
    if p.returncode != 0:
        raise RuntimeError(f'curl {p.returncode} {url}: {p.stderr.decode(errors="replace").strip()}')
    return p.stdout if binary else p.stdout.decode('utf-8', errors='replace')


def save(name, text):
    p = os.path.join(SRC, name)
    with open(p, 'w', encoding='utf-8') as f:
        f.write(text)
    return p


def strip(h):
    t = re.sub(r'<script.*?</script>|<style.*?</style>', '', h, flags=re.S)
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', t)))


# 1. Focus
try:
    q = ("https://olinda.bcb.gov.br/olinda/servico/Expectativas/versao/v1/odata/ExpectativaMercadoMensais?"
         "$top=40&$filter=" + urllib.parse.quote("Indicador eq 'IPCA' and DataReferencia eq '11/2026' and baseCalculo eq 0")
         + "&$orderby=Data%20desc&$format=json")
    t = get(q); d = json.loads(t)['value']
    save(f'bcb_focus_monthly_ipca_nov2026_{TS}.json', t)
    print('FOCUS (IPCA Nov-2026 median, latest 6 survey days):')
    for r in d[:6]:
        print(f"   {r['Data']}  median={r['Mediana']}  mean={r['Media']:.3f}  n={r['numeroRespondentes']}")
except Exception as e:
    errors.append(f'focus: {e!r}')

# 2. Fipe latest quadrissemana
try:
    t = get('https://www.fipe.org.br/IndicesConsulta-IPCUltimaQuadrissemana'); r = json.loads(t)
    save(f'fipe_ultima_quadri_{TS}.json', t)
    print(f"FIPE latest: {r['Ano']}-{r['Mes']:02d} Q{r['Quadrissemana']} geral={r['Geral']} alim={r['Alimentacao']} "
          f"transp={r['Transporte']} hab={r['Habitacao']}  ref={r.get('Referencia1')}|{r.get('Referencia4') or ''}")
    if (r['Ano'], r['Mes'], r['Quadrissemana']) == (2026, 11, 4):
        print('   >>> FIPE NOVEMBER MONTHLY IS OUT')
    if (r['Ano'], r['Mes'], r['Quadrissemana']) == (2026, 12, 1):
        print('   >>> FIPE DECEMBER Q1 IS OUT')
except Exception as e:
    errors.append(f'fipe: {e!r}')

# 3. FGV IPC-S pages
try:
    hits = []
    for page in (0, 1):
        h = get('https://portalibre.fgv.br/noticias' + (f'?page={page}' if page else ''))
        for s in sorted(set(re.findall(r'href="(/noticias/[^"]*ipc-s[^"]*)"', h))):
            if s not in hits:
                hits.append(s)
        time.sleep(1)
    print('FGV IPC-S pages on news list:')
    for s in hits:
        print('  ', s)
        if re.search(r'novembro-de-2026|dezembro-de-2026', s) and re.search(r'quarta|subiu|novembro-de-2026-$|primeira-quadrissemana-de-dezembro', s):
            pass
    for s in hits:
        if ('quarta-quadrissemana-de-novembro' in s) or ('primeira-quadrissemana-de-dezembro' in s) or re.search(r'ipc-s[-a-z]*-em-novembro', s):
            h = get('https://portalibre.fgv.br' + s)
            save('fgv_' + s.split('/')[-1][:70] + f'_{TS}.html', h)
            tt = strip(h)
            m = re.search(r'(Infla[^|]{0,200}?IPC-S[^|]{0,250})\|', tt)
            dt = re.findall(r'<time datetime="([^"]*)"', h)[:1]
            print('   >>> NEW IPC-S RELEASE:', dt, m.group(1) if m else tt[:300])
except Exception as e:
    errors.append(f'fgv: {e!r}')

# 4. ANP weekly list
try:
    h = get('https://www.gov.br/anp/pt-br/assuntos/precos-e-defesa-da-concorrencia/precos/levantamento-de-precos-de-combustiveis-ultimas-semanas-pesquisadas')
    files = re.findall(r'href="([^"]*resumo_semanal_lpc_2026[^"]*\.xlsx)"', h)[:2]
    upd = re.findall(r'Atualizado em ([0-9/]+)\)', h)[:2]
    print('ANP latest weekly files:', [f.split('/')[-1] for f in files], 'updated', upd)
except Exception as e:
    errors.append(f'anp: {e!r}')

if errors:
    print('ERROR', *errors, sep='\n  ')
    sys.exit(2)
print('OK', TS)
if '--grid' in sys.argv:
    subprocess.run([sys.executable, '-I', os.path.join(HERE, 'scripts', 'decision_grid.py')], cwd=HERE)
