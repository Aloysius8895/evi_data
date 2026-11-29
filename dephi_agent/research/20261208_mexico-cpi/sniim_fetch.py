"""Fetch SNIIM (Secretaria de Economia) daily wholesale fruit/vegetable prices, all markets.

Usage:  python -I sniim_fetch.py <dd/mm/yyyy start> <dd/mm/yyyy end> <out_dir> [product_ids...]
Saves one raw HTML per product and one parsed CSV (all products) in out_dir.
Public query pages (robots.txt does not disallow /NUEVO/Consultas/). 3 s pause between requests.
"""
import csv, html, os, re, sys, time, urllib.parse, urllib.request

BASE = ("http://www.economia-sniim.gob.mx/NUEVO/Consultas/MercadosNacionales/PreciosDeMercado/"
        "Agricolas/ResultadosConsultaFechaFrutasYHortalizas.aspx")

# SNIIM product id -> (SNIIM name, INEGI INPC generic it maps to)
PRODUCTS = {
    "839": ("Tomate Saladette", "Jitomate"),
    "836": ("Tomate Bola", "Jitomate"),
    "842": ("Tomate Verde", "Tomate verde"),
    "246": ("Chile Serrano", "Chile serrano"),
    "242": ("Chile Poblano", "Chile poblano"),
    "233": ("Chile Jalapeno", "Otros chiles frescos"),
    "183": ("Cebolla Bola", "Cebolla"),
    "740": ("Papa Alpha", "Papa y otros tuberculos"),
    "170": ("Calabacita Italiana", "Calabacita"),
    "133": ("Aguacate Hass", "Aguacate"),
    "426": ("Limon s/semilla", "Limon"),
    "551": ("Naranja Valencia mediana", "Naranja"),
    "732": ("Platano Tabasco", "Platanos"),
    "880": ("Zanahoria mediana", "Zanahoria"),
    "405": ("Lechuga Romanita grande", "Lechuga y col"),
    "275": ("Chayote", "Chayote"),
}


def url_for(pid, start, end):
    q = {"fechaInicio": start, "fechaFinal": end, "ProductoId": pid, "OrigenId": "-1",
         "Origen": "Todos", "DestinoId": "-1", "Destino": "Todos", "PreciosPorId": "2",
         "RegistrosPorPagina": "20000"}
    return BASE + "?" + urllib.parse.urlencode(q, safe="/")


def parse(text):
    out = []
    for r in re.findall(r"<tr[^>]*>(.*?)</tr>", text, re.S):
        cells = [html.unescape(re.sub("<[^>]+>", "", c)).strip()
                 for c in re.findall(r"<td[^>]*>(.*?)</td>", r, re.S)]
        if len(cells) >= 7 and re.match(r"\d\d/\d\d/\d{4}$", cells[0]):
            out.append(cells[:7])
    return out


def main():
    start, end, out_dir = sys.argv[1], sys.argv[2], sys.argv[3]
    pids = sys.argv[4:] or list(PRODUCTS)
    os.makedirs(out_dir, exist_ok=True)
    tag = start.replace("/", "") + "_" + end.replace("/", "")
    rows = []
    for i, pid in enumerate(pids):
        u = url_for(pid, start, end)
        req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 (research script)"})
        raw = urllib.request.urlopen(req, timeout=120).read().decode("utf-8", "replace")
        with open(os.path.join(out_dir, f"sniim_{pid}_{tag}.html"), "w", encoding="utf-8") as f:
            f.write(raw)
        got = parse(raw)
        print(pid, PRODUCTS.get(pid, ("?",))[0], len(got), "rows", file=sys.stderr)
        for c in got:
            rows.append([pid, PRODUCTS.get(pid, ("?", "?"))[0], PRODUCTS.get(pid, ("?", "?"))[1]] + c)
        if i < len(pids) - 1:
            time.sleep(3)
    with open(os.path.join(out_dir, f"sniim_prices_{tag}.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["product_id", "sniim_product", "inpc_generic", "date", "presentation", "origin",
                    "destination_market", "price_min_mxn_kg", "price_max_mxn_kg", "price_frequent_mxn_kg"])
        w.writerows(rows)
    print("source_url_template:", url_for("<id>", start, end), file=sys.stderr)


if __name__ == "__main__":
    main()
