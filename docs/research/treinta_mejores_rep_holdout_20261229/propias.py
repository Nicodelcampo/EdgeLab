"""K68: ajusta — matrices de `momentum_con_motivo_20261226/base.py`, sin escalones de contrato. Las reglas que no son fichas: las 31 de momentum con motivo y fin de mes en divisas.
Los bloques a operar se piden en `mercado`; el indicador usa todo el pasado anterior a TERMINAL."""
import sys
from functools import lru_cache
from pathlib import Path
import numpy as np, pandas as pd
RAIZ = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(RAIZ / "momentum_con_motivo_20261226"))
_a, sys.argv = sys.argv, sys.argv[:1]
import base as B, reglas as R, segunda as V, tercera as W                 # noqa: E402
sys.argv = _a
from edgelab.holdout import a5_bloque                                      # noqa: E402
SIN_STOP = 1000.0


def fin_de_mes(M):
    """Último día hábil: si las acciones de EE. UU. subieron en el mes más de un rango medio, comprar 6E y 6B de 18:05 a 11:00; si bajaron, vender (`futuros_flujos_hora_fija_20261225/tanda3.py`)."""
    E = R.mk("ES"); r = pd.Series((E.p(1000) - np.asarray(E.O[:, :60], float)[np.arange(len(E.ses)), np.isfinite(E.O[:, :60]).argmax(1)]) / E.u, E.ses).fillna(0); mes = r.index // 100; a = r.groupby(mes).cumsum().groupby(mes).shift(1).reindex(M.ses).to_numpy()
    d = M.fecha.values.astype("M8[D]"); fin = (M.fecha + pd.offsets.MonthEnd(0) + pd.Timedelta(days=1)).values.astype("M8[D]"); ult = np.busday_count(d, fin) == 1; lado = np.where(np.abs(a) > 1, np.sign(a), 0.0); q = np.flatnonzero(ult & (lado != 0)); return B.operar(M, q, -355, 660, lado[q], SIN_STOP, 1)


REGLAS = {**{k: (f[0], f[1]) for D in (R.REGLAS, V.V2, W.V3) for k, f in D.items() if k != "STOPS_VARIOS_DIAS"}, "FIN_DE_MES_DIVISAS": (fin_de_mes, ("6E", "6B"))}


@lru_cache(maxsize=3)
def limpias(sym, carpeta):
    """Sesiones contiguas y lejos de un empalme, en cualquier bloque: `base.py` sólo guarda las de DESC."""
    from edgelab.sdk import senales as S
    M = S.cargar_con_pasado(sym, ("DESC",)); assert (M.ses == B.Mkt(sym, Path(carpeta)).ses).all(); return M.contigua & ~M.empalme & ~np.r_[False, M.empalme[:-1]]


def mercado(sym, carpeta, bloques):
    R.DIR = Path(carpeta); M = B.Mkt(sym, R.DIR)
    if tuple(bloques) != ("DESC",): M.ok = limpias(sym, carpeta) & np.isin([a5_bloque(int(x)) for x in M.ses], bloques) & np.isfinite(M.u)
    return M


def operar(regla, sym, carpeta, bloques=("DESC",)):
    M = mercado(sym, carpeta, bloques); o = REGLAS[regla][0](M); o = o[o.clase == 1].reset_index(drop=True); return o.assign(clase="EVENTO", R=o.bruto - o.costo)[["fecha", "clase", "lado", "bruto", "costo", "R"]]
