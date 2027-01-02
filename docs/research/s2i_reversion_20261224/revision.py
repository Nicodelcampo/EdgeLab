#!/usr/bin/env python3
"""Segunda vuelta, mirada después de TABLA.csv: ¿se sostiene lo mejor? Vecinos, controles, EMD, stop, elegir en una época y medir en la otra, y cuánto queda del swing. Sólo DESC.
Uso: INTA=<carpeta temporal> python revision.py (después de medir.py)"""
import numpy as np
import pandas as pd

import medir as D
from medir import B

four = ("NQ", "ES", "YM", "RTY"); H = {}; SW = []; rng = np.random.default_rng(7)
for s in four + ("EMD",):
    p = B.P(s); p.tick = B.costos.tick_size(s); S, E, X = D.estados(p); en = D.entradas(p); ap = p.px("09:31"); n = p.n; R = {}
    for d in (.10, .15, .20, .25, .35):
        lim = np.floor((ap - d * p.atr) / p.tick) * p.tick; hit = p.L[:, D.c0:D.c12] <= (lim - p.tick)[:, None]; k = hit.any(1); j = hit.argmax(1) + D.c0; e = (np.where(k, j, -1), np.fmin(lim, np.where(j > D.c0, p.O[np.arange(n), j], lim)))
        for st in ((None,) if d not in (.15, .25) else (None, .75, 1.)): R[f"lim{d}|{st}"] = D.salida(p, *e, st=st)
    for st in (None, .75, 1.): R[f"fijo|{st}"] = D.salida(p, *en["09:31"], st=st)
    no = (np.where(np.isfinite(p.px("18:05")), B.col("18:05"), -1), p.px("18:05"))
    for st in (None, 1., 1.5): R[f"ses|{st}"] = D.salida(p, *no, st=st); R[f"noc|{st}"] = D.salida(p, *no, st=st, fin=D.c0)
    H[s] = dict(fe=p.fe, S=S, E=E, X=X, R=R)
    _, ib, c = D.DV.caida(p); pos, g = D.DV.ibs_us2(p, ib, c); SW.append(dict(sym=s, swing_ATR_total=round(g.sum(), 1), dias_en_posicion=int(pos.sum()), entradas=int(((pos > 0) & (np.r_[0, pos[:-1]] == 0)).sum()))); del p
F = np.unique(np.concatenate([H[s]["fe"] for s in H])); W = lambda f, sy, fill: (lambda A: A)(np.stack([pd.Series(f(H[s]), H[s]["fe"]).reindex(F, fill_value=fill).to_numpy() for s in sy], 1)); out = []
IB, PA, PN = (lambda h: h["S"]["IBS10"]), (lambda h: h["S"]["PANICO_AMPLIO"]), (lambda h: h["S"]["PANICO"]); UN = lambda h: IB(h) | PA(h); cay = lambda u: (lambda h: h["X"]["v"] < -u)
def poner(nom, m, r, sy=four): M, Y = W(m, sy, False), W(lambda h: h["R"][r], sy, np.nan); out.append(dict(v=nom, **D.fila(F, M, Y))); return M, Y
for e in ("fijo", "lim0.15", "lim0.25"):
    for st in (None, .75, 1.):
        poner(f"UNION cierre cayo|{e}|{st}", lambda h: UN(h) & cay(.14)(h), f"{e}|{st}"); 
        if st != .75: poner(f"IBS10 cierre cayo|{e}|{st}", lambda h: IB(h) & cay(.14)(h), f"{e}|{st}")
    poner(f"control: cierre cayo SIN señal|{e}", lambda h: ~UN(h) & cay(.14)(h), f"{e}|None"); poner(f"control: UNION, cierre no cayo|{e}", lambda h: UN(h) & ~cay(.14)(h), f"{e}|None"); poner(f"control: sin señal ni cierre|{e}", lambda h: ~UN(h) & ~cay(.14)(h), f"{e}|None")
    poner(f"EMD: UNION cierre cayo|{e}", lambda h: UN(h) & cay(.14)(h), f"{e}|None", ("EMD",)); poner(f"EMD: IBS10 cierre cayo|{e}", lambda h: IB(h) & cay(.14)(h), f"{e}|None", ("EMD",))
