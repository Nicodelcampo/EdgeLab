"""Ideas 3, 4 y 5: granos, fondos cerrados y pares de Brasil, sólo DESC. Uso: python medir_eeuu.py <seis.pkl> <viejo.pkl> <carpeta de futuros> <salida.json>. K68: el futuro continuo público pega contratos sin ajustar; se borran las ruedas del cambio."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from edgelab.holdout import a5_bloque
from edgelab.sdk.desvio import medir, posiciones
from edgelab.sdk.tanda import exigir_subido

exigir_subido(Path(__file__).parent)
D, V = pd.read_pickle(sys.argv[1]), pd.read_pickle(sys.argv[2]); S = {}


def rend(s):
    """Rendimiento diario ajustado: archivo público hasta 2015, data912 desde 2016 (en los 469 días en común coinciden)."""
    q = []
    if s in V: a = V[s].drop_duplicates("Date").set_index("Date").Close.astype(float).pct_change(); q.append(a[a.index < "2016-01-05"])
    if "usa_stocks/" + s in D: b = D["usa_stocks/" + s].drop_duplicates("date").set_index("date").c.astype(float).pct_change(); q.append(b[b.index >= "2016-01-05"])
    x = pd.concat(q); return x.where(x.abs() < .6) if len(q) else x


def fechas(R): return R.index.str.replace("-", "").astype(int).to_numpy()


def tramos(H, R, costo, f): return {n: {k: v for k, v in medir(H, R, costo, f, filtro=(f >= a) & (f < b)).items() if k in ("ops", "bruto", "neto", "t")} for n, a, b in (("2001-10", 0, 20110101), ("2011-18", 20110101, 20190101), ("2019-26", 20190101, 20261001))}


def granos():
    R = {}
    for n, e, meses in (("Corn", "CORN", (3, 5, 7, 9, 12)), ("Soybean", "SOYB", (1, 3, 5, 7, 8, 9, 11)), ("Wheat", "WEAT", (3, 5, 7, 9, 12))):
        a = pd.read_csv(f"{sys.argv[3]}/{n}.csv").dropna().drop_duplicates("Date").set_index("Date").Close.pct_change(); g = pd.to_datetime(a.index); a = a.where(~(g.month.isin(meses) & (g.day >= 12) & (g.day <= 18))); b = rend(e); R[n] = pd.concat([a[a.index < "2016-01-05"], b[b.index >= "2016-01-05"]])
    R = pd.DataFrame(R).sort_index(); R = R[R.index >= "2001-01-01"]; f = fechas(R); md = f % 10000; H = np.zeros(R.shape)
    for j in (0, 1): H[(md >= 616) & (md <= 930), j] = -1.; H[(md >= 1001) & (md <= 1231), j] = 1.
    H[(md >= 401) & (md <= 630), 2] = -1.; H[(md >= 701) & (md <= 930), 2] = 1.
    X = R.to_numpy(); rng = np.random.default_rng(3); q = {"principal": {**medir(H, X, .0015, f, rng), "adverso": medir(H, X, .004, f)["neto"], "tramos": tramos(H, X, .0015, f)}}
    for n, h in (("sólo vender antes de la cosecha", np.minimum(H, 0)), ("sólo comprar en la cosecha", np.maximum(H, 0))): q[n] = {**medir(h, X, .0015, f, rng), "tramos": tramos(h, X, .0015, f)}
    for j, n in enumerate(R): q[n] = medir(H[:, [j]], X[:, [j]], .0015, f, rng)
    y = pd.Series((np.nan_to_num(X) * H).sum(1) / 3, index=f // 10000)[[a5_bloque(int(x)) == "DESC" for x in f]]; y = y.groupby(level=0).sum(); q["por_anio"] = {"a favor": int((y > 0).sum()), "de": len(y), "media_pct": round(y.mean() * 100, 2), "t": round(float(y.mean() / y.std(ddof=1) * len(y) ** .5), 2)}
    return q


MUNI = "NVG NAD NEA NZF VMO NAC MQY MYI EAD KTF VKQ IQI MHD PML PMO MFM MMD NUV NMZ".split(); MUNI.remove("EAD")
RENTA = "PDI PTY GOF HYT BTZ PFN JFR EAD TEI AWF PCN PCM PFL PHK BGT FRA EFR EVN HIO HIX MIN DSU GGT".split(); RENTA.remove("EVN"); MUNI.append("EVN"); RENTA.remove("GGT")
ACC = "ADX UTF BST GDV ETV ETY USA AOD GAB RQI RNP RVT GAM TY CET EXG EOS EOI ETG ETB BDJ BOE BGY CII GGT".split()


def cerrados():
    R = pd.DataFrame({s: rend(s) for s in MUNI + RENTA + ACC}).sort_index(); R = R[R.notna().sum(axis=1) > 20]; f = fechas(R); g = np.array([0] * len(MUNI) + [1] * len(RENTA) + [2] * len(ACC)); X = R.to_numpy(); hay = np.isfinite(X); E = np.full(X.shape, np.nan)
    for k in range(3): E[:, g == k] = X[:, g == k] - np.nanmean(np.where(hay, X, np.nan)[:, g == k], 1, keepdims=True)
    L = np.nancumsum(E, 0); md, an = f % 10000, f // 10000; rng = np.random.default_rng(4); q = {"fondos": len(g), "desde": str(R.index[0])}; H = np.zeros(X.shape); azar = [np.zeros(X.shape) for _ in range(300)]
    for a in np.unique(an):
        i = np.flatnonzero((an == a) & (md <= 1219)); w = np.flatnonzero(((an == a) & (md >= 1222)) | ((an == a + 1) & (md <= 131)))
        if len(i) < 200 or not len(w): continue
        for k in range(3):
            c = np.flatnonzero((g == k) & (hay[i].mean(0) > .95)); n = max(1, round(len(c) * .2)); o = c[np.argsort(L[i[-1], c] - L[i[0], c])]; H[np.ix_(w, o[:n])] = 1. / n
            for z in azar: z[np.ix_(w, rng.choice(c, n, replace=False))] = 1. / n
    s = medir(H, E, .002, f); s["p_azar"] = round(float(np.mean([medir(z, E, .002, f)["bruto"] >= s["bruto"] for z in azar])), 3); en = pd.Series((np.nan_to_num(E) * H).sum(1) / 3, index=np.where(md > 600, an, an - 1)); en = en[(H.sum(1) > 0) & np.array([a5_bloque(int(x)) == "DESC" for x in f])].groupby(level=0).sum()
    q["principal diciembre y enero"] = {**s, "adverso": medir(H, E, .004, f)["neto"], "por_temporada_pct": {int(a): round(v * 100, 2) for a, v in en.items()}}
    for et, n in (("todo el año, 63 ruedas", 63), ("todo el año, 21 ruedas", 21)):
        H = np.zeros(X.shape); act = np.zeros(X.shape[1])
        for t in range(260, len(f) - 2):
            if t % 5 == 0:
                act = np.zeros(X.shape[1])
                for k in range(3): c = np.flatnonzero((g == k) & (hay[t - 62:t + 1].mean(0) > .95)); m = max(1, round(len(c) * .2)); act[c[np.argsort(L[t, c] - L[t - n, c])[:m]]] = 1. / m
            H[t + 2] = act
        q[et] = {**medir(H, E, .002, f, rng), "adverso": medir(H, E, .004, f)["neto"], "tramos": tramos(H, E, .002, f)}
    return q


def brasil():
    N = "VALE PBR PBR-A ITUB BBD BBDO BSBR ABEV GGB SID CIG SBS UGP VIV TIMB BAK SUZ PAGS STNE XP NU EBR ELP BRFS ERJ".split(); R = pd.DataFrame({s: rend(s) for s in N if s in V or "usa_stocks/" + s in D}).sort_index(); R = R[R.notna().sum(axis=1) >= 8]; f = fechas(R); c = list(R); X = R.to_numpy(); L = np.log1p(np.nan_to_num(X)).cumsum(0); hay = np.isfinite(X); rng = np.random.default_rng(5); q = {"acciones": len(c), "desde": str(R.index[0])}

    def correr(th, fijos=None):
        h, r = [], []
        for t in range(252, len(f) - 20, 126):
            v = slice(t - 252, t); w = slice(t, min(t + 126, len(f))); ok = np.flatnonzero(hay[v].mean(0) > .97); P = L[v][:, ok]; par = [(i, j) for a, i in enumerate(ok) for j in ok[a + 1:]]
            if fijos: par = [(c.index(a), c.index(b)) for a, b in fijos if {c.index(a), c.index(b)} <= set(ok.tolist())]
            dist = [(((L[v][:, i] - L[t - 252, i]) - (L[v][:, j] - L[t - 252, j])) ** 2).sum() for i, j in par]
            for k in np.argsort(dist)[:20]:
                i, j = par[k]; s = L[v][:, i] - L[v][:, j]; z = ((L[w][:, i] - L[w][:, j]) - s.mean()) / s.std(); z[-2:] = np.nan; p = posiciones(z[:, None], th, 0., 126)[:, 0]; x = np.zeros(len(f)); y = np.zeros(len(f)); x[w] = p; y[w] = np.nan_to_num(X[w][:, i]) - np.nan_to_num(X[w][:, j]); h.append(x); r.append(y)
        return np.array(h).T, np.array(r).T
    for et, th, fj in (("principal 2 desvíos", 2., None), ("1,5", 1.5, None), ("2,5", 2.5, None), ("misma empresa", 2., (("PBR", "PBR-A"), ("BBD", "BBDO")))):
        H, Y = correr(th, fj); s = medir(H, Y, .003, f); k = np.array([a5_bloque(int(x)) == "DESC" for x in f]); az = [float(((H * rng.choice([-1., 1.], H.shape[1])) * Y).sum(1)[k].sum()) for _ in range(1000)]; s["p_azar"] = round(float((np.array(az) >= (H * Y).sum(1)[k].sum()).mean()), 3); q[et] = {**s, "adverso": medir(H, Y, .006, f)["neto"], "tramos": tramos(H, Y, .003, f)}
    return q


S["3 granos"] = granos(); S["4 fondos cerrados"] = cerrados(); S["5 pares de Brasil"] = brasil()
Path(sys.argv[4]).write_text(json.dumps(S, indent=1, ensure_ascii=False))
for a, b in S.items():
    print("==", a, {k: v for k, v in b.items() if not isinstance(v, dict)})
    for k, v in b.items():
        if isinstance(v, dict): print("  ", k, json.dumps(v, ensure_ascii=False))
