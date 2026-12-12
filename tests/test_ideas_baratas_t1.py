"""Tanda T1 de ideas baratas (2026-12-12): la definición congelada y sus cuentas no cambian sin nuevo pre-registro."""
from edgelab.generador_prior import ideas_baratas_t1 as T


def test_conteos_congelados():
    I = T.evaluar()
    assert len(I) == 77
    assert len({i.id for i in I}) == 77
    el = [i for i in I if i.calc["decision"] != "COSTO_ALTO"]
    assert len(el) == 40


def test_ninguna_confirmable_y_desc_mirado_solo_rep():
    for i in T.evaluar():
        assert not i.calc["confirmable"]
        if i.desc_ya_mirado:
            assert i.calc["n_desc"] == 0
