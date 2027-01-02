#!/usr/bin/env python3
"""Reversión de índices de EE. UU. sólo de día: cuándo la ventaja queda para la rueda, cómo entrar y cómo salir. Lista cerrada en LECTURA.md; sólo DESC.
Uso: INTA=<carpeta temporal> python medir.py"""
import importlib.util
import sys
from pathlib import Path

import numpy as np
import pandas as pd

AQUI = Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI.parent / "intradia_nuevas_indices_20261224")]
import base as B  # noqa: E402

_s = importlib.util.spec_from_file_location("devuelve", AQUI.parent / "devuelve_vs_panico_20261224/medir.py"); DV = importlib.util.module_from_spec(_s); _s.loader.exec_module(DV)
c0, c1, c10, c12 = B.col("09:31"), B.col("15:55"), B.col("10:00"), B.col("12:00")
hm = lambda m: f"{m // 60:02d}:{m % 60:02d}"


def estados(p):
    """Señales y estados por sesión; todo conocido antes de las 09:31 (VIX de apertura: antes de las 09:36)."""
    q = pd.DatetimeIndex(p.dt); ca, _, c = DV.caida(p); mi = DV.miedo(q); C, M = p.prev(ca), p.prev(mi)
    k = slice(B.col("09:30"), B.col("15:55")); h, l = np.nanmax(np.where(np.isfinite(p.H[:, k]), p.H[:, k], -1e9), 1), np.nanmin(np.where(np.isfinite(p.L[:, k]), p.L[:, k], 1e9), 1)
    ibs = p.prev(np.where(p.entera, (p.sig("15:55") - l) / (h - l), np.nan)); V = pd.read_parquet(B.ROOT / "data/m1nt8/cboe_volatility_daily.parquet", columns=["vix_open", "vix_close", "vix9d_close"]); V.index = V.index.astype("datetime64[ns]"); V = V[V.index < "2026-10-01"]
    r9 = V.vix9d_close / V.vix_close; cz = (r9 < 1) & (r9.shift() >= 1) & (r9.rolling(10).max() >= 1.1); id8 = cz.shift(1).rolling(3).max().reindex(q).to_numpy(float) == 1   # sesiones 1 a 3 tras el cruce
    cie = c; cp = p.prev(cie); ret = np.where(p.contig, cie - cp, np.nan) / p.atr; ra = p.prev(ret); a = p.sig("09:31"); g = (a - cp) / p.atr; fr = np.where(ra < 0, g / -ra, np.nan)
    v = p.prev(np.where(p.entera, (np.mean([p.sig(hm(b)) for b in range(945, 956)], 0) - np.mean([p.sig(hm(b)) for b in range(925, 936)], 0)) / p.atr, np.nan))
    rel = (V.vix_close / V.vix_close.rolling(10).mean()).shift(1).reindex(q).to_numpy(float); vb = (V.vix_open - V.vix_close.shift(1)).reindex(q).to_numpy(float); lo = p.prev(np.nanmin(p.L[:, :B.col("16:00")], 1))
    S = {"PANICO": (C >= 3) & (M >= 2), "PANICO_AMPLIO": (C >= 2) & (M >= 1), "IBS10": ibs < .1, "ID08": id8 & np.isfinite(cp)}
    E = {"todos": np.ones(p.n, bool), "hueco<-0,2": g < -.2, "hueco medio": np.abs(g) <= .2, "hueco>0,2": g > .2, "noche devolvio <1/2": fr < .5, "noche devolvio >=1/2": fr >= .5, "cierre cayo": v < -.14, "cierre no cayo": v >= -.14, "VIX>1,2": rel > 1.2, "VIX<=1,2": rel <= 1.2,
         "abre bajo minimo": a < lo, "abre sobre minimo": a >= lo, "VIX abre abajo": vb < 0, "VIX abre arriba": vb >= 0, "cierre cayo y noche <1/2": (v < -.14) & (fr < .5), "cierre cayo y noche >=1/2": (v < -.14) & (fr >= .5), "cierre cayo o VIX>1,2": (v < -.14) | (rel > 1.2)}
    return S, E, dict(g=g, fr=fr, v=v, rel=rel, C=C, M=M, ibs=ibs)


