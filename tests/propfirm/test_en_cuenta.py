"""La cuenta prop dentro de la exploración: el motor es el auditado, los dólares son los de hoy y el filtro previo no deja pasar lo imposible."""
import importlib.util
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from edgelab import costos
from edgelab.propfirm import rotacion as RT
from edgelab.sdk import en_cuenta as Q, senales as S

ROOT = Path(__file__).resolve().parents[2]


def _mercado(n=80, sym="ES"):
    r = np.random.default_rng(1); c = 4000 + r.normal(0, 0.5, (n, S.COLUMNAS_MIN)).cumsum(1); ses = np.array([int(d.strftime("%Y%m%d")) for d in pd.bdate_range("2019-01-07", periods=n)]); f = np.zeros(n, bool)
    return S.Mercado(sym, ses, np.full(n, "DESC"), ~f, f, c, c + .25, c - .25, c, pd.DataFrame(index=ses))


def test_el_motor_es_el_de_la_auditoria():
    ruta = ROOT / "docs/research/canon_props_intradia_20261225/rotacion.py"; e = importlib.util.spec_from_file_location("rotacion_auditada", ruta); A = importlib.util.module_from_spec(e); sys.modules["rotacion_auditada"] = A; e.loader.exec_module(A)
    g = np.random.default_rng(4); p = g.normal(20, 400, 500); lo = np.minimum(p, 0) - 50; J = g.integers(0, 500, (60, 252)); P, L = np.stack([p, p]), np.stack([lo, lo])
    for plan in ("Lucid Flex 50K", "Tradeify Select Flex 50K", "Topstep Challenge 3K"):
        a, b = (X.rotar(J, P, L, np.stack([X.PLANES[plan]]), np.zeros(1, np.int64), np.ones(1), np.ones(1), 500.0, 1.0, 1, 10, 10, 0, 1e18, 0, 0., 0., 0., -1, 10, 0) for X in (A, RT)); assert np.array_equal(a, b) and a[:, 3].sum() > 60


def test_los_dolares_son_los_de_hoy():
    M = _mercado(); o = pd.DataFrame(dict(fecha=M.ses[[5, 40]], unidad=[20.0, 20.0], bruto=[1.0, 1.0])); d = Q.en_dolares(M, dict(stop_atr=0.5), o); p = M.ultimo(960)
    assert np.allclose(d.usd, 10.0 / p[[5, 40]] * p[-1] * 5) and np.allclose(d.costo_usd, costos.friccion_rt_usd("MES", "base"))          # MES: 5 USD por punto
    assert np.allclose(Q.en_dolares(M, dict(stop_atr=0.5), o.assign(disparos=2)).costo_usd, 2 * costos.friccion_rt_usd("MES", "base"))
    assert "usd" not in Q.en_dolares(M, dict(salida_dias={"tope": 5}), o)


def test_un_dia_junta_los_mercados_y_el_peor_momento_no_mejora_el_resultado():
    o = pd.DataFrame(dict(fecha=[1, 1, 2, 3], clase=["EVENTO", "EVENTO", "EVENTO", "NADA"], bruto=[1.0, -2.0, 1.0, 9.0], usd=[100.0, 50.0, 100.0, 100.0], costo_usd=[5.0, 5.0, 5.0, 5.0], mae=[0.3, 1.0, 0.0, 0.0])); d = Q.por_dia(o)
    assert d.bruto.tolist() == [0.0, 100.0] and d.costo.tolist() == [10.0, 5.0] and d.peor.tolist() == [-130.0, 0.0]


def test_juzga_igual_una_regla_mala_y_una_buena():
    f = Q._orb()[0]; g = np.random.default_rng(2); x = g.random(len(f)) < .6; k = int(x.sum()); o = lambda m: pd.DataFrame(dict(fecha=f[x], clase="EVENTO", mercado="ES", bruto=g.normal(m, 1, k), usd=200.0, costo_usd=5.0, mae=0.5))
    assert Q.juzgar(o(-0.1), .5)["veredicto"] == "NO" and Q.juzgar(o(0.0), .5)["veredicto"] == "NO" and Q.juzgar(o(0.5), .5)["veredicto"] == "SOLA" and Q.juzgar(o(0.5).head(20), .5) is None


def test_el_filtro_previo_corta_lo_imposible():
    rara, seguida = Q.exigencia(2, 300, de="rupturas"), Q.exigencia(16, 300, de="rupturas"); assert rara["sola"]["veredicto"] == "EN VANO" and rara["al_lado"]["veredicto"] == "POSIBLE" and seguida["sola"]["veredicto"] != "EN VANO" and seguida["sola"]["sharpe_desc"] < rara["sola"]["sharpe_desc"]
    assert Q.exigencia(12, 300, 60.0)["sola"]["bruto_desc"] == pytest.approx(Q.exigencia(12, 300, 5.0)["sola"]["bruto_desc"] + 55 / Q.conservacion()["otra"], abs=.3) and Q.tamano(100, 400) == 4 and Q.tamano(900, 400) == 1


