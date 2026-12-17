#!/usr/bin/env python3
"""Diagnóstico de CRIPTO_PROP_HYRO (no cuenta pruebas ni cambia su veredicto): el mínimo del día medido con velas de 1 h en vez de acotado.

  python tools/cripto_prop_hyro_1h_20261215.py   # -> RESULTADO_1H.json

Baja de data.binance.vision sólo los meses con días DESC o REP y sólo las monedas con peso en ese mes (data/crypto_binance_1h_prop, no se versiona)."""
from __future__ import annotations

import io
import json
import sys
import urllib.error
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
for _p in (str(ROOT), str(ROOT / "tools")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import cripto_prop_hyro_20261215 as H  # noqa: E402
import edgelab.cripto_simulador as CS  # noqa: E402
from edgelab.holdout import a5_bloque  # noqa: E402

CACHE = ROOT / "data/crypto_binance_1h_prop"; COL = ["t", "open", "high", "low", "close"]


def bajar(a):
    s, mes = a; f = CACHE / f"{s}_{mes}.parquet"
    if f.exists(): return pd.read_parquet(f).assign(s=s)
    url = f"https://data.binance.vision/data/futures/um/monthly/klines/{s}/1h/{s}-1h-{mes}.zip"
    for i in range(4):
        try:
            z = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(url, timeout=40).read())); break
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
        except Exception: pass
    else: raise RuntimeError(f"no bajó {s} {mes}")
    x = pd.read_csv(z.open(z.namelist()[0]), header=None, usecols=range(5), names=COL, low_memory=False)
    x = x[pd.to_numeric(x.t, errors="coerce").notna()].astype(float); x["t"] = x.t.astype("int64"); x.to_parquet(f); return x.assign(s=s)


