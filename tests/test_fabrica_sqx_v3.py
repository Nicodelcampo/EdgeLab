"""ADENDA_V3 de la fábrica SQX: viabilidad (V1 frecuencia, V2 movimiento/fricción), diversificación (V3), placebo (V4) y anulación de `rep`."""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]


def _mod():
    spec = importlib.util.spec_from_file_location("fabrica_sqx", ROOT / "tools" / "fabrica_sqx.py")
    m = importlib.util.module_from_spec(spec); sys.modules["fabrica_sqx"] = m; spec.loader.exec_module(m)
    return m


F = _mod()


def _ops(nombre, dias, bruto, fric=1.0, familia="X01", inst="NQ", arq="NOCHE", nulo=False, semilla=0):
    dias = pd.DatetimeIndex(dias)
    return pd.DataFrame(dict(estrategia=nombre, nulo=nulo, semilla=semilla, familia=familia, instrumento=inst, arquetipo=arq, estado="nueva",
                             salida=dias, dia=dias, bruto=bruto, neto=np.asarray(bruto, float) - fric,
                             bloque=[F.a5_bloque(int(d.strftime("%Y%m%d"))) for d in dias]))


def test_v1_frecuencia_y_v2_movimiento_friccion():
    todos = pd.bdate_range("2012-02-01", "2026-09-29")
    rng = np.random.default_rng(0)
    frecuente = _ops("A", todos[::5], rng.normal(0, 10, len(todos[::5])))           # ~1 por semana: alcanza en REP y HOLDOUT
    rara = _ops("B", todos[::120], rng.normal(0, 10, len(todos[::120])))             # ~2 por año: no alcanza
    chica = _ops("C", todos[::5], rng.normal(0, 1, len(todos[::5])), fric=1.0)      # |bruto| ≈ 0,8 × fricción
    v = F.viabilidad(pd.concat([frecuente, rara, chica]))
    assert v.loc["A", "viable"]
    assert not v.loc["B", "V1_frecuencia"] and v.loc["B", "ops_rep_esp"] < 30
    assert v.loc["C", "V1_frecuencia"] and not v.loc["C", "V2_mov_friccion"]


def test_v1_cuenta_desde_que_hay_datos():
    dias = pd.bdate_range("2019-03-20", "2026-09-29")[::3]
    v = F.viabilidad(_ops("R", dias, np.full(len(dias), 5.0)))
    # tasa ≈ 1/3 de los días desde 2019: las esperadas de REP salen de los días REP desde 2019, no desde 2012
    assert v.loc["R", "ops_rep_esp"] == pytest.approx(len(F.sesiones("REP", "2019-03-20")) * v.loc["R", "ops_desc"] /
                                                      len(F.sesiones("DESC", "2019-03-20")), abs=0.1)


def test_v3_salta_la_correlacionada_y_potencia_es_compuerta(monkeypatch):
    monkeypatch.setattr(F, "potencia_lectura", lambda c: dict(potencia=0.1, n_dias=1609, alfa=0.01))
    todos = pd.bdate_range("2012-02-01", "2026-09-29"); rng = np.random.default_rng(1)
    base = rng.normal(1, 10, len(todos))
    a = _ops("A", todos, base + 5, familia="X01", inst="NQ")
    b = _ops("B", todos, base + 5 + rng.normal(0, 1, len(todos)), familia="X02", inst="ES")     # gemela de A
    c = _ops("C", todos, rng.normal(1, 10, len(todos)) + 5, familia="X03", inst="YM")            # independiente
    o = pd.concat([a, b, c]); v = F.viabilidad(o)
    r = F.elegir_v3(o, v)
    assert ("A" in r["seleccion"]) != ("B" in r["seleccion"])        # nunca las dos gemelas
    assert "C" in r["seleccion"]
    assert any("correlación" in m for m in r["saltadas"].values())
    assert r["estado"] == "SIN_POTENCIA_PREVIA"                        # sin potencia no se lee


def test_placebo_con_pocas_semillas_bloquea(monkeypatch):
    monkeypatch.setattr(F, "potencia_lectura", lambda c: dict(potencia=0.9))
    todos = pd.bdate_range("2012-02-01", "2026-09-29"); rng = np.random.default_rng(2)
    nulos = pd.concat([_ops(f"N{s}", todos[::2], rng.normal(0, 10, len(todos[::2])) + 5, nulo=True, semilla=s) for s in (1, 2, 3)])
    r = F.compuerta_placebo(nulos, None, t_real=2.0)
    assert r["estado"] == "PLACEBO_INCOMPLETO" and r["semillas"] == 3


def test_rep_anulado():
    import subprocess
    out = subprocess.run([sys.executable, str(ROOT / "tools" / "fabrica_sqx.py"), "rep"], capture_output=True, text=True, cwd=ROOT)
    assert out.returncode != 0 and "ADENDA_V3" in (out.stderr + out.stdout)


