"""Reproduce el error del 2026-12-29: 300 corrimientos contra 210 cruces no podían aprobar un hallazgo único."""
import pytest

from edgelab.research.a5 import bh, exigir_sorteos


def test_pocos_sorteos_no_pueden_aprobar_y_se_frenan():
    assert not any(bh([1 / 301] + [.5] * 209, .10))
    with pytest.raises(ValueError, match="2099"):
        exigir_sorteos(300, 210, .10)


def test_con_los_que_pide_un_hallazgo_unico_puede_pasar():
    exigir_sorteos(2099, 210, .10)
    assert sum(bh([1 / 2100] + [.5] * 209, .10)) == 1
