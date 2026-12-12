"""Motor de RUPTURAS-HISTORIA (tools/rupturas_historia_motor.py): llenados de la ruptura, Donchian por tramos y E0."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import rupturas_historia_motor as M  # noqa: E402


def _dia(precios_rango, precios_despues):
    p = np.r_[precios_rango, precios_despues]; mi = np.arange(len(p))
    return mi, p.copy(), p + 0.001, p - 0.001, p.copy()


def test_ruptura_compra_y_stop_en_el_lado_opuesto():
    rango = np.full(180, 100.0); rango[10] = 101.0; rango[20] = 99.0
    despues = np.r_[np.full(5, 100.0), 101.5, 101.5, 98.0, np.full(10, 98.0)]
    mi, o, h, l, c = _dia(rango, despues)
    lado, e, x, w, ie, ix = M.ruptura_dia(mi, o, h, l, c, 0.0, 180)
    assert lado == 1 and e >= 101.0 and x <= 99.0 + 1e-9 and ix > ie


def test_spread_adelanta_la_compra():
    rango = np.full(180, 100.0); rango[10] = 101.0; rango[20] = 99.0
    despues = np.r_[np.full(5, 100.0), 100.95, np.full(20, 100.95)]
    mi, o, h, l, c = _dia(rango, despues)
    assert M.ruptura_dia(mi, o, h, l, c, 0.0, 180) is None or M.ruptura_dia(mi, o, h, l, c, 0.0, 180)[0] != 1
    assert M.ruptura_dia(mi, o, h, l, c, 0.05, 180)[0] == 1


def test_rango_incompleto_no_opera():
    mi = np.arange(100, 400); p = np.full(len(mi), 100.0)
    assert M.ruptura_dia(mi, p, p, p, p, 0.0, 180) is None


def test_tramos_cortan_en_dia_habil_no_desc():
    dias = [20040105, 20040106, 20040108]                      # falta el 7 (hábil, no DESC)
    seg, _ = M.tramos(dias, np.array(dias))
    assert seg[0] == seg[1] != seg[2]


def test_bh():
    assert M.bh([0.001, 0.5, 0.9]).tolist() == [True, False, False]
    assert not M.bh([0.2, 0.5, 0.9]).any()


def test_e0_detecta_senal_plantada_y_no_inventa():
    rng = np.random.default_rng(0); meses = list(range(100)); n_dias = 2000
    mes = np.repeat(meses, 20)
    nulo = lambda sh: (mes, rng.normal(0, 1, len(mes)))  # noqa: E731
    r0 = M.e0(mes, rng.normal(0, 1, len(mes)), meses, nulo, np.random.default_rng(1), n_placebo=200, n_dias=n_dias)
    r1 = M.e0(mes, rng.normal(0.3, 1, len(mes)), meses, nulo, np.random.default_rng(1), n_placebo=200, n_dias=n_dias)
    assert r1["gana_e0"] and r1["p_e0"] < 0.01
    assert r0["p_info"] > 0.01


def test_donch_sin_datos_fuera_de_tramo():
    rng = np.random.default_rng(3); dias = [int(d.strftime("%Y%m%d")) for d in pd.bdate_range("2004-01-05", "2004-03-31")]
    filas = []
    p = 400.0
    for d in dias:
        for m in range(0, 1440, 5):
            r = rng.normal(0, 0.3); filas.append((d, m, p, p + abs(r), p - abs(r), p + r)); p += r
    D = pd.DataFrame(filas, columns=["dia", "minuto", "o", "h", "l", "c"])
    ops, ok, seg = M.donch_ops(D, dias)
    assert not ok[0] and (ops.ix >= ops.k0).all()
    assert (seg[ops.k0.to_numpy()] == seg[ops.ix.to_numpy()]).all()
