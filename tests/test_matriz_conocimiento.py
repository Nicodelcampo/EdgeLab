"""La capa de precio de la matriz: que contraer sirva cuando hay algo que se repite y no invente cuando sólo hay ruido."""
from pathlib import Path

import numpy as np

from edgelab.research import matriz as MZ


def _tabla(efecto: float, semilla: int = 0) -> dict[str, np.ndarray]:
    r = np.random.default_rng(semilla); mer, hor = (x.ravel() for x in np.meshgrid(np.arange(30), np.arange(40)))
    verdad = efecto * r.normal(size=30)[mer]; n = len(mer); ruido = 0.4 / np.sqrt(500)
    a, b = verdad + r.normal(size=n) * ruido, verdad + r.normal(size=n) * ruido
    return dict(mercado=np.array([f"M{m}" for m in mer]), mecanismo=np.array(["RUPT1h"] * n), entrada=np.array([str(h) for h in hor]), salida=np.array(["16:00"] * n), stop=np.array([""] * n),
                tipo=np.array(["RUPT"] * n), n=np.full(n, 1000.0), ops_mes=np.full(n, 20.0), bruto=(a + b) / 2, desvio=np.full(n, 0.4), costo=np.full(n, 0.03), bruto_pares=a, bruto_impares=b, bruto_2021=b)


def test_con_efecto_por_mercado_contraer_gana():
    e = MZ.examen(_tabla(0.03))
    assert e["parientes"] < min(e["cero"], e["media"], e["crudo"])


def test_puro_ruido_se_contrae_casi_a_cero():
    d = _tabla(0.0); b, sd, k = MZ.estimar(d)
    assert np.abs(b).max() < np.abs(d["bruto"]).max() / 3 and k < 0.2 and (sd > 0).all()


def test_consultar_ordena_por_neto_y_cuenta_lo_mirado():
    d = _tabla(0.03); f, n = MZ.consultar(d, mercado="m3", tope=5)
    assert n == 40 and len(f) == 5 and {x["mercado"] for x in f} == {"M3"}
    assert [x["neto"] for x in f] == sorted((x["neto"] for x in f), reverse=True)


def test_la_tabla_del_repo_pasa_su_examen():
    e = MZ.examen(MZ.leer(Path(__file__).resolve().parents[1]))
    assert e["parientes"] < min(e["cero"], e["media"], e["crudo"])


def test_buscar_ideas_da_una_fila_por_idea_y_respeta_el_mercado():
    raiz = Path(__file__).resolve().parents[1]; q = MZ.buscar_ideas(raiz)
    assert len(q) == len({x["idea"] for x in q}) > 100
    f = MZ.buscar_ideas(raiz, "fin de mes", "6E")
    assert f and all("6E" in x["mercados"].split() and "fin" in x["nombre"].lower() for x in f)


def test_sugerir_pone_primero_lo_que_coincide_en_las_dos_mitades():
    q = MZ.sugerir(Path(__file__).resolve().parents[1], "orb", "NQ")
    assert q and {x["mercado"] for x in q} == {"NQ"}
    assert [x["coincide"] for x in q] == sorted((x["coincide"] for x in q), reverse=True)
