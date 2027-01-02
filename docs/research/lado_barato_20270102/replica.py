"""Réplica sin tocar nada: ADR 2005-2015 y fondos cerrados no vistos. Sólo DESC. Uso: python replica.py <copia de Kaggle> <rep.pkl> <salida.json>. K68: sin futuros."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from bajar_fondos import GRUPOS

from edgelab.holdout import a5_bloque
from edgelab.sdk.acciones_ar import de_kaggle, limpiar
from edgelab.sdk.desvio import medir, posiciones
from edgelab.sdk.tanda import exigir_subido

exigir_subido(Path(__file__).parent); D, V0 = de_kaggle(sys.argv[1]); R0 = pd.read_pickle(sys.argv[2]); N, V = R0["nuevo"], R0["viejo"]; S = {}; rng = np.random.default_rng(12)
LOCAL = "GGAL YPFD BMA PAMP BBAR TGSU2 TECO2 LOMA EDN SUPV CRES IRSA CEPU".split(); ADR = "GGAL YPF BMA PAM BFR TGS TEO LOMA EDN SUPV CRESY IRS CEPU".split()


def ent(i): return pd.Index(i).str.replace("-", "").astype(int).to_numpy()
def es_desc(f): return np.array([a5_bloque(int(x)) == "DESC" for x in f])


def t_mes(x, n, f):
    m = pd.Series(x).groupby(f // 100).sum(); return round(float(m.mean() / m.std(ddof=1) * len(m) ** .5), 2)


def adr(vieja):
    A = pd.DataFrame({a: D["stocks/" + a].drop_duplicates("date").set_index("date").c.astype(float) for a in LOCAL}).sort_index()
    if vieja: W = {a: V[b].set_index("Date") for a, b in zip(LOCAL, ADR) if b in V}; B = pd.DataFrame({a: x.Close for a, x in W.items()}).sort_index(); P = pd.DataFrame({a: x.Open for a, x in W.items()}).sort_index(); B = B[B.index >= "2005-02-25"]
    else: B = pd.DataFrame({a: D["usa_stocks/" + b.replace("BFR", "BBAR")].drop_duplicates("date").set_index("date").c.astype(float) for a, b in zip(LOCAL, ADR)}).sort_index(); P = B * np.nan
    i = A.index.intersection(B.index); A = A.loc[i, list(B)]; i = i[(A.notna() & B.loc[i].notna()).sum(axis=1) >= 5]; A, B, P = A.loc[i], B.loc[i], P.reindex(i); Ra, Rb = limpiar(A), limpiar(B)
    d = np.log1p(Ra).fillna(0) - np.log1p(Rb).fillna(0); d = d.where(d.abs() < .25); d = d.sub(d.median(axis=1), axis=0).fillna(0.); L = d.cumsum(); Z = (L - L.rolling(20).median().shift(1)).where(A.notna() & B.notna()).to_numpy(); X = Rb.sub(Rb.mean(axis=1), axis=0).fillna(0.).to_numpy(); oc = B / P - 1; oc = oc.sub(oc.mean(axis=1), axis=0).to_numpy(); return ent(i), Z, X, oc, list(B)


def cuenta(f, Z, X, filtro, cols=slice(None), th=.02, sin=0):
    k = es_desc(f) & filtro; H = np.zeros_like(Z); H[1:] = np.where(Z >= th, 1., np.where(Z <= -th, -1., 0.))[:-1]; H = np.where(np.isfinite(X), H, 0.); H, x = H[k][:, cols], np.nan_to_num(X)[k][:, cols]; g = H * x; n = np.abs(H).sum()
    if sin: c = np.sort(g[H != 0])[:-sin]; return round((c.mean() - .002) * 100, 3)
    return {"ops": int(n), "bruto": round(g.sum() / n * 100, 3), "neto": round((g.sum() / n - .002) * 100, 3), "adverso": round((g.sum() / n - .004) * 100, 3), "t": t_mes(g.sum(1) - np.abs(H).sum(1) * .002, n, f[k])}


f, Z, X, OC, nom = adr(True); v = f < 20160101; q = {"réplica 2005-2015, mismo cierre": cuenta(f, Z, X, v), "sin las 10 mejores, neto": cuenta(f, Z, X, v, sin=10), "2005-2010": cuenta(f, Z, X, f < 20110101), "2011-2015": cuenta(f, Z, X, v & (f >= 20110101)), "entrando en la apertura siguiente": cuenta(f, Z, OC, v), "apertura siguiente, 2016-01 a 2017-11": cuenta(f, Z, OC, ~v), "GGAL, YPF, BMA y PAM": cuenta(f, Z, X, v, [nom.index(s) for s in ("GGAL", "YPFD", "BMA", "PAMP")]), "por ADR, bruto": {s: cuenta(f, Z, X, v, [j]).get("bruto") for j, s in enumerate(nom) if np.isfinite(Z[v][:, j]).sum() > 400 and (np.abs(np.nan_to_num(Z[v & es_desc(f)][:, j])) >= .02).sum() > 20}}
f, Z, X, _, nom = adr(False); q["2016-2026, sin las 10 mejores, neto"] = cuenta(f, Z, X, f > 0, sin=10); q["2016-2026 por ADR, bruto"] = {s: cuenta(f, Z, X, f > 0, [j])["bruto"] for j, s in enumerate(nom)}; S["ADR"] = q


def serie(s):
    a = V[s].drop_duplicates("Date").set_index("Date").Close.astype(float).pct_change() if s in V else None; b = N[s].pct_change() if s in N else None
    x = b if a is None else a if b is None else pd.concat([a[a.index < "2016-01-05"], b[b.index >= "2016-01-05"]]); return x.where(x.abs() < .6)


def fondos(cobertura):
    E, W = [], []
    for g, etf in zip(GRUPOS, ("MUB", "HYG", "SPY")):
        R = pd.DataFrame({s: serie(s) for s in g if s in N or s in V}).sort_index(); R = R[(R.index >= "2005-03-01") & (R.notna().sum(axis=1) >= 10)]; e = np.log1p(R); e = e.sub(e.mean(axis=1), axis=0); l = e.fillna(0).cumsum(); z = (l - l.rolling(252).mean().shift(1)) / l.rolling(252).std().shift(1); W.append(z.where(R.notna() & (R.notna().rolling(252).mean() > .95)))
        if cobertura: m = serie(etf).reindex(R.index); be = R.rolling(252, min_periods=200).cov(m).div(m.rolling(252, min_periods=200).var(), axis=0).shift(2); e = R.sub(be.mul(m, axis=0))
        E.append(e)
    E, W = pd.concat(E, axis=1).sort_index(), pd.concat(W, axis=1).sort_index(); return ent(E.index), E, W, [len(x.columns) for x in (E,)]


f, E, W, n = fondos(False); w = W.to_numpy(); e = E.fillna(0).to_numpy(); q = {"fondos": n[0]}; H = posiciones(w, 2., .5, 60, vender=False)
q["réplica, 2 desvíos, comprar"] = {**medir(H, e, .002, f, rng, 200), "adverso": medir(H, e, .004, f)["neto"], "por tramo": [{a: medir(H, e, .002, f, filtro=(f >= x) & (f < y)).get(a) for a in ("ops", "neto", "t")} for x, y in ((0, 20110101), (20110101, 20190101), (20190101, 20261001))]}
q["réplica, también vender"] = medir(posiciones(w, 2., .5, 60), e, .002, f); sep = np.searchsorted(np.cumsum([sum(s in N or s in V for s in g) for g in GRUPOS]), np.arange(w.shape[1]), side="right"); q["por grupo"] = {a: {x: medir(H[:, sep == j], e[:, sep == j], .002, f).get(x) for x in ("ops", "bruto", "neto", "t")} for j, a in enumerate(("municipales", "renta fija", "acciones"))}
k = es_desc(f); dk = np.diff(H, axis=0, prepend=0); ganancia = []
for j in range(H.shape[1]):
    i = np.flatnonzero(dk[:, j] > 0); ganancia += [(H[a:a + 62, j] * e[a:a + 62, j] * k[a:a + 62])[:np.argmin(np.r_[H[a:a + 62, j], 0] > 0)].sum() for a in i if k[a]]
ganancia = np.sort(ganancia); q["sin las 10 mejores, neto %"] = round((ganancia[:-10].mean() - .002) * 100, 3); q["mediana por operación, bruto %"] = round(float(np.median(ganancia)) * 100, 3)
_, E2, _, _ = fondos(True); e2 = E2.reindex(columns=E.columns).fillna(0).to_numpy(); u = f >= 20081101; q["cubierto con fondo índice, desde 2008-11"] = medir(H, e2, .0025, f, rng, 200, filtro=u)
c = (H * e2).sum(1) - np.abs(dk).sum(1) * .00125; a = np.maximum(H.sum(1), 10); p = c / a; M = pd.Series(p[k & u]).groupby(f[k & u] // 100).sum(); q["cartera cubierta, tope 10 % por fondo"] = {"anual %": round(M.mean() * 1200, 1), "sharpe": round(float(M.mean() / M.std(ddof=1) * 12 ** .5), 2), "peor mes %": round(M.min() * 100, 1), "meses": len(M), "fondos a la vez": round(float(H.sum(1)[k & u].mean()), 1), "por año %": {int(y): round(v * 100, 1) for y, v in M.groupby(M.index // 100).sum().items()}}
# sólo municipales, el único grupo de fondos de verdad parecidos: los no vistos y, aparte, los 19 de la primera medición
V1 = "NVG NAD NEA NZF VMO NAC MQY MYI KTF VKQ IQI MHD PML PMO MFM MMD NUV NMZ EVN".split(); R = pd.DataFrame({s: pd.concat([V0[s].set_index("Date").Close.pct_change().loc[:"2016-01-04"] if s in V0 else pd.Series(dtype=float), D["usa_stocks/" + s].drop_duplicates("date").set_index("date").c.astype(float).pct_change().loc["2016-01-05":]]) for s in V1}).sort_index(); R = R.where(R.abs() < .6); R = R[R.index >= "2005-03-01"]
ev = np.log1p(R); ev = ev.sub(ev.mean(axis=1), axis=0); l = ev.fillna(0).cumsum(); z1 = ((l - l.rolling(252).mean().shift(1)) / l.rolling(252).std().shift(1)).where(R.notna() & (R.notna().rolling(252).mean() > .95)).to_numpy()
for n, zz, x, ff in (("no vistos", w[:, sep == 0], e[:, sep == 0], f), ("los 19 de antes", z1, ev.fillna(0).to_numpy(), ent(R.index))):
    for lado, vende in (("comprar", False), ("comprar y vender", True)): h = posiciones(zz, 2., .5, 60, vender=vende); q[f"municipales {n}, {lado}"] = {**medir(h, x, .002, ff, rng, 200), "adverso": medir(h, x, .004, ff)["neto"], "por tramo": [{a: medir(h, x, .002, ff, filtro=(ff >= i) & (ff < j)).get(a) for a in ("ops", "neto", "t")} for i, j in ((0, 20110101), (20110101, 20190101), (20190101, 20261001))]}


def cartera(f, Z, X, costo, tope=.25):
    """Partes iguales entre los avisos del día, hasta `tope` por ADR: un dólar repartido. Devuelve lo ganado por día DESC."""
    H = np.zeros_like(Z); H[1:] = np.where(Z >= .02, 1., np.where(Z <= -.02, -1., 0.))[:-1]; W = H * np.minimum(1 / np.maximum(np.abs(H).sum(1, keepdims=True), 1), tope); W = W - W.sum(1, keepdims=True) / W.shape[1]; k = es_desc(f); cruza = np.abs(np.diff(W, axis=0, prepend=0)).sum(1); return pd.Series(((W * X).sum(1) - cruza * costo / 2)[k], index=f[k]), float((np.abs(H).sum(1) > 0)[k].mean())


a0, a1 = adr(True), adr(False); q2 = S["ADR"]
for costo in (.0005, .001, .002, .004):
    y = pd.concat([(c0 := cartera(*a0[:3], costo)[0])[c0.index < 20160101], cartera(*a1[:3], costo)[0]]); M = y.groupby(y.index // 100).sum(); an = M.groupby(M.index // 100).sum(); q2[f"cartera, costo {costo * 100:.2f} % por vuelta"] = {"anual % de días DESC": round(y.mean() * 25200, 1), "sharpe": round(float(M.mean() / M.std(ddof=1) * 12 ** .5), 2), "peor mes %": round(M.min() * 100, 1), "meses": len(M), "años a favor": f"{int((an > 0).sum())} de {len(an)}", "por año %": {int(i): round(v * 100, 1) for i, v in an.items()}}
f, Z, X, _, _ = a1; ver = np.array([pd.Timestamp(str(x)).tz_localize("America/New_York").utcoffset().total_seconds() == -14400 for x in f]); q2["desde 2020, verano e invierno de EE. UU."] = [cuenta(f, Z, X, (f >= 20200101) & v) for v in (ver, ~ver)]; q2["por año, bruto por operación"] = {int(a): [(c := cuenta(f, Z, X, f // 10000 == a))["ops"], c["bruto"]] for a in range(2016, 2027)}
S["fondos cerrados"] = q; Path(sys.argv[3]).write_text(json.dumps(S, indent=1, ensure_ascii=False, default=float))
for a, b in S.items():
    print("==", a)
    for n, v in b.items(): print("  ", n, json.dumps(v, ensure_ascii=False, default=float))
