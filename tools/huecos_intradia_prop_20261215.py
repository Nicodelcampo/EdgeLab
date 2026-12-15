#!/usr/bin/env python3
"""HUECOS_INTRADIA_PROP_20261215: IBS partido por sesión CME, fixing de fin de mes en 6E/6B y gap del domingo en 6E/6B/GC.

Sólo DESC+REP de A5 (H2 y H3 leen REP sólo si pasan en DESC). Pre-registro: docs/research/huecos_intradia_prop_20261215/PREREGISTRO.md.
K68: excluye — toda ventana con empalme (CC.saltos_por_empalme / columna `empalme`) se descarta."""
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

import registro_global as RG  # noqa: E402
from edgelab import costos, holdout  # noqa: E402
from edgelab.metasimu import roll_nt8 as RN  # noqa: E402
from edgelab.research import catalogo_condiciones as CC  # noqa: E402
from edgelab.research.m1_intradia import leer_m1nt8  # noqa: E402
from edgelab.sdk.stats import bh_fdr, bloques_contiguos  # noqa: E402
from ibs_ejecucion_real_20261215 import FUT, TOPE, canasta, pares, resumen  # noqa: E402

DIR = ROOT / "docs" / "research" / "huecos_intradia_prop_20261215"
SERIES = ROOT / "docs/research/auditoria_cartera_20261126/SERIES_AUDITORIA_DIARIAS.csv.gz"


def cargar(sym, bloques=("DESC", "REP")):
    """(S por sesión con atr previo, bloque e id de tramo contiguo, velas con fecha operativa y minuto NY)."""
    M = leer_m1nt8(ROOT / "data" / "m1nt8" / f"{sym}_M1_nonadj_utc.parquet")
    f = CC.fecha_operativa(M.index); bl = {int(x): holdout.a5_bloque(int(x)) for x in np.unique(f)}
    M = M[np.array([bl[int(x)] in bloques for x in f])].sort_index()
    S = CC.resumen_sesiones(M, CC.saltos_por_empalme(M, sym, RN))
    cp = CC._previo(S.c.to_numpy(float)); h, l = S.h.to_numpy(float), S.l.to_numpy(float)
    tr = np.where(S.contigua.to_numpy(bool) & np.isfinite(cp), np.maximum(h, cp) - np.minimum(l, cp), h - l)
    S["atr"] = CC._previo(pd.Series(tr).rolling(CC.VENTANA_ATR, min_periods=15).mean().to_numpy())
    S["blq"] = [bl[int(x)] for x in S.index]; S["bid"] = bloques_contiguos(S.index.to_numpy(np.int64), S.blq.to_numpy(str))
    ix = pd.DatetimeIndex(M.index)
    D = pd.DataFrame(dict(t=ix, f=CC.fecha_operativa(ix), m=np.asarray(ix.hour * 60 + ix.minute), o=M.o.to_numpy(float),
                          h=M.h.to_numpy(float), l=M.l.to_numpy(float), c=M.c.to_numpy(float)))
    return S, D


