"""K81: la media de 2 minutos no puede cambiar por un precio posterior, y el cargador de 5 minutos no trae REP sin pedirlo."""
import inspect

import numpy as np
import pandas as pd

from edgelab.research.m1_intradia import ema_2min
from tools.kaggle_mini_builder import motor_intradia as MI


def test_la_media_no_mira_el_minuto_siguiente():
    c = 100 + np.random.default_rng(2).standard_normal(120).cumsum(); g = pd.DataFrame(dict(c=c), index=pd.date_range("2024-01-02 09:30", periods=120, freq="min")); a = ema_2min(g)
    for k in (40, 41, 77):
        x = g.copy(); x.iloc[k + 1:] += 50; assert np.array_equal(ema_2min(x)[:k + 1], a[:k + 1], equal_nan=True)
    assert np.isfinite(a[1:]).all()


def test_cargar_5m_no_trae_rep_por_omision(): assert inspect.signature(MI.cargar_5m).parameters["bloques"].default == ("DESC",)
