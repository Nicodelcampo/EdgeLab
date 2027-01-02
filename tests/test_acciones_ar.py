import numpy as np
import pandas as pd

from edgelab.sdk.acciones_ar import de_kaggle, limpiar


def _precios() -> pd.DataFrame:
    rng = np.random.default_rng(3); R = rng.normal(.001, .01, (60, 9)); return pd.DataFrame(100 * np.cumprod(1 + R, axis=0), columns=[f"A{i}" for i in range(9)])


def test_division_dia_roto_y_caida_real():
    P = _precios(); limpio = limpiar(P); D = P.copy()
    D.loc[30:, "A0"] /= 10; D.loc[20] *= .55; D.loc[45:] *= .55
    R = limpiar(D); assert abs(R.loc[30, "A0"]) < .03
    assert np.allclose(R.loc[20], 0) and R.loc[21].abs().max() < .06
    assert (R.loc[45] < -.4).all(), "la caída de todo el mercado es real"
    sin = [i for i in range(1, 60) if i not in (20, 21, 30, 45)]; assert np.allclose(R.loc[sin], limpio.loc[sin])


def test_copia_de_kaggle_vuelve_a_las_claves_de_bajar(tmp_path):
    d = pd.DataFrame({"date": ["2020-01-02", "2020-01-03"], "c": [1., 2.], "v": [5., 6.], "s": ["X", "X"]})
    for n in ("acciones_ar", "cedears", "bonos_ar", "acciones_fondos_eeuu_2016_2026", "acciones_fondos_eeuu_1962_2017"): d.to_parquet(tmp_path / f"{n}.parquet")
    D, V = de_kaggle(tmp_path); assert set(D) == {"stocks/X", "cedears/X", "bonds/X", "usa_stocks/X"} and D["cedears/X"].c.tolist() == [1., 2.] and list(V["X"]) == ["Date", "Close", "Volume"]
