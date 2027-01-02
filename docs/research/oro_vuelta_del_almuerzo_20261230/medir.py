"""K68: ajusta — matrices de base.py; se entra y se sale en la misma sesión. Seis reglas del oro cuando Shanghái vuelve del almuerzo (05:30 UTC). Uso: medir.py MATRICES [--antes]. Sólo DESC. RECORRIDO: la ruptura usa cierres de minuto, no máximos."""
import sys
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import numpy as np
AQ = Path(__file__).resolve().parent
_s = spec_from_file_location("base_mom", AQ.parent / "momentum_con_motivo_20261226/base.py"); B = module_from_spec(_s); sys.modules["base_mom"] = B; _s.loader.exec_module(B)
from edgelab.sdk import senales as S  # noqa: E402
from edgelab.sdk.tanda import ConControl, con_control, minuto_utc  # noqa: E402


def en(M, m): return np.asarray(M.F)[np.arange(len(m)), m - S.M0 - 1].astype(float)          # último precio antes del minuto m de cada sesión


def sigue(M, a, b, k): x = (en(M, b) - en(M, a)) / M.u; return np.where(np.abs(x) >= k, np.sign(x), 0.), b + 1


def almuerzo(M, X): v = minuto_utc(M.ses, "05:30"); return (*sigue(M, v - 120, v, .1), *sigue(M, v - 240, v - 120, .1))


def primera_media(M, X): v = minuto_utc(M.ses, "05:30"); return (*sigue(M, v, v + 30, .06), *sigue(M, v - 60, v - 30, .06))


def rompe(M, v, espera=90):
    """Primer cierre de minuto fuera del rango de las dos horas previas; se entra en el siguiente."""
    F = np.asarray(M.F); w, e = np.zeros(len(v)), v + 1
    for i in range(len(v)):
        c = v[i] - S.M0; z = F[i, c - 120:c]; y = F[i, c:c + espera]
        if not np.isfinite(z).all(): continue
        q = np.flatnonzero((y > z.max()) | (y < z.min()))
        if len(q): w[i] = 1. if y[q[0]] > z.max() else -1.; e[i] = v[i] + q[0] + 1
    return w, e


def rompe_almuerzo(M, X): v = minuto_utc(M.ses, "05:30"); return (*rompe(M, v), *rompe(M, v - 120))


def compra_caidas(M, X): v = minuto_utc(M.ses, "05:30"); w = np.where(M.ayer(M.p(960) - M.p(500)) / M.u <= -.35, 1., 0.); return w, v + 1, w, v - 179


def vela(hora):
    """Todos los días: seguir la vela del minuto exacto en que salta el volumen; el control es la misma vela media hora antes."""
    return lambda M, X: (lambda v: (*sigue(M, v, v + 1, 1e-9), *sigue(M, v - 30, v - 29, 1e-9)))(minuto_utc(M.ses, hora))


REGLAS = {k: ConControl("GC", f, "08:15") for k, f in (("ALMUERZO", almuerzo), ("PRIMERA_MEDIA", primera_media), ("ROMPE_ALMUERZO", rompe_almuerzo), ("COMPRA_CAIDAS", compra_caidas), ("MINUTO_0230", vela("05:30")), ("MINUTO_2200", vela("01:00")))}
if __name__ == "__main__": con_control(B, REGLAS, ("GC",), AQ, sys.argv[1:])
