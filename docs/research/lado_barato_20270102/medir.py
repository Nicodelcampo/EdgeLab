"""Cinco ideas del lado barato, sólo DESC. Uso: python medir.py <carpeta de la copia de Kaggle> <salida.json>. K68: sin futuros."""
import concurrent.futures as cf
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from edgelab.holdout import a5_bloque
from edgelab.sdk.acciones_ar import bajar, de_kaggle, limpiar
from edgelab.sdk.desvio import medir, posiciones
from edgelab.sdk.tanda import exigir_subido

exigir_subido(Path(__file__).parent); D, V = de_kaggle(sys.argv[1]); S = {}; rng = np.random.default_rng(11)
LOCAL = "GGAL YPFD BMA PAMP BBAR CEPU TGSU2 TECO2 LOMA EDN SUPV CRES IRSA".split(); ADR = "GGAL YPF BMA PAM BBAR CEPU TGS TEO LOMA EDN SUPV CRESY IRS".split()


def tabla(claves, col="c"): return pd.DataFrame({n: D[k].drop_duplicates("date").set_index("date")[col].astype(float) for n, k in claves.items()}).sort_index()
def ent(i): return pd.Index(i).str.replace("-", "").astype(int).to_numpy()
def es_desc(f): return np.array([a5_bloque(int(x)) == "DESC" for x in f])


def larga(s):
    a = V[s].drop_duplicates("Date").set_index("Date").Close.astype(float).pct_change() if s in V else pd.Series(dtype=float, index=pd.Index([], dtype="str")); b = D["usa_stocks/" + s].drop_duplicates("date").set_index("date").c.astype(float).pct_change() if "usa_stocks/" + s in D else pd.Series(dtype=float, index=pd.Index([], dtype="str"))
    x = pd.concat([a[a.index < "2016-01-05"], b[b.index >= "2016-01-05"]]); return x.where(x.abs() < .6)


A, P, B = tabla({a: "stocks/" + a for a in LOCAL}), tabla({a: "stocks/" + a for a in LOCAL}, "o"), tabla({a: "usa_stocks/" + b for a, b in zip(LOCAL, ADR)}); NY = B.index
i = A.index.intersection(B.index); i = i[A.loc[i].notna().sum(axis=1) >= 5]; A1, P1, B1 = A.loc[i], P.loc[i], B.loc[i]; f = ent(i); k = es_desc(f); Ra, Rb = limpiar(A1), limpiar(B1)
d = np.log1p(Ra).fillna(0) - np.log1p(Rb).fillna(0); d = d.where(d.abs() < .25); d = d.sub(d.median(axis=1), axis=0).fillna(0.); L = d.cumsum(); Z = (L - L.rolling(20).median().shift(1)).where(A1.notna() & B1.notna()).to_numpy(); X = Rb.sub(Rb.mean(axis=1), axis=0).fillna(0.).to_numpy()

# 1. ADR contra local, una rueda, en el mismo cierre (se calcula minutos antes) y esperando una
m = pd.to_datetime(i); ver = np.array([x.tz_localize("America/New_York").utcoffset().total_seconds() == -14400 for x in m]); grandes = [LOCAL.index(x) for x in ("GGAL", "YPFD", "BMA", "PAMP")]


def una(th, esp=0, lado=0):
    s = np.where(Z >= th, 1., np.where(Z <= -th, -1., 0.)); s = s if lado == 0 else np.where(s == lado, s, 0.); H = np.zeros_like(s); H[1 + esp:] = s[:-1 - esp]; return H


def una_rueda(H, filtro=None, cols=slice(None)):
    """Cada rueda es una operación entera, aunque el aviso siga al otro día."""
    q = k if filtro is None else k & filtro; h, x = H[q][:, cols], X[q][:, cols]; g = h * x; n = np.abs(h).sum()
    if n < 20: return {"ops": int(n)}
    mes = f[q] // 100; net = g.sum(1) - np.abs(h).sum(1) * .002; M = pd.Series(net).groupby(mes).sum(); return {"ops": int(n), "bruto": round(g.sum() / n * 100, 3), "neto": round(net.sum() / n * 100, 3), "adverso": round((g.sum() / n - .004) * 100, 3), "t": round(float(M.mean() / M.std(ddof=1) * len(M) ** .5), 2)}