def main():
    CACHE.mkdir(parents=True, exist_ok=True); cap = []; orig = CS.simular_cartera_cripto
    def espia(O, Hi, L, C, QV, F, W, **k):
        r = orig(O, Hi, L, C, QV, F, W, **k); cap.append((C, W, r)); return r
    CS.simular_cartera_cripto = espia; S = H.series(True); (C1, W1, s1), (C4, W4, s4) = cap[0], cap[1]
    pub = pd.read_csv(H.DIR / "SERIES_DESC_REP.csv.gz", index_col=0); pub.index = pd.to_datetime(pub.index, utc=True)
    dias = pub.index; S.index = pd.to_datetime(S.index, utc=True); assert np.allclose(S.taker.reindex(dias).round(6), pub.taker, atol=2e-6)
    assert {a5_bloque(int(d.strftime("%Y%m%d"))) for d in dias} <= {"DESC", "REP"}
    utc = lambda X: X.set_axis(pd.to_datetime(X.index, utc=True))
    w1, c1 = utc(W1.shift(1)).fillna(0.0), utc(C1.shift(1)); w4, c4 = utc(W4.shift(1)).fillna(0.0), utc(C4.shift(1))
    cols = w1.columns.union(w4.columns); w1, w4, c1, c4 = w1.reindex(columns=cols, fill_value=0.0), w4.reindex(columns=cols, fill_value=0.0), c1.reindex(columns=cols), c4.reindex(columns=cols)
    print("columnas", len(W1.columns), len(W4.columns), len(cols), flush=True)
    usa = (w1.reindex(dias).abs() > 0).astype(bool) | (w4.abs().groupby(w4.index.normalize()).max().reindex(dias) > 0).astype(bool)
    ped = sorted({(s, d) for s in usa.columns for d in usa.index[usa[s].to_numpy()].strftime("%Y-%m").unique()}); print("pedidos", len(ped), flush=True)
    with ThreadPoolExecutor(12) as ex: P = [x for x in ex.map(bajar, ped) if x is not None]
    print("bajados", len(P), flush=True); P = pd.concat(P, ignore_index=True); P["t"] = pd.to_datetime(P.t, unit="ms", utc=True); P = P[P.t.dt.normalize().isin(dias)]
    K = {k: P.pivot_table(index="t", columns="s", values=k, aggfunc="last").reindex(columns=w1.columns) for k in ("high", "low", "close")}
    t = K["close"].index; d1 = t.normalize(); d4 = t.floor("4h"); R = {}
    v = (K["close"][t.hour % 4 == 3]); v.index = v.index.floor("4h"); dif = (v / utc(C4).reindex(v.index) - 1).abs().stack().dropna(); R["control_cierre_1h_vs_4h"] = dict(n=int(len(dif)), iguales=round(float((dif < 1e-9).mean()), 5))
    a1, a4 = w1.reindex(d1).to_numpy(), w4.reindex(d4).fillna(0.0).to_numpy(); b1, b4 = c1.reindex(d1).to_numpy(), c4.reindex(d4).to_numpy()
    falta = ((np.abs(a1) > 0) & np.isnan(K["close"].to_numpy())).sum() / max((np.abs(a1) > 0).sum(), 1); R["peso_sin_vela"] = round(float(falta), 5)
    q4 = utc(s4["pnl_neto"]) / H.CAPITAL; prev4 = (q4.groupby(q4.index.normalize()).cumsum() - q4).reindex(d4).fillna(0.0).to_numpy()
    cost = 0.5 * utc((s1["pnl_funding"] + s1["pnl_costos"]) / H.CAPITAL).reindex(d1).fillna(0.0).to_numpy() + 0.5 * utc((s4["pnl_funding"] + s4["pnl_costos"]) / H.CAPITAL).reindex(d4).fillna(0.0).to_numpy()
    def camino(largo, corto):
        r1 = np.where(a1 > 0, largo / b1 - 1, corto / b1 - 1); r4 = np.where(a4 > 0, largo / b4 - 1, corto / b4 - 1)
        return 0.5 * np.nansum(a1 * r1, axis=1) + 0.5 * (np.nansum(a4 * r4, axis=1) + prev4) + cost
    cl = K["close"].to_numpy(); m = pd.DataFrame({"min_1h": camino(cl, cl), "min_1h_extremos": camino(K["low"].to_numpy(), K["high"].to_numpy())}, index=d1).groupby(level=0).min().reindex(dias)
    X = pub.join(m)
    for k in ("min_1h", "min_1h_extremos"): X[k] = np.minimum(X[k].fillna(X.min_4h), np.minimum(X.taker, 0.0))
    R["peor_dia_1x"] = {k: round(float(X[k].min()), 4) for k in ("taker", "min_4h", "min_1h", "min_1h_extremos", "min_pesimista")}
    R["p1_1x"] = {k: round(float(X[k].quantile(0.01)), 4) for k in ("taker", "min_4h", "min_1h", "min_1h_extremos", "min_pesimista")}
    sd = float(X.taker.std() * np.sqrt(365)); mu = float(X.taker.mean()); br = float(X.bruto.mean()); R["cuentas"] = {}
    for pl, r in H.PLANES.items():
        for v_ in H.VOLS:
            k = v_ / sd
            for nom, f in (("contraida", 0.5), ("cero", 0.0), ("medida", 1.0)):
                for mn in ("min_1h", "min_1h_extremos"):
                    q = (X.taker.to_numpy() - (1 - f) * mu) * k; lo = np.minimum((X[mn].to_numpy() - (1 - f) * mu) * k, 0.0)
                    x = H._sim_hyro(q, np.minimum(lo, q), 6000, 730, 10, r["obj"][0], r["obj"][1], r["dia"], r["total"], r["min_dias"], r["precio"], r["devuelve"], H.COSTO_PLANO * k * br, 11); c = x[:, 5] > 0
                    R["cuentas"][f"{pl}|vol{int(v_ * 100)}|{nom}|{mn}"] = dict(neto12=round(float(x[:, 0].mean())), neto24=round(float(x[:, 1].mean())), p_pos12=round(float((x[:, 0] > 0).mean()), 3),
                        p_pos24=round(float((x[:, 1] > 0).mean()), 3), evals24=round(float(x[:, 2].mean()), 2), retiros24=round(float(x[:, 4].mean()), 2), p_retiro12=round(float((c & (x[:, 5] <= 365)).mean()), 3),
                        meses_primer_retiro=round(float(np.median(x[c, 5]) / 30.4), 1) if c.any() else None)
    (H.DIR / "RESULTADO_1H.json").write_text(json.dumps(R, indent=1, ensure_ascii=False, default=float) + "\n", encoding="utf-8", newline="\n")
    X[["min_1h", "min_1h_extremos"]].round(6).to_csv(H.DIR / "MINIMOS_1H.csv.gz")
    print({k: v for k, v in R.items() if k != "cuentas"}); [print(k, c) for k, c in R["cuentas"].items() if "medida" not in k and ("vol8" in k or "vol1" in k)]


if __name__ == "__main__":
    main()
