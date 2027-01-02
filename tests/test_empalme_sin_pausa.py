"""El cambio de contrato de 6J y NKD cae en plena sesión y sin pausa: hay que encontrarlo por calendario y coserlo."""
import numpy as np
import pandas as pd

from edgelab.sdk import datos as D


def _velas(salto=.0001):
    ix = pd.date_range("2023-12-05 18:00", "2023-12-08 16:59", freq="min"); ix = ix[ix.hour != 17]; c = np.full(len(ix), .0068) + np.where(ix >= pd.Timestamp("2023-12-07 00:59"), salto, 0)
    return pd.DataFrame(dict(o=c, h=c + 1e-6, l=c - 1e-6, c=c, v=1.0), index=ix)


def test_encuentra_el_jueves_y_cose_solo_esa_sesion():
    M = _velas(); N, s = D.coser_sin_pausa(M); assert list(s) == [20231207] and abs(s[20231207] - .0001) < 1e-12
    dentro = N["2023-12-06 18:00":"2023-12-07 16:59"]; assert np.ptp(dentro.c) < 1e-12 and np.ptp(dentro.h) < 1e-12
    pd.testing.assert_frame_equal(N[:"2023-12-06 16:59"], M[:"2023-12-06 16:59"]); pd.testing.assert_frame_equal(N["2023-12-07 00:59":], M["2023-12-07 00:59":]); assert M.c.nunique() == 2


def test_sin_velas_alrededor_no_inventa():
    M = _velas(); assert D.coser_sin_pausa(M["2023-12-07 02:00":])[1] == {} and D.coser_sin_pausa(M[:"2023-12-06 23:00"])[1] == {} and D.coser_sin_pausa(M[:0])[1] == {}


def test_solo_toca_a_los_que_no_dejan_pausa(): assert D.EMPALME_SIN_PAUSA == ("6J", "NKD")
