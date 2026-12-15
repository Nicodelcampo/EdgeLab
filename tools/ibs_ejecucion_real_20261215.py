#!/usr/bin/env python3
"""IBS_EJECUCION_REAL_20261215: ¿el IBS U20 sobrevive al control de exposición (11 ETF) y a una señal anticipada (4 futuros)?

Sólo DESC+REP de A5 (nunca HOLDOUT ni terminal). Pre-registro: docs/research/ibs_ejecucion_real_20261215/PREREGISTRO.md.
K68: excluye — en futuros se descarta toda ventana que contenga un empalme (CC.saltos_por_empalme / columna `empalme`)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
for _p in (str(ROOT), str(ROOT / "tools")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import evaluar_ibs_global_sectores_20261214 as G  # noqa: E402
import registro_global as RG  # noqa: E402
from edgelab import costos, holdout  # noqa: E402
from edgelab.metasimu import roll_nt8 as RN  # noqa: E402
from edgelab.research import catalogo_condiciones as CC  # noqa: E402
from edgelab.research.m1_intradia import leer_m1nt8  # noqa: E402
from edgelab.sdk.datos import cargar_vix_dtb3_causal  # noqa: E402
from edgelab.sdk.stats import bh_fdr, bloques_contiguos, bootstrap_p_mensual, sharpe_ic90_bloques  # noqa: E402

DIR = ROOT / "docs" / "research" / "ibs_ejecucion_real_20261215"
FUT = ("ES", "NQ", "YM", "RTY")
TOPE, UMBRAL, SALIDA = 5, 0.20, 0.50


def pares(ibs, valido):
    """(d, e) sin solape: entra con ibs[d] <= UMBRAL, sale en el primer ibs > SALIDA o al tope. `valido(d, e)` filtra ventanas."""
    out, d, n = [], 0, len(ibs)
    while d < n - 1:
        if np.isfinite(ibs[d]) and ibs[d] <= UMBRAL:
            fin = d + TOPE
            e = next((j for j in range(d + 1, min(fin, n - 1) + 1) if np.isfinite(ibs[j]) and ibs[j] > SALIDA), fin)
            if e < n and valido(d, e):
                out.append((d, e)); d = e + 1; continue
        d += 1
    return out


def resumen(canasta, ops):
    m = canasta.to_numpy(float); sh, ic = sharpe_ic90_bloques(m, seed=20261215)
    return dict(meses=len(m), n=int(len(ops)), r_op=round(float(np.mean(ops)), 4), r_mes=round(float(m.mean()), 4),
                t=round(float(m.mean() / (m.std(ddof=1) / np.sqrt(len(m)))), 2), sharpe=round(float(sh), 3),
                ic90=[round(float(x), 2) for x in ic], p=round(float(bootstrap_p_mensual(m, seed=20261215)), 4))


def canasta(df, col, meses):
    """Media entre activos de la suma mensual; cada activo aporta 0 en los meses suyos sin operaciones."""
    s = [df[df.act == a].groupby("mes")[col].sum().reindex(ms).fillna(0.0) for a, ms in meses.items()]
    return pd.concat(s, axis=1).mean(axis=1).sort_index()


# ------------------------------------------------------------------------------------------------------------------ 11 ETF
def etf():
    vdf = cargar_vix_dtb3_causal(); filas, meses = [], {}
    for sym in G.ETFS_11:
        s = G._cargar_etf_bloque(sym, vdf, ("DESC", "REP"))
        fe = s.fecha.to_numpy(np.int64); blq = s.blq.to_numpy(str); bid = bloques_contiguos(fe, blq)
        o, h, l, c = (s[k].to_numpy(float) for k in "ohlc"); atr, rf = s.atr.to_numpy(float), s.rf.to_numpy(float)
        ibs = np.where(h > l, (c - l) / np.where(h > l, h - l, 1.0), np.nan); n = len(fe)
        dia = pd.to_datetime(fe.astype(str)).to_numpy("datetime64[D]").astype(int)

        def r(d, e, px, k):
            """R neto comprando en px[d+k] y vendiendo en px[e+k] (k=1 apertura siguiente, k=0 cierre)."""
            a, b = d + k, e + k
            return (px[b] - px[a] - rf[d] * max(dia[b] - dia[a], 1) / 365.0 * px[a] - 0.0002 * px[a]) / atr[d]

        ok = lambda d, e: e + 1 < n and bid[e + 1] == bid[d] and np.isfinite(atr[d]) and atr[d] > 0
        # control: todas las ventanas del mismo ETF, año y duración, haya o no señal
        ctl = {}
        for L in range(1, TOPE + 1):
            x = [(fe[d] // 10000, r(d, d + L, o, 1), r(d, d + L, c, 0)) for d in range(n - L - 1) if ok(d, d + L)]
            q = pd.DataFrame(x, columns=["y", "o", "c"]).groupby("y").mean()
            ctl.update({(L, int(y)): (v.o, v.c) for y, v in q.iterrows()})
        for d, e in pares(ibs, ok):
            co, cc = ctl[(e - d, int(fe[d] // 10000))]; ro, rc = r(d, e, o, 1), r(d, e, c, 0)
            filas.append(dict(act=sym, fecha=int(fe[d]), mes=int(fe[d] // 100), blq=blq[d], ap=ro, ap_exc=ro - co, ci=rc, ci_exc=rc - cc))
        meses[sym] = sorted({int(f // 100) for f, a in zip(fe, atr) if np.isfinite(a)})
    D = pd.DataFrame(filas); out = {}
    for nom, f in (("todo", lambda m: True), ("antes_2009", lambda m: m < 200901), ("desde_2009", lambda m: m >= 200901),
                   ("DESC_desde_2009", lambda m: m >= 200901 and holdout.a5_bloque(m * 100 + 15) == "DESC"),
                   ("REP_desde_2009", lambda m: m >= 200901 and holdout.a5_bloque(m * 100 + 15) == "REP")):
        ms = {a: [m for m in v if f(m)] for a, v in meses.items()}; X = D[D.mes.map(f)]
        out[nom] = {col: resumen(canasta(X, col, ms), X[col]) for col in ("ap", "ap_exc", "ci", "ci_exc")}
    return D, out


# --------------------------------------------------------------------------------------------------------------- 4 futuros
def futuros():
    filas, meses = [], {}
    for sym in FUT:
        M = leer_m1nt8(ROOT / "data" / "m1nt8" / f"{sym}_M1_nonadj_utc.parquet")
        f = CC.fecha_operativa(M.index); bl = {int(x): holdout.a5_bloque(int(x)) for x in np.unique(f)}
        M = M[np.array([bl[int(x)] in ("DESC", "REP") for x in f])].sort_index()
        S = CC.resumen_sesiones(M, CC.saltos_por_empalme(M, sym, RN))
        ix = pd.DatetimeIndex(M.index); mi = np.asarray(ix.hour * 60 + ix.minute)
        Df = pd.DataFrame(dict(f=CC.fecha_operativa(ix), m=mi, h=M.h.to_numpy(float), l=M.l.to_numpy(float), c=M.c.to_numpy(float)))
        Df = Df[(Df.m > 570) & (Df.m <= 960)]; off = (S.c - S.c_crudo).to_numpy(float)

        def ibs_hasta(m):
            g = Df[Df.m <= m].groupby("f"); hh, ll, cc = (g.h.max().reindex(S.index), g.l.min().reindex(S.index), g.c.last().reindex(S.index))
            return ((cc - ll) / (hh - ll).where(hh > ll)).to_numpy(float)

        p16 = Df.groupby("f").c.last().reindex(S.index).to_numpy(float) + off
        ult = Df.groupby("f").m.max().reindex(S.index).to_numpy(float)          # sesiones cortas (cierre 13:00) quedan afuera
        cp = CC._previo(S.c.to_numpy(float)); h, l = S.h.to_numpy(float), S.l.to_numpy(float)
        tr = np.where(S.contigua.to_numpy(bool) & np.isfinite(cp), np.maximum(h, cp) - np.minimum(l, cp), h - l)
        atr = CC._previo(pd.Series(tr).rolling(CC.VENTANA_ATR, min_periods=15).mean().to_numpy())
        emp = S.empalme.to_numpy(bool); fe = S.index.to_numpy(np.int64)
        b5 = np.array([bl[int(x)] for x in fe]); bid = bloques_contiguos(fe, b5)
        ok = lambda d, e: bool(bid[e] == bid[d] and not emp[d:e + 1].any() and np.isfinite(p16[d]) and np.isfinite(p16[e])
                               and np.isfinite(atr[d]) and atr[d] > 0 and ult[d] >= 955 and ult[e] >= 955)
        fr = costos.friccion_rt_puntos(sym, "base")
        for var, v in (("ideal", ibs_hasta(960)), ("s1550", ibs_hasta(950))):
            for d, e in pares(v, ok):
                filas.append(dict(act=sym, var=var, fecha=int(fe[d]), mes=int(fe[d] // 100), blq=b5[d], R=(p16[e] - p16[d] - fr) / atr[d]))
        meses[sym] = sorted({int(x // 100) for x in fe})
    D = pd.DataFrame(filas); out = {}
    for var in ("ideal", "s1550"):
        X = D[D["var"] == var]
        out[var] = dict(todo=resumen(canasta(X, "R", meses), X.R), por_activo=X.groupby("act").R.agg(["size", "mean"]).round(4).T.to_dict())
        Y = X[X.mes >= 200901]; out[var]["desde_2009"] = resumen(canasta(Y, "R", {a: [m for m in v if m >= 200901] for a, v in meses.items()}), Y.R)
    return D, out


def main():
    RG.exigir_contada(DIR / "PREREGISTRO.md")
    De, E = etf(); Df, F = futuros()
    ps = [E["desde_2009"]["ap_exc"]["p"], F["s1550"]["todo"]["p"]]; pasa, q = bh_fdr(ps, q=0.10)
    conserva = F["s1550"]["todo"]["r_op"] / F["ideal"]["todo"]["r_op"]
    ok = bool(ps[0] < 0.05 and pasa[0] and conserva >= 0.70)
    R = dict(etf=E, futuros=F, p=ps, q_bh=[round(float(x), 4) for x in q], conserva_r=round(float(conserva), 3),
             veredicto="OPERABLE_EN_PAPEL" if ok else "NO_OPERABLE_TODAVIA")
    (DIR / "RESULTADO.json").write_text(json.dumps(R, indent=1, ensure_ascii=False), encoding="utf-8")
    De.to_csv(DIR / "OPS_ETF11.csv.gz", index=False); Df.to_csv(DIR / "OPS_FUT4.csv.gz", index=False)
    for k, v in E.items():
        for c, x in v.items(): print(k, c, x)
    for k, v in F.items(): print(k, v)
    print(R["p"], R["q_bh"], R["conserva_r"], R["veredicto"])


if __name__ == "__main__":
    main()
