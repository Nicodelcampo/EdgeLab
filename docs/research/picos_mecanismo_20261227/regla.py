"""Vuelta 2: seguir la noche con el mercado trabado; umbral común, por percentil propio y elegido por activo. Uso: regla.py <panel> <diario> <salida>."""
# K68: no aplica — usa el panel ya ajustado.
import sys
from multiprocessing import Pool
import numpy as np, pandas as pd
import fenomeno as E, panel as G
SEIS = [f"{a}{n}" for a in ("rango", "efic") for n in (10, 15, 20)]; ZON = ["stops del 6a15 cerca", "stops atrás 6a15 cerca", "tiempo cerca del", "tiempo cerca atrás"]


def previo(x, minimo=120):
    """Lugar de cada valor entre los anteriores (0 a 1)."""
    x = np.asarray(x, float); r = np.full(len(x), np.nan); a = np.empty(0)
    for i, v in enumerate(x):
        if np.isfinite(v):
            if len(a) >= minimo: r[i] = (np.searchsorted(a, v) + np.searchsorted(a, v, "right")) / 2 / len(a)
            a = np.insert(a, np.searchsorted(a, v), v)
    return r


def armar(a):
    s, pan, dia = a; T = pd.read_parquet(pan, filters=[("sym", "==", s)]); T["sym"] = s; T = T[T.noche != 0].sort_values(["hora", "dia"]).reset_index(drop=True); X = pd.read_parquet(dia, filters=[("sym", "==", s)]).sort_values("dia"); g = np.sign(T.noche).to_numpy(); V = E.orientar(T, g); W = X[X.rango20.notna()].copy(); W["trab"] = np.mean([previo(W[c]) for c in SEIS], axis=0); W["trab_atr"] = W.rango15
    q = T[["sym", "dia", "hora", "u", "pe", "y", "noche"]].merge(W[["dia", "trab", "rango15", "efic15"]], on="dia", how="left"); q["g"] = g; q["bruto"] = q.y * g; q["mov"] = 0.; q["zona"] = 0.
    for h, i in q.groupby("hora").groups.items(): q.loc[i, "mov"] = previo(q.noche[i].abs()); q.loc[i, "zona"] = np.mean([previo(V.loc[i, c]) for c in ZON], axis=0)
    if s in G.FUT: c, est = G.B.costo(s, G.HOR[q.hora] + G.M0, np.full(len(q), G.FIN + G.M0)); q["neto"] = q.bruto - c / q.u
    else: q["neto"] = np.nan
    return q


if __name__ == "__main__":
    with Pool(4) as p: Q = pd.concat(p.map(armar, [(s, *sys.argv[1:3]) for s in (*G.FUT, *G.DIV)]), ignore_index=True)
    Q["trab"] = Q.groupby("sym").trab.transform(lambda x: x); Q.to_parquet(sys.argv[3]); print(len(Q)); print(Q[["trab", "mov", "zona", "bruto", "neto"]].describe().round(3).to_string()); print("costo medio en ATR por activo, 03:00"); print((Q.bruto - Q.neto)[Q.hora == 8].groupby(Q.sym).mean().round(3).to_dict())
