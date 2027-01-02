"""Lectores chinos: la fecha de Shanghái no se adelanta un día, TERMINAL no entra y `vispera` no da el dato de hoy."""
import json

import numpy as np
import pandas as pd

from edgelab.sdk import china as C


def test_referencia_fecha_de_pekin():
    f = lambda d: int(pd.Timestamp(d, tz="Asia/Shanghai").timestamp() * 1000)
    x = C.leer_referencia(json.dumps(dict(zp=[[f("2016-07-08"), 291.58], [f("2026-10-01"), 1.]], wp=[[f("2016-07-08"), 292.05]]))); assert x.values.tolist() == [[20160708, 291.58, 292.05]]


def test_futuro_y_yuan_cortan_terminal():
    t = '/*x*/ var _x=([{"d":"2026-09-30","o":"1","h":"2","l":"1","c":"2","v":"3","p":"4","s":"1.5"},{"d":"2026-10-08","o":"1","h":"2","l":"1","c":"2","v":"3","p":"4","s":"1.5"}]);'; assert list(C.leer_futuro(t).fecha) == [20260930]
    h = "<tr><th>3-JAN-00</th><td>8.2798</td></tr><tr><th>17-JAN-00</th><td>ND</td></tr><tr><th>1-OCT-26</th><td>7</td></tr>"; assert C.leer_yuan(h).values.tolist() == [[20000103, 8.2798]]


def test_vispera_no_da_el_de_hoy():
    s = pd.Series([1., 2., 3.], [20200103, 20200106, 20200107]); np.testing.assert_array_equal(C.vispera(s, [20200103, 20200106, 20200107, 20200301]), [np.nan, 1., 2., np.nan]); assert C.vispera(s, [20200107], 0)[0] == 3.


def test_geopolitica_corta_terminal():
    import io
    b = io.BytesIO(); pd.DataFrame(dict(date=pd.to_datetime(["2026-09-30", "2026-10-01"]), GPRD=[1., 2.], GPRD_ACT=[3., 4.], GPRD_THREAT=[5., 6.])).to_stata(b, write_index=False); assert C.leer_geopolitica(b.getvalue()).values.tolist() == [[20260930, 1., 3., 5.]]
