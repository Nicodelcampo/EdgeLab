"""Caída limpia, tal cual, en CFD de índices de afuera (Dukascopy, precio bid). Sólo DESC. Uso: medir.py <csv del Euro Stoxx>"""
from __future__ import annotations

import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

from edgelab.holdout import a5_bloque
from edgelab.sdk import filtros as FI
from edgelab.sdk.datos import raiz_datos
from edgelab.sdk.fichas import costo_puntos
from edgelab.sdk.senales import M0, Mercado, ancho_sesion

AQUI = Path(__file__).resolve().parent; P4 = ("DAX", "FTSE", "NIKKEI", "STOXX")
# costo ida y vuelta en puntos: Nikkei canónico; el resto SUPUESTO (diferencia de CFD más un punto)
MK = dict(DAX=("DEUIDXEUR", 2.5), FTSE=("GBRIDXGBP", 2.0), NIKKEI=("JPNIDXJPY", costo_puntos("NKD", "base")), STOXX=("EUSIDXEUR", 2.0), CAC=("FRAIDXEUR", 2.0), SUIZA=("CHEIDXCHF", 3.0), AUSTRALIA=("AUSIDXAUD", 2.5))


def cargar(nom: str, stoxx: str) -> Mercado:
    ins = MK[nom][0]; f = raiz_datos() / "m1dk" / f"{ins}-M1-.csv"; f = Path(stoxx) if nom == "STOXX" else f
    if f.exists(): d = pd.read_csv(f); t = pd.to_datetime(d.Date.astype(str) + d.Time, format="%Y%m%d%H:%M:%S"); X = {k: d[c].to_numpy(float) for k, c in zip("ohlcv", ("Open", "High", "Low", "Close", "Volume"))}
    else: d = pd.read_parquet(next((raiz_datos() / "dukascopy_m1").glob(f"{ins}_m1*.parquet"))); t = pd.to_datetime(d.time_utc_ns, unit="ns"); X = {k: d[c].to_numpy(float) for k, c in zip("ohlcv", ("bid_open", "bid_high", "bid_low", "bid_close", "bid_vol"))}
    l = pd.DatetimeIndex(t).tz_localize("UTC").tz_convert("America/New_York").tz_localize(None) - pd.Timedelta(minutes=M0); s = (l.year * 10000 + l.month * 100 + l.day).to_numpy(); j = (l.hour * 60 + l.minute).to_numpy(); u, i = np.unique(s, return_inverse=True); des = np.array([a5_bloque(int(x)) == "DESC" for x in u]); ok = des[i] & (j < 1380) & (l.dayofweek.to_numpy() < 5) & (X["v"] > 0)
    ses, i = np.unique(s[ok], return_inverse=True); A = {}
    for k in "ohlcv": A[k] = np.full((len(ses), 1380), np.nan); A[k][i, j[ok]] = X[k][ok]
    q = np.isfinite(A["c"]).sum(1) >= 300; A = {k: v[q] for k, v in A.items()}; ses = ses[q]; f = pd.to_datetime(ses.astype(str)).to_numpy(); cont = np.r_[False, np.diff(f) / np.timedelta64(1, "D") <= 4]; pos = {x: n for n, x in enumerate(u)}; g = np.array([pos[x] for x in ses]); cont &= np.r_[False, np.diff(g) <= 2]
    return Mercado(nom, ses, np.full(len(ses), "DESC"), cont, np.zeros(len(ses), bool), A["o"], A["h"], A["l"], A["c"], pd.DataFrame(index=ses), A["v"])


