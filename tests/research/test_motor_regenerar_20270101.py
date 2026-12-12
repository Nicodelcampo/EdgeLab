"""Regeneración del motor del 1 de enero: no se adelanta, no lee datos ≥ 2026-10-01, aplica V3-C y la foto de 2027 la usa."""
import datetime as dt
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

import forward_mensual as FM  # noqa: E402
import motor_v3c_regenerar_20270101 as RG  # noqa: E402

REGLAS = ("TSMOM126_LS", "TOM_L", "RSI2_L", "EMA20_100_LS")
ACTIVOS = ("SPY", "TLT", "GLD", "ES", "EURUSD_H1")
ARQ = {"TSMOM126_LS": "TREND_BO", "TOM_L": "CALENDAR_SESS", "RSI2_L": "MEAN_REV", "EMA20_100_LS": "TREND_BO"}


def cache_falso(ultima="2026-09-30"):
    dias = pd.bdate_range("2018-01-01", ultima)
    f = np.asarray(dias.strftime("%Y%m%d"), dtype=np.int64)
    from edgelab.metasimu.datos_v2 import mascara_dr_fechas_v2
    dr = mascara_dr_fechas_v2(f)
    filas = [dict(strat_id=f"{r}__{a}", rule_name=r, asset_key=a, archetype=ARQ[r], null_kind="REAL", is_prior_sym=True,
                  timeframe="H1" if a.endswith("_H1") else "D1", is_multi_asset=False) for r in REGLAS for a in ACTIVOS]
    cat = pd.DataFrame(filas)
    rng = np.random.default_rng(7)
    deriva = np.linspace(0.0, 0.002, len(cat))
    r1 = rng.normal(deriva, 0.01, (len(f), len(cat)))
    r1[:, cat["asset_key"].isin(["ES", "EURUSD_H1"]).to_numpy()] += 0.01      # las mejores son justo las excluidas por V3-C
    z = {"r1": r1, "tr": np.full_like(r1, 0.05), "p_daily": np.ones_like(r1)}
    return lambda: (cat, z, f, dr, pd.to_datetime(f.astype(str), format="%Y%m%d"))


def test_no_se_adelanta():
    with pytest.raises(SystemExit, match="no se adelanta"):
        RG.regenerar(hoy=dt.date(2026, 12, 31), cache=cache_falso(), escribir=False, exigir=False)


def test_rechaza_cache_con_terminal():
    with pytest.raises(SystemExit, match="caché sellado"):
        RG.regenerar(hoy=dt.date(2027, 1, 1), cache=cache_falso("2026-10-02"), escribir=False, exigir=False)


def test_cartera_v3c_con_topes_y_sin_excluidas():
    r = RG.regenerar(hoy=dt.date(2027, 1, 1), cache=cache_falso(), escribir=False, exigir=False)
    c = r["cartera_vigente_V3C_2027"]
    assert 0 < len(c) <= 10
    assert not {p["asset_key"] for p in c} & {"ES", "EURUSD_H1"}                # K68 y H1 fuera aunque rindan más
    assert max(pd.Series([p["asset_key"] for p in c]).value_counts()) <= 2
    assert max(pd.Series([p["archetype"] for p in c]).value_counts()) <= 4
    assert r["datos_hasta_cache"] < 20261001 and r["datos_hasta_desc_rep"] < 20260901   # septiembre de 2026 es HOLDOUT A5


def test_foto_de_2027_exige_la_cartera_regenerada():
    f, k = FM.cartera_motor("202612")
    assert f == FM.MOTOR and k == "cartera_vigente_V3C_2026"
    if not RG.SALIDA.exists():
        with pytest.raises(SystemExit, match="regeneración anual"):
            FM.cartera_motor("202701")
    with pytest.raises(SystemExit, match="no hay cartera"):
        FM.cartera_motor("202801")


def test_xasset_es_gc_fuera_del_pozo_aunque_sea_multi_activo():
    """K68/K70: la rotación ES/GC opera cierres CME sin ajuste aunque su asset_key sea MULTI_ASSET."""
    base = cache_falso()
    cat, z, f, dr, d = base()
    fila = dict(strat_id="XASSET_EQ_GOLD_ROT_63d__MULTI_ASSET", rule_name="XASSET_EQ_GOLD_ROT_63d", asset_key="MULTI_ASSET",
                archetype="CROSS_ASSET", null_kind="REAL", is_prior_sym=True, timeframe="D1", is_multi_asset=True)
    cat2 = pd.concat([cat, pd.DataFrame([fila])], ignore_index=True)
    z2 = {k: np.column_stack([v, v[:, -1] + 0.03]) for k, v in z.items()}     # la mejor de todas
    r = RG.regenerar(hoy=dt.date(2027, 1, 1), cache=lambda: (cat2, z2, f, dr, d), escribir=False, exigir=False)
    assert "XASSET_EQ_GOLD_ROT_63d__MULTI_ASSET" not in {p["strat_id"] for p in r["cartera_vigente_V3C_2027"]}
    assert RG.excluidas_2027(cat2, __import__("motor_v3c_20261208"))[-1]