# ------------------------------------------------------------------------------------------------------- H1: IBS por sesión
def h1(friccion="base"):
    filas, tramos, meses = [], [], {}
    for sym in FUT:
        S, D = cargar(sym)
        g = D[(D.m > 570) & (D.m <= 960)].groupby("f")
        hh, ll, p16, ult = (x.reindex(S.index).to_numpy(float) for x in (g.h.max(), g.l.min(), g.c.last(), g.m.max()))
        with np.errstate(invalid="ignore", divide="ignore"):
            ibs = np.where(hh > ll, (p16 - ll) / (hh - ll), np.nan)
        p18 = D[(D.m >= 1080) & (D.m <= 1085)].groupby("f").c.last().reindex(S.index).to_numpy(float)
        lo = D[(D.m > 1085) | (D.m <= 960)].groupby("f").l.min().reindex(S.index).to_numpy(float)
        atr, emp, bid, fe = S.atr.to_numpy(float), S.empalme.to_numpy(bool), S.bid.to_numpy(), S.index.to_numpy(np.int64)
        bien = np.isfinite(p18) & np.isfinite(p16) & (ult >= 955)          # sesión con reapertura y cierre normales
        fr = costos.friccion_rt_puntos(sym, friccion)

        def ok(d, e):
            return bool(e < len(fe) and bid[e] == bid[d] and not emp[d:e + 1].any() and ult[d] >= 955 and bien[d + 1:e + 1].all()
                        and np.isfinite(atr[d]) and atr[d] > 0)

        r = lambda d, e: float((p16[d + 1:e + 1] - p18[d + 1:e + 1] - fr).sum() / atr[d])
        ctl = {}
        for L in range(1, TOPE + 1):
            x = pd.DataFrame([(fe[d] // 10000, r(d, d + L)) for d in range(len(fe) - L) if ok(d, d + L)], columns=["y", "r"])
            ctl.update({(L, int(y)): v for y, v in x.groupby("y").r.mean().items()})
        for d, e in pares(ibs, ok):
            x = r(d, e)
            filas.append(dict(act=sym, fecha=int(fe[d]), mes=int(fe[d] // 100), blq=S.blq.iloc[d], tramos=e - d, R=x,
                              exc=x - ctl[(e - d, int(fe[d] // 10000))]))
            for k in range(d + 1, e + 1):
                tramos.append(dict(act=sym, fecha=int(fe[k]), R=(p16[k] - p18[k] - fr) / atr[d], mae=min(0.0, (lo[k] - p18[k]) / atr[d])))
        meses[sym] = sorted({int(x // 100) for x in fe})
    X = pd.DataFrame(filas)
    out = dict(neto=resumen(canasta(X, "R", meses), X.R), exceso=resumen(canasta(X, "exc", meses), X.exc),
               tramos_por_op=round(float(X.tramos.mean()), 2), por_indice=X.groupby("act")[["R", "exc"]].mean().round(4).T.to_dict())
    for b in ("DESC", "REP"):
        ms = {a: [m for m in v if holdout.a5_bloque(m * 100 + 15) == b] for a, v in meses.items()}; Y = X[X.blq == b]
        out[b] = dict(neto=resumen(canasta(Y, "R", ms), Y.R), exceso=resumen(canasta(Y, "exc", ms), Y.exc))
    return X, pd.DataFrame(tramos), out


# ------------------------------------------------------------------------------------------------ H2: fixing de fin de mes
def h2(bloque):
    SE, DE = cargar("ES"); es16 = SE.c16; filas = []
    for sym in ("6E", "6B"):
        S, D = cargar(sym); fr = costos.friccion_rt_puntos(sym, "base"); px = pd.Series(D.c.to_numpy(), index=pd.DatetimeIndex(D.t))
        px = px[~px.index.duplicated(keep="last")]; S = S[S.index.isin(es16.dropna().index)]
        for mes, G in S.groupby(S.index // 100):
            # el embargo de A5 recorta el último día junto a un mes HOLDOUT: sólo vale si no queda otro día hábil en el mes
            if G.blq.iloc[0] != bloque or len(G) < 15 or (pd.Timestamp(str(G.index[-1])) + pd.offsets.BDay(1)).month == mes % 100: continue
            F = G.index.to_numpy()
            for j in range(6, len(F)):                                      # j = último → evento; el resto, placebo descriptivo
                e = es16.reindex(F[:j]); emp = SE.empalme.reindex(F[1:j]).any() or bool(G.empalme.iloc[j])
                a = G.atr.iloc[j]
                if emp or not np.isfinite(a) or a <= 0: continue
                fx = pd.Timestamp(str(F[j]) + " 16:00", tz="Europe/London").tz_convert("America/New_York").tz_localize(None)
                i0, i1 = px.index.searchsorted(fx - pd.Timedelta(hours=3), "right") - 1, px.index.searchsorted(fx, "right") - 1
                if i0 < 0 or fx - px.index[i1] > pd.Timedelta(minutes=5) or fx - pd.Timedelta(hours=3) - px.index[i0] > pd.Timedelta(minutes=5): continue
                lado = np.sign(e.iloc[-1] - e.iloc[0])
                if lado == 0: continue
                b = lado * (px.iloc[i1] - px.iloc[i0]) / a
                filas.append(dict(act=sym, fecha=int(F[j]), mes=int(mes), evento=j == len(F) - 1, bruto=b, R=b - fr / a))
    X = pd.DataFrame(filas); E = X[X.evento]; ms = {a: sorted(X[X.act == a].mes.unique()) for a in ("6E", "6B")}
    P = X[~X.evento]
    return E, dict(neto=resumen(canasta(E, "R", ms), E.R), bruto_op=round(float(E.bruto.mean()), 4), por_activo=E.groupby("act").R.mean().round(4).to_dict(),
                   placebo_otros_dias=dict(n=int(len(P)), bruto_op=round(float(P.bruto.mean()), 4)))


# ------------------------------------------------------------------------------------------------------ H3: gap del domingo
def h3(bloque):
    filas, ms = [], {}
    for sym in ("6E", "6B", "GC"):
        S, D = cargar(sym); S = S.copy(); fr = costos.friccion_rt_puntos(sym, "base"); g = D.groupby("f")
        ini = g.t.first().reindex(S.index); ab = g.o.first().reindex(S.index).to_numpy(float)
        p1815 = D[(D.m >= 1080) & (D.m <= 1095)].groupby("f").c.last().reindex(S.index).to_numpy(float)
        q = D[(D.m > 570) & (D.m <= 960)].groupby("f"); p16, ult = q.c.last().reindex(S.index).to_numpy(float), q.m.max().reindex(S.index).to_numpy(float)
        cp = CC._previo(S.c_crudo.to_numpy(float)); dom = (pd.DatetimeIndex(ini).dayofweek == 6)
        for k in range(1, len(S)):
            a = S.atr.iloc[k]
            if not (dom[k] and S.contigua.iloc[k] and not S.empalme.iloc[k] and S.bid.iloc[k] == S.bid.iloc[k - 1] and S.blq.iloc[k] == bloque): continue
            if not (np.isfinite(a) and a > 0 and np.isfinite(p1815[k]) and np.isfinite(p16[k]) and ult[k] >= 955): continue
            gap = (ab[k] - cp[k]) / a
            if abs(gap) < 0.15: continue
            b = -np.sign(gap) * (p16[k] - p1815[k]) / a
            filas.append(dict(act=sym, fecha=int(S.index[k]), mes=int(S.index[k] // 100), gap=gap, bruto=b, R=b - fr / a))
        ms[sym] = sorted({int(x // 100) for x, y in zip(S.index, S.blq) if y == bloque})
    X = pd.DataFrame(filas)
    return X, dict(neto=resumen(canasta(X, "R", ms), X.R), bruto_op=round(float(X.bruto.mean()), 4), por_activo=X.groupby("act").R.agg(["size", "mean"]).round(4).T.to_dict())


def main():
    RG.exigir_contada(DIR / "PREREGISTRO.md")
    X1, T, R1 = h1(); _, _, R1a = h1("adverso"); X2, R2 = h2("DESC"); X3, R3 = h3("DESC")
    ps = [R1["neto"]["p"], R1["exceso"]["p"], R2["neto"]["p"], R3["neto"]["p"]]; pasa, q = bh_fdr(ps, q=0.10)
    R = dict(H1=R1, H1_friccion_adversa=dict(neto=R1a["neto"], exceso=R1a["exceso"]), H2_DESC=R2, H3_DESC=R3, p=ps, q_bh=[round(float(x), 4) for x in q])
    R["H1_tramo"] = dict(n=int(len(T)), R=round(float(T.R.mean()), 4), peor=round(float(T.R.min()), 2), mae_p50=round(float(T.mae.median()), 2),
                         mae_p95=round(float(T.mae.quantile(.05)), 2), mae_peor=round(float(T.mae.min()), 2))
    s = T.groupby("fecha").R.mean(); Z = pd.read_csv(SERIES); Z.index = Z.dia.str.replace("-", "").astype(int)
    A = pd.DataFrame({k: Z[k] for k in ("T_NQ", "R_NQ", "Z_NQ", "RQ5_NQ", "FR_NQ")}); A["IBS_SESION"] = s.reindex(A.index).fillna(0.0)
    R["correlacion_diaria"] = dict(dias=int(len(A)), **A.corr()["IBS_SESION"].drop("IBS_SESION").round(3).to_dict())
    R["veredicto"] = dict(H1="CANDIDATA_PROP" if pasa[0] and pasa[1] and R1a["neto"]["r_op"] > 0 else "NO_USAR",
                          H2="LEER_REP" if pasa[2] else "NO_PASA_DESC", H3="LEER_REP" if pasa[3] else "NO_PASA_DESC")
    if pasa[2]: R["H2_REP"] = h2("REP")[1]
    if pasa[3]: R["H3_REP"] = h3("REP")[1]
    (DIR / "RESULTADO.json").write_text(json.dumps(R, indent=1, ensure_ascii=False), encoding="utf-8")
    X1.to_csv(DIR / "OPS_H1.csv.gz", index=False); T.to_csv(DIR / "TRAMOS_H1.csv.gz", index=False)
    X2.to_csv(DIR / "OPS_H2_DESC.csv.gz", index=False); X3.to_csv(DIR / "OPS_H3_DESC.csv.gz", index=False)
    print(json.dumps(R, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
