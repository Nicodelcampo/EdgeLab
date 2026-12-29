"""Las cinco reglas de IDEAS.md sobre discursos de la Fed. Uso: medir.py MATRICES [OPS.pkl] -> TABLA.csv"""
# K68: ajusta — matrices sin el salto de contrato; la sesión del empalme y la siguiente no se operan. RECORRIDO: motivo
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
AQ = Path(__file__).resolve().parent; sys.path[:0] = [str(AQ.parent / "momentum_con_motivo_20261226")]
import base as B
IDX = ("ES", "NQ", "YM", "RTY"); NOCHE = ("GC", "SI", "HG", "6E", "6B"); REPS = 4000
NOM = ["", "ANTES_DE_HABLAR", "SIGUE_AL_DISCURSO", "BONOS_ESCUCHAN", "NOCHE_TRAS_DISCURSO", "CORRIGE_AL_MERCADO"]


def eventos(desde, hasta, ev=None):
    """Primer discurso del día en la franja. clase 1 = con peso; 0 = los demás, sólo en días sin ninguno con peso. Sin días de comunicado ni de testimonio."""
    E = pd.read_csv(AQ / "DISCURSOS.csv") if ev is None else ev; fomc = {int(x.replace("-", "")) for x in json.loads((AQ.parents[2] / "config/calendarios/fomc.json").read_text())["anuncios"]}
    E = E[~E.fecha.isin(fomc) & ~E.fecha.isin(E.fecha[E.tipo.str.startswith("Testim")])].assign(peso=lambda d: ((d.politica == 1) | (d.jefe == 1)).astype(int)); con = set(E.fecha[E.peso == 1]); E = E[(E.peso == 1) | ~E.fecha.isin(con)]
    return E[(E.minuto >= desde) & (E.minuto <= hasta)].sort_values(["fecha", "minuto"]).drop_duplicates("fecha")


def senales(K, ev=None):
    """(regla, mercado, fila, entrada, salida, lado, clase). `K.p(a)` es el último cierre ANTERIOR al minuto a."""
    L = []; at = lambda M, i, m: np.array([M.F[a, b - B.M0 - 1] for a, b in zip(i, m)], float)
    def filas(M, E): k = pd.Series(np.arange(len(M.ses)), M.ses).reindex(E.fecha).to_numpy(float); q = np.isfinite(k); return k[q].astype(int), E.minuto.to_numpy()[q], E.peso.to_numpy()[q]
    e1, e2, e4 = eventos(630, 900, ev), eventos(480, 840, ev), eventos(480, 895, ev); Z = K["ZN"]; iz, mz, _ = filas(Z, e2); zn = pd.Series(np.sign(at(Z, iz, mz + 60) - at(Z, iz, mz)), Z.ses[iz])
    for s in IDX:
        i, m, c = filas(K[s], e1); L.append((1, s, i, np.full(len(i), 571), m - 1, np.ones(len(i)), c)); i, m, c = filas(K[s], e2); L.append((3, s, i, m + 60, np.full(len(i), 955), zn.reindex(K[s].ses[i]).fillna(0).to_numpy(), c))
    for s in (*IDX, "ZN", "GC", "6E"): i, m, c = filas(K[s], e2); L.append((2, s, i, m + 60, np.full(len(i), 955), np.sign(np.nan_to_num(at(K[s], i, m + 60) - at(K[s], i, m))), c))
    for s in NOCHE:
        M = K[s]; i, m, c = filas(M, e4); g = np.sign(np.nan_to_num(M.p(955)[i] - at(M, i, m))); j = i + 1; q = j < len(M.ses); q[q] &= M.cont[j[q]]; L.append((4, s, j[q], np.full(q.sum(), -330), np.full(q.sum(), 500), g[q], c[q]))
    i, m, c = filas(Z, e2); y = Z.ayer(Z.p(955)); x = (y - Z.ayer(Z.p(955), 6)) / Z.u; q = np.abs(np.nan_to_num(x[i])) > 1; L.append((5, "ZN", i[q], m[q], np.full(q.sum(), 955), -np.sign(x[i][q]), c[q])); return L


def operar(K, L):
    T = pd.concat([B.operar(K[s], i, a, b, g, 1.0, c).assign(regla=r) for r, s, i, a, b, g, c in L if len(i)], ignore_index=True); T["neto"] = T.bruto - T.costo; return T


def cargar(d): return {s: B.Mkt(s, d) for s in dict.fromkeys((*IDX, "ZN", *NOCHE))}


if __name__ == "__main__":
    K = cargar(Path(sys.argv[1])); T = operar(K, senales(K)); E = T[T.clase == 1]; ds = np.unique(E.fecha); C = np.random.default_rng(31).choice([-1., 1.], (REPS, len(ds))); Z, F = [], []
    for k, x in E.groupby("regla"):
        y = x.groupby("fecha").bruto.agg(["sum", "size"]); X = C[:, np.searchsorted(ds, y.index)] * y["sum"].to_numpy(); v = X.sum(1) / len(x); Z.append(X.sum(1) / np.sqrt(((X - v[:, None] * y["size"].to_numpy()) ** 2).sum(1))); r = B.medir(T[T.regla == k]); n = T[(T.regla == k) & (T.clase == 0)]; h = x.fecha < np.median(ds)
        F.append(dict(regla=f"{k} {NOM[k]}", ops=len(x), dias=x.fecha.nunique(), **{a: r[a] for a in ("bruto", "t_b", "costo", "neto", "t_n", "ctrl", "t_dif")}, dias_ctrl=n.fecha.nunique(), mitad1=x.neto[h].mean(), mitad2=x.neto[~h].mean(), merc=r["merc"]))
    F = pd.DataFrame(F); lim = np.quantile(np.max(Z, 0), .95); F["pasa"] = (F.bruto > F.costo) & (F.t_n >= 2.5) & (F.mitad1 > 0) & (F.mitad2 > 0) & (F.bruto > F.ctrl) & (F.t_b > lim); F.round(4).to_csv(AQ / "TABLA.csv", index=False)
    print(f"mejor de {len(F)} al azar: t {lim:.2f}; fechas {T.fecha.min()} a {T.fecha.max()}"); print(F.round(3).to_string()); print(E.groupby(["regla", "sym"]).neto.agg(["size", "mean"]).unstack(0).round(3).to_string())
    if len(sys.argv) > 2: T.to_pickle(sys.argv[2])