q = {"principal 2 %": una_rueda(una(.02)), "1,5 %": una_rueda(una(.015)), "3 %": una_rueda(una(.03)), "sólo vender el caro": una_rueda(una(.02, lado=-1)), "sólo comprar el barato": una_rueda(una(.02, lado=1)), "esperando una rueda": una_rueda(una(.02, 1)), "los cuatro más operados": una_rueda(una(.02), cols=grandes), "verano de EE. UU.": una_rueda(una(.02), ver), "invierno de EE. UU.": una_rueda(una(.02), ~ver)}
q["por tramo"] = {n: una_rueda(una(.02), (f >= a) & (f < b)) for n, a, b in (("hasta 2019-08", 0, 20190901), ("cepo", 20190901, 20250415), ("desde 2025-04-15", 20250415, 20261001))}
acomp = np.where((np.abs(Z) < .01) & (np.abs(X) >= .02), -np.sign(X), 0.); H = np.zeros_like(acomp); H[1:] = acomp[:-1]; q["control: se movió 2 % y la local acompañó"] = una_rueda(H); solo = np.where((np.abs(Z) >= .02) & (np.sign(Z) == -np.sign(X)) & (np.abs(X) >= .02), -np.sign(X), 0.); H = np.zeros_like(solo); H[1:] = solo[:-1]; q["se movió 2 % y la local no acompañó"] = una_rueda(H)
h = una(.02); real = (h * X)[k].sum() / np.abs(h[k]).sum(); az = []
for _ in range(400): p = rng.permutation(len(LOCAL)); g = h[:, p]; az.append((g * X)[k].sum() / np.abs(g[k]).sum())
q["p_azar: el aviso de una puesto en otra"] = round(float((np.array(az) >= real).mean()), 3); S["1 ADR operado en Nueva York"] = q

# 2. Fondos cerrados en el extremo
G = ["NVG NAD NEA NZF VMO NAC MQY MYI KTF VKQ IQI MHD PML PMO MFM MMD NUV NMZ EVN", "PDI PTY GOF HYT BTZ PFN JFR EAD TEI AWF PCN PCM PFL PHK BGT FRA EFR HIO HIX MIN DSU", "ADX UTF BST GDV ETV ETY USA AOD GAB RQI RNP RVT GAM TY CET EXG EOS EOI ETG ETB BDJ BOE BGY CII GGT"]; E, W = [], []
for g in G:
    R = pd.DataFrame({s: larga(s) for s in g.split()}).sort_index(); R = R[R.index >= "2005-03-01"]; e = np.log1p(R); e = e.sub(e.mean(axis=1), axis=0); l = e.fillna(0).cumsum(); z = (l - l.rolling(252).mean().shift(1)) / l.rolling(252).std().shift(1); E.append(e); W.append(z.where(R.notna() & (R.notna().rolling(252).mean() > .95)))
E, W = pd.concat(E, axis=1).sort_index(), pd.concat(W, axis=1).sort_index(); ff = ent(E.index); e, w = E.fillna(0).to_numpy(), W.to_numpy(); q = {}
for n, th, v in (("principal 2 desvíos", 2., False), ("2,5", 2.5, False), ("3", 3., False), ("2, también vender", 2., True)):
    H = posiciones(w, th, .5, 60, vender=v); q[n] = {**medir(H, e, .002, ff, rng, 200), "adverso": medir(H, e, .004, ff)["neto"], "bruto por tramo": [medir(H, e, .002, ff, filtro=(ff >= a) & (ff < b)).get("bruto") for a, b in ((0, 20110101), (20110101, 20190101), (20190101, 20261001))]}
S["2 fondos cerrados en el extremo"] = q

# 3. Local muy atrasada, desde la apertura
ap = (P1 / A1.shift() - 1).where(lambda x: x.abs() < .3); Oc = (1 + Ra) / (1 + ap) - 1; Oc = Oc.sub(Oc.mean(axis=1), axis=0).to_numpy(); lo = Ra.sub(Ra.mean(axis=1), axis=0).to_numpy(); q = {}
for th in (.04, .06, .08):
    u = (Z <= -th) & ~(np.roll(Z, 1, 0) <= -th) & k[:, None]; t, j = np.nonzero(u); ok = t < len(f) - 4; t, j = t[ok], j[ok]; a = Oc[t + 1, j]; b = a + lo[t + 2, j] + lo[t + 3, j]
    for n, x in (("mismo día", a), ("dos ruedas más", b)):
        x = x[np.isfinite(x)]; q[f"{int(th * 100)} %, {n}"] = {"avisos": len(x), "bruto": round(x.mean() * 100, 2), "neto": round(x.mean() * 100 - 1.4, 2), "t_bruto": round(float(x.mean() / x.std(ddof=1) * len(x) ** .5), 2)}
