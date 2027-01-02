"""¿Qué lectura de ticks dice algo sobre cada decisión? Entrada (filtrar o dar tamaño), espera, corte o suma en el camino y reentrada. Sólo DESC. Uso: examen_tick.py <carpeta de módulos> <rasgos.npz> [veces]
Placebo: la misma lectura, a la misma hora, tomada de otra sesión; el listón es el mejor de TODAS las combinaciones en cada placebo.
K68: excluye — ticks sin roll y operaciones dentro de la sesión."""
import sys

import numpy as np
import pandas as pd
from mejoras import FIN, PROPIAS, operaciones, t

from edgelab.sdk import senales as Q

RUPT = ("T", *PROPIAS)


def cargar(car, npz):
    M = Q.cargar_con_pasado("NQ", ("DESC",)); T = operaciones(car, M); z = np.load(npz); ses = [int(x) for x in z["ses"]]; T = T[T.ses.isin(ses) & (T.ses != 20260316)].reset_index(drop=True); T["k"] = np.searchsorted(ses, T.ses); return M, T, [str(x) for x in z["nombres"]], z["X"], np.array(ses)          # 16-mar-2026: NT8 ya usaba el otro contrato


def decisiones(T, M):
    """(nombre, fila de T, columna en que se decide, resultado en ATR a favor de la operación)."""
    i, e, x, s, u, px, y = (T[c].to_numpy() for c in ("i", "ce", "cx", "s", "U", "px", "y")); O = pd.DataFrame(M.O).bfill(axis=1).to_numpy(); n = np.arange(len(T)); r = lambda a, b: s * (O[i, np.minimum(b, FIN + 60)] - O[i, a]) / u; L = [("entrada: resultado", n, e, y)]
    for m in (5, 15, 30): L.append((f"entrada: próximos {m}m", n, e, r(e, e + m)))
    for m in (5, 15, 30, 60): q = e + m < x; b = e + m; L.append((f"a los {m}m: lo que falta", n[q], b[q], (s * (px - O[i, np.minimum(b, FIN + 60)]) / u)[q]))
    q = (y < 0) & (x < FIN - 60); L.append(("tras perder: hasta 15:55", n[q], x[q] + 1, r(np.minimum(x + 1, FIN), np.full(len(T), FIN))[q])); return L


def preparar(L, T, nom, X, mapa):
    """Lectura a favor de la operación, en rango dentro de su regla y centrada."""
    con = np.array([not n.startswith("u_") for n in nom]); R = []
    for _, f, c, y in L:
        V = X[mapa[T.k.to_numpy()[f]], :, c].astype(float); V = np.where(con, V * T.s.to_numpy()[f][:, None], V); g = T.regla.to_numpy()[f]; Z = pd.DataFrame(V).groupby(g).rank(pct=True); Z = (Z - Z.groupby(g).transform("mean")).fillna(0).to_numpy(); R.append(Z)
    return R


def tes(Z, y, g, d):
    y = y - pd.Series(y).groupby(g).transform("mean").to_numpy(); G = np.zeros((d.max() + 1, Z.shape[1])); np.add.at(G, d, Z * y[:, None]); return G.sum(0) / np.sqrt(np.maximum((G ** 2).sum(0), 1e-12))


def sin_precio(Z, nom):
    P = Z[:, [nom.index("precio_15m"), nom.index("precio_60m")]]; return Z - P @ np.linalg.lstsq(P, Z, rcond=None)[0]


if __name__ == "__main__":
    M, T, nom, X, ses = cargar(sys.argv[1], sys.argv[2]); B = int(sys.argv[3]) if len(sys.argv) > 3 else 200; L = decisiones(T, M); K = len(ses); rng = np.random.default_rng(7); g = T.regla.to_numpy(); k = T.k.to_numpy(); print("operaciones", len(T), "sesiones", T.ses.nunique(), "|", T.groupby("regla").y.agg(["size", "mean"]).round(3).to_dict("index"))
    grupos = {"todas": np.ones(len(T), bool), "rupturas": np.isin(g, RUPT), "módulos": ~np.isin(g, PROPIAS)}; mitad = k < np.median(k)
    def todo(mapa):
        R = {}
        for (n, f, c, y), Z in zip(L, preparar(L, T, nom, X, mapa)):
            for a, q in grupos.items(): v = q[f]; R[n, a, "solo"] = tes(Z[v], y[v], g[f][v], k[f][v]); R[n, a, "sin precio"] = tes(sin_precio(Z[v], nom), y[v], g[f][v], k[f][v])
        return R
    V = todo(np.arange(K)); W = [todo(rng.permutation(K)) for _ in range(B)]; H = {}
    for h, q in (("1ª", mitad), ("2ª", ~mitad)):
        for (n, f, c, y), Z in zip(L, preparar(L, T, nom, X, np.arange(K))):
            for a, w in grupos.items(): v = w[f] & q[f]; H[n, a, h] = tes(Z[v], y[v], g[f][v], k[f][v])
    F = pd.DataFrame([dict(decision=n, grupo=a, lectura=l, t=V[n, a, "solo"][j], t_sin_precio=V[n, a, "sin precio"][j], t1=H[n, a, "1ª"][j], t2=H[n, a, "2ª"][j], p=np.mean([abs(w[n, a, "solo"][j]) >= abs(V[n, a, "solo"][j]) for w in W])) for n, a in {(n, a) for n, a, _ in V} for j, l in enumerate(nom)]); mx = np.array([max(np.abs(w[c]).max() for c in w if c[2] == "solo") for w in W]); m2 = np.array([max(np.abs(w[c]).max() for c in w if c[2] != "solo") for w in W])
    F["p_del_mejor"] = [np.mean(mx >= abs(x)) for x in F.t]; print("combinaciones", len(F), "| listón 5 % del mejor:", round(np.quantile(mx, .95), 2), "sin precio", round(np.quantile(m2, .95), 2), "| mejores:", round(F.t.abs().max(), 2), round(F.t_sin_precio.abs().max(), 2), "| con p<5 %:", f"{(F.p < .05).mean():.1%}", "| placebo:", f"{np.mean([np.mean([np.abs(w[c]) > 1.96 for c in w if c[2] == 'solo']) for w in W]):.1%}", "contra real", f"{(F.t.abs() > 1.96).mean():.1%}")
    F["firme"] = np.where(np.sign(F.t1) == np.sign(F.t2), np.minimum(F.t1.abs(), F.t2.abs()), 0); pd.set_option("display.width", 220)
    print(F.reindex(F.t.abs().sort_values(ascending=False).index).head(30).round(2).to_string(index=False)); print("\nmás parejas en las dos mitades\n", F.sort_values("firme", ascending=False).head(20).round(2).to_string(index=False)); print("\npor decisión: parte con |t|>1,96 real y placebo\n", pd.DataFrame({n: dict(real=(F[F.decision == n].t.abs() > 1.96).mean(), placebo=np.mean([np.mean([np.abs(w[n, a, "solo"]) > 1.96 for a in grupos]) for w in W])) for n in F.decision.unique()}).T.round(3).to_string()); F.to_csv(sys.argv[2].replace(".npz", "_examen.csv"), index=False)
