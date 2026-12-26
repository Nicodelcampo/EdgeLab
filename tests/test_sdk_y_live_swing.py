"""Tests integrales del SDK unificado, CLI transaccional, shards, sincronización IA y live_swing."""
from __future__ import annotations

import datetime as dt
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from edgelab.live_swing.senales import en_ventana_temporada, evaluar_ibs_dia  # noqa: E402
from edgelab.live_swing.sizing_boleta import aplicar_freno_drawdown, construir_boleta_nucleo3p  # noqa: E402
from edgelab.sdk.cartera import combinar_ex_ante_1sd, correlacion_cola_izquierda  # noqa: E402
from edgelab.sdk.datos import inventario_datos  # noqa: E402
from edgelab.sdk.stats import bh_fdr, bootstrap_p_mensual, neff_correlacion, sharpe_ic90_bloques  # noqa: E402


def test_sdk_stats_y_cartera():
    pasa, qv = bh_fdr([0.005, 0.04, 0.50], q=0.10)
    assert pasa == [True, True, False] and qv[0] <= 0.02
    arr = np.array([0.5, 0.8, 0.4, 0.9, 0.6, 0.7], dtype=float)
    assert bootstrap_p_mensual(arr, reps=500, seed=7) < 0.05
    sh, ic = sharpe_ic90_bloques(arr, reps=300, bloque=2, seed=7)
    assert sh > 3.0 and ic[1] >= ic[0]
    assert abs(neff_correlacion(np.eye(3)) - 3.0) < 1e-9

    s1 = pd.Series([1.0, -1.0, 2.0, -2.0, 1.0, 1.0], index=[202401, 202402, 202403, 202404, 202405, 202406])
    s2 = pd.Series([0.5, 1.0, -0.5, 1.5, 0.2, 0.3], index=[202401, 202402, 202403, 202404, 202405, 202406])
    df_z = combinar_ex_ante_1sd({"A": s1, "B": s2}, {"A": 2.0, "B": 1.0})
    assert list(df_z.columns) == ["A", "B"] and len(df_z) == 6
    assert isinstance(correlacion_cola_izquierda(s2, s1), float)


def test_inventario_datos_sin_abrir_sellados():
    items = inventario_datos(ROOT)
    ids = {x["id"]: x for x in items}
    assert "m1nt8_futuros_cme" in ids and "dukascopy_holdout_sellado" in ids
    assert ids["dukascopy_holdout_sellado"]["conteo_elementos"] is None
    assert ids["dukascopy_holdout_sellado"]["acceso_agente"] == "PROHIBIDO_SELLADO_TERMINAL"


def test_cli_doctor_datos():
    r = subprocess.run([sys.executable, "-m", "edgelab", "doctor-datos", "--json"], cwd=ROOT, capture_output=True, text=True)
    assert r.returncode == 0
    rows = json.loads(r.stdout)
    assert any(x["id"] == "cboe_vix_dtb3" for x in rows)


