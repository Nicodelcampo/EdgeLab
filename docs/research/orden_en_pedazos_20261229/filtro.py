"""Regla 11 de IDEAS.md y prueba de dosis. Uso: filtro.py MATRICES CARPETA_GRUPO -> FILTRO.csv y DOSIS.csv"""
# K68: ajusta — matrices de base.py; las operaciones de T y ORB_NQ ya excluyen los empalmes. RECORRIDO: motivo
import importlib.util, sys
from pathlib import Path
import numpy as np, pandas as pd
AQ = Path(__file__).resolve().parent; sys.path = [x for x in sys.path if Path(x or ".").resolve() != AQ]; sys.path.insert(0, str(AQ.parent / "grupo_rupturas_20261228"))
from grupo import diferencia, tablas  # noqa: E402
sys.modules.pop("base"); e = importlib.util.spec_from_file_location("orden_en_pedazos", AQ / "medir.py"); P0 = importlib.util.module_from_spec(e); e.loader.exec_module(P0); B = P0.B          # las dos carpetas tienen un base.py distinto


def filtro(K, D):
    """Regla 11: T y ORB_NQ según cómo llegó el precio desde las 09:30 hasta la entrada (ventana al múltiplo de 5 anterior)."""
    M = K["NQ"]; X = [x.assign(regla=n) for n, s, _, x in tablas(D) if n in ("T", "ORB_NQ")]; X = pd.concat(X, ignore_index=True); k = pd.Series(np.arange(len(M.ses)), M.ses).reindex(X.fecha).to_numpy(); mi = X.m0.to_numpy() + B.M0; assert mi.min() >= 570 and mi.max() < 960, 'm0 es la columna de la matriz, no el minuto'; m = mi // 5 * 5; P, J, g = (np.zeros(len(X), t) for t in (bool, bool, float))
    for b in np.unique(m[m >= 585]): w = P0.ventana(M, 570, int(b)); q = m == b; g[q], P[q], J[q] = w[0][k[q]], w[2][k[q]], w[3][k[q]]
    a = g == X.lado.to_numpy(); d, f, r = (X.b - X.costo).to_numpy(), X.fecha.to_numpy(), X.regla.to_numpy(); F = []
    for et, q in (("todo", f > 0), ("desde 2018", f >= 20180101), ("antes", f < 20180101)):
        for n, w in (("parejo", P & a), ("salto", J & a)): z, t = diferencia(d[q], w[q], f[q], r[q]); F.append(dict(etapa=et, llega=n, con=int(w[q].sum()), sin=int((~w[q]).sum()), neto_con=d[q & w].mean(), neto_sin=d[q & ~w].mean(), dif=z, t=t))
    return pd.DataFrame(F)


def dosis(K):
    """Bruto de seguir hasta las 15:55 según qué tan parejo fue el movimiento (avance sobre recorrido, por quintos de la historia propia), entre los grandes y entre todos."""
    F = []
    for r, b, ent in ((1, 690, 690), (2, 840, 840), (3, 565, 571)):
        for s, M in K.items():
            a = -355 if r == 3 else P0.abre(s); k = np.arange(b, a - 1, -5)[::-1] - B.M0 - 1; X = np.asarray(M.F[:, k], float); x = X[:, -1] - X[:, 0]
            with np.errstate(all="ignore"): er = np.abs(x) / np.abs(np.diff(X, axis=1)).sum(1); t = np.abs(x) / M.u
            q = sum((er > P0.corte(M, er, c)).astype(int) for c in (.2, .4, .6, .8, .95)); z = np.flatnonzero(np.isfinite(er) & np.isfinite(P0.corte(M, er, .5))); T = B.operar(M, z, ent, 955, np.sign(x[z]), 1.0, q[z]); T["grande"] = T.fecha.isin(M.ses[t > P0.corte(M, t, .6)]); F.append(T.assign(regla=r))
    T = pd.concat(F); L = []
    for (r, c), y in T.groupby(["regla", "clase"]): L.append(dict(regla=P0.NOM[r], quinto=["1", "2", "3", "4", "80 a 95 %", "95 % o más"][c], ops=len(y), bruto=y.bruto.mean(), t=B.t_dia(y.bruto, y.fecha), costo=y.costo.mean(), de18=y.bruto[y.fecha >= 20180101].mean(), indices=y.bruto[y.sym.isin(P0.IDX)].mean(), t_indices=B.t_dia(y.bruto[y.sym.isin(P0.IDX)], y.fecha[y.sym.isin(P0.IDX)])))
    return pd.DataFrame(L)


if __name__ == "__main__":
    K = {s: B.Mkt(s, Path(sys.argv[1])) for s in B.TODOS}; R = filtro(K, Path(sys.argv[2])); R.round(4).to_csv(AQ / "FILTRO.csv", index=False); print(R.round(3).to_string()); Q = dosis(K); Q.round(4).to_csv(AQ / "DOSIS.csv", index=False); print(Q.round(3).to_string())
