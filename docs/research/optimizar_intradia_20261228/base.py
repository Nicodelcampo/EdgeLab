"""K68: excluye — operaciones sin empalmes de `combinaciones_intradia_20261227/operaciones.py`. Tablas base de todas las reglas, ya controladas por `edgelab.sdk.variantes`."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

AQUI = Path(__file__).parent; DESDE = 20180101; STOP_PUNTAJE = .4
sys.path[:0] = [str(AQUI.parent / "combinaciones_intradia_20261227"), str(AQUI.parent / "mejorar_todas_20261227")]
from medir import reglas  # noqa: E402
from puntaje import condiciones, mercados, panel  # noqa: E402

from edgelab.sdk import estrategias as X, fichas as F, senales as S, variantes as V  # noqa: E402


def tablas(D):
    """(regla, mercado, velas, tabla). Franklin, AFLOJA y TARDE no guardan la hora de su stop y SOM marca velas de cinco minutos: `ubicar_salida`. C entra con una orden dentro de la vela y `reloj` le quitaba un minuto de más."""
    MM = mercados(); P = {s: panel(M) for s, M in MM.items()}; T = []; o = F.operar(MM["NQ"], F.completar(X.catalogo()["RUPTURA_PREVIA"]["ficha"]), detalle=True); o = o[o.clase == "EVENTO"].reset_index(drop=True); ti = pd.to_datetime(o.fecha.astype(str)); h = lambda m: pd.to_timedelta(m, "m")
    RP = pd.DataFrame(dict(t_in=ti + h(o.m_ent), t_out=ti + h(o.m_sal), lado=o.lado, precio=o.p_ent, bruto=o.bruto * o.riesgo_pts, fecha=o.fecha, sale=o.fecha))
    for n, s, o in reglas(D, MM) + [("RUPTURA_PREVIA", "NQ", RP)]:
        o = o.reset_index(drop=True); M = MM[s]; x = condiciones(o, s, MM, P); i = P[s]["fila"].reindex(o.fecha).to_numpy().astype(int); m0 = x.m.to_numpy(int) - S.M0 + (n == "C"); e = np.where(np.isfinite(o.precio), o.precio, P[s]["C"][i, m0 - 1]); y = o.t_out.dt.hour.to_numpy() * 60 + o.t_out.dt.minute.to_numpy(); y0 = np.where(o.fecha == o.sale, np.minimum(np.where(y >= 1080, y - 1440, y) - S.M0, S.COLUMNAS_MIN - 1), -1)
        t = pd.DataFrame(dict(fecha=o.fecha, i=i, m0=m0, y0=y0, lado=o.lado.astype(float), e=e, a=P[s]["ancho"][i], b=x.R, costo=x.costoR))
        if n == "SOM": t["y0"] = V.ubicar_salida(M, t, velas=5)
        elif n.startswith("FRANKLIN"): t["y0"] = V.ubicar_salida(M, t, stop=o.riesgo.to_numpy(float))
        elif n.startswith(("AFLOJA", "TARDE")): t["y0"] = V.ubicar_salida(M, t, stop=STOP_PUNTAJE * t.a.to_numpy())
        T.append((n, s, M, V.preparar(M, t, limite=n == "C" or n.startswith("FRANKLIN"), nombre=n)))
    return T
