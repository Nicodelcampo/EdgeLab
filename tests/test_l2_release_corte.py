"""El release de L2 no puede incluir sesiones selladas (HOLDOUT-A4): el corte sólo estaba escrito en el manifiesto y octubre pasaba."""
from edgelab.holdout import es_holdout_trade_date
from tools import build_l2_release as L2


def test_el_release_deja_afuera_las_sesiones_selladas():
    assert L2.sesiones_permitidas(["20260929", "20260930", "20261001", "20261014"]) == ["20260929", "20260930"]
    assert not es_holdout_trade_date(int(L2.DEV_END)) and es_holdout_trade_date(20261001)


def test_detecta_archivos_sellados_de_una_corrida_anterior(tmp_path):
    for d in ("20260930", "20261001"):
        (tmp_path / f"{d}.npz").write_bytes(b"x")
    assert [p[-12:] for p in L2.sellados_en(tmp_path)] == ["20261001.npz"]
