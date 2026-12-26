"""Intento de romper cada finalista, en su versión base. Uso: pruebas.py MATRICES V2.pkl GRILLAS.pkl ...

1 azar de toda la búsqueda (se da vuelta el signo de cada día en todas las celdas miradas); 2 misma operación, mercado, lado y hora en 40 fechas cercanas sin aviso;
3 entrar 3 y 10 minutos tarde; 4 costo adverso (doble); 5 sin los 10 mejores días; 6 por año; 7 parecido con lo que ya tenemos."""
# K68: ajusta — trabaja sobre las matrices de base.py, sin escalones de contrato.
import pickle, sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
import base as B, reglas as R, segunda as S
from edgelab.holdout import a5_bloque
VIVAS = ("STOPS_FRESCOS", "ACUERDO_FRESCO", "NOCHE_ATRAPADA_FRESCA", "CIERRE_CONFIRMADO", "SQUEEZE_FRESCO", "IMAN_DE_STOPS"); STOP = dict(CIERRE_CONFIRMADO=0.35); SAL = dict(CIERRE_CONFIRMADO=B.m("15:59"))


def placebo(x):
    n, s, T = x; M = R.mk(s); g = np.random.default_rng(7); i = np.searchsorted(M.ses, T.fecha.to_numpy()); bueno = np.flatnonzero(M.ok); av = np.zeros(len(M.ses), bool); av[i] = True; bueno = bueno[~av[bueno]]; L = []; k = np.searchsorted(bueno, i)
    for r in range(40): j = np.clip(k + g.integers(-125, 126, len(i)), 0, len(bueno) - 1); q = B.operar(M, bueno[j], T.ent.to_numpy(int), SAL.get(n, R.FIN), T.lado.to_numpy(), STOP.get(n, 0.5)); L.append((q.bruto.sum(), len(q)))
    tarde = [B.operar(M, i, T.ent.to_numpy(int) + d, SAL.get(n, R.FIN), T.lado.to_numpy(), STOP.get(n, 0.5)) for d in (0, 3, 10)]; return n, np.array(L), [(t.bruto.sum(), len(t)) for t in tarde]


def azar(celdas, reps=300):
    """Mejor t de toda la búsqueda si cada día fuera moneda al aire. Mismo sorteo para todas las celdas: respeta que se parecen."""
    dias = np.unique(np.concatenate([c[0] for c in celdas])); g = np.random.default_rng(3); W = g.choice([-1.0, 1.0], (reps, len(dias))); X = []
    for f, x in celdas: d, k = np.unique(f, return_inverse=True); s = np.bincount(k, x); X.append((W[:, np.searchsorted(dias, d)] @ s) / np.sqrt((s ** 2).sum()))
    return np.array(X).max(0)


if __name__ == "__main__":
    A = pickle.load(open(sys.argv[2], "rb")); celdas = []
    for f in sys.argv[3:]:
        for n, T in pickle.load(open(f, "rb"))[1].items(): celdas += [(t.fecha.to_numpy(), t.bruto.to_numpy()) for _, t in T[T.clase == 1].groupby("celda") if len(t) > 50]
    for n, T in A.items(): celdas += [(t.fecha.to_numpy(), t.bruto.to_numpy()) for _, t in T[T.clase == 1].groupby("celda") if len(t) > 50]
    z = azar(celdas); print(f"1) {len(celdas)} celdas miradas; mejor t que da el azar: mediana {np.median(z):.2f}, 5 % {np.quantile(z, .95):.2f}")
    E = {n: A[n][(A[n].celda == 0) & (A[n].clase == 1)] for n in (*VIVAS, "STOPS_VARIOS_DIAS")}
    with Pool(4) as p: P = p.map(placebo, [(n, s, t) for n in VIVAS for s, t in E[n].groupby("sym")], chunksize=1)
    F = []
    for n in (*VIVAS, "STOPS_VARIOS_DIAS"):
        T = E[n]; t = B.t_dia(T.bruto, T.fecha); r = dict(regla=n, n=len(T), bruto=T.bruto.mean(), t=t, p_busqueda=(z >= t).mean())
        if n in VIVAS: L = sum(x[1] for x in P if x[0] == n); q = L[:, 0] / L[:, 1]; r.update(placebo=q.mean(), max_placebo=q.max()); r.update({k: sum(x[2][j][0] for x in P if x[0] == n) / sum(x[2][j][1] for x in P if x[0] == n) for j, k in enumerate(("a_tiempo", "tarde3", "tarde10"))})
        d = (T.bruto - T.costo).groupby(T.fecha).sum().sort_values(); r.update(neto=(T.bruto - T.costo).mean(), costo_doble=(T.bruto - 2 * T.costo).mean(), hoy=(T.bruto - T.hoy).mean(), sin10=d.iloc[:-10].sum() / len(T), largo=T.bruto[T.lado > 0].mean(), corto=T.bruto[T.lado < 0].mean()); F.append(r)
    pd.set_option("display.width", 300); print(B.tabla(F)); print("\nNeto (a costo de hoy) por año, suma en ATR; '.' = sin DESC")
    Y = pd.DataFrame({n: (T.bruto - T.hoy).groupby(T.fecha // 10000).sum() for n, T in E.items()}).T; print(Y.to_string(float_format="%.1f", na_rep=".")); print("años positivos:", {n: f"{(v > 0).sum()}/{v.notna().sum()}" for n, v in Y.iterrows()})
    Dn = {n: (T.bruto - T.hoy).groupby(T.fecha).mean() for n, T in E.items()}
    for f in ("ORB_NQ", "RUPTURA_PREVIA", "PANICO", "REVERSION_DE_DIA", "DEVUELVE", "NOCHE_ARRIBA", "IBS_SESION", "V_CONTEXTO"):
        p = Path(f"docs/estrategias/{f}.csv.gz")
        if p.exists(): t = pd.read_csv(p); t["f"] = t.sesion.astype(str).str.replace("-", "").str[:8].astype(int); t = t[[a5_bloque(x) == "DESC" for x in t.f]]; Dn[f] = t.groupby("f").R_bruto.mean()
    C = pd.DataFrame(Dn).fillna(0).corr(); print("\nCorrelación diaria"); print(C.loc[:, list(E)].to_string(float_format="%.2f"))
