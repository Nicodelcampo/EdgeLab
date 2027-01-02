"""Los dos cambios que sobrevivieron a `mejoras.py`, a igual riesgo: sumar cuando va a favor y tamaño por el flujo previo. Contra lo mismo a ciegas y sólo con precio. Uso: finalistas.py <carpeta de operaciones>
K68: excluye — hereda las operaciones de `mejoras.operaciones`."""
import sys

import numpy as np
import pandas as pd

import mejoras as J
from edgelab.sdk import senales as Q

M = {s: Q.cargar_con_pasado(s, ("DESC",)) for s in J.IND}; A = M["NQ"]; T = J.operaciones(sys.argv[1], A).sort_values(["ses", "ce"]).reset_index(drop=True); E = (J.estimado(A), np.nan_to_num(A.V)); G = J.real("NQ", A.ses, A.O.shape[1]); R = tuple(np.nan_to_num(G[k]) for k in "FV"); con = np.flatnonzero(R[1].sum(1) > 0); tk = np.isin(T.i, con); y, reg, ses = T.y.to_numpy(), T.regla.to_numpy(), T.ses.to_numpy(); dias = np.unique(ses)
GR = {"T": ["T"], "ORB_NQ": ["ORB_NQ"], "RUPTURA_PREVIA": ["RUPTURA_PREVIA"], "V": ["V"], "R": ["R"], "Z": ["Z"], "A20": ["A20"], "S": ["S"], "T+ORB+previa": ["T", "ORB_NQ", "RUPTURA_PREVIA"], "T+R+Z+V+ORB+previa": ["T", "R", "Z", "V", "ORB_NQ", "RUPTURA_PREVIA"]}; B = np.random.default_rng(5)


def comparar(nombre, nuevo, periodos=None):
    """Sharpe por día operado y ganancia a igual desvío; p de una cola por remuestreo de días, pareado."""
    F = []
    for g, rs in GR.items():
        for z, q in (periodos or {"2018-25": ~tk, "ticks": tk}).items():
            w = q & np.isin(reg, rs) & np.isfinite(nuevo)
            if w.sum() < 14: continue
            a, b = (pd.Series(v[w]).groupby(ses[w]).sum().to_numpy() for v in (y, nuevo)); sh = lambda x: x.mean() / x.std() * 252 ** .5; n = len(a); k = B.integers(0, n, (1500, n)); f = lambda x: x[k].mean(1) / x[k].std(1); cai = lambda x: (np.maximum.accumulate(np.r_[0, x.cumsum()]) - np.r_[0, x.cumsum()]).max(); b2 = b * a.std() / b.std()
            F.append((g, z, f"{sh(a):.2f}→{sh(b):.2f} p{(f(b) <= f(a)).mean():.2f} gan {b2.sum() / a.sum() - 1:+.0%} caída {cai(b2) / cai(a) - 1:+.0%}" if a.sum() > 0 else f"{sh(a):.2f}→{sh(b):.2f} p{(f(b) <= f(a)).mean():.2f}"))
    return pd.DataFrame(F, columns=["grupo", "datos", nombre]).set_index(["grupo", "datos"])[nombre]


i, e, x, s, u, k, pe, px = (T[c].to_numpy() for c in ("i", "ce", "cx", "s", "U", "costo", "pe", "px")); O = pd.DataFrame(A.O).bfill(axis=1).to_numpy(); C = pd.DataFrame(A.C).ffill(axis=1).to_numpy(); S = {}
for m in (5, 15, 30): b = np.minimum(e + m, O.shape[1] - 1); viva = b < x; r = np.where(viva, s * (px - O[i, b]) / u - k, 0.); fav = s * (C[i, b - 1] - pe) > 0; S[f"mitad + mitad si va a favor {m}m"] = y / 2 + np.where(fav, r, 0) / 2; S[f"mitad + mitad a ciegas {m}m"] = y / 2 + r / 2; S[f"1 + 1 si va a favor {m}m"] = y + np.where(fav, r, 0); S[f"1 + 1 a ciegas {m}m"] = y + r
def parte(F, V, n): a, b = J.ac(F), J.ac(V); d = np.maximum(e - n, 0); v = b[i, e] - b[i, d]; return np.where(v > 0, s * (a[i, e] - a[i, d]) / np.where(v > 0, v, 1), np.nan)
def peso(z, alto=1.5, bajo=.5):
    """Más tamaño si supera la mediana de las 100 operaciones anteriores de la misma regla."""
    med = pd.Series(z).groupby(reg).transform(lambda q: q.shift(1).rolling(100, min_periods=30).median()).to_numpy(); return np.where(np.isfinite(med) & np.isfinite(z), np.where(z > med, alto, bajo), np.nan)
XE = {n: parte(*E, w) for n, w in {"15m": 15, "60m": 60, "sesión": 1380}.items()}; XP = {n: s * (C[i, e - 1] - (C[i, np.maximum(e - 1 - w, 0)] if w < 1380 else O[i, 0])) / u for n, w in {"15m": 15, "60m": 60, "sesión": 1380}.items()}; XR = {n: np.where(tk, parte(*R, w), XE[n]) for n, w in {"15m": 15, "60m": 60, "sesión": 1380}.items()}
for n in XE: S[f"tamaño por flujo {n} (estimado)"] = y * peso(XE[n]); S[f"tamaño por precio {n}"] = y * peso(XP[n])
for n in XR: z = XR[n].copy(); med = pd.Series(np.where(tk, z, np.nan)).groupby(reg).transform("median").to_numpy(); S[f"tamaño por flujo {n} (ticks, mediana de la muestra)"] = np.where(tk, y * np.where(z > med, 1.5, .5), np.nan)
pd.set_option("display.width", 250, "display.max_columns", 30, "display.max_colwidth", 80)
for q in S: print("\n##", q); print(comparar(q, S[q]).unstack().to_string(header=False))
print("\nTamaño por flujo de la sesión, año por año (ganancia extra por operación, ATR):"); v = S["tamaño por flujo sesión (estimado)"] - y; w = np.isfinite(v); print(pd.Series(v[w]).groupby([reg[w], ses[w] // 10000]).mean().unstack().round(3).to_string())
W = pd.read_csv(sys.argv[2] + "/MEJORAS.csv"); q = W[W.cambio.str.startswith("tamaño") & W.grupo.isin(["TODAS", "RUPTURAS (T, ORB, previa)", "V"])]; print(q[["cambio", "grupo", "suma_ticks", "t_ticks", "suma_est_mismos", "t_est_mismos", "suma_est_2018", "t_est_2018"]].round(3).to_string(index=False))
