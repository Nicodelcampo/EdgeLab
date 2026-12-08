#!/usr/bin/env python3
"""Reproducción del frente 1 de la exploración del marketplace SQX (gap ATR en NQ) con código versionado.

La exploración `docs/research/exploracion_marketplace_sqx_20261207/EXPLORACION_DESC.md` publicó Sharpe neto 0,6–0,9 para
la continuación del gap en NQ (DESC A5 2006–2026) sin dejar el script que la generó, mientras que
`edgelab/motor_prop_retiros.py` (PROP_GAP_CONT_RTH) da negativo en NQ. Esta herramienta reimplementa la regla tal como la
describe el informe y la mide en las mismas sesiones (DESC de A5), por período, en R y en puntos, para reconciliar.

Regla (según el informe): RTH 09:30–15:55 NY; brecha = apertura 09:30 − cierre RTH previo; si |brecha| > r·ATR, orden STOP
en la dirección de la brecha (DIR), contra la brecha (FADE) o en ambas (OCO, la primera que se llena) a apertura ± k·ATR,
activa desde 09:31 y cancelada a las 15:45; stop 1,5·ATR; salida 15:55. ATR = media de 20 rangos de sesión previos (como
`motor_prop_retiros`). Fricción canónica de `edgelab/costos.py`. Sólo lee sesiones DESC de A5 (`edgelab.holdout.a5_bloque`).

  python tools/reproducir_gap_atr_marketplace.py [NQ ES ...]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from edgelab import costos  # noqa: E402
from edgelab.holdout import a5_bloque  # noqa: E402
from edgelab.research.m1_intradia import leer_m1nt8  # noqa: E402

OUT = ROOT / "docs/research/exploracion_marketplace_sqx_20261207/REPRODUCCION_GAP_ATR.json"
CONFIGS = [("DIR", 1.0, 0.25, 1.5), ("DIR", 0.0, 0.25, 1.5), ("DIR", 1.0, 0.50, 1.5), ("DIR", 0.5, 0.25, 1.5),
           ("OCO", 1.0, 0.25, 1.5), ("OCO", 0.0, 0.25, 1.5), ("FADE", 1.0, 0.25, 1.5)]


def sesiones(inst: str):
    df = leer_m1nt8(ROOT / "data/m1nt8" / f"{inst}_M1_nonadj_utc.parquet")
    df = df.loc[df.index < "2026-10-01"]
    ny = df.index
    ses = (ny + pd.Timedelta(hours=6)).normalize().strftime("%Y%m%d").to_numpy(np.int64)
    hm = (ny.hour * 100 + ny.minute).to_numpy(np.int64)
    o, h, l, c = (df[k].to_numpy(float) for k in "ohlc")
    cortes = np.flatnonzero(np.diff(ses)) + 1
    st, en = np.r_[0, cortes], np.r_[cortes, len(ses)]
    rng = np.array([h[a:b].max() - l[a:b].min() for a, b in zip(st, en)])
    atr = pd.Series(rng).rolling(20, min_periods=20).mean().shift(1).to_numpy()
    rth_cl = np.full(len(st), np.nan)
    for i, (a, b) in enumerate(zip(st, en)):
        k = np.flatnonzero((hm[a:b] >= 930) & (hm[a:b] < 1600))
        if len(k): rth_cl[i] = c[a + k[-1]]
    prev_cl = pd.Series(rth_cl).ffill().shift(1).to_numpy()
    return dict(ses=ses[st], st=st, en=en, hm=hm, o=o, h=h, l=l, c=c, atr=atr, prev_cl=prev_cl)


def _operaciones_gap(S: dict, modo: str, r: float, k: float, sl_m: float, fric: float):
    """Una operación por sesión como máximo; stop tiene prioridad sobre la salida en la misma vela (conservador)."""
    filas = []
    for i in range(len(S["ses"])):
        A = S["atr"][i]; pc = S["prev_cl"][i]
        if not (np.isfinite(A) and A > 0 and np.isfinite(pc)): continue
        a, b = S["st"][i], S["en"][i]; hm = S["hm"][a:b]
        j930 = np.flatnonzero((hm >= 930) & (hm <= 935))
        if not len(j930): continue
        p0 = S["o"][a + j930[0]]; gap = p0 - pc
        if gap == 0 or abs(gap) <= r * A: continue
        g = 1 if gap > 0 else -1
        lados = {"DIR": [g], "FADE": [-g], "OCO": [1, -1]}[modo]
        nivel = {s: p0 + s * k * A for s in lados}
        ent = None
        ix = np.flatnonzero((hm >= 931) & (hm < 1545))
        for t in ix:
            hi, lo = S["h"][a + t], S["l"][a + t]
            toc = [s for s in lados if (hi >= nivel[s] if s > 0 else lo <= nivel[s])]
            if len(toc) == 2: break                                   # vela ambigua: no se opera
            if toc:
                s = toc[0]; op = S["o"][a + t]
                pe = max(op, nivel[s]) if s > 0 else min(op, nivel[s])
                ent = (t, s, pe); break
        if ent is None: continue
        t, s, pe = ent; sl = sl_m * A; stop = pe - s * sl
        sal = None
        for u in range(t, len(hm)):
            if hm[u] >= 1555:
                sal = S["o"][a + u]; break
            hi, lo = S["h"][a + u], S["l"][a + u]
            if (lo <= stop) if s > 0 else (hi >= stop):
                op = S["o"][a + u]
                sal = (min(op, stop) if s > 0 else max(op, stop)) if u > t else stop; break
        if sal is None: sal = S["c"][b - 1]
        pts = s * (sal - pe)
        filas.append((int(S["ses"][i]), s, pts - fric, (pts - fric) / sl, sl))
    return pd.DataFrame(filas, columns=["ses", "lado", "pts_net", "R_net", "riesgo_pts"])


def resumen(df: pd.DataFrame) -> dict:
    if len(df) < 10: return dict(n=len(df))
    anos = df.ses // 10000
    por = {}
    for nom, m in (("2006-2011", anos <= 2011), ("2012-2019", (anos >= 2012) & (anos <= 2019)), ("2020-2026", anos >= 2020)):
        x = df[m]
        por[nom] = dict(n=int(len(x)), R_med=float(x.R_net.mean()) if len(x) else None,
                        t_R=float(x.R_net.mean() / x.R_net.std(ddof=1) * np.sqrt(len(x))) if len(x) > 2 else None)
    ra = df.groupby(anos).R_net.sum()
    return dict(n=int(len(df)), R_med=float(df.R_net.mean()), t_R=float(df.R_net.mean() / df.R_net.std(ddof=1) * np.sqrt(len(df))),
                pts_med=float(df.pts_net.mean()), t_pts=float(df.pts_net.mean() / df.pts_net.std(ddof=1) * np.sqrt(len(df))),
                pct_anos_R_pos=float((ra > 0).mean()), por_periodo=por,
                R_med_largos=float(df[df.lado > 0].R_net.mean()), R_med_cortos=float(df[df.lado < 0].R_net.mean()))


def main(a: list[str]) -> None:
    inst = a or ["NQ", "ES"]
    out = {}
    for s in inst:
        S = sesiones(s)
        desc = np.array([a5_bloque(int(x)) == "DESC" for x in S["ses"]])
        fric = float(costos.friccion_rt_puntos(s, "base"))
        for modo, r, k, slm in CONFIGS:
            df = _operaciones_gap(S, modo, r, k, slm, fric)
            df = df[df.ses.isin(S["ses"][desc])]
            nom = f"{s}_{modo}_r{r}_k{k}_SL{slm}"
            out[nom] = resumen(df)
            print(nom, {kk: (round(v, 4) if isinstance(v, float) else v) for kk, v in out[nom].items() if kk != "por_periodo"},
                  {p: (v["n"], round(v["R_med"], 4) if v["R_med"] is not None else None) for p, v in out[nom].get("por_periodo", {}).items()},
                  flush=True)
    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1:])
