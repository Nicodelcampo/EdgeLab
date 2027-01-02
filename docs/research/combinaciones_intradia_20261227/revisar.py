"""K68: excluye — usa las operaciones de `combinar.py`. Revisión de las dos que con las cuatro condiciones ganan (1 y 2): lados, mercados, hora de entrada, stop, cada condición sacada, etapas y azar dentro del año."""
from concurrent.futures import ThreadPoolExecutor
import sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
from combinar import Dato, IND, OTROS, armar, operar
from edgelab.sdk import en_cuenta as E
from puntaje import t_dia
def f(x): n = x.R - x.costoR; return f"ops {len(x):4d} días {x.fecha.nunique():4d} neto {n.mean():+.3f} t {t_dia(n, x.fecha):5.2f}" if len(x) > 9 else f"ops {len(x)}"
def main():
    sm = IND + OTROS
    with ThreadPoolExecutor(4) as ex: D = dict(zip(sm, ex.map(Dato, sm)))
    R = [r for r in armar(D) if r[0] in (1, 2)]; g = np.random.default_rng(3)
    for n, horas in ((1, (571, 575, 585, 600)), (2, (900, 905, 915))):
        rs = [r for r in R if r[0] == n]; T = pd.concat([operar(D, *r) for r in rs]); C = T[T.puntaje == 4]; print(f"\n== {n}\nlados:", {l: f(C[C.lado == l]) for l in (1, -1)}); print("hecho solo por lado:", {l: f(T[T.lado == l]) for l in (1, -1)}); print("mercados:", {s: f(C[C.mercado == s]) for s in IND}); et = pd.cut(C.fecha // 10000, [0, 2011, 2015, 2019, 2023, 2026]); print("etapas:", {str(k): f(x) for k, x in C.groupby(et)})
        d = (C.R - C.costoR).groupby(C.fecha).mean().sort_values(ascending=False); print("sin los 5 mejores días:", round(d.iloc[5:].mean(), 3), "| mediana", round(d.median(), 3))
        for q in range(4): m = T[[f"c{i + 1}" for i in range(4) if i != q]].sum(axis=1) == 3; print(f"  sin exigir c{q + 1}:", f(T[m]), "| esas tres pero c falla:", f(T[m & (T[f'c{q + 1}'] == 0)]))
        for h in horas: V = pd.concat([operar(D, r[0], r[1], r[2], r[3], h, r[5]) for r in rs]); print("  entrada", h, f(V[V.puntaje == 4]))
        for s in (.25, .7, 9): V = pd.concat([operar(D, *r, stop=s) for r in rs]); print("  stop", s, f(V[V.puntaje == 4]))
        for l in (1, -1):
            x = T[T.lado == l]; P = x.assign(k=(x.puntaje == 4)).set_index(["fecha", "mercado"]); K, RR = P.k.unstack().fillna(False).to_numpy(bool), P.R.unstack().to_numpy(); an = np.array(sorted(x.fecha.unique())) // 10000; az = []
            for _ in range(500): o = np.lexsort((g.random(len(an)), an)); az.append(np.nanmean(np.where(K[o], RR, np.nan)))
            print("  azar dentro del año, lado", l, ": bruto", round(x.R[x.puntaje == 4].mean(), 3), "azar", round(np.mean(az), 3), "p", np.mean(np.array(az) >= x.R[x.puntaje == 4].mean()))
        for s in (None, "NQ", "ES"): x = C[(C.fecha >= 20180101) & ((C.mercado == s) | (s is None))]; j = E.juzgar(x, E.conservacion()["otra"]); print("  cuenta", s, j and {k: j[k] for k in ("dias_mes", "neto_usd", "sharpe_hoy", "corr_orb", "sola_neto", "con_orb_neto", "con_orb_pierde", "veredicto")})
if __name__ == "__main__": main()