def ultimo(p, c): return p.Cf[:, c - 1].astype(float)


def salida(p, ent, pre, st=None, tp=None, fin=c1):
    """Resultado neto en ATR de comprar en la columna `ent` (vector, -1 = no entra) a `pre`. Stop y objetivo por velas de 1 minuto; si caen en la misma vela, vale el stop. Con stop pasado por un salto se sale en la apertura."""
    n = p.n; i = np.arange(n); O, H, L = p.O, p.H, p.L; fx = p.px(hm((fin + 1080) % 1440)); fx = np.where(np.isfinite(fx), fx, ultimo(p, fin)); val = fx - pre; cc = np.arange(1440)[None, :]; viva = (cc >= ent[:, None]) & (cc < fin) & (ent[:, None] >= 0); js = np.full(n, 9999)
    if st:
        s = pre - st * p.atr; hit = viva & (L <= s[:, None]); k = hit.any(1); js = np.where(k, hit.argmax(1), 9999); j = np.where(k, js, 0); op = np.where(j > ent, O[i, j], np.inf); val = np.where(k, np.fmin(s, op) - pre, val)
    if tp:
        s = pre + tp * p.atr; tick = p.tick; hit = viva & (cc > ent[:, None]) & (H >= (s + tick)[:, None]); k = hit.any(1); j = np.where(k, hit.argmax(1), 9999); val = np.where(j < js, tp * p.atr, val)
    ok = (ent >= 0) & np.isfinite(pre) & np.isfinite(val) & (p.atr > 0) & p.entera & ~p.emp
    return np.where(ok, (val - p.cost) / p.atr, np.nan)


def entradas(p):
    """Columna y precio de entrada de cada forma. El límite cuenta si el precio atraviesa un tick y se paga como el resto, con el costo entero."""
    n = p.n; fijo = lambda c: (np.where(np.isfinite(p.px(hm((c + 1080) % 1440))), c, -1), p.px(hm((c + 1080) % 1440))); E = {"09:31": fijo(c0), "09:36": fijo(c0 + 5), "10:00": fijo(c10)}; ap = p.px("09:31")
    for d in (.15, .25):
        lim = np.floor((ap - d * p.atr) / p.tick) * p.tick; hit = p.L[:, c0:c12] <= (lim - p.tick)[:, None]; k = hit.any(1); j = hit.argmax(1) + c0; E[f"limite {d}"] = (np.where(k, j, -1), np.fmin(lim, np.where(j > c0, p.O[np.arange(n), j], lim)))
    b = np.arange(c0 - 1, c1 - 29, 5); Ch, Cl, Cc = [np.stack([f(x[:, s:s + 5]) for s in b], 1) for x, f in ((np.where(np.isfinite(p.H), p.H, -1e9), lambda z: z.max(1)), (np.where(np.isfinite(p.L), p.L, 1e9), lambda z: z.min(1)), (p.Cf, lambda z: z[:, -1]))]
    baja = np.minimum.accumulate(Cl, 1) <= (ap - .25 * p.atr)[:, None]; g = np.zeros(Cc.shape, bool); g[:, 1:] = baja[:, 1:] & (Cc[:, 1:] > Ch[:, :-1]) & (Ch[:, :-1] > 0)
    top = np.nanmax(np.where(np.isfinite(p.H[:, c0 - 1:c10]), p.H[:, c0 - 1:c10], -1e9), 1); r = (Cc > top[:, None]) & (b[None, :] >= c10) & (top[:, None] > 0)
    for nom, x in (("giro", g), ("ruptura 30m", r)):
        x = x & (b[None, :] + 5 < c12 + 120); k = x.any(1); j = np.where(k, b[x.argmax(1)] + 5, 0); pr = p.O[np.arange(n), j]; pr = np.where(np.isfinite(pr), pr, p.O[np.arange(n), j + 1]).astype(float); E[nom] = (np.where(k & np.isfinite(pr), j, -1), pr)
    return E


