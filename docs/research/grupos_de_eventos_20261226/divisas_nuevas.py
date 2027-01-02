"""Prueba congelada del grupo de bancos centrales en cuatro divisas nuevas y con Canadá. Uso: divisas_nuevas.py HISTDATA CANADA.json"""
# K68: ajusta — divisas al contado, sin cambio de contrato.
import json, sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
AQ = Path(__file__).parent; sys.path[:0] = [str(AQ.parent / "obligados_nuevos_20261226")]
import afuera as A, no_vistos as N
from reglas import B, en
from segunda import FE
HD = Path(sys.argv[1]); CA = {pd.Timestamp(x) for x in json.loads(Path(sys.argv[2]).read_text())}
SP = dict(USDCAD=.0150, NZDUSD=.0220, AUDUSD=.0143, USDCHF=.0146)          # punta sobre rango medio; las dos primeras son estimadas
BK = dict(BCE=("13:45", "Europe/Berlin", FE["BCE"]), INGLATERRA=("12:00", "Europe/London", FE["BOE"] - FE["BCE"]), JAPON=("12:00", "Asia/Tokyo", FE["BOJ"]), SUIZA=("09:30", "Europe/Zurich", FE["SNB"]), AUSTRALIA=("14:30", "Australia/Sydney", FE["RBA"]))
CAN = {"09:00": lambda f: f.year < 2013, "10:00": lambda f: 2013 <= f.year < 2024, "09:45": lambda f: f.year >= 2024}


def una(s):
    if not (HD / f"{s}_s.npz").exists(): N.armar((s, (f"{HD}/{s.lower()}:2006-01-01:2026-10-01", "America/New_York", 570), HD))
    B.costo = lambda y, a, b: (np.zeros(np.shape(a)), True); M = B.Mkt(s, HD); L = []; todos = set().union(*(x[2] for x in BK.values()), CA)
    for b, (h, z, d) in {**BK, **{f"CANADA {h}": (h, "America/New_York", {x for x in CA if q(x)}) for h, q in CAN.items()}}.items():
        T = A.regla(M, h, z, d); T = T[(T.clase == 1) | ~T.fecha.isin([int(f"{x:%Y%m%d}") for x in todos])]; L.append(T.assign(banco=b.split()[0], costo=SP[s]))
    reloj = {}
    if s == "USDCAD":
        w = slice(530 - B.M0, 620 - B.M0); r = pd.DataFrame(np.asarray(M.H[:, w], float) - np.asarray(M.L[:, w], float)); q = en(M, CA); y = M.fecha.year
        reloj = {int(k): f"{divmod(530 + int(r[q & (y == k)].mean().argmax()), 60)[0]:02d}:{(530 + int(r[q & (y == k)].mean().argmax())) % 60:02d}" for k in sorted(set(y[q]))}
    return pd.concat(L), reloj


if __name__ == "__main__":
    with Pool(4) as p: R = p.map(una, list(SP), chunksize=1)
    print("reloj de Canadá, minuto más movido por año:", *[r for _, r in R if r]); T = pd.concat([x for x, _ in R]); T["neto"] = T.bruto - T.costo; T["y"] = T.fecha // 10000; T.to_pickle(HD.parent / "divisas_nuevas.pkl")
    E, C = T[T.clase == 1], T[T.clase == 0]; visto = ((E.sym == "AUDUSD") & (E.banco == "AUSTRALIA") | (E.sym == "USDCHF") & (E.banco == "SUIZA")) & (E.y >= 2016)
    f = lambda x: pd.Series(dict(n=len(x), dias=x.fecha.nunique(), bruto=x.bruto.mean(), neto=x.neto.mean(), t=B.t_dia(x.neto, x.fecha)))
    E = E.assign(todo="CONJUNTO", par=np.where(E.y % 2 == 0, "par", "impar"), ep=np.where(E.y >= 2020, "desde 2020", "antes")); X = E[~visto]
    print(pd.concat([X.groupby(k).apply(f) for k in ("todo", "banco", "sym", "par", "ep")]).round(3).to_string()); m = B.medir(pd.concat([X, C])); print("control", round(m["ctrl"], 4), "t de la diferencia", round(m["t_dif"], 2), "| lo ya visto, aparte:", f(E[visto]).round(3).to_dict())
    print(X.pivot_table(index="banco", columns="sym", values="bruto").round(2).to_string())
