"""K68: excluye — el motor de fichas no opera la sesión del empalme ni la siguiente. Vecinas de las reglas leídas afuera y de las que no. Uso: medir.py --ops REGLA... (guarda operaciones en /dev/shm, por tandas) y después medir.py todas. Sólo DESC."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from edgelab.sdk import estrategias as E, fichas as F, vecinas as V
from edgelab.sdk.tanda import exigir_subido

AQ = Path(__file__).resolve().parent; RAIZ = AQ.parents[2]; IDX = ["ES", "NQ", "YM", "RTY"]; LOCAL = Path("/dev/shm/vecinas")
SIN_LEER = {"BCE_SIGUE": None, "FED_1445": dict(senal="PRE_FOMC", mercados=IDX, ventana=["14:45", "15:55"], unidad="tr20", invertir=True), "ID08": dict(senal="DESCOMPRESION_VIX9D", mercados=IDX, ventana=["18:30", "15:55"], stop_atr=1., costo="hora"), "NOCHE_NQ": dict(senal="SIEMPRE", mercados=["NQ"], ventana=["18:05", "03:00"], unidad="tr20", costo="hora")}
MIDE = {"neto de DESC": "neto", "t de DESC": "t", "vecinas que ganan": "ganan", "vecinas contra la regla": "conserva", "p de la familia": "menos_p"}


def main(pedidas):
    C = E.catalogo(); L = {r["regla"]: r for r in json.loads((RAIZ / "config/conservacion.json").read_text(encoding="utf-8"))["lecturas"]}; quiere = pedidas or [*(k for k in C if k in L), *SIN_LEER]; H, todas = {}, []
    for k in quiere:
        f = SIN_LEER.get(k) or {a: b for a, b in C[k]["ficha"].items() if a != "id"}; H[k] = V.armar(f); todas += [{**x, "id": f"{k}|{n}"} for n, x in H[k].items()]
    if sys.argv[1] == "--ops": pd.to_pickle(F.operaciones(todas, procesos=3), LOCAL / f"{quiere[0]}.pkl"); return
    O = {a: b for g in LOCAL.glob("*.pkl") for a, b in pd.read_pickle(g).items()}; filas, det = [], []
    for k in quiere:
        T = V.tabla({n: O[f"{k}|{n}"] for n in H[k]}, int(C.get(k, {}).get("desde", 0)))
        try: r = V.juzgar(T, np.random.default_rng(30))
        except ValueError as x: print(k, "no se juzga:", x); continue
        d = T[T.index >= 20200101]; x = T.iloc[:, 0].dropna(); filas.append(dict(regla=k, **r, t=x.mean() / x.std() * len(x) ** .5, conserva=r["promedio_vecinas"] / r["neto"], vecinas_desde_2020=d.iloc[:, 1:].mean().mean(), afuera=L.get(k, {}).get("fuera", np.nan))); det.append(pd.DataFrame(dict(regla=k, variante=T.columns, dias=T.count().to_numpy(), neto=T.mean().to_numpy())))
    R = pd.DataFrame(filas); R["menos_p"] = -R.p_familia; R.drop(columns="menos_p").round(4).to_csv(AQ / "REGLAS.csv", index=False); pd.concat(det).round(4).to_csv(AQ / "VARIANTES.csv", index=False); print(R.drop(columns="menos_p").round(3).to_string()); q = R[R.afuera.notna()]; az = np.random.default_rng(31); P = []
    if len(q) < 10: return
    for n, c in MIDE.items():
        a, b = q[c].rank().to_numpy(), q.afuera.rank().to_numpy(); s = np.corrcoef(a, b)[0, 1]; z = np.array([np.corrcoef(a, az.permutation(b))[0, 1] for _ in range(4000)]); P.append(dict(medida=n, orden=s, p=(1 + (z >= s).sum()) / 4001))
    P = pd.DataFrame(P).round(3); P.to_csv(AQ / "PREDICE.csv", index=False); print(len(q), "leídas\n", P.to_string())


if __name__ == "__main__": exigir_subido(AQ); LOCAL.mkdir(exist_ok=True); main(sys.argv[2:])
