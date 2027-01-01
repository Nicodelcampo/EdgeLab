"""K76: una semana de octubre de 2020 vino con el reloj corrido 11 h 12 min; ninguna rueda puede tener la madrugada en el lugar de Nueva York."""
from edgelab.sdk.datos import raiz_datos

import numpy as np
import pandas as pd
import pytest

from edgelab.research.m1_intradia import enderezar_reloj, leer_m1nt8

DATOS = raiz_datos() / "m1nt8"


def test_corrige_la_semana_corrida_y_nada_mas():
    bien = pd.date_range("2020-10-12", "2020-10-30", freq="min"); bien = bien[(bien < "2020-10-16 21:00") | (bien >= "2020-10-18 22:00")]; q = (bien >= "2020-10-19 09:12") & (bien < "2020-10-23 21:01")
    mal = pd.DatetimeIndex(np.r_[bien[bien < "2020-10-18 22:00"], bien[q] - pd.Timedelta(minutes=672), bien[bien >= "2020-10-25 22:00"]])
    r = enderezar_reloj(mal); assert r.is_monotonic_increasing and r.is_unique and (r == pd.DatetimeIndex(np.r_[bien[bien < "2020-10-18 22:00"], bien[q], bien[bien >= "2020-10-25 22:00"]])).all()
    assert enderezar_reloj(bien) is bien and enderezar_reloj(r) is r          # bien exportado o ya corregido: no se toca


@pytest.mark.parametrize("sym", ["NQ", "ES", "YM", "RTY"])
def test_ninguna_rueda_con_la_madrugada_en_lugar_de_la_rueda(sym):
    f = DATOS / f"{sym}_M1_nonadj_utc.parquet"
    if not f.exists(): pytest.skip("sin datos locales")
    d = leer_m1nt8(f); d = d[d.index >= "2012-01-01"]; m = d.index.hour * 60 + d.index.minute; v = d.v.to_numpy()
    g = pd.DataFrame(dict(noche=np.where(m < 330, v, 0), dia=np.where((m >= 570) & (m < 900), v, 0), n=1)).groupby(d.index.to_numpy().astype("datetime64[D]")).sum(); g = g[g.n > 1000]
    assert list(g.index[g.noche > 5 * g.dia]) == []
    # La copia DESC de RTY sólo tiene 1318 sesiones desde 2017. Conservar
    # el requisito original para exportaciones completas y medir la cobertura DESC.
    from edgelab.holdout import mascara_a5_desc
    solo_desc = mascara_a5_desc((d.index + pd.Timedelta(hours=6)).normalize().unique().strftime("%Y%m%d")).all()
    if solo_desc and sym == "RTY":
        assert len(g) >= 1000 and g.index.min().year == 2017 and g.index.max().year >= 2026
    else:
        assert len(g) > 1500      # los feriados llegan a 3,9 veces; la semana corrida, a 7,4 o más
