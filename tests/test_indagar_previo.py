"""Tests para tools/indagar_previo.py v2 (compuerta pre-corrida y almacén componible de hechos)."""
import json
from pathlib import Path

from tools import indagar_previo as IP


def test_buscar_antecedentes_reales_y_normalizacion():
    r_no = IP.buscar_antecedentes(["ECB", "LBMA", "subasta"])
    ids_no = {x["id"] for x in r_no["no_repetir"]}
    assert r_no["alerta_bloqueante"] is True
    assert "F-FIXES-ECB-LBMA-Y-SWEEP-CONT-NO" in ids_no
    assert "F-SUBASTAS-TESORO-INTRADIA-NO" in ids_no

    # Normalización de barra y tildes: "EUR/JPY" matchea EURJPY
    r_pv = IP.buscar_antecedentes(["WMR", "EUR/JPY"])
    ids_pv = {x["id"] for x in r_pv["pista_viva"]}
    assert "F-WMR-DAILY-PREFIX-HOLDOUT" in ids_pv
    assert "F-FX-DN-EURJPY-GBPJPY-L20H10" in ids_pv
    hay_nr, colisiones = IP.verificar_no_repetir(["ECB"])
    assert hay_nr is True and len(colisiones) >= 1
    # Ranking descendente
    scores = [x["score"] for x in r_pv["pista_viva"]]
    assert scores == sorted(scores, reverse=True)


def test_auditar_rechaza_faltantes_y_grilla_sin_e0(tmp_path: Path):
    p = tmp_path / "IDEAS.md"
    p.write_text(
        "# Pre-registro DESC: prueba\n"
        "Fecha: 2027-01-01\n"
        "Estado: `PREREGISTRO_DESC`\n"
        "Encaje: cuenta=intradia_prop; ops_mes=12; ops_rep=300; potencia_rep=0.80; bruto_sd=0.20\n"
        "K=80 variantes en grilla.\n"
        "E0_previo: ninguno\n",
        encoding="utf-8",
    )
    errs = IP.auditar_ficha_indagacion(p)
    assert any("Mecanismo:" in e for e in errs)
    assert any("Placebo:" in e for e in errs)
    assert any("Presupuesto_friccion:" in e for e in errs)
    assert any("K=80" in e for e in errs)


def test_auditar_acepta_ficha_completa(tmp_path: Path):
    p = tmp_path / "IDEAS.md"
    p.write_text(
        "# Pre-registro DESC: valida\n"
        "Fecha: 2027-01-01\n"
        "Estado: `PREREGISTRO_DESC`\n"
        "Encaje: cuenta=intradia_prop; ops_mes=12; ops_rep=300; potencia_rep=0.80; bruto_sd=0.20\n"
        "Mecanismo: rebalanceo obligado al cierre por mandato de ETFs 3x\n"
        "Placebo: ventana 14:00-14:25 NY y días quietos (<0.5%)\n"
        "Presupuesto_friccion: costo marginal 0 R (salida de posición ya abierta)\n"
        "E0_previo: este documento define únicamente el diagnóstico E0 sin grilla (K=4)\n",
        encoding="utf-8",
    )
    assert IP.auditar_ficha_indagacion(p) == []


def test_auditar_respeta_retrocompatibilidad_antes_de_corte(tmp_path: Path):
    p = tmp_path / "IDEAS.md"
    p.write_text("# Viejo\nFecha: 2026-12-31\nEstado: `PREREGISTRO_DESC`\n", encoding="utf-8")
    assert IP.auditar_ficha_indagacion(p) == []
    errs = IP.auditar_ficha_indagacion(p, estricto=True)
    assert len(errs) >= 4


def test_hechos_mercado_real_integro_y_brief_completo():
    errs = IP.errores_hechos()
    assert errs == [], f"hechos_mercado.json inválido: {errs}"
    spr = IP.spread_real_bps("GBPJPY", "0800_UTC")
    assert spr is not None and 0.2 < spr < 5.0
    pf = IP.presupuesto_friccion("GBPJPY", "0800_UTC", payout_binaria=0.80)
    assert pf["bruto_min_lineal_bps"] == round(3.0 * spr, 3)
    assert pf["wr_breakeven_pct"] == 55.56
    assert pf["wr_min_objetivo_pct"] == 59.56

    brief = IP.armar_brief(["eurjpy", "gbpjpy"])
    assert "GBPJPY" in brief["spreads_reales_bps"]
    assert "EURJPY" in brief["spreads_reales_bps"]
    assert len(brief["kaggle_datasets"]) >= 1
    assert len(brief["notas_datos"]) >= 1 or len(brief["pistas_listas_para_decision"]) >= 1
    md = IP.resumen_compacto_md(["gbpjpy", "s1"])
    assert "GBPJPY" in md and len(md) <= 2401


def test_registrar_mecanismo_y_nuevo_e0_en_tmp(tmp_path: Path):
    # Mini repo aislado
    cfg = tmp_path / "config"
    cfg.mkdir(parents=True)
    doc = tmp_path / "docs/research/demo"
    doc.mkdir(parents=True)
    (doc / "EXPLORACION.md").write_text("# Demo\nEstado: `EXPLORACION`\n", encoding="utf-8")
    (cfg / "necesidades.json").write_bytes((IP.ROOT / "config/necesidades.json").read_bytes())
    (cfg / "hechos_mercado.json").write_text(
        json.dumps({
            "version": "1.0",
            "reglas_compuerta": {"bruto_costo_min_lineal": 3.0, "wr_margen_pp_binarias": 4.0, "max_k_sin_e0": 12, "ops_mes_min": 4.0},
            "spreads_reales_bps": {"TESTFX": {"ventanas": {"0800_1700_UK": {"mean_bps": 1.0, "med_bps": 0.9}}, "fuente": "docs/research/demo/EXPLORACION.md"}},
            "mecanismos_fisicos": [],
            "notas_datos": [{"id": "TRAMPA_DEMO", "nota": "Usar versión s1", "fuente": "docs/research/demo/EXPLORACION.md", "tags": ["testfx"]}],
            "pistas_listas_para_decision": [],
        }),
        encoding="utf-8",
    )
    (tmp_path / "docs/research/FACTORES.jsonl").write_text("", encoding="utf-8")
    IP.registrar_mecanismo(
        {"id": "MEC_DEMO", "veredicto": "PISTA_VIVA", "resumen": "Prueba atómica", "fuente": "docs/research/demo/EXPLORACION.md", "tags": ["testfx"]},
        root=tmp_path,
    )
    # Upsert idempotente
    IP.registrar_mecanismo(
        {"id": "MEC_DEMO", "veredicto": "NO_REPETIR", "resumen": "Actualizado", "fuente": "docs/research/demo/EXPLORACION.md", "tags": ["testfx"]},
        root=tmp_path,
    )
    h = IP.cargar_hechos(root=tmp_path)
    assert len(h["mecanismos_fisicos"]) == 1 and h["mecanismos_fisicos"][0]["veredicto"] == "NO_REPETIR"

    ideas = IP.nuevo_e0(tmp_path / "docs/research/e0_nuevo", "intradia_prop", ["testfx"], simbolo="TESTFX", fecha="2027-01-01", root=tmp_path)
    txt = ideas.read_text(encoding="utf-8")
    assert "TRAMPA_DEMO" in txt and "spread real TESTFX" in txt
    assert IP.auditar_ficha_indagacion(ideas, root=tmp_path, estricto=True) == []
