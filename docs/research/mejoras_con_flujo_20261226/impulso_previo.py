"""Rupturas del NQ (T, ORB_NQ, RUPTURA_PREVIA): ¿conviene poner más tamaño cuando el precio ya venía a favor en los minutos previos? Sólo DESC. Uso: impulso_previo.py <carpeta de módulos>
El umbral de cada operación sale de las 40 anteriores de su regla. Se compara el Sharpe diario (no depende del tamaño total) contra el mismo recuento sorteado. K68: excluye — todo dentro de la sesión."""
import sys

import numpy as np
import pandas as pd
from examen_tick import RUPT
from mejoras import operaciones

from edgelab.sdk import senales as Q

if __name__ == "__main__":
    M = Q.cargar_con_pasado("NQ", ("DESC",)); T = operaciones(sys.argv[1], M); T = T[T.regla.isin(RUPT)].sort_values(["ses", "ce"], kind="stable").reset_index(drop=True); C = pd.DataFrame(M.C).ffill(axis=1).to_numpy(); i, c, s, u = T.i.to_numpy(), T.ce.to_numpy(), T.s.to_numpy(), T.U.to_numpy(); dias = M.ses[(M.bloque == "DESC") & (M.ses >= 20180101)]; rng = np.random.default_rng(2)
    sh = lambda w, q: (lambda x: x.mean() / x.std() * 252 ** .5)(pd.Series((T.y.to_numpy() * w)[q]).groupby(T.ses.to_numpy()[q]).sum().reindex(dias[(dias >= T.ses[q].min()) & (dias <= T.ses[q].max())], fill_value=0))
    print("operaciones", len(T)); reglas = {"las tres": np.ones(len(T), bool), **{k: (T.regla == k).to_numpy() for k in RUPT}}; per = {"todo": np.ones(len(T), bool), "2018–21": (T.ses < 20220101).to_numpy(), "2022–jul 25": ((T.ses >= 20220101) & (T.ses < 20250801)).to_numpy(), "ago 25→": (T.ses >= 20250801).to_numpy()}
    for W in (30, 45, 60, 90, 120):
        x = pd.Series(s * (C[i, c - 1] - C[i, np.maximum(c - 1 - W, 0)]) / u)
        for corte in (.5, .67):
            um = x.groupby(T.regla).transform(lambda z: z.shift(1).rolling(40, min_periods=15).quantile(corte)); a = (x > um).to_numpy(); sirve = um.notna().to_numpy(); w = np.where(a, 2., 1.); txt = f"{W:>3}m > pct {corte:.0%}"
            for n, q in reglas.items():
                L = []
                for m, z in per.items(): v = q & z & sirve; L.append(f"{sh(np.ones(len(T)), v):.2f}→{sh(w, v):.2f}" + (f" (sólo a favor {sh(a * 1., v):.2f})" if m == "todo" else ""))
                if n == "las tres":
                    v = sirve; g = T.regla.to_numpy(); b = sh(w, v); az = []
                    for _ in range(150):
                        ww = w.copy()
                        for k in RUPT: j = np.flatnonzero(v & (g == k)); ww[j] = np.roll(w[j], rng.integers(5, len(j) - 5))
                        az.append(sh(ww, v))
                    L.append(f"p contra corrido {np.mean(np.array(az) >= b):.2f} | por op a favor {T.y[v & a].mean():+.3f} y no {T.y[v & ~a].mean():+.3f}")
                print(txt, f"{n:<15}", " | ".join(L))
