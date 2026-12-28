"""Tres hechos con causas sumadas a pesos iguales. Uso: medir.py <matrices> [control]. Escribe PUNTAJES.csv y CAUSAS.csv."""
# RECORRIDO: arma las causas de la señal antes de entrar; las operaciones salen de `base.operar`.
# K68: ajusta — matrices sin el salto de contrato; la sesión del empalme y la siguiente no se operan.
import sys, time
from pathlib import Path
import numpy as np, pandas as pd
from edgelab.sdk import senales as Q
AQ = Path(__file__).resolve().parent; sys.path.insert(0, str(AQ.parent / "momentum_con_motivo_20261226"))
import base as B
GR = {s: g for g in (("ES", "NQ", "YM", "RTY", "EMD", "NKD"), B.METALES, B.ENERGIA, B.BONOS, B.DIVISAS) for s in g}
CIERRE = {**{s: 810 for s in B.METALES}, **{s: 870 for s in B.ENERGIA}, **{s: 900 for s in B.BONOS}}; CORTE = {"A": 4, "B 10:00": 5, "B 12:00": 5, "C": 3}
NOM = {"A": ["grande", "volumen", "cierre empujado", "extremo", "más que su grupo", "VIX alto", "sin devolver"], "B": ["lejos de lo operado", "volumen", "grupo igual", "45 min a favor", "ayer ida y vuelta", "VIX alto", "tendencia 20 d"], "C": ["dólar no explica", "metales no acompañan", "poco volumen", "S&P quieto"]}


def cargar(d): return {s: B.Mkt(s, d) for s in B.TODOS}


def llevar(M, N, x):
    """Serie de N llevada a las sesiones de M por fecha."""
    return pd.Series(x, index=N.ses).reindex(M.ses).to_numpy(float)


def vix(M):
    v = Q._cboe().vix_close.dropna(); r = v.rolling(250, min_periods=120).rank(pct=True); f = v.index.strftime("%Y%m%d").astype(int).to_numpy(); j = np.searchsorted(f, M.ses, side="left") - 1; return np.where(j >= 0, r.to_numpy()[np.maximum(j, 0)], np.nan)


def alto(x, q):
    s = np.zeros(len(x)); y = pd.Series(x[q]); s[np.flatnonzero(q)] = y > y.rolling(120, min_periods=60).quantile(2 / 3).shift(1); return s


def previos(D):
    """Por mercado: movimiento de cada sesión y precio de ayer, una sola vez."""
    P = {}
    for s, M in D.items(): c = M.p(960); ay = M.ayer(c); P[s] = dict(c=c, ay=ay, dia=(c - ay) / M.u)
    return P


def grupo_a(D, P, s):
    M = D[s]; x = P[s]["dia"]; h, l = M.rango(570, 960); V = np.asarray(M.V[:, 570 - B.M0:960 - B.M0], float).sum(1); k = CIERRE.get(s, 960); emp = (M.p(k) - M.p(k - 30)) / M.u; lugar = (P[s]["c"] - l) / np.maximum(h - l, 1e-9); g = np.sign(x)
    with np.errstate(all="ignore"): rel = V / M.ventana(np.where(V > 0, V, np.nan), 20, "median", 10); otros = np.nanmean([llevar(M, D[o], P[o]["dia"]) for o in GR[s] if o != s], 0)
    q = (np.abs(x) > .25) & np.isfinite(rel); X = [np.abs(x) > .75, alto(rel, q), g * emp > 0, np.where(g > 0, lugar > .8, lugar < .2), g * (x - otros) > .25]; X = [M.ayer(np.asarray(z, float)) for z in X]; x = M.ayer(x); g = np.sign(x); noche = g * (M.p(570) - P[s]["ay"]) / M.u
    return x, .25, -g, np.array([*X, vix(M) > .5, noche > -.1], float), 571, 955


