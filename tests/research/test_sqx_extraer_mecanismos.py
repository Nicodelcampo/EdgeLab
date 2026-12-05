"""Tests de extracción de mecanismos XML, agrupación por correlación y Lift vs nulos."""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]


def _cargar_mod(rel: str, name: str):
    p = ROOT / rel
    spec = importlib.util.spec_from_file_location(name, p)
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


EX = _cargar_mod("tools/sqx_extraer_mecanismos.py", "sqx_extraer_mecanismos")


def test_parsear_sqx_reales_orb_v2(tmp_path):
    tools_dir = str(ROOT / "tools")
    if tools_dir not in sys.path:
        sys.path.insert(0, tools_dir)
    PL = _cargar_mod("tools/sqx_plantillas_orb_v2.py", "sqx_plantillas_orb_v2")
    assert PL.main(["TODAS", str(tmp_path)]) == 0

    f_k01 = EX.parsear_firma_sqx(tmp_path / "K01" / "K01__NQ__u0.20_s0.75.sqx")
    assert f_k01.orden == "MARKET"
    assert f_k01.salida == "EOD_TIME"
    assert f_k01.simetria == "SIMETRICA"
    assert not f_k01.lee_d1_shift0
    assert "ATR" in f_k01.indicadores

    f_k02 = EX.parsear_firma_sqx(tmp_path / "K02" / "K02__NQ__u0.15_c0.85.sqx")
    assert "ATR_COMP" in f_k02.indicadores
    assert f_k02.firma != f_k01.firma


def test_detecta_d1_shift0_lookahead():
    xml_malo = b"""<StrategyFile Version="3.9.133"><Strategy name="MALA_SHIFT0">
      <Rules><Events><Event key="OnBarUpdate">
        <Rule type="IfThen" name="Enter">
          <If><Item key="AverageTrueRange"><Param key="#Chart#">1</Param><Param key="#Shift#">Shift0</Param></Item></If>
          <Then><Item key="EnterAtMarket"><Param key="#Direction#">1</Param></Item></Then>
        </Rule>
      </Event></Events></Rules></Strategy></StrategyFile>"""
    f = EX.parsear_firma_sqx(xml_malo)
    assert f.lee_d1_shift0 is True
    assert f.simetria == "LONG_ONLY"


def test_agrupar_por_correlacion_colapsa_clones():
    rng = np.random.default_rng(42)
    base = rng.normal(0.0, 1.0, 200)
    otro = rng.normal(0.0, 1.0, 200)
    df = pd.DataFrame({
        "A1": base,
        "A2": base + rng.normal(0.0, 0.1, 200),  # rho > 0.9
        "B1": otro,
    })
    grupos = EX.agrupar_por_correlacion(df, ["A1", "A2", "B1"], umbral=0.60)
    assert len(grupos) == 2
    assert any(set(g) == {"A1", "A2"} for g in grupos)
    assert any(g == ["B1"] for g in grupos)


def test_enriquecimiento_vs_nulos_promueve_y_descarta():
    # Mecanismo A aparece en 4 clusters independientes reales con Sharpe OOS 1.2 vs 0 en nulos -> PROMOVER
    # Mecanismo B aparece igual en real y nulos (favorito del Builder sobre ruido) -> DESCARTAR
    real = [
        {"nombre": f"RA{i}", "firma": "STOP|ATR_COMP|EOD_TIME|SIMETRICA", "lee_d1_shift0": False, "sharpe_oos": 1.2}
        for i in range(4)
    ] + [
        {"nombre": f"RB{i}", "firma": "MARKET|MA_TREND|TP_AMPLIO|SIMETRICA", "lee_d1_shift0": False, "sharpe_oos": 0.4}
        for i in range(4)
    ]
    nulos = [
        [{"nombre": f"N{s}_B{i}", "firma": "MARKET|MA_TREND|TP_AMPLIO|SIMETRICA", "lee_d1_shift0": False, "sharpe_oos": 0.5}
         for i in range(6)]
        for s in range(5)
    ]
    res = EX.enriquecimiento_vs_nulos(real, nulos, umbral_lift=2.0, min_clusters_real=2)
    por_f = {r["firma"]: r for r in res}
    assert por_f["STOP|ATR_COMP|EOD_TIME|SIMETRICA"]["veredicto"] == "PROMOVER"
    assert por_f["MARKET|MA_TREND|TP_AMPLIO|SIMETRICA"]["veredicto"] == "DESCARTAR"


def test_cli_extremo_a_extremo(tmp_path):
    tools_dir = str(ROOT / "tools")
    if tools_dir not in sys.path:
        sys.path.insert(0, tools_dir)
    PL = _cargar_mod("tools/sqx_plantillas_orb_v2.py", "sqx_plantillas_orb_v2")
    real_dir = tmp_path / "real"
    nulo1_dir = tmp_path / "nulo1"
    nulo2_dir = tmp_path / "nulo2"
    assert PL.main(["K02", str(real_dir)]) == 0
    assert PL.main(["K01", str(nulo1_dir), "NULO_"]) == 0
    assert PL.main(["K01", str(nulo2_dir), "NULO_"]) == 0

    out_md = tmp_path / "MECANISMOS_CANDIDATOS.md"
    out_json = tmp_path / "MECANISMOS_CANDIDATOS.json"
    rc = EX.main([
        "--real", str(real_dir),
        "--nulos", str(nulo1_dir), str(nulo2_dir),
        "--out", str(out_md),
        "--json", str(out_json),
    ])
    assert rc == 0
    txt = out_md.read_text(encoding="utf-8")
    assert "ATR_COMP" in txt and "PROMOVER" in txt


def test_sin_nulo_no_promueve_sharpe_oos_negativo():
    """2026-12-03: sin Sharpe OOS de nulos, un mecanismo con Sharpe OOS real < 0 salía PROMOVER (`STOP|ATR+BB_BAND+RANGE_EXP|EOD_TIME`)."""
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
    import inspect
    import sqx_extraer_mecanismos as X
    src = inspect.getsource(X.enriquecimiento_vs_nulos)
    assert "(not np.isfinite(max_sh_n)) or" not in src
    assert "(not np.isfinite(sh_real)) or (delta_oos > 0.0)" in src
