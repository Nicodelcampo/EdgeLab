from edgelab.holdout import a5_bloque
from edgelab.research.holdout_calentamiento import es_calentamiento, legible_como_historia


def _primer(anio, bloque):
    for m in range(1, 13):
        for d in range(1, 29):
            f = anio * 10000 + m * 100 + d
            if a5_bloque(f) == bloque: return f


def test_solo_holdout_2006_2015():
    assert es_calentamiento(_primer(2010, "HOLDOUT"))
    assert not es_calentamiento(_primer(2016, "HOLDOUT")) and not legible_como_historia(_primer(2020, "HOLDOUT"))
    assert not es_calentamiento(_primer(2010, "DESC")) and legible_como_historia(_primer(2010, "DESC"))
    assert not legible_como_historia(20261005)
