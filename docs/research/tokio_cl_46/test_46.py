import sys
from pathlib import Path
import numpy as np
import pandas as pd

D46 = Path(__file__).resolve().parent
sys.path.insert(0, str(D46))
from medir import muestra, mascara_a5_desc


def test_no_anticipar_ni_arrastrar():
    b, a = muestra(
        np.array([10, 20]),
        np.array([101, 103]),
        np.array([102, 104]),
        np.array([9, 19, 20, 5000000021]),
    )
    assert np.isnan(b[[0, 3]]).all() and np.isnan(a[[0, 3]]).all()
    assert list(b[1:3]) == [101e6, 103e6]


def test_coincide_con_45():
    x = pd.read_csv(D46 / "TOKIO_DIAS46.csv")
    assert mascara_a5_desc(x.sesion).all()
    g = x.query("minuto==55 and tipo!='control' and escenario=='medio' and ausentes==0")
    assert len(g) == g.sesion.nunique() == 404
    assert abs(1.9 * g.acierto.mean() - 1 - 0.199257) < 1e-6
    z = pd.read_csv(D46 / "CL_DIAS46.csv")
    assert mascara_a5_desc(z.sesion).all()
    assert z.eficiencia.between(0, 1).all()


def test_contraste():
    z = (
        pd.read_csv(D46 / "PARES46.csv")
        .query("escenario=='puntas' and grupo=='delta'")
        .set_index("ventana")
    )
    v = z.media
    assert z.n.eq(295).all()
    assert abs(v["55"] - (v["50"] + v["60"]) / 2 - v["diferencia"]) < 1e-6
