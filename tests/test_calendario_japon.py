"""Feriados de Japón y días de pago: casos conocidos, incluidos los años con feriados movidos."""
import datetime as dt

from edgelab.sdk import calendario_japon as J


def test_feriados_conocidos():
    si = ["2009-09-22", "2012-04-30", "2012-11-23", "2016-08-11", "2018-12-24", "2019-04-30", "2019-05-02", "2019-05-06", "2020-05-06", "2020-07-24", "2021-08-09", "2024-02-23", "2024-08-12", "2024-09-23", "2015-09-22", "2024-12-31"]
    no = ["2015-08-11", "2019-02-22", "2019-12-23", "2020-10-12", "2021-07-19", "2021-10-11", "2024-12-30", "2023-05-02"]
    assert all(dt.date.fromisoformat(x) in J.feriados(int(x[:4])) for x in si); assert not any(dt.date.fromisoformat(x) in J.feriados(int(x[:4])) for x in no)


def test_dias_de_pago():
    p = J.dias_de_pago(2012, 2024)
    assert p[20121122] == "dia" and p[20121228] == "ultimo" and p[20240222] == "dia" and p[20241230] == "ultimo" and p[20190426] == "ultimo"
    assert 20121123 not in p and 20241231 not in p and all(J.habil(dt.datetime.strptime(str(x), "%Y%m%d").date()) for x in p)
