"""Diario sellado de ETF/FX/tasas: parseo, append-only, retorno total con dividendos y splits, y sin escribir fuera del espejo."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

import forward_diario_sellado as FD  # noqa: E402


def _ts(f: int) -> int:
    return int(pd.Timestamp(str(f)).timestamp()) + 14 * 3600 + 4 * 3600   # 14:00 local NY (gmtoffset −4 h)


def chart(fechas, cierres, divs=None, splits=None, sin_open=False):
    j = {"meta": {"gmtoffset": -4 * 3600}, "timestamp": [_ts(f) for f in fechas],
         "indicators": {"quote": [{"open": None if sin_open else [c * 0.99 for c in cierres], "high": [c * 1.01 for c in cierres],
                                   "low": [c * 0.98 for c in cierres], "close": list(cierres)}]}, "events": {}}
    if divs:
        j["events"]["dividends"] = {str(_ts(f)): {"amount": a, "date": _ts(f)} for f, a in divs.items()}
    if splits:
        j["events"]["splits"] = {str(_ts(f)): {"numerator": n, "denominator": d, "date": _ts(f)} for f, (n, d) in splits.items()}
    return j


def test_simbolos_cubren_motor_y_fabrica():
    from edgelab.fabrica_frecuente_prop_v4 import BONOS_METALES_ETFS
    from edgelab.fabrica_primas_prop import ETFS_MACRO, FX_PARES
    from edgelab.fabrica_primas_prop_v2 import GLOBAL_DM_ETFS
    from edgelab.metasimu.datos_v2 import ETFS_D1_V2
    faltan = (set(ETFS_D1_V2) | set(ETFS_MACRO) | set(FX_PARES) | set(GLOBAL_DM_ETFS) | set(BONOS_METALES_ETFS) | {"IRX"}) - set(FD.SIMBOLOS)
    assert not faltan, faltan
    assert not any(Path(f"{s}.parquet").match("*_*_ticks.parquet") for s in FD.SIMBOLOS)   # no se mezcla con los ticks


def test_parseo_invierte_fx_y_ubica_eventos():
    d = FD.parsear_chart(chart([20260930, 20261001], [150.0, 151.0], divs={20261001: 0.5}, splits={20261001: (2, 1)}), True, 20261002)
    assert d["fecha"].tolist() == [20260930, 20261001]
    assert d["c"].iloc[0] == pytest.approx(1 / 150.0)
    assert d["h"].iloc[0] == pytest.approx(1 / (150.0 * 0.98))       # el máximo del par invertido es 1 / mínimo
    assert d["div"].tolist() == [0.0, 0.5] and d["split"].tolist() == [1.0, 2.0]
    assert (d["descarga"] == 20261002).all()


def test_parseo_sin_open_usa_el_cierre():
    d = FD.parsear_chart(chart([20260930], [4.1], sin_open=True), False, 20261001)
    assert d["o"].iloc[0] == pytest.approx(4.1)


def test_fusion_no_reescribe_y_anota_revisiones_sin_valores():
    v = FD.parsear_chart(chart([20260930, 20261001], [100.0, 101.0]), False, 20261002)
    n = FD.parsear_chart(chart([20260930, 20261001, 20261002, 20261005], [100.0, 999.0, 102.0, 103.0]), False, 20261005)
    f, inf = FD.fusionar(v, n, hoy=20261005)
    assert f.loc[f.fecha == 20261001, "c"].item() == 101.0               # la fila guardada queda
    assert f["fecha"].tolist() == [20260930, 20261001, 20261002]          # el 5 todavía no cerró
    assert inf["nuevas"] == 1 and inf["revisiones"] == [dict(fecha=20261001, campo="c")]
    assert "999" not in json.dumps(inf)


def test_retorno_total_dividendo_y_split():
    a = FD.parsear_chart(chart([20260930, 20261001], [100.0, 100.0], divs={20261001: 1.0}), False, 20261002)
    assert FD.retorno_total(a).tolist() == pytest.approx([0.01])
    # split 2:1 el 2026-10-02: la fila previa se bajó antes (precio en unidades viejas) → se ajusta
    b, _ = FD.fusionar(a, FD.parsear_chart(chart([20261002], [50.0], splits={20261002: (2, 1)}), False, 20261005), hoy=20261005)
    assert FD.retorno_total(b).tolist() == pytest.approx([0.01, 0.0])
    # todo bajado junto después del split: Yahoo ya trae las dos filas en unidades nuevas → no se ajusta
    c = FD.parsear_chart(chart([20261001, 20261002], [50.0, 50.0], splits={20261002: (2, 1)}), False, 20261005)
    assert FD.retorno_total(c).tolist() == pytest.approx([0.0])


def test_diario_exige_sellado_y_ancla(tmp_path):
    with pytest.raises(SystemExit, match="SELLADO"):
        FD.diario(tmp_path, 20261010, bajar=lambda t, d: {}, simbolos={"SPY": ("SPY", False)})
    (tmp_path / "SELLADO.txt").write_text("x")
    f = {"SPY": chart([20260930, 20261001, 20261002], [10.0, 10.1, 10.2]), "GLD": chart([20261001], [5.0])}
    r = FD.diario(tmp_path, 20261005, bajar=lambda t, d: f[t], simbolos={"SPY": ("SPY", False), "GLD": ("GLD", False)})
    assert r["simbolos"]["SPY"]["filas"] == 3 and "GLD" in r["errores"]
    assert not (tmp_path / FD.CARPETA / "GLD.parquet").exists()
    linea = json.loads((tmp_path / FD.CARPETA / FD.REGISTRO).read_text().splitlines()[-1])
    assert "10.1" not in json.dumps(linea)
    # segunda corrida: agrega sin tocar lo guardado
    f["SPY"] = chart([20261001, 20261002, 20261005], [77.0, 10.2, 10.3])
    r2 = FD.diario(tmp_path, 20261006, bajar=lambda t, d: f[t], simbolos={"SPY": ("SPY", False)})
    d = pd.read_parquet(tmp_path / FD.CARPETA / "SPY.parquet")
    assert d["fecha"].tolist() == [20260930, 20261001, 20261002, 20261005] and d["c"].iloc[1] == pytest.approx(10.1)
    assert r2["simbolos"]["SPY"]["revisiones"] == [dict(fecha=20261001, campo="c")]
    assert np.isfinite(FD.retorno_total(d)).all()