FORMAS = ("limite 0.15", "limite 0.25", "giro", "10:00", "ruptura 30m"); SALIDAS = {"stop 0,5": (.5, None, c1), "stop 0,75": (.75, None, c1), "stop 1,0": (1., None, c1), "stop 0,75 obj 0,75": (.75, .75, c1), "stop 0,75 hasta 12:00": (.75, None, c12)}; TRES = ("todos", "cierre cayo", "noche devolvio <1/2")


def resultados(p):
    E = entradas(p); R = {"09:31": salida(p, *E["09:31"]), "09:36": salida(p, *E["09:36"])}
    for f in FORMAS: R[f] = salida(p, *E[f]); R[f + " | stop 0,75"] = salida(p, *E[f], st=.75)
    for n, (s, t, f) in SALIDAS.items(): R[n] = salida(p, *E["09:31"], st=s, tp=t, fin=f)
    R["18:05"] = salida(p, np.where(np.isfinite(p.px("18:05")), B.col("18:05"), -1), p.px("18:05")); R["18:05 a 09:31"] = salida(p, np.where(np.isfinite(p.px("18:05")), B.col("18:05"), -1), p.px("18:05"), fin=c0)
    return R


def variantes(S, E):
    """(nombre, máscara, resultado) de la lista cerrada A, B y C."""
    A = [(f"A|{s}|{e}|09:31", S[s] & E[e], "09:36" if "VIX abre" in e else "09:31") for s in S for e in E]
    return A + [(f"B|{s}|{e}|{r}", S[s] & E[e], r) for s in S for e in TRES for f in FORMAS for r in (f, f + " | stop 0,75")] + [(f"C|{s}|{e}|{r}", S[s] & E[e], r) for s in S for e in TRES for r in SALIDAS]


def cargar(syms):
    Q = {}
    for s in syms:
        p = B.P(s); p.tick = B.costos.tick_size(s); S, E, X = estados(p); Q[s] = dict(fe=p.fe, S=S, E=E, X=X, R=resultados(p), atr=p.atr, cost=p.cost); del p
    return Q


def apilar(Q, syms):
    F = np.unique(np.concatenate([Q[s]["fe"] for s in syms])); ix = {s: np.searchsorted(F, Q[s]["fe"]) for s in syms}; K = [(n, r) for n, _, r in variantes(Q[syms[0]]["S"], Q[syms[0]]["E"])]
    M = np.zeros((len(K), len(F), len(syms)), bool); Y = {r: np.full((len(F), len(syms)), np.nan) for r in Q[syms[0]]["R"]}
    for j, s in enumerate(syms):
        for i, (_, m, _r) in enumerate(variantes(Q[s]["S"], Q[s]["E"])): M[i, ix[s], j] = m
        for r in Y: Y[r][ix[s], j] = Q[s]["R"][r]
    return F, K, M, Y


def t_dia(m, y):
    """t de la suma por día: un día con cuatro índices es una sola apuesta."""
    ok = m & np.isfinite(y); d = np.where(ok, y, 0).sum(1)[ok.any(1)]; return d.mean() / d.std(ddof=1) * len(d) ** .5 if len(d) > 15 and d.std() > 0 else np.nan


