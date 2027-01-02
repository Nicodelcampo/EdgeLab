"""K88: borrar los otros bloques antes del promedio de 14 días pierde el comienzo de cada tramo DESC."""
import numpy as np
import pandas as pd
import pytest

from edgelab.sdk.pasado import con_pasado, exigir_pasado


def test_el_orden_viejo_pierde_dias_y_el_nuevo_no():
    d = pd.date_range("2020-01-01", "2026-12-31"); x, opera = con_pasado(pd.DataFrame({"m": np.arange(len(d)) % 7 + 1.}, d)); media = lambda s: s.rolling(14, min_periods=14).mean().shift(1)
    assert x.index.max() == pd.Timestamp("2026-09-30") and 1300 < opera.sum() < 1400
    exigir_pasado(media(x.m), opera); viejo = media(x.m.where(opera)); assert viejo[opera].isna().mean() > .25
    with pytest.raises(ValueError, match="K88"): exigir_pasado(viejo, opera)
    with pytest.raises(ValueError, match="K88"): exigir_pasado(np.full(len(x), np.nan), opera)
