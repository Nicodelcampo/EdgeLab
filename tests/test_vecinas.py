import numpy as np
import pandas as pd
import pytest

from edgelab.sdk import vecinas as V

DIAS = np.array([a * 10000 + m * 100 + d for a in range(2018, 2025) for m in range(1, 13) for d in range(1, 11)])


def _familia(az, media, ruido=.2, k=9): return pd.DataFrame(media + az.normal(0, 1, (len(DIAS), 1)) + ruido * az.normal(0, 1, (len(DIAS), k)), DIAS)


def test_que_ganen_todas_las_vecinas_es_facil_por_azar_si_se_parecen():
    """El oro de las 03:01: nueve de nueve a favor y afuera, cero."""
    r = V.juzgar(_familia(np.random.default_rng(1), 0.), np.random.default_rng(2)); assert r["pruebas_distintas"] < 1.3 and r["azar_todas_ganan"] > .25
    s = V.juzgar(pd.DataFrame(np.random.default_rng(3).normal(0, 1, (len(DIAS), 9)), DIAS), np.random.default_rng(2)); assert s["pruebas_distintas"] > 7 and s["azar_todas_ganan"] < .03


def test_no_inventa_y_ve_una_ventaja():
    p = [V.juzgar(_familia(np.random.default_rng(s), 0.), np.random.default_rng(9), 400)["p_familia"] for s in range(60)]; assert np.mean(np.array(p) <= .05) < .15
    assert V.juzgar(_familia(np.random.default_rng(4), .15), np.random.default_rng(9))["p_familia"] < .02


def test_pocos_dias_no_se_juzga():
    with pytest.raises(ValueError, match="20 días"): V.juzgar(_familia(np.random.default_rng(1), 0.).iloc[:10], np.random.default_rng(2))


def test_armar_nunca_adelanta_la_entrada_y_cambia_de_a_una_cosa():
    f = dict(senal="DEVUELVE", mercados=["NQ"], ventana=["09:31", "15:55"], stop_atr=.5); A = V.armar(f); assert next(iter(A)) == "la regla" and len(A) > 8
    for n, x in A.items(): assert x["ventana"][0] >= "09:31" and x["ventana"][1] <= "15:55" and sum(x.get(k) != f.get(k) for k in ("ventana", "stop_atr", "parametros")) == (n != "la regla")


def test_con_disparador_no_corre_la_entrada_ni_cambia_el_rango():
    """El rango de una ruptura se cuenta desde la entrada: correrla dejaba el rango vacío y cortaba la corrida."""
    A = V.armar(dict(senal="CONTEXTO_RUPTURA", mercados=["NQ"], ventana=["09:30", "15:55"], unidad="sesion20", stop_atr=.15, entrada=dict(disparador="ruptura_rango", disparos=2, parametros=dict(rangos=15, vela=15, salida_vwap=2, antes=30))))
    assert len(A) > 5 and all(x["ventana"][0] == "09:30" and x["entrada"]["parametros"]["rangos"] == 15 for x in A.values())


def test_el_comando_avisa_si_no_existe(capsys):
    from edgelab import cli_piezas as C
    assert C._vecinas("NO_EXISTE", None) == 1 and "ORB_NQ" in capsys.readouterr().out
