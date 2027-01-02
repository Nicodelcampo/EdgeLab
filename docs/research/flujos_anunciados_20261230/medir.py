"""K68: ajusta — matrices de base.py; entra y sale en la misma sesión. Flujos que se conocen antes. Uso: medir.py MATRICES [--cuenta | --futuro]. Sólo DESC."""
import sys
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import numpy as np, pandas as pd
from edgelab.sdk import flujos_publicos as P, tanda as N
AQ = Path(__file__).resolve().parent; _s = spec_from_file_location("base_mom", AQ.parent / "momentum_con_motivo_20261226/base.py"); B = module_from_spec(_s); sys.modules["base_mom"] = B; _s.loader.exec_module(B)


def nuevas(ses): b = P.salidas_a_bolsa(); return np.searchsorted(b, ses, "right") - np.searchsorted(b, ses, "left")


def del_dia(ses): return -(nuevas(ses) > 0).astype(float)


def semana(ses):
    x = pd.Series(nuevas(ses), ses, dtype=float).rolling(5).sum(); x[x.index < 20190101] = np.nan; return -(N.tercios(x, 120).to_numpy() > 0).astype(float)


def en_sesion(fechas, ses):
    """Marca la primera sesión en o después de cada fecha, si llega en cinco días."""
    k = np.searchsorted(ses, fechas); q = k < len(ses); f, k = np.asarray(fechas)[q], k[q]; d = lambda z: pd.to_datetime(pd.Series(z).astype(str)); q = ((d(ses[k]) - d(f)).dt.days <= 5).to_numpy(); s = np.zeros(len(ses)); s[k[q]] = 1.; return s


def cobro(ses):
    """Día 15 y fin de mes (o el hábil previo) por calendario, y la sesión siguiente. El feriado sale del calendario, no de los precios."""
    from pandas.tseries.holiday import USFederalHolidayCalendar as H
    a, z = pd.Timestamp(str(ses[0])), pd.Timestamp(str(ses[-1])); hab = pd.offsets.CustomBusinessDay(calendar=H()); F = []
    for m in pd.date_range(a, z, freq="MS"): F += [hab.rollback(m + pd.Timedelta(days=14)), hab.rollback(m + pd.offsets.MonthEnd(0))]
    F = F + [f + hab for f in F]; return np.isin(ses, [int(f.strftime("%Y%m%d")) for f in F]).astype(float)


def presion(ses):
    T = P.tesoro(); c = P.cupones(T); return cobro(ses) + en_sesion(c.index.to_numpy()[(c > c.shift(1).rolling(24, min_periods=12).median()).to_numpy()], ses) + np.isin(ses, P.recompras()) - N.tercios(P.caja(T), 120).reindex(ses).fillna(0.).to_numpy() + del_dia(ses) + semana(ses)


def sumada(ses): x = presion(ses); return np.where(np.abs(x) >= 2, np.sign(x), 0.)


IDEAS = {"1 SALIDA DEL DIA": N.Regla("RTY", del_dia, "09:32", "15:55"), "2 SEMANA CARGADA": N.Regla("RTY", semana, "09:32", "15:55"), "3 DIA DE COBRO": N.Regla("RTY", cobro, "09:32", "15:55"),
         "4 PRESION SUMADA": N.Regla("RTY", sumada, "09:32", "15:55"), "5 PRESION a favor": N.Regla("RTY", sumada, "10:01", "15:55", mira="10:00")}
REPLICAS = {f"{k[0]} en {s}": r.en(s) for s in ("ES", "NQ", "YM") for k, r in IDEAS.items()}
if __name__ == "__main__": N.principal(B, IDEAS, REPLICAS, AQ, sys.argv[1:])
