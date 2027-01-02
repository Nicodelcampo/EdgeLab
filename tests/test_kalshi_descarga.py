"""El programa de Kalshi no puede pedir un día que no sea de DESC: los resultados vienen pegados al contrato."""
import importlib.util
from pathlib import Path

from edgelab.holdout import a5_bloque

_s = importlib.util.spec_from_file_location("kalshi_descarga", Path(__file__).resolve().parents[1] / "tools" / "kalshi_descarga.py")
K = importlib.util.module_from_spec(_s); _s.loader.exec_module(K)


def test_fecha_del_nombre():
    assert K.dia_de("KXINX-26JUN10H1600") == 20260610 and K.dia_de("INX-22APR28") == 20220428 and K.dia_de("KXINXY-26") is None


def test_solo_quedan_dias_de_desc():
    meses = list(K.MESES); ev = [f"INX-{a}{m}15" for a in range(22, 28) for m in meses] + ["INX-RARO"]; q = K.solo_desc(ev)
    assert q and all(a5_bloque(K.dia_de(e)) == "DESC" for e in q) and not any(e.startswith(("INX-26OCT", "INX-26NOV", "INX-26DEC", "INX-27")) for e in q)
    assert len(q) == sum(a5_bloque(K.dia_de(e)) == "DESC" for e in ev if K.dia_de(e))
