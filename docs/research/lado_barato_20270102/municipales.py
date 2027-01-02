"""Fondos cerrados municipales: la regla de 2 desvíos como cartera operable. Sólo DESC. Uso: python municipales.py <copia de Kaggle> <rep.pkl> <salida.json>. K68: sin futuros."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from bajar_fondos import GRUPOS

from edgelab.holdout import a5_bloque
from edgelab.sdk.acciones_ar import de_kaggle
from edgelab.sdk.desvio import medir, posiciones

D, V0 = de_kaggle(sys.argv[1]); R0 = pd.read_pickle(sys.argv[2]); N, V = R0["nuevo"], R0["viejo"]; ANTES = "NVG NAD NEA NZF VMO NAC MQY MYI KTF VKQ IQI MHD PML PMO MFM MMD NUV NMZ EVN".split(); TODOS = list(dict.fromkeys(ANTES + GRUPOS[0])); rng = np.random.default_rng(13)


def serie(s):
    a = next((x[s] for x in (V, V0) if s in x), None); b = N[s] if s in N else D["usa_stocks/" + s].drop_duplicates("date").set_index("date").c.astype(float) if "usa_stocks/" + s in D else None
    x = pd.concat([y for y in (a.drop_duplicates("Date").set_index("Date").Close.astype(float).pct_change().loc[:"2016-01-04"] if a is not None else None, b.pct_change().loc["2016-01-05":] if b is not None else None) if y is not None]); return x.where(x.abs() < .6)


R = pd.DataFrame({s: serie(s) for s in TODOS if s in N or s in V or s in V0 or "usa_stocks/" + s in D}).sort_index(); R = R[(R.index >= "2005-03-01") & (R.notna().sum(axis=1) >= 10)]; f = R.index.str.replace("-", "").astype(int).to_numpy(); k = np.array([a5_bloque(int(x)) == "DESC" for x in f]); mub = serie("MUB").reindex(R.index); q = {"fondos": R.shape[1], "vivos hoy": int(R.iloc[-5:].notna().any().sum())}


def zeta(R, n=252):
    e = np.log1p(R); e = e.sub(e.mean(axis=1), axis=0); l = e.fillna(0).cumsum(); return e.fillna(0).to_numpy(), ((l - l.rolling(n).mean().shift(1)) / l.rolling(n).std().shift(1)).where(R.notna() & (R.notna().rolling(n).mean() > .95)).to_numpy()


e, z = zeta(R); M = lambda y: pd.Series(y[k & u]).groupby(f[k & u] // 100).sum()
def resumen(y):
    m = M(y); a = m.groupby(m.index // 100).sum(); return {"anual %": round(m.mean() * 1200, 1), "sharpe": round(float(m.mean() / m.std(ddof=1) * 12 ** .5), 2), "t": round(float(m.mean() / m.std(ddof=1) * len(m) ** .5), 2), "meses": len(m), "peor mes %": round(m.min() * 100, 1), "años a favor": f"{int((a > 0).sum())} de {len(a)}", "por año %": {int(i): round(v * 100, 1) for i, v in a.items()}}


u = f > 0
for n, kw in (("todos, comprar y vender", {}), ("esperando dos ruedas", {"espera": 2}), ("esperando cinco ruedas", {"espera": 5}), ("sólo comprar", {"vender": False})): q[n] = {**medir(posiciones(z, 2., .5, 60, **kw), e, .002, f, rng, 200), "adverso": medir(posiciones(z, 2., .5, 60, **kw), e, .004, f)["neto"]}
X = R.fillna(0).to_numpy()
# A. 100 dólares comprados y 100 vendidos entre fondos reales (sin restar el promedio del grupo); tope 10 % por fondo
H = posiciones(z, 2., .5, 60); hay = R.notna().to_numpy(); H = H * hay; largo, corto = np.maximum(H, 0), np.maximum(-H, 0); w = np.minimum(largo / np.maximum(largo.sum(1, keepdims=True), 1), .1), np.minimum(corto / np.maximum(corto.sum(1, keepdims=True), 1), .1); lado = np.minimum(w[0].sum(1), w[1].sum(1))[:, None]; W = w[0] / np.maximum(w[0].sum(1, keepdims=True), 1e-9) * lado - w[1] / np.maximum(w[1].sum(1, keepdims=True), 1e-9) * lado
for costo, alq in ((.002, .03), (.004, .06)): y = (W * X).sum(1) - np.abs(np.diff(W, axis=0, prepend=0)).sum(1) * costo / 2 - lado[:, 0] * alq / 252; q[f"comprados contra vendidos, costo {costo * 100:.1f} % y alquiler {alq * 100:.0f} %"] = resumen(y)
q["invertido de cada lado, promedio"] = round(float(lado[k].mean()), 2); q["rotación anual por lado"] = round(float(np.abs(np.diff(W, axis=0, prepend=0)).sum(1).mean() * 252 / 4), 1)
# B. sin vender fondos: los baratos, contra MUB con la misma plata, y contra el promedio de los municipales
u = f >= 20080901; L = largo * hay; w = np.minimum(L / np.maximum(L.sum(1, keepdims=True), 1), .1); p = w.sum(1); c = np.abs(np.diff(w, axis=0, prepend=0)).sum(1) * .001; m = mub.fillna(0).to_numpy(); prom = R.mean(axis=1).fillna(0).to_numpy()
q["sólo comprar los baratos, rinde"] = resumen((w * X).sum(1) - c); q["  lo mismo en MUB"] = resumen(p * m); q["  lo mismo en el promedio de municipales"] = resumen(p * prom)
g = pd.Series((w * X).sum(1) / np.maximum(p, 1e-9), index=R.index).where(p > 0); be = (R.mean(axis=1).rolling(252).cov(mub) / mub.rolling(252).var()).shift(2).to_numpy(); q["  cubierto con MUB"] = resumen(np.nan_to_num((w * X).sum(1) - c - p * be * m)); q["beta contra MUB"] = round(float(np.nanmean(be)), 2); q["baratos a la vez"] = round(float(L.sum(1)[k & u].mean()), 1)
u = f > 0; q["vecinas, neto y t"] = {f"{n} ruedas, {th} desvíos": [(r := medir(posiciones(zeta(R, n)[1], th, .5, 60), e, .002, f))["neto"], r["t"], r["ops"]] for n in (126, 252, 504) for th in (1.5, 2., 2.5)}
Path(sys.argv[3]).write_text(json.dumps(q, indent=1, ensure_ascii=False, default=float))
for a, b in q.items(): print(a, json.dumps(b, ensure_ascii=False, default=float))