for n, s in (("IBS10", IB), ("UNION", UN)):
    for u in (.08, .11, .14, .20):
        for d in ("fijo", "lim0.1", "lim0.15", "lim0.2", "lim0.25", "lim0.35"): poner(f"meseta {n}|u{u}|{d}", lambda h: s(h) & cay(u)(h), f"{d}|None")
T = pd.DataFrame(out).drop_duplicates("v"); pd.set_option("display.width", 260); pd.set_option("display.max_rows", 999); pd.set_option("display.max_columns", 40); print(T.to_string(index=False)); T.to_csv(D.AQUI / "REVISION.csv", index=False)
print("\n== por oportunidad: límite contra entrada fija (0 si no entra), suma por día")
for n, s in (("IBS10", IB), ("UNION", UN), ("PANICO", PN)):
    M = W(lambda h: s(h) & cay(.14)(h), four, False); f = W(lambda h: h["R"]["fijo|None"], four, np.nan); 
    for d in ("lim0.15|None", "lim0.25|None"):
        y = W(lambda h: h["R"][d], four, np.nan); ok = M & np.isfinite(f); x = (np.nan_to_num(y) - np.nan_to_num(f)) * ok; q = x.sum(1)[ok.any(1)]; print(n, d, "fijo por señal", round(f[ok].mean(), 3), "límite por señal", round(np.nan_to_num(y)[ok].mean(), 3), "t dif", round(q.mean() / q.std(ddof=1) * len(q) ** .5, 2), "no llenó", round((~np.isfinite(y[ok])).mean(), 2), "fijo en los no llenados", round(f[ok & ~np.isfinite(y)].mean(), 3), "fijo en los llenados", round(f[ok & np.isfinite(y)].mean(), 3))
print("\n== sesión CME con stop (toda PÁNICO)"); M = W(PN, four, False); A = []
for st in (None, 1., 1.5):
    a, b = W(lambda h: h["R"][f"ses|{st}"], four, np.nan), W(lambda h: h["R"][f"noc|{st}"], four, np.nan)
    for n, m in (("sigue siempre", None), ("sigue si cierre cayo", cay(.14)), ("sigue si noche<1/2", lambda h: h["X"]["fr"] < .5)): A.append(dict(v=f"{n}|stop {st}", **D.fila(F, M, a if m is None else np.where(W(m, four, False), a, b))))
