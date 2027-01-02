"""Baja los mercados de dichos de meses DESC de 2026 (marzo y julio) por la API pública, despacio y con reintentos. Uso: python bajar_2026.py <carpeta fuera del repo> <series.json>. K68: sin futuros."""
import json
import sys
import threading
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd

from edgelab.holdout import a5_bloque

B = "https://api.elections.kalshi.com/trade-api/v2/"; P = Path(sys.argv[1]); paso, turno = threading.Lock(), [0.]


def pedir(u):
    for k in range(40):
        with paso: espera = max(0, turno[0] - time.time()); turno[0] = max(turno[0], time.time()) + .11
        time.sleep(espera)
        try: return json.load(urllib.request.urlopen(urllib.request.Request(B + u, headers={"User-Agent": "research-client"}), timeout=30))
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504): raise
        except (TimeoutError, urllib.error.URLError, ConnectionError): pass
        time.sleep(min(.3 * (k + 1), 4))
    raise RuntimeError("no respondió: " + u)


def paginas(u, clave, tope=40):
    c, r = "", []
    for _ in range(tope):
        d = pedir(u + (f"&cursor={c}" if c else "")); r += d.get(clave) or []; c = d.get("cursor")
        if not c: break
    return r


def dia(s): return int(s[:10].replace("-", ""))


def contratos(s):
    """Sólo los que cerraron en un día DESC de 2026; el resto se tira sin mirar."""
    return [m for m in paginas(f"historical/markets?series_ticker={s}&limit=1000", "markets") if m["close_time"] >= "2026-02-15" and a5_bloque(dia(m["close_time"])) == "DESC" and m.get("result") in ("yes", "no")]


def centavos(t): return round(float(t["yes_price_dollars"]) * 100) if t.get("yes_price_dollars") else t["yes_price"]


def operaciones(m): return [(m, int(pd.Timestamp(t["created_time"]).timestamp()), centavos(t), float(t.get("count_fp") or t.get("count")), t["taker_side"] == "yes") for t in paginas(f"historical/trades?ticker={m}&limit=1000", "trades") if a5_bloque(dia(t["created_time"])) == "DESC"]


if __name__ == "__main__":
    f = P / "contratos.parquet"
    if not f.exists():
        s = [x["ticker"] for x in json.load(open(sys.argv[2]))["series"] if x.get("category") == "Mentions"]
        with ThreadPoolExecutor(6) as ex: L = [m for r in ex.map(contratos, s) for m in r]
        pd.DataFrame([(m["ticker"], m["event_ticker"], m["event_ticker"].split("-")[0], m["result"] == "yes", m["open_time"], m["close_time"], float(m.get("volume_fp") or m.get("volume") or 0)) for m in L], columns=["ticker", "ev", "serie", "si", "abre", "cierre", "vol"]).to_parquet(f)
    m = pd.read_parquet(f); m = m[m.vol > 0]; print("contratos", len(m), "eventos", m.ev.nunique(), m.cierre.str[:7].value_counts().to_dict(), flush=True); m = m[~m.serie.str.contains("TRUMP|DJT")]; m = m.sample(frac=1, random_state=7); hechos = {t for g in P.glob("t-*.parquet") for t in pd.read_parquet(g, columns=["lote"]).lote.unique()}
    for i in range(0, len(m), 300):
        if i in hechos: continue
        with ThreadPoolExecutor(6) as ex: r = [y for x in ex.map(operaciones, m.ticker[i:i + 300]) for y in x]
        pd.DataFrame(r, columns=["ticker", "seg", "p", "n", "compra"]).assign(lote=i).to_parquet(P / f"t-{i:05d}.parquet"); print(i, "de", len(m), len(r), time.strftime("%H:%M:%S"), flush=True)
