"""Rupturas que siguen al cierre extremo de ayer contra las demás. Uso: no_perseguir.py → NO_PERSEGUIR.csv

K68: excluye — `previo` exige sesión contigua y las operaciones no usan días de empalme."""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

DIR = Path(__file__).resolve().parent; ROOT = DIR.parents[2]; sys.path.insert(0, str(ROOT))
from edgelab.sdk import fichas as F, senales as S  # noqa: E402

E = {e["id"]: e["ficha"] for e in json.loads((ROOT / "config/estrategias.json").read_text(encoding="utf-8"))["estrategias"] if e["id"] in ("ORB_NQ", "RUPTURA_PREVIA")}


def _m(a):
    k, sym = a; M = S.cargar_con_pasado(sym, ("DESC",)); o = F.operar(M, dict(E[k], id=k, mercados=[sym], costo="hora"), detalle=True).drop(columns="stop"); c = M.primera(M.O, 955, 5); h, lo = M.rango(S.M0, 955); q = (c - lo) / (h - lo) - .5; p1 = M.previo(q); p2 = M.previo(p1)
    return o.assign(regla=k, mercado=sym, a1=o.lado * pd.Series(p1, index=M.ses).reindex(o.fecha).to_numpy(), a2=o.lado * pd.Series(p2, index=M.ses).reindex(o.fecha).to_numpy())


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as ex: O = pd.concat(ex.map(_m, [(k, s) for k in E for s in S.INDICES]), ignore_index=True)
    fil = []; g = np.random.default_rng(2); O["y"] = O.fecha // 10000; O = O[np.isfinite(O.a1) & np.isfinite(O.a2)]
    grupos = [(k, m, c, O[(O.regla == k) & (O.mercado == m) & (O.clase == ("EVENTO" if c else "NADA"))]) for k in E for m in S.INDICES for c in (True, False)] + [("TODAS", "ES+YM+RTY", c, O[(O.mercado != "NQ") & (O.clase == ("EVENTO" if c else "NADA"))]) for c in (True, False)]
    for k, m, c, o in grupos:
        for u in (.15, .25, .35):
            x = o.R.to_numpy(); b = (o.a1 > u).to_numpy(); d = x[~b].mean() - x[b].mean(); dias = pd.factorize(o.fecha)[0]; nd = dias.max() + 1; f = np.bincount(dias, b) / np.bincount(dias); s = []
            for _ in range(1000): z = (f[g.permutation(nd)][dias] > .5); s.append(x[~z].mean() - x[z].mean())
            b2 = (o.a2 > u).to_numpy(); y = o.y.to_numpy(); dd = lambda w: x[w & ~b].mean() - x[w & b].mean()
            fil.append(dict(regla=k, mercado=m, con_contexto=c, corte=u, ops=len(x), persigue=int(b.sum()), R_todas=x.mean(), R_persigue=x[b].mean(), R_resto=x[~b].mean(), total_todas=x.sum(), total_resto=x[~b].sum(), dif=d, p=(1 + sum(v >= d for v in s)) / 1001, dif_dos_atras=x[~b2].mean() - x[b2].mean(), dif_par=dd(y % 2 == 0), dif_impar=dd(y % 2 == 1), dif_hasta_2019=dd(y < 2020), dif_desde_2020=dd(y >= 2020)))
    T = pd.DataFrame(fil); T.round(3).to_csv(DIR / "NO_PERSEGUIR.csv", index=False, lineterminator="\n"); pd.set_option("display.width", 250); print(T.round(3).to_string())
