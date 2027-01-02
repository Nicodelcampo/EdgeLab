"""Rotación entre acciones argentinas, sólo DESC. Uso: python medir.py <bolsa.parquet> <salida.json>. K68: sin futuros ni cambio de contrato; divisiones limpiadas en `sdk.acciones_ar`."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from edgelab.holdout import a5_bloque
from edgelab.sdk.acciones_ar import bajar, limpiar
from edgelab.sdk.tanda import exigir_subido

exigir_subido(Path(__file__).parent)
d = pd.read_parquet(sys.argv[1]); d = d[d.date >= "2001-01-01"]
C, V = d.pivot(index="date", columns="s", values="c"), d.pivot(index="date", columns="s", values="v")
dias = C.notna().sum(axis=1) >= 8; C, V = C[dias], V[dias]; td = C.index.str.replace("-", "").astype(int).to_numpy(); mes = td // 100
desc = np.array([a5_bloque(int(x)) == "DESC" for x in td]); primera = np.r_[True, mes[1:] != mes[:-1]]; M = np.unique(mes); M = M[M >= 200301]


def panel(R):
    """Por mes: las 20 más operadas, puntajes con datos hasta el último día del mes anterior y rendimiento de los días DESC desde el cierre de la primera rueda."""
    L = np.log1p(R.fillna(0.)).cumsum().to_numpy(); hay, plata = C.notna().to_numpy(), (C * V).fillna(0.).to_numpy(); r = R.fillna(0.).to_numpy(); q = []
    for m in M:
        i = int(np.searchsorted(mes, m)); a = i - 1; w = slice(max(0, i - 63), i); ok = (hay[w].mean(0) >= .8) & (hay[:max(1, i - 252)].any(0)); u = np.argsort(-np.where(ok, np.median(plata[w], 0), -1))[:20]; u = u[ok[u]]
        k = np.flatnonzero((mes == m) & desc & ~primera); q.append(dict(m=m, u=u, s={"6-1": L[a - 21, u] - L[a - 126, u], "12-1": L[a - 21, u] - L[a - 252, u], "3-0": L[a, u] - L[a - 63, u]}, r=np.prod(1 + r[k], 0) - 1 if len(k) >= 8 else None, k=k))
    return q


def correr(Q, cual, cada, costo, rng=None, cambios=None, n=5, salida=10):
    """Exceso neto mensual contra las 20 en partes iguales. Con `rng`, elige al azar cambiando la misma cantidad de acciones que la regla."""
    t, ex, neto, rot, fechas = [], [], [], [], []
    for j, x in enumerate(Q):
        o = [int(v) for v in x["u"][np.argsort(-x["s"][cual])]]; antes = list(t)
        if j % cada == 0 or not t:
            if rng is None: t = [v for v in t if v in o[:salida]]; t += [v for v in o if v not in t][:n - len(t)]
            else:
                fuera = [v for v in t if v not in o]; resto = [v for v in t if v in o]; rng.shuffle(resto); t = resto[max(0, cambios[j] - len(fuera)):]; libres = [v for v in o if v not in t]; rng.shuffle(libres); t += libres[:n - len(t)]
        c = len(set(t) - set(antes)); rot.append(c)
        if x["r"] is None: continue
        g = float(x["r"][t].mean()) - c / n * costo; neto.append(g); ex.append(g - float(x["r"][x["u"]].mean())); fechas.append(x["m"])
    return np.array(ex), np.array(neto), rot, np.array(fechas)


def t_de(x): return float(x.mean() / x.std(ddof=1) * len(x) ** .5)


Rl = limpiar(C); Q = panel(Rl); S = {}; base = {}
for cual in ("6-1", "12-1", "3-0"):
    for cada in (1, 3):
        e, g, rot, f = correr(Q, cual, cada, .014); e0, *_ = correr(Q, cual, cada, 0.); ea, *_ = correr(Q, cual, cada, .022); base[cual, cada] = (e, rot)
        tr = {n: [round(float(e[(f >= a) & (f < b)].mean()) * 100, 2), int(((f >= a) & (f < b)).sum())] for n, a, b in (("2003-10", 200301, 201101), ("2011-18", 201101, 201901), ("2019-26", 201901, 202701))}
        S[f"{cual}/{cada}m"] = dict(meses=len(e), bruto=round(e0.mean() * 100, 2), neto=round(e.mean() * 100, 2), t=round(t_de(e), 2), adverso=round(ea.mean() * 100, 2), sin5=round(np.sort(e)[:-5].mean() * 100, 2), cambios_mes=round(float(np.mean(rot[1:])), 2), tramos=tr)
rng = np.random.default_rng(7); az = np.array([[t_de(correr(Q, k, c, .014, rng, base[k, c][1])[0]) for k, c in base] for _ in range(400)])
p = base["6-1", 1][0]; S["azar"] = dict(p_principal=float((az[:, 0] >= t_de(p)).mean()), p_mejor_de_seis=float((az.max(1) >= max(t_de(v[0]) for v in base.values())).mean()), t_medio=round(float(az.mean()), 2))
Qs = panel(C.ffill().pct_change(fill_method=None)); S["sin_limpiar_6-1"] = round(t_de(correr(Qs, "6-1", 1, .014)[0]), 2)
# en dólares desde 2016, con el contado con liquidación de Galicia (10 acciones por ADR)
n = bajar("usa_stocks/GGAL").set_index("date").c.astype(float); ccl = (C.GGAL * 10 / n).reindex(C.index); ccl = ccl.where((ccl / ccl.rolling(5, center=True, min_periods=1).median() - 1).abs() < .15).ffill()
us = {}
for k, c in base:
    _, g, _, f = correr(Q, k, c, .014); h = []
    for x, y in zip(f, g):
        z = next(w for w in Q if w["m"] == x)["k"]
        if x >= 201602: h.append((1 + y) * ccl.iloc[z[0] - 1] / ccl.iloc[z[-1]] - 1)
    h = np.array(h); us[f"{k}/{c}m"] = [round(h.mean() * 100, 2), round(t_de(h), 2), round(float(h.mean() / h.std(ddof=1) * 12 ** .5), 2), len(h)]
h = np.array([(1 + x["r"][x["u"]].mean()) * ccl.iloc[x["k"][0] - 1] / ccl.iloc[x["k"][-1]] - 1 for x in Q if x["r"] is not None and x["m"] >= 201602]); us["las 20"] = [round(h.mean() * 100, 2), round(t_de(h), 2), round(float(h.mean() / h.std(ddof=1) * 12 ** .5), 2), len(h)]
S["dolares_desde_2016"] = us; S["ccl"] = {a: round(float(ccl.loc[:a].iloc[-1]), 1) for a in ("2016-06-30", "2019-08-30", "2023-12-28", "2025-12-30")}
Path(sys.argv[2]).write_text(json.dumps(S, indent=1, ensure_ascii=False)); print(json.dumps(S, ensure_ascii=False, indent=0))
