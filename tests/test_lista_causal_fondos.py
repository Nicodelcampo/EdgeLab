"""La lista de fondos se decide con el mes anterior. Exigir que el fondo siga en la lista en el mes medido mira el futuro (error del 2026-12-29: subía el Sharpe de GDXJ de 0,5 a 2)."""
import sys
from pathlib import Path

import numpy as np
import pytest

ESTUDIO = Path(__file__).resolve().parents[1] / "docs/research/amplitud_gigantes_20261229"


def _mes(ruta, top, semilla):
    r = np.random.default_rng(semilla); c = 50 * np.exp(np.cumsum(r.normal(0, 5e-4, (2, 20 * 390)), 1)).reshape(2, 20, 390)
    np.savez(ruta, A=np.stack([c, c * 1.0001, c * 1000]), tk=np.array(["GDX", "QQQ"]), dv=np.array([1e9, 1e10]), top=np.array([top, True]), ses=np.arange(20160101, 20160121))


@pytest.mark.parametrize("antes, durante, mide", [(True, False, True), (True, True, True), (False, True, False)])
def test_solo_cuenta_el_mes_anterior(tmp_path, monkeypatch, antes, durante, mide):
    monkeypatch.syspath_prepend(str(ESTUDIO))
    for n in ("medir", "canastas", "una_entrada", "bajar"): monkeypatch.delitem(sys.modules, n, raising=False)
    import canastas
    import una_entrada
    monkeypatch.setattr(una_entrada, "APAL", {})
    _mes(tmp_path / "m_201601.npz", antes, 1); _mes(tmp_path / "m_201602.npz", durante, 2)
    assert ("GDX" in {r[1] for r in una_entrada.uno((tmp_path, 2016, 2))}) == mide
    assert ("GDX" in {r[0] for r in canastas.uno((tmp_path, 2016, 2))}) == mide
