"""Juez de familias: distingue una copia, una apuesta nueva y una que no paga; ningún mes fuera de DESC entra."""
import numpy as np
import pandas as pd
import pytest

from edgelab import holdout
from edgelab.sdk import aporte as A

MESES = A.meses_desc(200701, 202512)


def _ops(x, costo=.02, variantes=4):
    """Una operación por mes y variante, todas con el mismo resultado."""
    return pd.concat([pd.DataFrame(dict(fecha=[m * 100 + 10 for m in MESES], variante=f"v{i}", bruto=x, costo=costo)) for i in range(variantes)])


def _hay(rng): return pd.DataFrame({k: rng.normal(.3, 1, len(MESES)) for k in ("a", "b", "c")}, index=MESES)


def test_copia_apuesta_nueva_y_la_que_no_paga():
    rng = np.random.default_rng(5); H = _hay(rng); copia = A.juzgar(_ops(H.a.to_numpy()), H); nueva = A.juzgar(_ops(rng.normal(.6, 1, len(MESES))), H); mala = A.juzgar(_ops(rng.normal(0, 1, len(MESES)) - .1), H)
    assert copia["veredicto"] == "MÁS DE LO MISMO" and copia["mas_cerca"] == "a" and copia["parecido"]["a"] > .99
    assert nueva["veredicto"] == "SUMA" and nueva["apuestas_despues"] > nueva["apuestas_antes"] and copia["apuestas_despues"] < nueva["apuestas_despues"]
    assert mala["veredicto"] == "NO PAGA"


def test_no_alcanza_con_una_variante_buena_ni_con_la_mitad_de_los_anios():
    rng = np.random.default_rng(6); H = _hay(rng); x = rng.normal(.6, 1, len(MESES)); a = np.array(MESES) // 100
    m = pd.concat([_ops(x, variantes=1), _ops(x * .2 - .2, variantes=3).assign(variante=lambda d: "malas_" + d.variante)]); assert A.juzgar(m, H)["veredicto"] == "NO PAGA"
    assert A.juzgar(_ops(np.where(a % 2 == 0, 1.5, -.3) + rng.normal(0, .3, len(a))), H)["veredicto"] == "NO AGUANTA"


def test_moverse_al_reves_no_es_mas_de_lo_mismo():
    rng = np.random.default_rng(8); H = _hay(rng); r = A.juzgar(_ops(1.2 - .5 * H.a.to_numpy() + rng.normal(0, .5, len(MESES))), H); assert r["parecido"]["a"] < -.3 and r["veredicto"] == "SUMA"


def test_solo_meses_desc_y_familias_sin_repetir(tmp_path):
    assert MESES and all(holdout.a5_meses(m // 100)[m % 100] == "DESC" for m in MESES)
    p = tmp_path / "f.json"; p.write_text('{"familias": {"x": {"razon": "", "estrategias": ["A"]}, "y": {"razon": "", "estrategias": ["A"]}}}')
    with pytest.raises(ValueError, match="dos familias"): A.familias(p)
    from edgelab.sdk import estrategias as E
    assert {i for f in A.familias().values() for i in f["estrategias"]} <= set(E.catalogo())


def test_apuestas_equivalentes():
    rng = np.random.default_rng(7); z = rng.normal(size=400); assert A.apuestas(pd.DataFrame({i: z for i in "abc"})) == pytest.approx(1)
    assert 2.5 < A.apuestas(pd.DataFrame(rng.normal(size=(400, 3)))) <= 3


def test_suma_a_canasta_no_confunde_una_buena_con_la_bolsa_ni_con_lo_que_ya_hay():
    rng = np.random.default_rng(8); m = pd.period_range("2008-01", periods=180, freq="M"); F = pd.DataFrame(rng.normal(.2, 1, (180, 5)), m, list("abcde")); bolsa = pd.Series(rng.normal(.4, 4, 180), m)
    buena = A.suma_a_canasta(F, pd.Series(rng.normal(.4, 1, 180), m), bolsa, .01); repetida = A.suma_a_canasta(F, F.mean(axis=1) + rng.normal(0, .05, 180), bolsa, .01); disfrazada = A.suma_a_canasta(F, bolsa * .5 + rng.normal(0, .1, 180), bolsa, .01)
    assert buena["veredicto"] == "PASA" and buena["canasta_despues"] > buena["canasta_antes"]
    assert repetida["veredicto"] == "NO SUMA" and repetida["corr_canasta"] > .95 and disfrazada["veredicto"] == "NO SUMA" and disfrazada["corr_bolsa"] > .95
    assert A.suma_a_canasta(F, pd.Series(rng.normal(.4, 1, 180), m), bolsa, .5)["veredicto"] != "PASA"          # su control la iguala
    assert abs(A.suma_a_canasta(F, F.a * 100, bolsa, .01)["t"] - A.suma_a_canasta(F, F.a, bolsa, .01)["t"]) < .01     # el tamaño no cambia el juicio
