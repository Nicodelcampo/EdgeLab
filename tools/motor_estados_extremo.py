#!/usr/bin/env python3
"""MOTOR_ESTADOS_EXTREMO: ¿la expansión del rango (o un segundo cierre extremo) agrega a la reversión tras un cierre en el mínimo?

Pre-registro: docs/research/motor_estados_extremo_20261209/PREREGISTRO.md. Reutiliza `motor_estados` (estados causales, bootstrap por
sesión, BH) y su camino de datos y simulación (`barras_futuro` con roll ajustado, `sqx_catalogo.simular` calibrado, costos canónicos).

  python tools/motor_estados_extremo.py correr   # largos tras IBS(t) < 0,2 con la salida de Carril 2 → OPS.csv.gz (DESC y REP)
  python tools/motor_estados_extremo.py desc     # diferencias en DESC → DESC.json (commitear antes de rep)
  python tools/motor_estados_extremo.py rep      # diferencias en REP, BH q 0,10 → REP.json

Grupos dentro de IBS(t) < 0,2 (largo, entrada en la apertura de t+1, salida cierre > máximo previo o IBS > 0,8, tope 10, stop 1,5 ATR20):
  X: rango(t) > 1,2 × ATR20(t−1)        N: el resto
  LL: IBS(t−1) < 0,2 también            L1: IBS(t−1) ≥ 0,2
D1 = R(X) − R(N);  D2 = R(LL) − R(L1). Una cola (> 0), diferencia de medias por operación con bootstrap por sesión.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from statistics import NormalDist

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]

import motor_estados as ME  # noqa: E402

DIR = ROOT / "docs/research/motor_estados_extremo_20261209"
PRE = "docs/research/motor_estados_extremo_20261209/PREREGISTRO.md"
INST = ME.INST
SL_ATR = 1.5
_N = NormalDist()


def correr() -> None:
    from registro_global import exigir_contada
    from edgelab.metasimu.datos_fut import barras_futuro
    from edgelab.research import sqx_catalogo as Q
    from edgelab.holdout import a5_bloque
    exigir_contada(PRE)
    partes = []
    for inst in INST:
        B, m1 = barras_futuro(inst, "D1", PRE, con_m1=True); B = B.reset_index(drop=True)
        o, h, l, c = (B[k].to_numpy(float) for k in "ohlc"); ib = (c - l) / np.maximum(h - l, 1e-12)
        a20 = Q.atr(h, l, c, 20); a_prev = np.r_[np.nan, a20[:-1]]; ib_prev = np.r_[np.nan, ib[:-1]]
        ok = np.isfinite(a20) & np.isfinite(a_prev) & np.isfinite(ib_prev)
        L = ok & (ib < 0.2); X = (h - l) > ME.EXPANSION * a_prev; LL = ib_prev < 0.2
        sig = dict(lado=L.astype(int), tipo="mkt", sl=SL_ATR * a20, tp=np.nan, tope=10,
                   salida=lambda i, ld: bool((c[i] > h[i - 1]) or (ib[i] > 0.8)))
        O = Q.simular(B, sig, viernes=False, m1=m1)
        i_sen = O.i0.to_numpy() - 1; f = B.fecha.to_numpy()
        fr = (B.fric_rt_pct.to_numpy(float) * c)[O.i0.to_numpy()]; rg = (O.entrada - O.stop0).abs()
        O["R"] = (O.lado * (O.salida_px - O.entrada) - fr) / rg
        O["X"], O["LL"] = X[i_sen], LL[i_sen]; O["fecha_salida"] = f[np.minimum(O.i0 + O.barras - 1, len(f) - 1)]
        O["inst"] = inst; partes.append(O[rg > 0])
        print(inst, len(O), flush=True)
    T = pd.concat(partes, ignore_index=True)
    bl = {int(x): a5_bloque(int(x)) for x in pd.unique(np.r_[T.fecha.to_numpy(), T.fecha_salida.to_numpy()])}
    T["bloque"] = T.fecha.map(bl); T["bloque_salida"] = T.fecha_salida.map(bl)
    T = T[(T.fecha_salida <= ME.FIN) & T.bloque.isin(["DESC", "REP"]) & (T.bloque == T.bloque_salida)]
    T[["inst", "fecha", "fecha_salida", "R", "X", "LL", "bloque"]].to_csv(DIR / "OPS.csv.gz", index=False)
    print(T.groupby(["bloque", "X", "LL"]).size().to_string())


def _dif(g1: pd.DataFrame, g0: pd.DataFrame, B=2000, seed=7) -> dict:
    """Diferencia de R medio por operación (g1 − g0) con bootstrap por sesión en cada grupo."""
    rng = np.random.default_rng(seed)
    def agg(g): return g.groupby("fecha").R.agg(["sum", "count"]).to_numpy(float)
    a, b = agg(g1), agg(g0)
    m = lambda x: x[:, 0].sum() / x[:, 1].sum()
    bs = [m(a[rng.integers(0, len(a), len(a))]) - m(b[rng.integers(0, len(b), len(b))]) for _ in range(B)]
    d, se = m(a) - m(b), float(np.std(bs, ddof=1))
    return dict(n1=int(len(g1)), n0=int(len(g0)), R1=float(m(a)), R0=float(m(b)), dif=float(d), se=se, z=d / se, p=1 - _N.cdf(d / se),
                ops_mes_1=float(len(g1) / max(g1.fecha.floordiv(100).nunique(), 1)))


def _leer(bloque: str) -> dict:
    T = pd.read_csv(DIR / "OPS.csv.gz"); T = T[T.bloque == bloque]
    return dict(D1=_dif(T[T.X], T[~T.X]), D2=_dif(T[T.LL], T[~T.LL]), todos=dict(n=int(len(T)), R=float(T.R.mean())))


def desc() -> None:
    out = _leer("DESC"); (DIR / "DESC.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(out, indent=2, ensure_ascii=False))


def rep() -> None:
    out = _leer("REP"); p = {k: out[k]["p"] for k in ("D1", "D2")}
    conf = ME._bh(p)
    for k in p: out[k]["BH_q010"] = k in conf
    (DIR / "REP.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    {"correr": correr, "desc": desc, "rep": rep}[sys.argv[1]]()
