"""Reconocer dibujos de las últimas 24 horas sin decir cuáles: filtros al azar con regresión y días parecidos. Uso: dibujos.py → DIBUJOS.json

K68: excluye — los días de empalme, el siguiente y los que siguen a un hueco no operan, así que las 24 horas previas son del mismo contrato."""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

DIR = Path(__file__).resolve().parent; ROOT = DIR.parents[2]; sys.path.insert(0, str(ROOT))
from edgelab.sdk import fichas as F, senales as S  # noqa: E402

NB = 276; NF = 1000


def _mercado(sym):
    """Retornos de 5 minutos de las 23 horas de mercado previas a las 09:30 en ATR, resultado 09:31→15:55 y costo."""
    M = S.cargar_con_pasado(sym, ("DESC",)); u = S.ancho_sesion(M); c = pd.DataFrame(M.C).ffill(axis=1).to_numpy(); corta = M.col(570)
    hoy = c[:, np.arange(0, corta + 1, 5)]; ayer = np.full_like(c, np.nan); ayer[1:] = c[:-1]; ay = ayer[:, np.arange(corta, 1380, 5)]; X = np.diff(np.c_[ay, hoy], axis=1)[:, -NB:] / u[:, None]
    ok = M.pedidas() & M.contigua & ~M.empalme & ~np.r_[False, M.empalme[:-1]] & (np.isfinite(X).mean(1) > .9); r = (M.primera(M.O, 955, 5) - M.primera(M.O, 571, 5)) / u; ok &= np.isfinite(r)
    return M.ses[ok], np.clip(np.nan_to_num(X[ok]), -1, 1).astype(np.float32), r[ok], np.broadcast_to(F.costo_puntos(S.MICRO.get(sym, sym), "base") / u, r.shape)[ok]


def _filtros(a):
    """Filtros de 9 pesos con separación y sesgo al azar sobre 4 canales: proporción positiva y máximo (el método ROCKET)."""
    s, X = a; rng = np.random.default_rng(s); out = []
    for _ in range(NF // 4):
        w = rng.normal(size=9); w -= w.mean(); d = int(2 ** rng.uniform(0, np.log2((NB - 1) / 8))); ch = rng.random(4) < .6; ch[rng.integers(4)] = True; x = X[:, ch].sum(1); y = sum(w[i] * x[:, i * d:NB - (8 - i) * d] for i in range(9)); b = np.quantile(y[::37], rng.uniform(.1, .9)); out += [(y > b).mean(1), y.max(1)]
    return np.array(out, np.float32).T


def medir(p, r, dia, c):
    """Correlación por día y neto del quinto más extremo de la predicción."""
    e = np.abs(p) >= np.quantile(np.abs(p), .8); g = np.sign(p[e]) * r[e]; q = pd.Series(g).groupby(dia[e]).mean(); return dict(corr=float(np.corrcoef(p, r)[0, 1]), bruto=float(g.mean()), t=float(q.mean() / q.std() * len(q) ** .5), costo=float(c[e].mean()))


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as ex: L = dict(zip(S.FUTUROS_16, ex.map(_mercado, S.FUTUROS_16)))
    canal = {k: pd.Series(range(len(L[k][0])), index=L[k][0]) for k in ("ES", "ZN", "6E")}; X, r, dia, c, sim = [], [], [], [], []
    for s, (d, x, q, co) in L.items():
        Z = np.zeros((len(d), 4, NB), np.float32); Z[:, 0] = x
        for j, k in enumerate(("ES", "ZN", "6E"), 1): i = canal[k].reindex(d).to_numpy(); h = np.isfinite(i); Z[h, j] = L[k][1][i[h].astype(int)]
        X.append(Z); y = pd.Series(q); r.append((y - y.groupby(d // 10000).transform("mean")).to_numpy()); dia.append(d); c.append(co); sim += [s] * len(d)
    X = np.concatenate(X); r = np.clip(np.concatenate(r), -3, 3); dia = np.concatenate(dia); c = np.concatenate(c); sim = np.array(sim); par = dia // 10000 % 2 == 0; rng = np.random.default_rng(11); dias = np.unique(dia)
    with ProcessPoolExecutor(4) as ex: G = np.concatenate(list(ex.map(_filtros, [(s, X) for s in range(4)])), 1)
    G = (G - G.mean(0)) / (G.std(0) + 1e-9); G = np.c_[G, np.ones(len(G))].astype(np.float64)
    corridas = [r]                                                                              # el resultado de cada mercado pasa a otro día: conserva su reparto y la fecha común
    for s in rng.integers(100, len(dias) - 100, 60):
        q = np.full(len(r), 0.); dest = dias[(np.searchsorted(dias, dia) + s) % len(dias)]
        for m in S.FUTUROS_16: k = sim == m; q[k] = pd.Series(r[k], index=dia[k]).reindex(dest[k]).fillna(0).to_numpy()
        corridas.append(q)
    Y = np.array(corridas).T; P = np.zeros_like(Y)
    for m in (par, ~par): A = G[m].T @ G[m]; P[~m] = G[~m] @ np.linalg.solve(A + np.eye(len(A)) * 30 * np.trace(A) / len(A), G[m].T @ Y[m])
    cam = X[:, 0].reshape(len(X), 46, 6).sum(2).cumsum(1); cam = np.c_[cam, X[:, 1].reshape(len(X), 46, 6).sum(2).cumsum(1) * .5]; cam = cam.astype(np.float32); V = np.zeros_like(Y); n2 = (cam ** 2).sum(1)
    for m in (par, ~par):
        a, b = np.flatnonzero(~m), np.flatnonzero(m)
        for q in np.array_split(a, 20): d2 = n2[q][:, None] + n2[b][None] - 2 * cam[q] @ cam[b].T; i = np.argpartition(d2, 50, 1)[:, :50]; V[q] = Y[b][i].mean(1)
    out = {}
    for n, Q in (("filtros_al_azar", P), ("dias_parecidos", V)):
        T = pd.DataFrame([medir(Q[:, k], Y[:, k], dia, c) for k in range(Y.shape[1])]); z = T.iloc[0]; u = T.iloc[1:]; out[n] = dict(real=z.round(4).to_dict(), mitades=[medir(Q[m, 0], r[m], dia[m], c[m]) for m in (par, ~par)], nulo={k: dict(media=float(u[k].mean()), p95=float(u[k].quantile(.95)), p=float((1 + (u[k] >= z[k]).sum()) / (1 + len(u)))) for k in ("corr", "bruto", "t")})
        out[n]["por_mercado"] = {s: {k: round(v, 3) for k, v in medir(Q[sim == s, 0], r[sim == s], dia[sim == s], c[sim == s]).items()} for s in S.FUTUROS_16}
    out["casos"] = len(r); (DIR / "DIBUJOS.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8"); print(json.dumps(out))
