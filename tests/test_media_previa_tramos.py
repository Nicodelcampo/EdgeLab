"""El rango medio no cruza los huecos entre tramos (incidente RANGO_MEDIO_CRUZA_HUECOS_DESC_2026-12-25)."""
import numpy as np

from edgelab.sdk.senales import media_previa


def test_reinicia_en_cada_hueco_y_no_mira_la_sesion_actual():
    x = np.r_[np.full(30, 1.0), np.full(30, 9.0)]
    contigua = np.ones(60, bool); contigua[[0, 30]] = False
    u = media_previa(x, contigua)
    assert np.isnan(u[30:40]).all()          # el tramo nuevo espera sus propias 10 sesiones
    assert (u[10:30] == 1.0).all() and (u[40:] == 9.0).all()
    y = x.copy(); y[-1] = 1e6
    assert media_previa(y, contigua)[-1] == u[-1]


def test_sin_huecos_es_la_media_movil_corrida_uno():
    x = np.arange(40.0); contigua = np.ones(40, bool); contigua[0] = False
    assert media_previa(x, contigua)[25] == x[5:25].mean()
