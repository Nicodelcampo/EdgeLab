"""Alquiler (Interactive Brokers, publicado por ChartExchange) de los municipales vivos. Guarda tasa y acciones, nunca precios. Uso: python costo_real.py <salida.csv> [FONDO ...]. K68: sin futuros."""
import re
import sys
import time
import urllib.error
import urllib.request

import pandas as pd

VIVOS = "NVG NAD NEA NZF VMO NAC MQY MYI KTF VKQ IQI MHD PML PMO MFM MMD NUV NMZ EVN NXP NIM NAN NKX NRK MYN MPA MIY BTT MUA MUC MUJ EIM EOT VGM VPV VCV VTN PCQ PNI DSM LEO NBH AFB SBI MMU MHF DTF".split()
FILA = re.compile(r"(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d [AP]M) E[SD]T ([\d.,]+) ([\d,]+) (-?[\d.,]+)")


def leer(s):
    for bolsa in ("nyse", "nyseamerican"):
        try: h = urllib.request.urlopen(urllib.request.Request(f"https://chartexchange.com/symbol/{bolsa}-{s.lower()}/borrow-fee/", headers={"User-Agent": "research-client"}), timeout=20).read().decode()
        except urllib.error.HTTPError: continue
        finally: time.sleep(1.2)
        t = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", re.sub(r"<script.*?</script>", " ", h, flags=re.S))); f = {m.groups() for m in FILA.finditer(t)}
        if f: return [(s, pd.to_datetime(a), float(b.replace(",", "")), int(c.replace(",", ""))) for a, b, c, _ in f]
    return []


if __name__ == "__main__":
    VIVOS = sys.argv[2:] or VIVOS; filas = [x for s in VIVOS for x in leer(s)]; T = pd.DataFrame(filas, columns=["fondo", "hora", "tasa", "acciones"]).sort_values(["fondo", "hora"]); T.to_csv(sys.argv[1], index=False); u = T.groupby("fondo").last(); print("fondos", len(u), "de", len(VIVOS), "faltan", sorted(set(VIVOS) - set(u.index)))
    print(T.groupby("fondo").agg(filas=("tasa", "size"), desde=("hora", "min"), mediana=("tasa", "median"), p90=("tasa", lambda x: x.quantile(.9)), maximo=("tasa", "max"), ultima=("tasa", "last"), acciones=("acciones", "median"), minimo=("acciones", "min")).to_string())
