#!/usr/bin/env python3
"""Calendarios de DefiLlama y precios y funding de Binance para medir los desbloqueos. Sólo meses y días DESC; todo queda fuera del repo.
K68: no aplica, sin futuros de CME. Uso: python datos.py CARPETA"""
import collections
import concurrent.futures as cf
import io
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(ROOT))
from edgelab.holdout import a5_bloque  # noqa: E402

LLAMA = "https://defillama-datasets.llama.fi/"; VIS = "https://data.binance.vision/data/futures/um/monthly/"; S3 = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision?delimiter=/&prefix=data/futures/um/monthly/klines/"
# Mismo símbolo, otra moneda o repetida: FlowSwap no es Flow, Arbitrum Exchange no es Arcium, Velodrome repite a Aerodrome.
MAL = {"flowswap", "arbitrum-exchange", "velodrome-v3", "aerodrome-slipstream"}


def desc(dias): return all(a5_bloque(int(x.strftime("%Y%m%d"))) == "DESC" for x in dias)


def baja(u):
    for _ in range(4):
        try: return urllib.request.urlopen(urllib.request.Request(urllib.parse.quote(u, safe=":/?&="), headers={"User-Agent": "research-client"}), timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
        except OSError: pass
    raise RuntimeError(u)


def eventos(D, M, ME):
    R = []
    for k, s in M.items():
        v = D[k]; cat = {n.lower(): c for c, ns in v["categories"].items() for n in ns}; dia = collections.defaultdict(collections.Counter); circ = collections.Counter()
        for e in v["metadata"].get("events", []):
            if e["unlockType"] == "cliff" and e.get("kind") == "scheduled": dia[int(e["timestamp"]) // 86400][e["category"]] += sum(e["noOfTokens"])
        for a in v["documentedData"]["data"]:
            if cat.get(a["label"].lower()) != "noncirculating":
                for r in a["data"]: circ[int(r["timestamp"]) // 86400] += r["unlocked"] or 0
        for d, c in dia.items():
            b = circ.get(d - 2, 0); t = pd.Timestamp(d * 86400, unit="s")
            if b > 0 and t < pd.Timestamp("2026-10-01"): R.append(dict(moneda=k, s=s, t=t, venden=(c["insiders"] + c["privateSale"]) / b, todos=sum(x for q, x in c.items() if q != "noncirculating") / b))
    X = pd.DataFrame(R); return X[X.todos >= .01].reset_index(drop=True)


def main(dest):
    dest.mkdir(parents=True, exist_ok=True); js = lambda p: json.loads(baja(LLAMA + p)); L = js("emissionsProtocolsList")
    with cf.ThreadPoolExecutor(8) as ex: D = dict(zip(L, ex.map(lambda p: js("emissions/" + p), L)))
    P = json.loads(baja("https://api.llama.fi/protocols")); g = {p["gecko_id"]: p["symbol"] for p in P if p.get("gecko_id") and p.get("symbol") not in (None, "-")}; ids = {str(p["id"]): p["symbol"] for p in P}
    S = set(); mk = ""
    while True:
        x = baja(S3 + (f"&marker={mk}" if mk else "")).decode(); a = re.findall(r"<Prefix>data/futures/um/monthly/klines/([^/<]+)/</Prefix>", x); S |= set(a)
        if "<IsTruncated>true" not in x: break
        mk = f"data/futures/um/monthly/klines/{a[-1]}/"
    M = {}
    for k, v in D.items():
        n = (g.get(v.get("gecko_id")) or next((ids[i] for i in v["defillamaIds"] if ids.get(i) not in (None, "-")), "?")).upper(); s = next((c for c in (f"{n}USDT", f"1000{n}USDT") if c in S), None)
        if s and k not in MAL: M[k] = s
    meses = lambda s: (s, sorted(set(re.findall(r"-1d-(\d{4}-\d{2})\.zip<", baja(f"{S3}{s}/1d/{s}-1d-").decode()))))
    with cf.ThreadPoolExecutor(16) as ex: ME = dict(ex.map(meses, sorted(set(M.values()) | {"BTCUSDT"})))
    E = eventos(D, M, ME); E["gecko"] = E.moneda.map({k: D[k].get("gecko_id") for k in M}); E.to_parquet(dest / "eventos.parquet"); usa = sorted(set(E.s) | {"BTCUSDT"})
    tareas = [(s, m, c) for s in usa for m in ME[s] if m < "2026-10" and a5_bloque(int(m.replace("-", "") + "15")) == "DESC" for c in ("klines", "fundingRate")]

    def uno(a):
        s, m, c = a; b = baja(f"{VIS}klines/{s}/1d/{s}-1d-{m}.zip" if c == "klines" else f"{VIS}fundingRate/{s}/{s}-fundingRate-{m}.zip")
        if b is None: return c, None
        z = zipfile.ZipFile(io.BytesIO(b)); x = pd.read_csv(z.open(z.namelist()[0]), header=None, low_memory=False); x = x[pd.to_numeric(x[0], errors="coerce").notna()].astype(float); t = pd.to_datetime(x[0].astype("int64"), unit="ms")
        x = pd.DataFrame(dict(s=s, t=t, o=x[1], h=x[2], usd=x[7])) if c == "klines" else pd.DataFrame(dict(s=s, t=t, tasa=x.iloc[:, -1], horas=x.iloc[:, 1])); dd = x.t.dt.normalize()
        return c, x[dd.isin([y for y in dd.unique() if desc([pd.Timestamp(y)])])]
    with cf.ThreadPoolExecutor(32) as ex: R = list(ex.map(uno, tareas))
    for c in ("klines", "fundingRate"): x = [y for q, y in R if q == c and y is not None]; pd.concat(x, ignore_index=True).to_parquet(dest / f"{c}.parquet"); print(c, len(x), "archivos;", sum(y is None for q, y in R if q == c), "sin publicar")
    print(len(E), "fechas de 1 % o más;", len(usa) - 1, "monedas")


if __name__ == "__main__": main(Path(sys.argv[1]))
