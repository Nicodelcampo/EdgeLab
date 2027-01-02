"""El lector de ticks respeta contrato, roll, sellado y limpieza."""
import pandas as pd
import pytest

from edgelab.holdout import a5_bloque
from edgelab.sdk import ticks


def _resolver(filas): return {"instruments": {"NQ": {"sessions": [dict(date=d, contract=c, approved=a, reason=None, rows=1) for d, c, a in filas]}}}


def test_excluye_el_roll_y_la_sesion_siguiente():
    s = ticks.sesiones("NQ", ("DESC", "REP", "HOLDOUT", "EMBARGO"), _resolver([("2025-09-15", "NQ_09-25", True), ("2025-09-16", "NQ_09-25", True), ("2025-09-17", "NQ_12-25", True), ("2025-09-18", None, False), ("2025-09-19", "NQ_12-25", True), ("2025-09-22", "NQ_12-25", True)]))
    assert s.ses[s.roll].tolist() == [20250917] and s.ses[s.tras_roll].tolist() == [20250919] and s.ses[s.usable].tolist() == [20250915, 20250916, 20250922]


def test_nunca_ofrece_sesiones_selladas_ni_de_otro_bloque():
    s = ticks.sesiones("NQ", ("DESC",)); u = s[s.usable]
    assert len(u) > 80 and u.ses.max() < 20261001 and all(a5_bloque(int(x)) == "DESC" for x in u.ses) and u.contract.str.match(r"NQ \d\d-\d\d").all()
    assert not ticks.sesiones("NQ", ("TERMINAL",), _resolver([("2026-10-01", "NQ_12-26", True), ("2026-10-02", "NQ_12-26", True)])).usable.any()


def test_limpia_y_cuenta():
    d = pd.DataFrame(dict(ts_utc_ns=[3, 1, 2, 4, 5, 6], price_ticks=[10, 11, 12, 13, 0, 14], bid_ticks=[9, -1, 12, 14, 9, 13], ask_ticks=[10, 11, 13, 13, 10, 14], volume=1, aggressor=[1, -1, 0, 1, 1, 1], contract=["NQ 12-25"] * 5 + ["NQ 03-26"], outside_regular=False)); X, c = ticks.limpiar(d, "NQ 12-25")
    assert X["t"].tolist() == [1, 2, 3, 4] and X["p"].tolist() == [11, 12, 10, 13] and pd.isna(X["b"]).tolist() == [True, False, False, True]
    assert c == dict(filas=6, fuera_de_horario=0, otro_contrato=1, precio_o_volumen_malo=1, hora_atras=1, puntas_invalidas=2, sin_agresor=1)


def test_no_abre_un_archivo_sin_fechas_en_los_metadatos(tmp_path):
    pq = pytest.importorskip("pyarrow.parquet"); pa = pytest.importorskip("pyarrow"); pq.write_table(pa.table({c: [1] for c in ticks.COLUMNAS}), tmp_path / "NQ_ticks.parquet", write_statistics=False)
    with pytest.raises(ValueError, match="sellado"): next(ticks.leer("NQ", carpeta=tmp_path))
