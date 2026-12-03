"""Tests de BUILDER-V2: guardas de fecha <= 2011, XML IS/OOS, Rankings, CSV y puente extractor."""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]


def _cargar_mod(rel: str, name: str):
    p = ROOT / rel
    spec = importlib.util.spec_from_file_location(name, p)
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


B2 = _cargar_mod("tools/sqx_builder_v2.py", "sqx_builder_v2")


_DATA_XML = """<Data>
  <Setups>
    <Setup dateFrom="2005.1.1" dateTo="2023.12.29" testPrecision="2" session="No Session" slippage="1" minDist="0" engine="MetaTrader4">
      <Chart symbol="EURUSD_M1_dukas" timeframe="H1" spread="0.3" />
    </Setup>
  </Setups>
  <OutOfSample showGraph="false">
    <Range dateFrom="2018.4.18" dateTo="2023.12.29" type="oos" />
  </OutOfSample>
</Data>"""

_RANKINGS_XML = """<Rankings type="never">
  <MaxStrategies>1000</MaxStrategies>
  <Conditions>
    <Condition use="true">
      <Left-Side valueType="column">
        <Column-Value column="AvgTradesPerMonth" class="AvgTradesPerMonth" />
      </Left-Side>
    </Condition>
    <Condition use="true">
      <Left-Side valueType="column">
        <Column-Value column="ProfitFactor" class="ProfitFactor" />
      </Left-Side>
    </Condition>
    <Condition use="true">
      <Left-Side valueType="column">
        <Column-Value column="ReturnDDRatio" class="ReturnDDRatio" />
      </Left-Side>
    </Condition>
  </Conditions>
  <StopCondition type="time" passedStrategies="100" restartCount="5" days="0" hours="0" minutes="90" />
</Rankings>"""


@pytest.mark.parametrize("fecha_mala", ["2012.1.1", "2012-01-01", "2015.6.15", "2026.9.29", "2011.12.31"])
def test_validar_fecha_techo_2011_rechaza_2012_o_mayor(fecha_mala):
    with pytest.raises(ValueError, match="techo <= 2011.12.30"):
        B2.validar_fecha_techo_2011(fecha_mala)


def test_configurar_data_xml_parte_is_oos_y_spread():
    out = B2.configurar_data_xml(
        _DATA_XML,
        simbolo="NULO_EURUSD_M1_dukas_M1_b1",
        desde="2003.6.1",
        hasta="2011.12.30",
        oos_desde="2009.1.1",
        spread=2.0,
    )
    assert 'dateFrom="2003.6.1" dateTo="2011.12.30"' in out
    assert 'symbol="NULO_EURUSD_M1_dukas_M1_b1"' in out
    assert 'spread="2"' in out
    assert '<OutOfSample showGraph="true">' in out
    assert '<Range dateFrom="2009.1.1" dateTo="2011.12.30" type="oos" />' in out

    with pytest.raises(ValueError):
        B2.configurar_data_xml(_DATA_XML, simbolo="EURUSD_M1_dukas", hasta="2012.01.01")


def test_configurar_rankings_xml_apaga_filtros_y_fija_candidatas():
    out = B2.configurar_rankings_xml(_RANKINGS_XML, objetivo_candidatas=20000)
    # AvgTradesPerMonth queda activo, ProfitFactor y ReturnDDRatio se apagan
    assert out.count('<Condition use="true">') == 1
    assert out.count('<Condition use="false">') == 2
    assert 'type="passed-count"' in out
    assert 'passedStrategies="20000"' in out

    out_embudo = B2.configurar_rankings_xml(_RANKINGS_XML, objetivo_candidatas=1000, apagar_todos_filtros=True)
    assert '<Condition use="true">' not in out_embudo


def test_parsear_metricas_oos_y_puente_extractor(tmp_path):
    databank = {
        "databank": {
            "columns": ["Fitness (IS)", "Sharpe Ratio (IS)", "Sharpe Ratio (OOS)"],
            "rows": [
                {"strategy": "K02__NQ__u0.15_c0.85", "values": ["0.9", "1.10", "1.45"]},
                {"strategy": "NULO_K01__NQ__u0.20_s0.75", "values": ["0.8", "0.95", "0.15"]},
            ],
        }
    }
    csv_path = tmp_path / "metricas_oos.csv"
    res = B2.parsear_metricas_oos_databank(databank, out_csv=csv_path)
    assert res["K02__NQ__u0.15_c0.85"] == pytest.approx(1.45)
    assert res["NULO_K01__NQ__u0.20_s0.75"] == pytest.approx(0.15)

    # Verifica integración extremo-a-extremo con tools/sqx_extraer_mecanismos.py
    PL = _cargar_mod("tools/sqx_plantillas_orb_v2.py", "sqx_plantillas_orb_v2")
    real_dir = tmp_path / "real"
    nulo1_dir = tmp_path / "nulo1"
    nulo2_dir = tmp_path / "nulo2"
    assert PL.main(["K02", str(real_dir)]) == 0
    assert PL.main(["K01", str(nulo1_dir), "NULO_"]) == 0
    assert PL.main(["K01", str(nulo2_dir), "NULO_"]) == 0

    out_md = tmp_path / "MECANISMOS_CANDIDATOS.md"
    out_json = tmp_path / "MECANISMOS_CANDIDATOS.json"
    rc = B2.main([
        "extraer",
        "--real-dir", str(real_dir),
        "--nulos-dirs", str(nulo1_dir), str(nulo2_dir),
        "--metricas", str(csv_path),
        "--out-md", str(out_md),
        "--out-json", str(out_json),
    ])
    assert rc == 0
    md = out_md.read_text(encoding="utf-8")
    assert "ATR_COMP" in md
    assert "PROMOVER" in md
    assert "1.45" in md


def test_parsear_metricas_oos_databank_raw_query_con_clave_databank_str():
    raw_query = {
        "databank": "Results",
        "project": "BUILDER_V2_REAL",
        "columns": ["Sharpe Ratio (OOS)"],
        "rows": [{"strategy": "Strategy 1.1.1", "values": ["1.23"]}],
    }
    res = B2.parsear_metricas_oos_databank(raw_query)
    assert res == {"Strategy 1.1.1": pytest.approx(1.23)}