def grupo_b(D, P, s, m):
    M = D[s]; w = slice(0, m - B.M0); x = (M.p(m) - P[s]["ay"]) / M.u; g = np.sign(x); V = np.asarray(M.V[:, w], float).sum(1); H, L, C = (np.asarray(z[:, w], float) for z in (M.H, M.L, M.C)); T = np.isfinite(C); a0 = ((np.abs((H + L + C) / 3 - M.p(m)[:, None]) <= .10 * M.u[:, None]) & T).sum(1) / np.maximum(T.sum(1), 1)
    with np.errstate(all="ignore"): rel = V / M.ventana(np.where(V > 0, V, np.nan), 20, "median", 10)
    q = (np.abs(x) > .3) & (T.sum(1) > 60); y = pd.Series(a0[q]); bajo = np.zeros(len(x)); bajo[np.flatnonzero(q)] = y < y.rolling(120, min_periods=60).quantile(1 / 3).shift(1); o = np.array([np.sign(llevar(M, D[z], (D[z].p(m) - P[z]["ay"]) / D[z].u)) for z in GR[s] if z != s]); h, l = M.rango(570, 960); ida = M.ayer((np.abs(P[s]["c"] - M.p(570)) / np.maximum(h - l, 1e-9) < .5).astype(float)); ten = M.ayer(M.ventana(P[s]["dia"], 20, "sum", 15, corre=0))
    return x, .3, g, np.array([bajo, rel > 1.25, (o == g).all(0), g * (M.p(m) - M.p(m - 45)) > 0, ida, vix(M) > .5, g * ten > 0], float), m + 1, 955


def grupo_c(D, P, s):
    M = D[s]; a, b = -354 - B.M0, -240 - B.M0; mov = lambda N: (np.asarray(N.F[:, a:b], float) - N.p(-354)[:, None]) / N.u[:, None]; Z = mov(M); t = np.abs(Z) > .2; hay = t.any(1); j = t.argmax(1); r = np.arange(len(j)); x = np.where(hay, Z[r, j], 0.); g = np.sign(x)
    def de(o): f = pd.Series(np.arange(len(D[o].ses)), index=D[o].ses).reindex(M.ses).to_numpy(float); ok = np.isfinite(f); y = np.full(len(j), np.nan); y[ok] = mov(D[o])[f[ok].astype(int), j[ok]]; return y
    cv = np.asarray(M.V[:, :b], float).cumsum(1)[r, a + j]; med = np.full(len(j), np.nan); CV = np.asarray(M.V[:, :b], float).cumsum(1)
    for i in np.flatnonzero(hay): med[i] = np.median(CV[max(0, i - 20):i, a + j[i]]) if i >= 10 else np.nan
    e, es = de("6E"), de("ES"); o = np.mean([de(z) for z in B.METALES if z != s], 0); return x, .1, -g, np.array([np.isfinite(e) & (g * e <= .1), np.isfinite(o) & (g * o < np.abs(x) / 2), cv < med, np.abs(es) < .1], float), j + a + B.M0 + 1, 120


def todos(D, P):
    for s in B.TODOS:
        yield "A", s, grupo_a(D, P, s); yield "B 10:00", s, grupo_b(D, P, s, 600); yield "B 12:00", s, grupo_b(D, P, s, 720)
        if s in B.METALES: yield "C", s, grupo_c(D, P, s)


def pendiente(T):
    """Bruto por punto de puntaje, dentro de cada mercado, con error por día."""
    x = T.p - T.groupby("sym").p.transform("mean"); y = T.b - T.groupby("sym").b.transform("mean"); b = (x * y).sum() / (x ** 2).sum(); e = (x * (y - b * x)).groupby(T.fecha).sum(); return b, b * (x ** 2).sum() / np.sqrt((e ** 2).sum())


def control(d):
    """Altera el futuro de unas sesiones en todos los mercados: ni el hecho ni las causas de esa sesión pueden moverse."""
    D = cargar(d); P = previos(D); A = {(n, s): r for n, s, r in todos(D, P)}; n = mal = 0
    for g, m in (("A", 570), ("B 10:00", 600), ("B 12:00", 720), ("C", -240)):
        E = cargar(d); f = D["ES"].ses[300::int(sys.argv[3]) if len(sys.argv) > 3 else 1300]
        for M in E.values():
            i = np.flatnonzero(np.isin(M.ses, f))
            for k in "OHLCVF": z = np.array(getattr(M, k)); z[i, m - B.M0:] *= 1.3 if k != "V" else 9; setattr(M, k, z)
        PE = previos(E)
        for s in (B.METALES if g == "C" else B.TODOS):
            r = grupo_a(E, PE, s) if g == "A" else grupo_c(E, PE, s) if g == "C" else grupo_b(E, PE, s, m); i = np.flatnonzero(np.isin(E[s].ses, f)); a = A[(g, s)]; n += len(i) * (len(a[3]) + 1); mal += int((~np.isclose(a[0][i], r[0][i], equal_nan=True)).sum() + (~np.isclose(a[3][:, i], r[3][:, i], equal_nan=True)).sum())
    print("datos revisados", n, "| cambiados por el futuro", mal)


