"""K88: borrar los otros bloques antes del promedio de 14 días pierde el comienzo de cada tramo DESC."""
import re
from pathlib import Path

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


RAIZ = Path(__file__).resolve().parents[1]
MEDIA = re.compile(r"\.(?:rolling|ewm|expanding)\(")
A_SALVO = ("sdk.pasado", "sdk import pasado", "con_pasado", "exigir_pasado", "cargar_con_pasado")


def sin_guarda(texto: str) -> bool:
    """Filtra bloques por su cuenta y calcula medias móviles sin pasar por `pasado` ni por el lector de futuros."""
    return "a5_bloque" in texto and bool(MEDIA.search(texto)) and not any(k in texto for k in A_SALVO)


def test_los_estudios_nuevos_no_arman_su_propio_recorte():
    """FC84 pasó de Sharpe 2,10 a 1,13 al devolverle los 263 días que su panel se comía. Los estudios viejos quedan como están, listados en K88."""
    assert sin_guarda("from edgelab.holdout import a5_bloque\nx = x[desc]; m = x.rolling(14).mean()") and not sin_guarda("x, opera = con_pasado(x)  # a5_bloque\nx.rolling(14)")
    nuevos = [f for f in (RAIZ / "docs/research").glob("*/*.py") if (m := re.search(r"_(20\d{6})$", f.parent.name)) and int(m[1]) > 20270102]   # el lector sellado de hoy ya calcula con todo el pasado
    assert not [str(f.relative_to(RAIZ)) for f in nuevos if sin_guarda(f.read_text(encoding="utf-8", errors="replace"))]
