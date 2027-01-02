"""Parte A de IDEAS.md: ocho reglas nuevas contra su control. Uso: reglas.py MATRICES INDICES -> REGLAS.csv"""
# K68: ajusta — matrices sin el salto de contrato; la sesión del empalme y la siguiente no se operan.
import sys
from pathlib import Path
import numpy as np, pandas as pd
AQ = Path(__file__).resolve().parent; sys.path[:0] = [str(AQ), str(AQ.parent / "momentum_con_motivo_20261226")]
import base as B, miedos as Q
IDX, PROPIO, REPS = ("ES", "NQ", "YM", "RTY"), dict(NQ="VXN", RTY="RVX", YM="VXD"), 4000


def senales(D, X):
    F = []; z = Q.zetas(X)
    def f(k, c, s, on, ent, sal, g): g = np.broadcast_to(np.asarray(np.nan_to_num(g), float), len(D[s].ses)); on = np.asarray(on, bool) & (g != 0); F.append(B.operar(D[s], np.flatnonzero(on), ent, sal, g[on], 1.0, c).assign(regla=k))
    with np.errstate(invalid="ignore"):
        for s, v in PROPIO.items():
            p = Q.percentil(np.log(X[v] / X.VIX).diff(5))
            for m, g in ((s, 1), ("ES", -1)): x = Q.vispera(p, D[m].fecha); f("1 MIEDO_PROPIO", 1, m, x >= .8, 571, 955, g); f("1 MIEDO_PROPIO", 0, m, (x >= .4) & (x <= .6), 571, 955, g)
        for s, v, a, b in (("CL", "OVX", 541, 868), ("GC", "GVZ", 501, 808)):
            M = D[s]; c = M.p(960); mv = M.ayer((c - M.ayer(c)) / M.u); x = Q.vispera(z[v], M.fecha); f("2 PROTECCION_SIN_CAIDA", 1, s, (x > 1) & (np.abs(mv) < .5), a, b, -1); f("2 PROTECCION_SIN_CAIDA", 0, s, (x < -1) & (np.abs(mv) < .5), a, b, -1)
            y = Q.vispera(z.VIX, M.fecha)
            if s == "CL": f("3 SOLO_PETROLEO", 1, s, (x > 1) & (y < .5), a, b, np.sign(mv)); f("3 SOLO_PETROLEO", 0, s, (x > 1) & (y > 1), a, b, np.sign(mv))
            else: f("8 ORO_REFUGIO", 1, s, (x > 1) & (y > 1), a, b, 1); f("8 ORO_REFUGIO", 0, s, (x > 1) & (y <= 1), a, b, 1)
        todos = ((z[Q.CINCO] > 0).all(axis=1) & (z[Q.CINCO].mean(axis=1, skipna=False) > 1)).astype(float).where(z[Q.CINCO].notna().all(axis=1)); solo = ((z.VIX > 1) & (z.OVX <= .5) & (z.GVZ <= .5)).astype(float).where(z[Q.CINCO].notna().all(axis=1))
        r = (X.VIX / X.VIX3M).dropna(); cede = ((r < 1) & (r.shift(1) >= 1)).astype(int); des = pd.Series(np.nan, r.index)                                   # sesiones desde el último cruce
        for i in np.flatnonzero(cede.to_numpy())[::1]: des.iloc[i:i + 6] = np.arange(1, 1 + len(des.iloc[i:i + 6]))
        pk, pv = Q.percentil(X.SKEW), Q.percentil(X.VIX)
        for s in IDX:
            M = D[s]; t, o, n, k, v = (Q.vispera(x, M.fecha) for x in (todos, solo, des, pk, pv)); f("4 TODOS_SUBEN", 1, s, t == 1, 571, 955, -1); f("4 TODOS_SUBEN", 0, s, o == 1, 571, 955, -1); f("5 SOLO_BOLSA", 1, s, o == 1, 571, 955, 1); f("5 SOLO_BOLSA", 0, s, t == 1, 571, 955, 1)
            f("6 CEDE_LA_CURVA", 1, s, n <= 3, 571, 955, 1); f("6 CEDE_LA_CURVA", 0, s, n >= 4, 571, 955, 1); baja = M.p(630) < M.ayer(M.p(960)); f("7 SIN_SEGURO", 1, s, (k <= .2) & (v < .5) & baja, 631, 955, -1); f("7 SIN_SEGURO", 0, s, (k >= .8) & (v < .5) & baja, 631, 955, -1)
    return pd.concat(F, ignore_index=True)


def main():
    D = {s: B.Mkt(s, Path(sys.argv[1])) for s in (*IDX, "CL", "GC")}; X = Q.cierres(sys.argv[2]); T = senales(D, X); T["neto"] = T.bruto - T.costo
    Y = X.copy(); corte = pd.Timestamp("2019-06-05"); Y[Y.index >= corte] *= 1 + .5 * np.random.default_rng(1).random(Y[Y.index >= corte].shape); U = senales(D, Y); h = lambda A: set(map(tuple, A[A.fecha <= 20190605][["regla", "clase", "sym", "fecha", "lado"]].to_numpy())); print("futuro alterado: distintas", len(h(T) ^ h(U)), "de", len(h(T)))
    G = T.groupby(["regla", "clase", "fecha"])[["bruto", "costo", "neto"]].mean().reset_index(); E = G[G.clase == 1]; dd = np.unique(E.fecha); C = np.random.default_rng(8).choice([-1., 1.], (REPS, len(dd))); Z, f = [], []; t = lambda x: x.mean() / x.std() * len(x) ** .5
    for k, g in E.groupby("regla"):
        x = g.bruto.to_numpy(); y = C[:, np.searchsorted(dd, g.fecha)] * x; Z.append(y.mean(1) / y.std(1, ddof=1) * len(x) ** .5); c = G[(G.regla == k) & (G.clase == 0)]; q = g.fecha >= 20180101
        f.append(dict(regla=k, dias=len(g), bruto=x.mean(), t_bruto=t(x), costo=g.costo.mean(), neto=g.neto.mean(), t_neto=t(g.neto), control=c.bruto.mean(), n_control=len(c), antes18=g.neto[~q].mean(), desde18=g.neto[q].mean()))
    R = pd.DataFrame(f); lim = np.quantile(np.max(Z, 0), .95); R["pasa"] = (R.bruto > R.costo) & (R.t_neto >= 2.5) & (R.antes18 > 0) & (R.desde18 > 0) & (R.bruto > R.control) & (R.t_bruto > lim); R.round(4).to_csv(AQ / "REGLAS.csv", index=False); print(f"mejor de {len(R)} al azar: t {lim:.2f}"); print(R.round(3).to_string(index=False)); print("estimado:", T[T.est].sym.unique())


if __name__ == "__main__": main()
