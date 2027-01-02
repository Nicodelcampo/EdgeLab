"""Paso 1: resultado neto y bruto (en ATR) de cada señal del SDK por mercado, sesión y ventana, y marca de volatilidad propia. Uso: PYTHONPATH=. python medir.py <carpeta_temporal> [mercados]"""
import pickle, sys, warnings; warnings.filterwarnings("ignore")
import numpy as np
from edgelab.holdout import a5_bloque
from edgelab.sdk import senales as Q
from edgelab.sdk.fichas import costo_puntos
MIC = dict(NQ="MNQ", ES="MES", YM="MYM", RTY="M2K", GC="MGC", SI="SIL", CL="MCL")
W = ((571, 955), (571, 720), (720, 955), (840, 955), (500, 955), (935, 959))
# señales de sólo precio que el SDK limita a índices: se prueban afuera, marcadas con '*'
EXT = {"DEVUELVE": {}, "IBS10": {}, "DIA_EXTREMO": {}, "CAIDA_FUERTE": {"propia": True}}
for m in (sys.argv[2:] or "ES NQ YM RTY EMD GC SI HG CL NG ZN ZB 6E 6B".split()):
    M = Q.cargar(m); assert all(a5_bloque(int(x)) == "DESC" for x in M.ses)
    u = np.asarray(Q.ancho_sesion(M), float); c = costo_puntos(MIC.get(m, m), "base") / u
    v = Q.volatilidad_propia(M); R = {}; mal = {}
    P = {x: M.primera(M.O, x, 5) for x in {x for w in W for x in w}}
    L = [(n, n, dict(s.parametros or {}), s) for n, s in Q.SENALES.items() if m in s.mercados and n != "VOLATILIDAD_PROPIA"]
    L += [(n + "*", n, p, Q.SENALES[n]) for n, p in EXT.items() if m not in Q.SENALES[n].mercados]
    for eti, n, p, s in L:
        try: d = s.funcion(M, **p); la = np.nan_to_num(np.asarray(d["lado"], float) * np.asarray(d["activa"]) * np.asarray(d["valida"]))
        except Exception as e: mal[eti] = repr(e)[:80]; continue
        hubo = False
        for a, b in W:
            if s.minuto_conocida(p) > a or ((a, b) == (935, 959) and n != "DIA_EXTREMO"): continue
            hubo = True; R[eti, a, b] = np.where(la != 0, la * (P[b] - P[a]) / u, np.nan).astype("f4")
        if not hubo: mal[eti] = f"se conoce en el minuto {s.minuto_conocida(p)}: no entra en ninguna ventana"
    pickle.dump(dict(ses=M.ses, c=c, alta=np.where(v["valida"], v["activa"].astype(float), np.nan), R=R, mal=mal), open(f"{sys.argv[1]}/{m}.pkl", "wb"))
    print(m, len(M.ses), "celdas", len(R), "costo ATR", round(float(np.nanmedian(c)), 4), "no corren", mal, flush=True); del M
