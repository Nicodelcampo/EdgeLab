"""EOD_MOM_M1: señales causales por prefijo (todo con datos ≤ 15:30) y R finito con el motor calibrado."""
import numpy as np

from tests.research.test_motor_intradia import _S, _serie
from tools import eod_momentum_m1 as E


def test_senales_causales_por_prefijo():
    b, ses = _serie()
    S = _S(b, ses)
    L, kd = E.senales(S)
    # prefijo: cortar la serie justo después de la vela de las 15:25 de una sesión no cambia su señal
    for i in (60, 150, 250):
        corte = int(kd[i]) + 1
        Sp = _S(b.iloc[:corte], ses[:corte])
        Lp, _ = E.senales(Sp)
        for g in E.REGLAS:
            assert L[g][i] == Lp[g][i], (g, i)
    for g in E.REGLAS:
        assert (L[g] != 0).sum() > 50


def test_r_finito_y_acotado():
    b, ses = _serie()
    S = _S(b, ses)
    L, kd = E.senales(S)
    r = E.r_regla(S, L["R1"], kd, 0.25)
    x = r[np.isfinite(r)]
    assert len(x) > 50 and np.all(x > -3)
