import numpy as np
import pytest

pytest.importorskip("edgelab.discovery.regimen_v3", reason="regimen_v3 es código local de Astra, sin publicar")
from edgelab.discovery import recuperacion_dr as R
from tests.research.test_regimen_v4 import _velas, _valida


def test_plantar_nulo_no_cambia():
    _, v = _velas(30, 2)
    assert R.plantar(v, 0., np.random.default_rng(0)) is v


def test_plantar_revierte_la_noche_y_respeta_velas():
    _, v = _velas(400, 3)
    z = R.plantar(v, 1.5, np.random.default_rng(1))
    _valida(z)
    noche = v[0, :, 885, 3] - v[0, :, 0, 0]
    dia = (z[0, :, -1, 3] - z[0, :, 885, 3]) - (v[0, :, -1, 3] - v[0, :, 885, 3])
    assert np.corrcoef(noche, dia)[0, 1] < -.5
    np.testing.assert_array_equal(z[1], v[1])
    np.testing.assert_array_equal(z[0, :, :885], v[0, :, :885])


def test_desalinear_corre_corte_y_respeta_apertura():
    import numpy as np
    from edgelab.discovery import recuperacion_dr2 as R2
    rng = np.random.default_rng(3)
    for m, cfg in R2.MECANISMOS.items():
        c = {k: v for k, v in cfg.items() if k != "objetivo"}
        for _ in range(50):
            d = R2.desalinear(c, rng)
            assert abs(d["corte"] - c["corte"]) <= 60
            assert d["desde"] == 0 if c["desde"] == 0 else d["desde"] - c["desde"] == d["corte"] - c["corte"]
            assert 0 <= d["retraso"][0] < d["retraso"][1] and d["duracion"][0] > 0


def test_detalle_completo_coincide_con_completo():
    import numpy as np
    from edgelab.discovery import recuperacion_dr as R
    rng = np.random.default_rng(5)
    def mitad(n):
        M = rng.normal(0, 1, (n, 6)) * (rng.random((n, 6)) < .4)
        M[:, 3] += .5 * (M[:, 3] != 0)
        return M, (M != 0).astype(float), np.ones(n)
    d, r = mitad(400), mitad(400)
    j, ok = R._completo(d, r, [1])
    e = R.detalle_completo(d, r, [1])
    assert e["columna"] == 3 and j == 3
    assert ok == (e["pasa"] and e["m1_suma"] > 0 and e["m2_suma"] > 0)
    assert e["n"] == e["m1_n"] + e["m2_n"] and e["m1_t"] > 0