if __name__ == "__main__":
    t0 = time.time(); d = Path(sys.argv[1]); pd.set_option("display.width", 230); pd.set_option("display.max_rows", 200)
    if len(sys.argv) > 2: control(d); sys.exit()
    D = cargar(d); P = previos(D); T = []
    for n, s, (x, k, lado, X, a, b) in todos(D, P):
        M = D[s]; i = np.flatnonzero((np.abs(x) > k) & np.isfinite(x)); X = np.nan_to_num(X); y = B.operar(M, i, a[i] if np.ndim(a) else a, b, lado[i], 1.0); j = np.searchsorted(M.ses, y.fecha); T.append(pd.DataFrame(dict(g=n, sym=s, fecha=y.fecha, b=y.bruto, c=y.costo, p=X[:, j].sum(0).astype(int), **{f"c{q}": X[q, j] for q in range(len(X))})))
    T = pd.concat(T, ignore_index=True); T["n"], T["y"] = T.b - T.c, T.fecha // 10000; T.to_pickle(Path(sys.argv[1]).parent / "causas.pkl"); F, K = [], []; rng = np.random.default_rng(7)
    for g, G in T.groupby("g"):
        s, t = pendiente(G); print(f"\n== {g}: {len(G)} operaciones, bruto {G.b.mean():+.4f} (t {B.t_dia(G.b, G.fecha):+.1f}), costo {G.c.mean():.3f} | pendiente por causa {s:+.4f} (t {t:+.1f}) | antes de 2020 {pendiente(G[G.y < 2020])[0]:+.4f}, desde 2020 {pendiente(G[G.y >= 2020])[0]:+.4f}")
        for p, z in G.groupby("p"): F.append(dict(g=g, puntaje=str(p), n=len(z), bruto=z.b.mean(), t_b=B.t_dia(z.b, z.fecha), neto=z.n.mean(), t_n=B.t_dia(z.n, z.fecha), de20=z.n[z.y >= 2020].mean()))
        z = G[G.p >= CORTE[g]]; q = z.groupby("fecha").n.sum().sort_values(); gr = G.groupby(["sym", "y"]).ngroup().to_numpy(); az = []; pv, bv = G.p.to_numpy(), G.b.to_numpy(); o0 = np.argsort(gr, kind="stable")
        for _ in range(300): pp = np.empty(len(G), int); pp[o0] = pv[np.lexsort((rng.random(len(G)), gr))]; az.append(bv[pp >= CORTE[g]].mean())
        m = z.groupby("sym").n.mean(); F.append(dict(g=g, puntaje=f">={CORTE[g]}", n=len(z), bruto=z.b.mean(), t_b=B.t_dia(z.b, z.fecha), neto=z.n.mean(), t_n=B.t_dia(z.n, z.fecha), de20=z.n[z.y >= 2020].mean(), par=z.n[z.y % 2 == 0].mean(), impar=z.n[z.y % 2 == 1].mean(), sin5=(q.sum() - q.tail(5).sum()) / len(z), merc=f"{(m > 0).sum()}/{len(m)}", mes=len(z) / 246, dias=len(q), p_azar=float(np.mean(np.array(az) >= z.b.mean()))))
        for i, nm in enumerate(NOM[g[0]]): c = G[f"c{i}"] > 0; a, b = G[c], G[~c]; K.append(dict(g=g, causa=nm, parte=c.mean(), con=a.b.mean(), sin=b.b.mean(), t_dif=(a.b.mean() - b.b.mean()) / np.hypot(a.b.mean() / B.t_dia(a.b, a.fecha), b.b.mean() / B.t_dia(b.b, b.fecha)), dif_pre20=a.b[a.y < 2020].mean() - b.b[b.y < 2020].mean(), dif_20=a.b[a.y >= 2020].mean() - b.b[b.y >= 2020].mean()))
    F, K = pd.DataFrame(F), pd.DataFrame(K); F.round(4).to_csv(AQ / "PUNTAJES.csv", index=False); K.round(4).to_csv(AQ / "CAUSAS.csv", index=False); print("\n", F.round(3).to_string(index=False, na_rep="")); print("\n", K.round(3).to_string(index=False)); print(round(time.time() - t0), "s")
