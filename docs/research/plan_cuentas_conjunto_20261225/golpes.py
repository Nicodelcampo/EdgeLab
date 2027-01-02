"""Golpes a los planes elegidos y a sus rivales. Uso: INTA=<temporal> python golpes.py "500:LH:crecer" ... (capital:arranque:cobros)"""
import sys

import numpy as np
import pandas as pd

import plan as P

if __name__ == "__main__":
    M, C, Q, E = (P.abre("todo", v) for v in (.5, 0.0, .25, 1.0)); G = P.abre("todo", .5, "_neg"); S, S0 = P.abre("sin2526", .5), P.abre("sin2526", 0.0); F = []
    fx = [k for k in M if k.startswith("ftmo")]; mez = lambda a, b: {**a, "hyro": b["hyro"]}                       # T+R+Z de a, COMBO de b
    CASOS = [("ventaja entera", E, {}), ("mitad (base)", M, {}), ("un cuarto", Q, {}), ("cero", C, {}), ("T+R+Z cero, COMBO mitad", mez(C, M), {}), ("T+R+Z mitad, COMBO cero", mez(M, C), {}), ("Lucid a precio de lista (139,43)", M, dict(pl=139.43)),
             ("1 de 5 cobros negado", G, {}), ("Lucid cierra al mes 9", M, dict(fin_l=10)), ("Hyro cierra al mes 9", M, dict(fin_h=10)), ("cierran las dos al mes 9", M, dict(fin_l=10, fin_h=10)), ("negado + cierran las dos", G, dict(fin_l=10, fin_h=10)),
             ("reserva de 300 por Lucid nueva", M, dict(rl=300.)), ("nada a propio", M, dict(rep=1e18)), ("sin 2025-26, mitad", S, {}), ("sin 2025-26, cero", S0, {})]
    for a in sys.argv[1:]:
        cap, arr, modo = a.split(":")
        for nom, d, k in CASOS: F.append(dict(capital=int(cap), arranque=P.NOM[arr], cobros=modo, caso=nom) | P.res(P.corre(d, int(cap), arr, modo, **k)))
    T = pd.DataFrame(F).round(3); T.to_csv(P.A / "T2_GOLPES.csv", index=False); pd.set_option("display.width", 250)
    print(T["capital arranque cobros caso neto12 med12 pierde12 neto24 med24 pierde24 peor5_24 mes_1er_cobro puesta_media puesta_max cobrado24 en_propio".split()].round(2).to_string(index=False))