def uno(a):
    nom, stoxx = a; M = cargar(nom, stoxx); u = ancho_sesion(M); ok = np.isfinite(M.O[:, :600]); c = ok.argmax(1); C = pd.DataFrame(M.C).ffill(axis=1).to_numpy(); fin = M.primera(M.O, 955, 14); fin = np.where(np.isfinite(fin), fin, C[:, 1314]); tarde = np.isfinite(M.C[:, 1200:1329]).any(1); T = []
    for corre in (0, 30):
        cc = np.where(ok.any(1), np.minimum(c + corre, 1100), 0); B = pd.DataFrame(M.O).bfill(axis=1).to_numpy(); hay = np.isfinite(M.O[np.arange(len(cc)), cc]); i = np.flatnonzero(ok.any(1) & hay & tarde & np.isfinite(u) & M.contigua); e = M.O[i, cc[i]]; T.append(pd.DataFrame(dict(corre=corre, regla="x", mercado=nom, ses=M.ses[i], m_ent=cc[i] + M0, p_ent=e, lado=1.0, u=u[i], bruto=(fin[i] - e) / u[i], costo=MK[nom][1] / u[i])))
    T = pd.concat(T, ignore_index=True); X, fal = FI.rasgos(M, T); T["libre"], T["poc"], T["ayer"], T["falsa"] = X["PIVOTES_M15:libre"], X["PERFIL:poc_de_ayer"], X["AYER:retorno"], fal[2]["PIVOTES_M15:libre"]; T["neto"] = T.bruto - T.costo; return T


def fila(n, q):
    d = q.groupby("ses")[["bruto", "neto"]].mean(); x = d.neto; a, b, c = (x[(x.index >= p) & (x.index < r)] for p, r in ((0, 20160101), (20160101, 20220101), (20220101, 30000000)))
    return dict(caso=n, ops=len(q), noches=len(x), bruto=d.bruto.mean(), neto=x.mean(), t=x.mean() / x.std() * len(x) ** .5 if len(x) > 5 else np.nan, hasta_2015=a.mean(), n1=len(a), de_2016_a_2021=b.mean(), n2=len(b), desde_2022=c.mean(), n3=len(c), sin_5=x.sort_values()[:-5].mean(), gana=(x > 0).mean())


if __name__ == "__main__":
    st = sys.argv[1]; pd.set_option("display.width", 230, "display.max_columns", 30); noms = [n for n in MK if n != "STOXX" or Path(st).exists()]
    with ProcessPoolExecutor(3) as ex: T = pd.concat(list(ex.map(uno, [(n, st) for n in noms])), ignore_index=True)
    eeuu = set(pd.read_csv(AQUI.parent / "filtros_indicadores_20261226" / "caida_limpia_ops.csv.gz").ses); z = T.corre == 0; lim = (T.libre >= .5) & (T.poc < 0); pr = T.mercado.isin(P4); print(T[z].groupby("mercado").agg(noches=("ses", "size"), desde=("ses", "min"), hasta=("ses", "max"), entra=("m_ent", "median"), costo=("costo", "mean"), u=("u", "median")).round(3).to_string()); R = []
    for g, m in (("LOS CUATRO", pr), ("apoyo", ~pr)):
        m = m & z; R += [fila(f"{g}: CAÍDA LIMPIA", T[m & lim]), fila(f"{g}: todas las noches", T[m]), fila(f"{g}: ayer cayó > 0,4 sin caída limpia", T[m & ~lim & (T.ayer < -.4)]), fila(f"{g}: zona falsa y bajo el más operado", T[m & (T.falsa >= .5) & (T.poc < 0)]), fila(f"{g}: limpia, EE. UU. también", T[m & lim & T.ses.isin(eeuu)]), fila(f"{g}: limpia, EE. UU. no", T[m & lim & ~T.ses.isin(eeuu)])]
    R += [fila("LOS CUATRO: 30 min tarde", T[pr & (T.corre == 30) & lim])] + [fila(n, T[z & lim & (T.mercado == n)]) for n in noms]
    for a in (.25, .5, .75, 1.):
        for b in (0., -.25, -.5): R.append(fila(f"vecina libre {a} poc {b}", T[pr & z & (T.libre >= a) & (T.poc < b)]))
    R = pd.DataFrame(R); print(R.round(3).to_string(index=False)); R.to_csv(AQUI / "medidas.csv", index=False, float_format="%.4f")
