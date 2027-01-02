"""Compras de la Fed: sólo compras de verdad, y nunca antes de que cierre la operación."""
from edgelab.sdk import fed


def _f(dia, tipo, cierre, monto): return dict(operationDate=dia, operationType=tipo, closeTime=cierre, totalParAmtAccepted=str(monto))


FILAS = [_f("2020-04-01", "Outright Coupon Purchase", "11:20", 5e9), _f("2020-04-01", "Outright TIPS Purchase", "10:30", 2e9), _f("2020-04-02", "Outright Coupon Sale", "11:00", 9e9),
         _f("2020-04-03", "Outright Coupon Purchase", "10:30", 5e7), _f("2020-04-06", "Outright Agency Debt Purchase", "11:00", 3e9), _f("2026-10-02", "Outright Bill Purchase", "09:20", 4e9)]


def test_solo_compras_de_verdad_y_sin_terminal():
    T = fed.ordenar(FILAS); assert T.fecha.tolist() == [20200401, 20200401] and T.cierre.tolist() == [630, 680]


def test_se_usa_despues_del_cierre_de_la_primera():
    G = fed.por_dia(fed.ordenar(FILAS), dias_programa=1); assert G.desde.loc[20200401] == 630 + fed.ESPERA and G.monto.loc[20200401] == 7e9 and G.programa.all()
    assert not fed.por_dia(fed.ordenar(FILAS), dias_programa=2).programa.any()