def fila(F, m, y, base=None):
    ok = m & np.isfinite(y); i, j = np.nonzero(ok); v = y[ok]; n = len(v)
    if n < 20: return dict(n=n)
    f = F[i]; meses = np.unique(F // 100); s = pd.Series(v).groupby(f // 100).sum().reindex(meses, fill_value=0.); a = s.groupby(s.index // 100).sum(); Y = f // 10000; c = lambda k: round(float(v[k].mean()), 3) if k.sum() > 4 else np.nan; o = s.sort_values().iloc[:-3]
    r = dict(n=n, ops_mes=round(n / len(meses), 1), dias=len(np.unique(f)), neto=round(v.mean(), 3), t=round(t_dia(m, y), 2), Sh=round(s.mean() / s.std() * 12 ** .5, 2), Sh_sin3=round(o.mean() / o.std() * 12 ** .5, 2), hasta17=c(Y < 2018), d18=c(Y >= 2018), d22=c(Y >= 2022), par=c(Y % 2 == 0), impar=c(Y % 2 == 1), anios=f"{(a > 0).sum()}/{(a != 0).sum()}", peor=round(v.min(), 2), p_ind="/".join(f"{v[j == q].mean():+.2f}" if (j == q).any() else "-" for q in range(y.shape[1])))
    return r


def main():
    pd.set_option("display.width", 260); pd.set_option("display.max_rows", 999); pd.set_option("display.max_columns", 40); four = ("NQ", "ES", "YM", "RTY"); Q = cargar(four + ("EMD",)); (B.CACHE.parent / "i1").mkdir(exist_ok=True); pd.to_pickle(Q, B.CACHE.parent / "i1/Q.pkl"); F, K, M, Y = apilar(Q, four); T = pd.DataFrame([dict(v=n, **fila(F, M[i], Y[r])) for i, (n, r) in enumerate(K)])
    rng = np.random.default_rng(20261225); N = 1000; n = len(F); Z = np.full((N, len(K)), np.nan)                    # corre el calendario de señales y estados juntos, en círculo
    for b in range(N):
        d = int(rng.integers(20, n - 20)); Mb = np.roll(M, d, 1)
        for r in Y: k = [i for i, x in enumerate(K) if x[1] == r]; ok = Mb[k] & np.isfinite(Y[r]); x = np.where(ok, Y[r], 0).sum(2); a = ok.any(2); q = a.sum(1); mu = x.sum(1) / np.maximum(q, 1); sd = np.sqrt(((x - mu[:, None]) ** 2 * a).sum(1) / np.maximum(q - 1, 1)); Z[b, k] = np.where(q > 15, mu / np.where(sd > 0, sd, np.nan) * q ** .5, np.nan) if k else Z[b, k]
    t = T.t.to_numpy(float); T["p_azar"] = [(np.nanmean(Z[:, i] >= t[i]) if np.isfinite(t[i]) else np.nan) for i in range(len(K))]; mx = np.nanmax(Z, 1); T["p_corr"] = [(mx >= x).mean() if np.isfinite(x) else np.nan for x in t]
    T.round(4).to_csv(AQUI / "TABLA.csv", index=False); print(T[T.v.str.startswith("A")].drop(columns=["dias"]).to_string(index=False)); print("max t azar p50/p95", np.nanpercentile(mx, [50, 95]))
    print("BC mejores\n", T[~T.v.str.startswith("A")].sort_values("t", ascending=False).head(30).drop(columns=["dias"]).to_string(index=False))
    sw = []
    for s in ("PANICO", "PANICO_AMPLIO", "IBS10", "ID08"):
        i = [x[0] for x in K].index(f"A|{s}|todos|09:31"); sw += [dict(v=f"sesion 18:05|{s}", **fila(F, M[i], Y["18:05"])), dict(v=f"noche|{s}", **fila(F, M[i], Y["18:05 a 09:31"]))]
        if s[0] == "P":
            for e in ("cierre cayo", "noche devolvio <1/2"): m = M[[x[0] for x in K].index(f"A|{s}|{e}|09:31")]; sw.append(dict(v=f"D sigue a 09:31 si {e}|{s}", **fila(F, M[i], np.where(m, Y["18:05"], Y["18:05 a 09:31"]))))
    sw = pd.DataFrame(sw); sw.to_csv(AQUI / "SESION.csv", index=False); print(sw.to_string(index=False))


if __name__ == "__main__":
    main()