def test_cada_familia_se_descuenta_por_lo_que_conservo():
    q = Q.conservacion(); assert q["calendario"] < q["caida_en_indices"] < q["otra"] < q["rupturas"] < 1 and .2 < q["otra"] < .4
    f = lambda s, **k: Q.familia(dict(senal=s, parametros=k, entrada=None)); assert f("IBS10") == "caida_en_indices" and f("SIEMPRE") == "sin_motivo" and f("COMBINADA", de=["PRE_FOMC", {"senal": "CAIDA_FUERTE"}]) == "caida_en_indices"
    assert Q.familia(dict(senal="SIEMPRE", parametros={}, entrada={"disparador": "ruptura_rango"})) == "rupturas"


def test_una_regla_sin_motivo_no_se_descuenta_como_las_que_lo_tenian():
    """El error: a cualquier combinación de precio y contexto se le suponía el 30 % que conservaron las reglas con motivo; lo medido es 5 % (factores_que_se_potencian_20261228)."""
    from edgelab.sdk import fichas as F
    q = Q.conservacion(); f = dict(id="x", senal="SIEMPRE", ventana=["09:30", "15:55"]); con = {**f, "motivo": "los fondos apalancados rebalancean al cierre"}
    assert q["sin_motivo"] <= .10 < q["otra"] and Q.familia(F.completar(f)) == "sin_motivo" and Q.familia(F.completar({**f, "motivo": "  "})) == "sin_motivo" and Q.familia(F.completar(con)) == "otra" and F.huella(f) == F.huella(con)
    assert Q.exigencia(12, 300, de="sin_motivo")["sola"]["veredicto"] == "EN VANO" and Q.exigencia(12, 300, de="otra")["sola"]["bruto_desc"] < Q.exigencia(12, 300, de="sin_motivo")["sola"]["bruto_desc"] / 4


def test_lo_que_queda_rechaza_el_cero_que_queria_decir_sin_descuento():
    """El error (2026-12-29): `queda=0` quitó toda la ventaja y la cuenta «perdía» 88 de cada 100 veces; con 1 pierde 14."""
    from edgelab.sdk import en_cuenta
    assert en_cuenta.lo_que_queda(1) == 1.0 and en_cuenta.lo_que_queda(.3) == .3
    for malo in (0, -.2, 1.5, float("nan")):
        with pytest.raises(ValueError): en_cuenta.lo_que_queda(malo)


def test_exige_no_supone_el_dia_entero(capsys):
    """2026-12-29: sin --ventana se suponía 09:30-15:55 y dio POSIBLE a dos reglas de una hora en petróleo y oro que con su ventana eran EN VANO."""
    from edgelab import cli_piezas as P
    assert P._exige(8, ["CL"], None, None, "otra") == 2 and "ventana" in capsys.readouterr().out


def test_una_ventana_corta_pide_mas_punteria_que_una_larga(monkeypatch):
    M = _mercado(400, "CL"); monkeypatch.setattr(S, "cargar_con_pasado", lambda s, b: M); m = Q.movimientos("CL", ["09:32-15:55", "13:32-14:28"])
    (largo, c), (corto, _) = m["09:32-15:55"], m["13:32-14:28"]; assert corto < largo and m["13:32-14:28"] == Q.movimiento("CL", "13:32-14:28")
    a, b = (Q.exigencia(8, s, c, "otra", ("al_lado",)) for s in (60.0, 250.0)); assert "sola" not in a and a["al_lado"]["bruto_desc"] / 60 > b["al_lado"]["bruto_desc"] / 250
    assert a["al_lado"] == Q.exigencia(8, 60.0, c)["al_lado"]
    with pytest.raises(ValueError): Q.movimientos("CL", ["15:55-09:32"])


def test_movimiento_carga_cada_mercado_una_vez(monkeypatch):
    """Una tanda pregunta varias ventanas del mismo mercado: se carga una vez, y otro lector no recibe lo guardado."""
    M, veces = _mercado(400, "CL"), []; lee = lambda s, b: (veces.append(s), M)[1]; monkeypatch.setattr(S, "cargar_con_pasado", lee)
    a = [Q.movimiento("CL", v) for v in ("09:32-15:55", "13:32-14:28", "09:32-15:55")]; assert veces == ["CL"] and a[0] == a[2] == Q.movimientos("CL", ["09:32-15:55"])["09:32-15:55"]
    monkeypatch.setattr(S, "cargar_con_pasado", lambda s, b: lee(s, b)); Q.movimiento("CL", "09:32-15:55"); assert len(veces) == 3