def test_usdjpy_6j_friccion_en_jpy():
    """6J está en USD/JPY; en datos USDJPY (~120 JPY/USD), la fricción en puntos JPY debe ser ~fr_usd * p_abre * p_cierra (~0.025 JPY)."""
    pa = pd.Series([115.0, 120.0, 125.0])
    pc = pd.Series([115.2, 119.8, 125.1])
    fr = F._friccion_en_unidades_serie("6J", 1.91e-6, pa, pc)
    assert np.all((fr > 0.020) & (fr < 0.035)), f"Fricción USDJPY errónea: {fr}"

    # ES no es recíproco: mantiene la fricción directa en puntos ES
    fr_es = F._friccion_en_unidades_serie("ES", 0.90, pd.Series([4500.0, 4510.0]), pd.Series([4505.0, 4508.0]))
    assert np.allclose(fr_es, 0.90)


def test_viabilidad_expone_edge_requerido_y_v2_honesta():
    todos = pd.bdate_range("2012-02-01", "2026-09-29")
    rng = np.random.default_rng(7)
    buena = _ops("BUENA", todos[::5], rng.normal(0, 30, len(todos[::5])), fric=1.0)     # ~24 |mov|, edge_req ~ 0.04 <= 0.07
    cara = _ops("CARA", todos[::5], rng.normal(0, 5, len(todos[::5])), fric=1.0)        # ~4 |mov|, pasa V2=3x pero falla V2_honesta <= 0.07
    v = F.viabilidad(pd.concat([buena, cara]))
    assert "edge_requerido" in v.columns and "V2_honesta" in v.columns
    assert v.loc["BUENA", "V2_honesta"] and v.loc["BUENA", "edge_requerido"] <= 0.07
    assert v.loc["CARA", "V2_mov_friccion"] and not v.loc["CARA", "V2_honesta"]


def test_meseta_separa_familias_por_sentido_monodireccional(monkeypatch):
    monkeypatch.setattr(F, "potencia_lectura", lambda c: dict(potencia=0.1, n_dias=1609, alfa=0.01))
    todos = pd.bdate_range("2012-02-01", "2026-09-29")
    rng = np.random.default_rng(11)
    c1 = _ops("F19__NQ__k1.5_sentidocont", todos[::3], rng.normal(-3.0, 1.0, len(todos[::3])), fric=0.5, familia="F19", inst="NQ", arq="REVERSION")
    c2 = _ops("F19__NQ__k2.0_sentidocont", todos[::3], rng.normal(-2.5, 1.0, len(todos[::3])), fric=0.5, familia="F19", inst="NQ", arq="REVERSION")
    r1 = _ops("F19__NQ__k1.5_sentidorev", todos[::3], rng.normal(4.0, 1.0, len(todos[::3])), fric=0.5, familia="F19", inst="NQ", arq="REVERSION")
    r2 = _ops("F19__NQ__k2.0_sentidorev", todos[::3], rng.normal(3.0, 1.0, len(todos[::3])), fric=0.5, familia="F19", inst="NQ", arq="REVERSION")
    o = pd.concat([c1, c2, r1, r2])
    v = F.viabilidad(o)
    r = F.elegir_v3(o, v)
    assert r["meseta"]["F19_rev|NQ"]["meseta"] is True
    assert r["meseta"]["F19_cont|NQ"]["meseta"] is False
    assert any("sentidorev" in e for e in r["seleccion"])


def test_elegir_v3_filtra_t_minimo_y_no_diluye(monkeypatch):
    monkeypatch.setattr(F, "potencia_lectura", lambda c: dict(potencia=0.1, n_dias=1609, alfa=0.01))
    monkeypatch.setattr(F, "K", 2)
    todos = pd.bdate_range("2012-02-01", "2026-09-29")
    rng = np.random.default_rng(22)
    f1 = _ops("S1", todos, rng.normal(5.0, 4.0, len(todos)), fric=0.5, familia="A1", inst="NQ", arq="ARQ1")
    f2 = _ops("S2", todos, rng.normal(4.0, 4.0, len(todos)), fric=0.5, familia="A2", inst="ES", arq="ARQ2")
    # S3 pasa t >= 0.5 pero es mucho más débil y al agregarla después de K=2 baja el t de la canasta
    s3_ruido = rng.normal(0.0, 50.0, len(todos))
    s3_ruido = s3_ruido - s3_ruido.mean() + 3.0
    f3 = _ops("S3", todos, s3_ruido, fric=0.5, familia="A3", inst="YM", arq="ARQ3")
    # S4 queda por debajo de T_MIN_INDIVIDUAL (0 < t < 0.5) en DESC
    desc_mask = np.array([F.a5_bloque(int(d.strftime("%Y%m%d"))) == "DESC" for d in todos])
    s4_ruido = rng.normal(0.0, 100.0, len(todos))
    s4_ruido = s4_ruido - s4_ruido[desc_mask].mean() + 1.2
    f4 = _ops("S4", todos, s4_ruido, fric=0.5, familia="A4", inst="RTY", arq="ARQ4")
    o = pd.concat([f1, f2, f3, f4])
    v = F.viabilidad(o)
    r = F.elegir_v3(o, v)
    assert r["seleccion"] == ["S1", "S2"]
    assert "S4" in r["saltadas"] and r["saltadas"]["S4"].startswith("t<")
    assert "S3" in r["saltadas"] and "diluye" in r["saltadas"]["S3"]
