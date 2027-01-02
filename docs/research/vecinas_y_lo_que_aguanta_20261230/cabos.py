"""K68: excluye — sesiones con empalme fuera. Dos cabos: la Fed de las 14:45 (no hay ficha que la opere) y con qué costo dan ID08 y la noche del Nasdaq lo que se publicó. Sólo DESC."""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

from edgelab import noticias
from edgelab.sdk import fichas as F, senales as S, vecinas as V
from edgelab.sdk.tanda import exigir_subido

AQ = Path(__file__).resolve().parent; sys.path.insert(0, str(AQ)); IDX = ["ES", "NQ", "YM", "RTY"]; HORAS = [885, 845, 855, 870, 900, 915, 930]          # primero la regla; las otras seis, las de la tanda original


def fed(s):
    M = S.cargar_con_pasado(s, ("DESC",)); c = noticias.cargar(); t = c.ts_utc.dt.tz_convert("America/New_York"); q = (c.evento == "FOMC_DECISION") & (t.dt.hour * 60 + t.dt.minute == 840); dia = (t.dt.year * 10000 + t.dt.month * 100 + t.dt.day)[q]
    a = S.ancho_sesion(M); k = np.isin(M.ses, dia) & M.pedidas() & ~M.empalme; sale = M.primera(M.O, 955, 5); costo = F.costo_puntos(S.MICRO[s], "base"); return pd.DataFrame({h: ((M.primera(M.O, h, 5) - sale - costo) / a)[k] for h in HORAS}, M.ses[k])


def main():
    with ProcessPoolExecutor(3) as ex: P = list(ex.map(fed, IDX))
    T = pd.concat(P).groupby(level=0).mean().sort_index(); filas = [dict(regla="FED_1445", **V.juzgar(T, np.random.default_rng(30)), vecinas_desde_2020=T[T.index >= 20200101].iloc[:, 1:].mean().mean())]
    i = dict(senal="DESCOMPRESION_VIX9D", mercados=IDX, ventana=["18:30", "15:55"], stop_atr=1.); n = dict(senal="SIEMPRE", mercados=["NQ"], ventana=["18:05", "03:00"], unidad="sesion20"); q = {"ID08 costo fijo": i, "NOCHE_NQ contrato chico": n, "NOCHE_NQ contrato grande": {**n, "contrato": "mini"}}
    H = {k: V.armar(f) for k, f in q.items()}; O = F.operaciones([{**x, "id": f"{k}|{m}"} for k, h in H.items() for m, x in h.items()], procesos=3)
    for k, h in H.items():
        T = V.tabla({m: O[f"{k}|{m}"] for m in h}); r = V.juzgar(T, np.random.default_rng(30)); x = O[f"{k}|la regla"]; x = x[x.clase == "EVENTO"]; filas.append(dict(regla=k, **r, vecinas_desde_2020=T[T.index >= 20200101].iloc[:, 1:].mean().mean(), por_operacion=x.R.mean(), operaciones=len(x)))
    R = pd.DataFrame(filas).round(4); R.to_csv(AQ / "CABOS.csv", index=False); print(R.to_string())


if __name__ == "__main__": exigir_subido(AQ); main()