def test_live_swing_senales_y_boleta():
    acc, ibs = evaluar_ibs_dia(close=100.5, high=110.0, low=100.0, posicion_abierta=False)
    assert acc == "COMPRAR" and abs(ibs - 0.05) < 1e-9
    acc2, _ = evaluar_ibs_dia(close=106.0, high=110.0, low=100.0, posicion_abierta=True)
    assert acc2 == "CERRAR"
    act_on, d1 = en_ventana_temporada(dt.date(2026, 7, 13))   # 13 días después de 2026-06-30
    act_off, _ = en_ventana_temporada(dt.date(2026, 9, 7))   # > 45 días después de 2026-06-30
    assert act_on and d1 == 13 and not act_off

    assert aplicar_freno_drawdown(-0.05) == 1.0
    assert aplicar_freno_drawdown(-0.11) == 0.5
    assert aplicar_freno_drawdown(-0.16) == 0.0

    fake_sen = {
        "fecha": "2026-09-30",
        "ibs_us2": {"YM": {"etf": "DIA", "micro": "MYM", "precio_ref": 450.0, "atr20": 5.0, "accion": "COMPRAR"}},
        "temporada_intl4": {"DEUIDXEUR": {"etf": "EWG", "futuro": "FESX", "precio_ref": 35.0, "atr20": 0.6, "accion": "MANTENER_LARGO"}},
    }
    bol = construir_boleta_nucleo3p(20000.0, "etf", fake_sen)
    assert bol["cap_ibkr_usd"] == 15000.0 and bol["cap_cripto_usd"] == 5000.0 and bol["sgov_tbills_usd"] > 0.0
    acc_u20, _ = evaluar_ibs_dia(close=101.8, high=110.0, low=100.0, posicion_abierta=False, umbral_entrada=0.20)
    assert acc_u20 == "COMPRAR"
    fake_sen_11 = {
        **fake_sen,
        "ibs_sectores_11etf": {"XLK": {"etf": "XLK", "precio_ref": 220.0, "atr20": 4.0, "accion": "COMPRAR"}},
        "cripto_taker_7d": {"longs": [{"sym": "BTCUSDT", "flow_7d": 0.15}], "shorts": [{"sym": "DOGEUSDT", "flow_7d": -0.18}]},
    }
    bol_11 = construir_boleta_nucleo3p(20000.0, "etf", fake_sen_11)
    assert any(o["pata"] == "IBS_11ETF" and o["nocional_usd"] > 0 for o in bol_11["ordenes"]) and bol_11["sgov_tbills_usd"] >= 0.0
    assert any(o["pata"] == "CRIPTO_TAKER_7D" and "LARGO" in o["accion"] for o in bol_11["ordenes"])
    assert all(o["nocional_usd"] == 0.0 for o in bol_11["ordenes"] if o["pata"] == "CRIPTO_TAKER_7D")   # pista: peso 0
    bol_f = construir_boleta_nucleo3p(20000.0, "futuros", fake_sen)
    assert any("Capital < $75k" in a for a in bol_f["advertencias"])


def test_sdk_indicadores_y_cli_recursos():
    from edgelab.sdk import indicadores as IND
    assert "vm_dir_neg" in IND.CONDICIONES_PERFIL_RVOL
    r = subprocess.run([sys.executable, "-m", "edgelab", "recursos", "--json"], cwd=ROOT, capture_output=True, text=True)
    assert r.returncode == 0
    data = json.loads(r.stdout)
    assert "indicadores" in data["sdk"] and data["condiciones_base"] >= 20


def test_forward_nucleo3p_auto_kaggle_cli():
    r = subprocess.run(
        [sys.executable, "tools/forward_nucleo3p_eproceso.py", "auto-kaggle", "--help"],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    assert r.returncode == 0 and "--hasta" in r.stdout

    sys.path.insert(0, str(ROOT / "tools"))
    import forward_nucleo3p_eproceso as FN  # noqa: E402
    idx = pd.bdate_range("2026-10-01", periods=10)
    out = FN.evaluar_eproceso_desde_series({"IBS_US2": pd.Series(0.01, index=idx)}, "20261015")
    assert out["patas"]["IBS_US2"]["n_dias"] == 10
    assert out["patas"]["IBS_US2"]["estado"] in ("EDGE", "SIN_DECIDIR", "SUSPENDER_FUTILIDAD", "SUSPENDER_DRAWDOWN")


def test_tope_conjunto_de_riesgo_ibs():
    from edgelab.live_swing.sizing_boleta import limitar_riesgo_ibs
    o = [{"pata": "IBS_US2", "contratos": 3, "riesgo_usd": 900.0}, {"pata": "IBS_11ETF", "nocional_usd": 50000.0, "riesgo_usd": 600.0},
         {"pata": "TEMPORADA_INTL4", "nocional_usd": 1000.0, "riesgo_usd": 5000.0}]
    f = limitar_riesgo_ibs(o, 100000.0)
    assert f == 1000.0 / 1500.0
    assert sum(x["riesgo_usd"] for x in o[:2]) <= 1000.0 and o[0]["contratos"] == 2 and o[2]["riesgo_usd"] == 5000.0
    chico = [{"pata": "IBS_US2", "nocional_usd": 100.0, "riesgo_usd": 5.0}]
    assert limitar_riesgo_ibs(chico, 100000.0) == 1.0 and chico[0]["nocional_usd"] == 100.0


def test_inventario_usa_la_carpeta_de_datos_declarada(tmp_path, monkeypatch):
    (tmp_path / "m1nt8").mkdir(); (tmp_path / "m1nt8" / "ES.parquet").write_bytes(b"")
    monkeypatch.setenv("EDGELAB_DATOS", str(tmp_path))
    ids = {x["id"]: x for x in inventario_datos()}
    assert ids["m1nt8_futuros_cme"]["existe"] and ids["m1nt8_futuros_cme"]["conteo_elementos"] == 1