A = pd.DataFrame(A); print(A.to_string(index=False)); A.to_csv(D.AQUI / "SESION_STOP.csv", index=False)
print("\n== elegir la mejor de 248 en una época y medirla en la otra"); Q = pd.read_pickle(B.CACHE.parent / "i1/Q.pkl"); F2, K, M2, Y2 = D.apilar(Q, four)
for nom, a in (("elige hasta 2017", F2 < 20180000), ("elige 2018+", F2 >= 20180000), ("elige años pares", F2 // 10000 % 2 == 0), ("elige años impares", F2 // 10000 % 2 == 1)):
    t = np.array([D.t_dia(M2[i][a], Y2[r][a]) for i, (_, r) in enumerate(K)]); o = np.argsort(-np.nan_to_num(t, nan=-9))[:5]
    for i in o: y = Y2[K[i][1]][~a]; m = M2[i][~a]; print(nom, "|", K[i][0], "t", round(t[i], 2), "-> afuera neto", round(np.nanmean(y[m]), 3), "t", round(D.t_dia(m, y), 2))
print("\nswing", SW)
for n, s in (("PANICO", PN), ("IBS10", IB)):
    M = W(s, four, False); Mc = W(lambda h: s(h) & cay(.14)(h), four, False); tot = lambda m, r: round(float(np.nansum(W(lambda h: h["R"][r], four, np.nan)[m])), 1); print(n, "ATR netos totales: sesión", tot(M, "ses|None"), "día", tot(M, "fijo|None"), "día cierre cayó", tot(Mc, "fijo|None"), "límite 0,25", tot(Mc, "lim0.25|None"), "límite 0,25 stop 1", tot(Mc, "lim0.25|1.0"), "stop 0,75", tot(Mc, "lim0.25|0.75"))
M = {n: W(lambda h: s(h) & cay(.14)(h), four, False) for n, s in (("IBS10", IB), ("AMPLIO", PA), ("PANICO", PN))}; print("solape IBS10 con PÁNICO AMPLIO:", round((M["IBS10"] & M["AMPLIO"]).sum() / M["IBS10"].sum(), 2), "con PÁNICO:", round((M["IBS10"] & M["PANICO"]).sum() / M["IBS10"].sum(), 2))
print("\n== verificación: misma regla con el medidor común (base.ops), costo de micro y costo doble; diferencia entre estados"); L = []; mic = dict(NQ="MNQ", ES="MES", YM="MYM", RTY="M2K")
for s in four:
    p = B.P(s); h = H[s]; m = UN(h) & cay(.14)(h); x = B.ops(p, m * 1., "09:31", "15:55"); cm = B.costos.friccion_rt_puntos(mic[s], "base"); at = p.atr[np.searchsorted(p.fe, x.f)]; L.append(x.assign(micro=x.bruto - cm / at, doble=x.neto - p.cost / at)); del p
L = pd.concat(L); d = L.groupby("f")[["bruto", "neto", "micro", "doble"]].sum(); print("ops", len(L), L[["bruto", "neto", "micro", "doble", "pbb", "pb"]].mean().round(3).to_dict(), "t por día", (d.mean() / d.std() * len(d) ** .5).round(2).to_dict(), "sin los 10 mejores días", round(d.neto.sort_values().iloc[:-10].sum() / len(L), 3), "ops", L.groupby(L.f // 10000).neto.agg(["size", "mean"]).round(2).T.to_dict())
f = W(lambda h: h["R"]["fijo|None"], four, np.nan)
def media(m): ok = m & np.isfinite(f); q = np.where(ok, f, 0).sum(1)[ok.any(1)]; return f[ok].mean(), q, ok.sum()
def dif(a, b):
    x, qa, na = media(a); y, qb, nb = media(b); ea, eb = qa.std(ddof=1) * len(qa) ** .5 / na, qb.std(ddof=1) * len(qb) ** .5 / nb; return round(x - y, 3), "t", round((x - y) / (ea ** 2 + eb ** 2) ** .5, 2)
g = lambda u, c: W(lambda h: (UN(h) if u else ~UN(h)) & (cay(.14)(h) if c else ~cay(.14)(h) & np.isfinite(h["X"]["v"])), four, False)
print("con señal, cierre cayó contra no cayó", dif(g(1, 1), g(1, 0)), "| cierre cayó, con señal contra sin señal", dif(g(1, 1), g(0, 1)))
M = g(1, 1); t0 = D.t_dia(M, f); z = np.array([D.t_dia(np.roll(M, int(rng.integers(20, len(F) - 20)), 0), f) for _ in range(2000)]); print("placebo de calendario corrido: t", round(t0, 2), "p", (z >= t0).mean(), "media azar", round(np.mean([f[np.roll(M, int(k), 0) & np.isfinite(f)].mean() for k in rng.integers(20, len(F) - 20, 500)]), 3))
a, dv = W(lambda h: cay(.14)(h) & np.isfinite(h["X"]["v"]), four, False), W(lambda h: np.where(np.abs(h["X"]["v"]) > .14, 1., 0.), four, 0.) > 0; print("parte de las compras de DEVUELVE:", round((M & np.isfinite(f)).sum() / (a & np.isfinite(f)).sum(), 2), "de toda DEVUELVE:", round((M & np.isfinite(f)).sum() / (dv & np.isfinite(f)).sum(), 2)); print("swing", [(x["sym"], float(x["swing_ATR_total"])) for x in SW[:4]])