g = B.pct_change(fill_method=None).mean(axis=1); cal = A.index[A.notna().sum(axis=1) >= 5]; oc = ((A / P) - 1).where(lambda x: x.abs() < .3).mean(axis=1); ev = []
for x, y in zip(cal[:-1], cal[1:]):
    c = NY[(NY > x) & (NY < y)]
    if len(c) and a5_bloque(int(y.replace("-", ""))) == "DESC" and y >= "2016-02-01" and abs(z := g[c].sum()) >= .02: ev.append(np.sign(z) * oc[y])
ev = np.array(ev); q["después de feriado, ADR 2 % o más"] = {"avisos": len(ev), "bruto": round(float(np.nanmean(ev)) * 100, 2), "neto": round(float(np.nanmean(ev)) * 100 - 1.4, 2), "t_bruto": round(float(np.nanmean(ev) / np.nanstd(ev, ddof=1) * len(ev) ** .5), 2)}; S["3 local atrasada desde la apertura"] = q

# 4. Dólar de cada bono
bo = "GD30 AL30 GD35 AL35 GD38 AE38 GD41".split()
with cf.ThreadPoolExecutor(4) as ex: dol = dict(zip(bo, ex.map(lambda b: bajar(f"bonds/{b}D").drop_duplicates("date").set_index("date").c.astype(float), bo)))
pe = tabla({b: "bonds/" + b for b in bo if "bonds/" + b in D}); u = np.log(pe / pd.DataFrame(dol)).dropna(thresh=5); u = u.sub(u.median(axis=1), axis=0); u = u.where(u.abs() < .15); fb = ent(u.index); R = u.ffill().diff().fillna(0.).to_numpy(); q = {"desvío típico %": round(float(u.abs().stack().median()) * 100, 2), "desde 2025-04-15 %": round(float(u[u.index >= "2025-04-15"].abs().stack().median()) * 100, 2)}
for n, th in (("principal 1 %", .01), ("2 %", .02)): H = posiciones(u.to_numpy(), th, .002, 10); q[n] = {**medir(H, R, .0072, fb, rng), "bruto sin cepo": medir(H, R, .0072, fb, filtro=fb >= 20250415).get("bruto")}
S["4 dólar de cada bono"] = q

# 5. Estar o no en el país
q = {}
for pais, g in (("Argentina", "GGAL YPF BMA PAM BBAR TGS TEO EDN CRESY IRS SUPV CEPU LOMA"), ("Brasil (réplica)", "VALE PBR ITUB BBD BSBR ABEV GGB SID CIG SBS UGP VIV BAK")):
    R = pd.DataFrame({s: larga(s) for s in g.split()}).sort_index(); R = R[R.notna().sum(axis=1) >= 5]; r = R.mean(axis=1); l = (1 + r).cumprod(); fp = ent(R.index); kk = es_desc(fp)
    for n in (100, 50, 200):
        s = (l > l.rolling(n).mean()).astype(float).where(l.rolling(n).mean().notna(), 0.).shift(2).fillna(0.).to_numpy(); ex = s[kk].mean(); x = r.fillna(0).to_numpy(); c = np.abs(np.diff(s, prepend=0)) * .001; y = ((s - ex) * x - c)[kk]; M = pd.Series(y).groupby(fp[kk] // 100).sum(); az = [float(((np.roll(s, j) - ex) * x)[kk].mean()) for j in rng.integers(250, len(s) - 250, 400)]
        q[f"{pais}, {n} ruedas"] = {"desde": str(R.index[0]), "exposición": round(float(ex), 2), "ventaja anual %": round(y.mean() * 25200, 1), "t": round(float(M.mean() / M.std(ddof=1) * len(M) ** .5), 2), "p_azar": round(float((np.array(az) >= ((s - ex) * x)[kk].mean()).mean()), 3), "cambios por año": round(float(np.abs(np.diff(s)).sum() / len(s) * 252), 1), "por tramo %": [round(float(y[(fp[kk] >= a) & (fp[kk] < b)].mean() * 25200), 1) for a, b in ((0, 20110101), (20110101, 20190101), (20190101, 20261001))]}
S["5 estar o no en el país"] = q
Path(sys.argv[2]).write_text(json.dumps(S, indent=1, ensure_ascii=False, default=float))
for a, b in S.items():
    print("==", a)
    for n, v in b.items(): print("  ", n, json.dumps(v, ensure_ascii=False, default=float))
