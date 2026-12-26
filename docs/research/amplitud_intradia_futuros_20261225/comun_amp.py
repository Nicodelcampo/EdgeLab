"""Une la amplitud (acciones) con los futuros por minuto. La vela de futuros rotula su INICIO: precio a las T = apertura de la vela T.
La amplitud de la hora T usa la primera operación del minuto T: se conoce al cerrar ese minuto, y se opera en la apertura de T+1."""
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, "/home/user/EdgeLab")
from edgelab.costos import friccion_rt_puntos  # noqa: E402
from edgelab.holdout import a5_bloque  # noqa: E402

TMP = "/tmp/claude-0/-home-user-EdgeLab/c1d99ed7-90f8-5ca5-8a93-7e5ff1aefe21/scratchpad"
SYMS = ("ES", "NQ", "YM", "RTY")
C0 = 570 + 360                                     # columna de las 09:30 en el panel (minutos desde las 18:00)


def k5(hhmm): h, m = map(int, hhmm.split(":")); return (h * 60 + m - 570) // 5


class Fut:
    def __init__(s, sym, fe):
        z = np.load(f"{TMP}/p2/inta/{sym}.npz"); f = z["fe"]; i = np.searchsorted(f, fe); i = np.minimum(i, len(f) - 1); hay = f[i] == fe
        s.sym, s.fe, s.costo = sym, fe, friccion_rt_puntos(sym)
        O = z["O"]; s.O = np.where(hay[:, None], O[i, C0 - 1:C0 + 392], np.nan).astype(float)          # [0] = 09:29
        s.H = np.where(hay[:, None], z["H"][i, C0 - 1:C0 + 392], np.nan).astype(float); s.L = np.where(hay[:, None], z["L"][i, C0 - 1:C0 + 392], np.nan).astype(float)
        C = pd.DataFrame(z["C"]).ffill(axis=1).to_numpy(float); s.C = np.where(hay[:, None], C[i, C0 - 1:C0 + 392], np.nan)
        j = np.maximum(i - 1, 0); bid, emp = z["bid"], z["emp"]; seg = (i > 0) & (bid[j] == bid[i]) & ~emp[i]
        s.ay = np.where(hay & seg, C[j, C0 + 389], np.nan)                                              # último precio antes de las 16:00 de ayer
        s.atr = np.where(hay, z["atr"][i], np.nan)
        s.ok = hay & ~emp[i] & np.isfinite(s.atr) & (np.isfinite(s.O[:, 376:386]).sum(1) >= 8)
        s.atr_hoy = float(z["atr"][-1])

    def px(s, m):
        """Precio operable en el minuto m desde las 09:30 (apertura de esa vela o de las 3 siguientes)."""
        a = s.O[:, m + 1].copy()
        for q in (2, 3, 4): a = np.where(np.isfinite(a), a, s.O[:, min(m + q, s.O.shape[1] - 1)])
        return a

    def ap(s, m): return (s.C[:, m + 1] - s.px(0)) / s.atr          # recorrido desde la apertura, conocido al cerrar la vela m
    def ayer(s, m): return (s.C[:, m + 1] - s.ay) / s.atr


def t_dia(x, d):
    """t con errores agrupados por día."""
    x = np.asarray(x, float); m = x.mean(); e = pd.Series(x - m).groupby(np.asarray(d)).sum(); return m / (np.sqrt((e * e).sum()) / len(x))


def resumen(neto, fe, bruto=None):
    """neto/bruto en ATR por operación, fe = día. Sharpe con la suma por mes sobre todos los meses mirados."""
    d = pd.Series(np.asarray(neto, float)).groupby(np.asarray(fe)).mean(); return dict(n=len(neto), bruto=None if bruto is None else round(float(np.mean(bruto)), 4), neto=round(float(np.mean(neto)), 4), t=round(float(t_dia(neto, fe)), 2), dias=len(d))
