"""Tests para las 6 mejoras de herramientas FX/Cloud y la guía no-descartante del simulador prop."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest

from edgelab.propfirm import cuenta as CU
from edgelab.research import cerrar_desc as CD
from edgelab.research import kaggle_catalog as KC
from edgelab.research import radar as RD
from edgelab.research import techo_fx as TFX
from edgelab.sdk import cloud_kit as CK
from edgelab.sdk import forex_props as FP


def test_cloud_kit_a5_y_bh_fdr():
    assert CK.is_desc_ymd(20261001) is False
    assert CK.is_desc_ymd(20260930) in (True, False)
    with pytest.raises(AssertionError):
        CK.assert_only_desc([20261001])
    qs = CK.bh_fdr_desde_t([3.5, 0.2, -0.1, 2.0])
    assert len(qs) == 4
    assert qs[0] < 0.01
    assert qs[1] > qs[0]
    m = CK.chequear_meseta([10.0, 8.0, 5.0, -1.0])
    assert m["es_meseta"] is True


def test_forex_props_swap_asimetrico_y_fill_through():
    c_l = FP.costo_fx_prop("EURJPY", sesion="solape_ldn_ny", dias_hold=5, lado=1)
    c_s = FP.costo_fx_prop("EURJPY", sesion="solape_ldn_ny", dias_hold=5, lado=-1)
    assert c_l["estimado"] is True
    assert c_l["costo_total_bps"] < c_s["costo_total_bps"]  # largo EURJPY cobra carry vs corto paga

    # Estricto fill-through: toque exacto (ask == p_lim) NO debe llenarse
    sec = np.array([10, 20, 30, 40, 100], dtype=np.int32)
    bid = np.array([1.1000, 1.0998, 1.0997, 1.1005, 1.1010], dtype=np.float64)
    ask = np.array([1.1001, 1.1000, 1.0999, 1.1006, 1.1011], dtype=np.float64)
    r_touch = FP.simular_limite_ticks(sec, bid, ask, side=1, p_lim=1.1000, t_start=10, t_end=25, h_s=10)
    assert r_touch["filled"] is False
    r_fill = FP.simular_limite_ticks(sec, bid, ask, side=1, p_lim=1.1000, t_start=10, t_end=35, h_s=10)
    assert r_fill["filled"] is True
    assert r_fill["t_fill"] == 30
    assert r_fill["net_bps"] > 0

    adv = FP.resumir_seleccion_adversa([1.0, 2.0, -1.0], [-1.0], [1.0, 2.0])
    assert adv["hay_seleccion_adversa"] is True
    assert adv["fill_rate_pct"] == pytest.approx(33.3, abs=0.1)


def test_guia_prop_no_descarta_rentable():
    rng = np.random.default_rng(7)
    # Rentable positiva pero con media chica que no alcanza 50% retiro en 12m
    noise = rng.normal(0.0, 0.005, size=260)
    serie = (noise - noise.mean()) + 0.00025
    out = CU.evaluar(serie, None, ["FTMO_DOS_PASOS"], vols=(0.06,), caminos=200, dias_anio=252)
    gp = out["guia_prop"]
    assert gp["es_guia"] is True
    assert gp["rentable_propia"] is True
    assert gp["veredicto_guia"] in ("APTA_PROP", "RENTABLE_NO_DESCARTAR")
    if not out["apta"]:
        assert gp["veredicto_guia"] == "RENTABLE_NO_DESCARTAR"
        assert "NO descartar" in gp["nota_guia"]


def test_kaggle_catalog_cerrar_desc_radar_techo(tmp_path: Path):
    cat = KC.sincronizar_catalogo(
        write=True,
        root=tmp_path,
        datasets_override=[{"ref": "u/d1", "title": "t", "bytes": 123, "last_updated": "2026-12-31"}],
    )
    assert cat["total_datasets_kaggle"] == 1
    assert KC.consultar_simbolo("USDJPY", tmp_path)["encontrado"] is True

    camp = tmp_path / "docs" / "research" / "demo_desc"
    camp.mkdir(parents=True)
    (camp / "RESULTADOS.json").write_text(
        json.dumps(
            {
                "corte_estricto": "SOLO DESC A5",
                "symbols_meta": [{"sym": "EURUSD", "max_ymd": 20260731}],
                "rows": [
                    {"bloque": "A", "regla": "OK1", "net_bps": 10.0, "t_net": 3.1, "n": 60},
                    {"bloque": "A", "regla": "OK2", "net_bps": 8.0, "t_net": 2.4, "n": 60},
                    {"bloque": "A_CTRL", "regla": "CTRL1", "net_bps": 0.1, "t_net": 0.1, "n": 60},
                ],
            }
        ),
        encoding="utf-8",
    )
    rep = CD.analizar_carpeta_desc(camp, root=tmp_path)
    assert rep["alertas_fuga"] == []
    assert rep["filas_no_control_con_t"] == 2
    assert rep["pasan_bh_q10_pos"] >= 1

    tfx = TFX.calcular_techo_fx("GBPUSD", sesion="solape_ldn_ny", dias_hold=0, lado=-1)
    assert tfx["binarias"][-1]["payout_pct"] == 90.0
    assert tfx["binarias"][-1]["pBE_wr_pct"] == pytest.approx(52.63, abs=0.05)

    # Radar con factores sintéticos
    (tmp_path / "docs" / "research" / "FACTORES.jsonl").write_text(
        json.dumps({"id": "F1", "fecha": "2026-12-31", "estado": "PISTA_VIVA", "familia": "FX", "factor": "EURJPY EOM", "efecto": "1 op/mes", "donde": "FX"}) + "\n",
        encoding="utf-8",
    )
    rad = RD.construir_radar(root=tmp_path)
    assert rad["vigentes"] == 1
    assert rad["top_pistas"][0]["etiqueta"] == "BAJA_FREC_CAPITAL_PROPIO_O_CARTERA"
