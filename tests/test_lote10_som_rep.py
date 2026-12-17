"""tools/lote10_som_rep.py: sesiones REP de A5, separación de DESC, plan MDE-A1, veredicto y kernel (sin datos de mercado)."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "tools"))


def test_sesiones_rep_igual_a_a5_y_sin_desc_ni_despues_de_septiembre():
    import lote10_som_rep as S
    from edgelab.holdout import a5_bloque
    from lote9_intradia_desc import sesiones_desc
    rep = S.sesiones_rep()
    assert rep == S.sesiones_rep_a5()
    assert all(a5_bloque(f) == "REP" for f in rep)
    assert not (rep & sesiones_desc()) and max(rep) <= 20260930


def test_plan_y_veredicto():
    import lote10_som_rep as S
    rng = np.random.default_rng(1); f = np.repeat(np.arange(200801, 200901), 20)[:200].astype(np.int64) * 100 + 15
    O = pd.DataFrame({h: rng.normal(0.1, 1.0, len(f)) for h in S.HIPOTESIS}); O["f"] = f
    pl = S.plan_desde_desc(O, n_ses_rep=400, n_ses_desc=200)
    for h in S.HIPOTESIS:
        assert pl[h]["plan"] in ("CONFIRMABLE", "SOLO_VALOR_ESPERADO") and np.isclose(pl[h]["ops_rep_esperadas"], 400.0)
    x = dict(media=0.2, ee=0.05)
    assert S.veredicto("SOM_SIN_TRAIL_NETO", x, True, 5, 100, True) == "CONFIRMADA"
    assert S.veredicto("SOM_SIN_TRAIL_NETO", x, True, 5, 100, False) == "NO_CONCLUYENTE"     # puerta de costo
    assert S.veredicto("SOM_SIN_TRAIL_NETO", x, True, 5, 20, True) == "SIN_POTENCIA"
    assert S.veredicto("SOM_SIN_TRAIL_NETO", dict(media=-0.1, ee=0.05), False, 1, 100, True) == "EN_CONTRA"
    assert S.veredicto("SIN_TRAIL_MENOS_FAB", dict(media=0.01, ee=0.05), False, 3, 100, True) == "NO_CONCLUYENTE"


def test_kernel_valido():
    import lote10_som_rep as S
    txt = S.kernel("0" * 40)
    assert "lote10_som_rep.py correr" in txt and "RESULTADO_SOM_REP.json" in txt and "edgelab/holdout.py" in txt
