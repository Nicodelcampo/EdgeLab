import json

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import pytest

from tools import flujo_por_minuto as F


def _ticks(ruta, inicio, n=400, contrato="ES 09-26", bloque=70):
    ts = pd.Timestamp(inicio, tz="America/Chicago").value + np.arange(n) * 10**9
    d = pd.DataFrame(dict(ts_utc_ns=ts, price_ticks=100 + np.arange(n) % 7, volume=1 + np.arange(n) % 3, aggressor=np.where(np.arange(n) % 4 == 0, "sell", "buy"), contract=contrato, bid_ticks=99, ask_ticks=101))
    pq.write_table(pa.Table.from_pandas(d, preserve_index=False), ruta, row_group_size=bloque); return d


def test_minuto_partido_entre_bloques_conserva_totales(tmp_path):
    d = _ticks(tmp_path / "a.parquet", "2026-03-02 16:57:00"); assert F.main([str(tmp_path / "s"), str(tmp_path / "a.parquet")]) == 0
    b = pd.read_parquet(tmp_path / "s" / "ES_09-26__60s.parquet"); m = json.loads((tmp_path / "s" / "MANIFIESTO.json").read_text(encoding="utf-8"))[0]
    assert len(b) == 7 and b.volume.sum() == d.volume.sum() and (b.signed_volume == b.buy_volume - b.sell_volume).all() and m["ticks"] == 400
    x = d.iloc[60:120]; y = b.iloc[1]; assert (y.open, y.high, y.low, y.close, y.trades) == (x.price_ticks.iloc[0], x.price_ticks.max(), x.price_ticks.min(), x.price_ticks.iloc[-1], 60)
    assert list(b.session_date) == ["2026-03-02"] * 3 + ["2026-03-03"] * 4


def test_no_lee_desde_el_corte_y_no_pisa_contratos(tmp_path):
    _ticks(tmp_path / "a.parquet", "2026-09-30 16:57:00", bloque=180); _ticks(tmp_path / "b.parquet", "2026-03-02 10:00:00")
    b, m = F.resumir(tmp_path / "a.parquet", pd.Timestamp("2026-09-30 17:00", tz="America/Chicago")); assert m["bloques_salteados_por_corte"] == 2 and b.session_date.max() == "2026-09-30"
    with pytest.raises(ValueError, match="una sola fuente"): F.main([str(tmp_path / "s"), str(tmp_path / "a.parquet"), str(tmp_path / "b.parquet")])
