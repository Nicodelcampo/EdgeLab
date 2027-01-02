"""Vecinas, otros mercados, fechas al azar y solapamiento de las dos causas que pasaron el tanteo. Uso: vecinas.py → VECINAS.csv

K68: excluye — lo mismo que reglas.py."""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

DIR = Path(__file__).resolve().parent; sys.path.insert(0, str(DIR))
import reglas as G  # noqa: E402
from reglas import F, S  # noqa: E402

ENER, MAT, IND = ("CL", "NG"), ("GC", "SI", "HG"), G.IND


def cinco(M, k=5, x=2.0, lado=-1, sube=1):
    d = G._cinco(M, k); return G.res(sube * d >= x, sube * d > 0, np.full(len(d), float(lado)))
def casos():
    c = {}; g = lambda n, f, ms, a="09:05", b="14:25", s=.5: c.__setitem__(n, (f, ms, a, b, s, S.M0))
    for ms, nm in ((ENER, "energía"), (("CL",), "CL"), (("NG",), "NG"), (MAT, "metales")):
        g(f"productor {nm} base", lambda M: cinco(M), ms)
    for k in (3, 10):
        g(f"productor energía {k} sesiones", lambda M, k=k: cinco(M, k, 2 * (k / 5) ** .5), ENER)
    for x in (1.0, 1.5, 2.5, 3.0): g(f"productor energía umbral {x}", lambda M, x=x: cinco(M, 5, x), ENER)
    for a, b in (("18:05", "14:25"), ("09:05", "12:00"), ("12:00", "14:25"), ("03:00", "14:25"), ("09:31", "15:55")): g(f"productor energía {a} a {b}", lambda M: cinco(M), ENER, a, b, 1. if a == "18:05" else .5)
    g("productor energía cayó → comprar", lambda M: cinco(M, 5, 2.0, 1, -1), ENER); g("productor energía cayó → vender", lambda M: cinco(M, 5, 2.0, -1, -1), ENER)
    e = lambda n, f, ms, a="09:31", s=.5: c.__setitem__(n, (f, ms, a, "15:55", s, 570))
    for ms, nm in ((("NQ",), "NQ"), (("ES",), "ES"), (("YM", "RTY"), "YM y RTY")): e(f"gigante día {nm} 0,2", lambda M: G.gigante_dia(M), ms)
    for x in (0.0, .1, .3, .4): e(f"gigante día NQ ES {x}", lambda M, x=x: G.gigante_dia(M, x), ("NQ", "ES"))
    e("gigante día NQ ES entra 10:00", lambda M: G.gigante_dia(M), ("NQ", "ES"), "10:00")
    return c


def _m(sym):
    M = S.cargar_con_pasado(sym, ("DESC",)); out = []
    for i, (n, (f, ms, a, b, s, d)) in enumerate(casos().items()):
        if sym in ms:
            k = f"VEC{i}"; S.SENALES[k] = S.Senal(f, ms, d, "obligados_tercera_20261227"); out.append(F.operar(M, dict(id=k, senal=k, mercados=[sym], ventana=[a, b], unidad="sesion20", stop_atr=s, costo=G._costo(sym))).drop(columns="stop").assign(regla=n, riesgo_u=s))
    return pd.concat(out)


def azar(o, n=4000):
    """Fracción de sorteos de la misma cantidad de días (entre eventos y controles) que igualan el bruto por día."""
    d = (o.bruto * o.riesgo_u).groupby([o.fecha, o.clase]).mean().unstack(); e = d.EVENTO.dropna(); p = np.r_[e, d.NADA[d.EVENTO.isna()].dropna()]; g = np.random.default_rng(3)
    return float((np.array([g.choice(p, len(e), False).mean() for _ in range(n)]) >= e.mean()).mean())


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as ex: O = pd.concat(ex.map(_m, (*ENER, *MAT, *IND)), ignore_index=True)
    f = []
    for n in casos():
        o = O[O.regla == n]; f.append(G.fila(o, n) | dict(p_azar=azar(o)))
    T = pd.DataFrame(f).drop(columns=["bruto_par", "sobre_costo_par", "control_par"]).round(4); T.to_csv(DIR / "VECINAS.csv", index=False, lineterminator="\n"); pd.set_option("display.width", 260); print(T.round(3).to_string())
