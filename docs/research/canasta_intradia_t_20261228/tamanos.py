"""K68: excluye — parte de `patas_trz.py`. T siempre igual contra T con más tamaño los días de siete causas o más, sola y en T+R+Z, en cuentas de tres tamaños. Sólo DESC desde 2020. Uso: tamanos.py CARPETA_LOCAL"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from patas_trz import DESDE, LICENCIA, caminos, de_modulos, junta  # noqa: E402

from edgelab.propfirm import rotacion as RT  # noqa: E402
from edgelab.sdk import en_cuenta as E, senales as S  # noqa: E402

CUENTAS = {"50K": ((3000, 2000, 1200, 150, 2000, 97.6), 500.0), "100K": ((6000, 3000, 1800, 200, 2500, 155.0), 800.0), "150K": ((9000, 4500, 2700, 250, 3000, 232.9), 1200.0)}


def cuenta(p, w, cual):
    a, bolsillo = CUENTAS[cual]; plan = RT.lflex(*a, cons_e=.5, dmin=2); lo = np.minimum(np.minimum(w, p), 0.0); r = RT.rotar(E._caminos(len(p)), np.stack([p, p]), np.stack([lo, lo]), np.stack([plan]), np.zeros(1, np.int64), np.ones(1), np.ones(1), bolsillo, 1.0, 1, 10, 10, 0, 1e18, 0, 0., 0., 0., -1, 10, 0)[:, 1]
    return round(float(r.mean())), round(float((r < 0).mean()), 2)


def main(local):
    M = S.cargar_con_pasado("NQ", ("DESC",)); v = pd.read_pickle(local / "MEJORAR.pkl"); alto = set(v[(v.regla == "T") & (v.puntaje >= 7)].fecha); e = M.empalme.copy(); e[1:] |= M.empalme[:-1]; f = M.ses[M.pedidas() & ~e & (M.ses >= DESDE)]; G = caminos(M, de_modulos({k: pd.read_pickle(local / f"{k}_NQ.pkl") for k in LICENCIA}, alto), f); R = []; j = lambda ks, q: junta(G, ks, q)
    for otras in ((), ("R", "Z")):
        for n, x in (("1 siempre", ("T",)), ("1 y 2 con causas", ("T", "TX")), ("2 siempre", ("T", "T")), ("2 y 4 con causas", ("T", "T", "TX", "TX")), ("2 y 3 con causas", ("T", "T", "TX")), ("0 y 1: sólo con causas", ("TX",)), ("0 y 2: sólo con causas", ("TX", "TX"))):
            p, _ = j((*x, *otras), 1.0); r = dict(con="+".join(("T", *otras)), micros=n, sharpe=round(p.mean() / p.std() * 252 ** .5, 2), usd_mes=round(p.mean() * 21))
            for c in CUENTAS:
                for q in (.5, 1.0): r[f"{c}_{q:g}"], r[f"{c}_{q:g}_pierde"] = cuenta(*j((*x, *otras), q), c)
            R.append(r)
    R = pd.DataFrame(R); R.to_csv(AQUI_CSV, index=False); print(R.to_string())


AQUI_CSV = Path(__file__).resolve().parent / "TAMANOS.csv"
if __name__ == "__main__": main(Path(sys.argv[1]))
