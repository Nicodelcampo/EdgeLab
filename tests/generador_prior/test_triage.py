"""Triage barato de ideas (docs/research/triage_ideas_20261212): señales, puntaje, bandas y correcciones. Sin desenlaces."""
import json
import sys
from pathlib import Path

import numpy as np
import pytest

from edgelab.generador_prior import triage as T

REPO = Path(__file__).resolve().parents[2]


def test_senales_economica_y_regla():
    r = T.rasgos("prima de carry por cargar el riesgo de liquidez en una canasta de 8 futuros")
    assert r["mecanismo"] or r["prima"]
    assert r["prima"] == 1 and r["amplitud"] == 1
    q = T.rasgos("ORB de 15 min en NQ con filtro de régimen, la mejor celda de una grilla de variantes")
    assert q["intradia"] == 1 and q["condicional"] == 1 and q["busqueda"] == 1
    assert T.puntaje(r) > T.puntaje(q)


def test_puntaje_suma_con_signos_y_bandas():
    r = {k: 0 for k in T.SIGNOS}
    assert T.puntaje(r) == 0 and T.banda(0) == "medio"
    r.update(regla=1, busqueda=1)
    assert T.puntaje(r) == -2 and T.banda(-2) == "bajo"
    assert T.banda(1) == "alto" and T.banda(-1) == "medio"
    assert set(T.SIGNOS.values()) == {1, -1}


def test_amplitud_por_instrumentos():
    assert T.rasgos("ES NQ GC juntos")["amplitud"] == 1
    assert T.rasgos("ES solo")["amplitud"] == 0


def test_antecedente_solo_rotulados():
    ant = [("reversión de extremos en metales tras gap", "NO_REPETIR"), ("otra cosa distinta", "PISTA_VIVA")]
    a, parecida, sim = T.antecedente("reversión de extremos en metales tras gap grande", ant)
    assert a == -1 and parecida.startswith("reversión") and sim >= T.UMBRAL_ANTECEDENTE
    assert T.antecedente("algo sin relación alguna", ant)[0] == 0
    assert T.antecedente("cualquier cosa", [])[0] == 0
    assert T.rasgos("x", -1)["antecedente_neg"] == 1 and T.rasgos("x", 1)["antecedente_pos"] == 1


def test_efecto_esperado_achica():
    assert T.efecto_esperado(0.10, True) == pytest.approx(0.042)
    assert T.efecto_esperado(0.10, False) == pytest.approx(0.074)


def test_potencia_analitica():
    assert T.potencia_analitica(1, 0.1) == 0.0
    # n = ((z_.95 + z_.8)/d)^2 da potencia 0,8
    n = ((1.6449 + 0.8416) / 0.1) ** 2
    assert T.potencia_analitica(n, 0.1) == pytest.approx(0.8, abs=0.002)
    assert T.potencia_analitica(100, 0.0) == pytest.approx(0.05, abs=0.001)


def test_cargar_calibracion(tmp_path):
    assert T.cargar_calibracion(tmp_path / "no.json") is None
    p = tmp_path / "c.json"
    p.write_text(json.dumps(dict(fuente="x", vinculante=False, tasas_banda=dict(bajo=[2, 30], medio=[10, 40], alto=[8, 15]))))
    c = T.cargar_calibracion(p)
    assert c.tasas["bajo"] == (2, 30) and c.vinculante is False


def test_triage_ideas_sin_leer_campos_con_resultados(tmp_path):
    sys.path.insert(0, str(REPO / "tools"))
    import triage_ideas as TI
    filas = [dict(id="A", estado="NO_REPETIR", factor="regla de cruce de medias en ES", efecto="t=-3 refutada", donde="x"),
             dict(id="B", estado="EN_SEGUIMIENTO", factor="prima de roll en canasta de futuros", efecto="sin efecto", donde="y"),
             dict(id="C", estado="PISTA_VIVA", factor="regla de cruce de medias en NQ", efecto="", donde="")]
    f = tmp_path / "F.jsonl"; f.write_text("\n".join(json.dumps(x) for x in filas))
    F = TI.filas_con_rasgos(f)
    assert [x["id"] for x in F] == ["A", "B", "C"]
    assert F[0]["sim_antecedente"] == 0.0                  # la primera no tiene anteriores
    assert F[2]["rasgos"]["antecedente_neg"] == 1          # C se parece a A, anterior y NO_REPETIR
    # cambiar `efecto` no cambia nada (sólo se lee `factor`)
    filas[0]["efecto"] = "t=+9 confirmada"; f.write_text("\n".join(json.dumps(x) for x in filas))
    assert [x["puntaje"] for x in TI.filas_con_rasgos(f)] == [x["puntaje"] for x in F]


def test_auc_mann_whitney():
    sys.path.insert(0, str(REPO / "tools"))
    import triage_ideas as TI
    assert TI.auc([1, 2, 3, 4], [0, 0, 1, 1]) == 1.0
    assert TI.auc([1, 1, 1, 1], [0, 1, 0, 1]) == 0.5
    assert np.isnan(TI.auc([1, 2], [1, 1]))


def test_potencia_previa_celda_mde():
    pytest.importorskip("edgelab.discovery.banco_plantado")
    sys.path.insert(0, str(REPO / "tools"))
    import pandas as pd
    import triage_banco as TB

    class P:  # panel mínimo: 1 celda, 200 eventos en 100 días, sd 1
        celdas = pd.DataFrame(dict(j=[0], n=[200], fric_r=[0.01]))
        A = [np.arange(200)]
        r = np.ones((200, 1))
        dia_ev = np.repeat(np.arange(100), 2)
    rep = np.zeros(100, bool); rep[:40] = True
    a = TB.potencia_previa_celda(P, 0, 0.25, rep, 50, "cadena_tablas")
    assert a["n_rep"] == 80 and a["n_desc"] == 120 and a["ses_rep"] == 40
    assert a["mde80"] > 0.1 and a["pred"] == 0.0                     # la puerta MDE la rechaza
    b = TB.potencia_previa_celda(P, 0, 0.25, rep, 50, "cadena_tablas_sin_mde")
    assert b["pred"] > 0 and b["pred"] == pytest.approx(b["p_sel"] * b["p_conf"])


def test_potencia_previa_dos_etapas():
    # hipótesis declarada sin exploración: sólo la confirmación cuenta
    a = T.potencia_previa(0, 900, 0.10, 1.0, 1, mde_max=0.1)
    assert a["p_sel"] == 1.0 and a["puerta"] and a["potencia"] == pytest.approx(a["p_conf"])
    assert a["potencia"] == pytest.approx(T.potencia_analitica(900, 0.10, 1.0, alfa=0.10), abs=1e-9)
    # puerta MDE: 200 operaciones en REP con sd 1 → MDE80 0,18 > 0,1
    b = T.potencia_previa(800, 200, 0.25, 1.0, 50)
    assert not b["puerta"] and b["potencia"] == 0.0
    assert T.potencia_previa(800, 200, 0.25, 1.0, 50, mde_max=None)["potencia"] > 0
    # más celdas compitiendo → menos potencia de selección
    assert T.potencia_previa(800, 900, 0.1, 1.0, 500)["p_sel"] < T.potencia_previa(800, 900, 0.1, 1.0, 20)["p_sel"]


def test_presupuesto_potencia_lapiz_y_bruto():
    from edgelab.generador_prior import presupuesto as PZ
    b, k = PZ.potencia_lapiz(0, 900, 0.10, 1.0, 1, publicado=True)
    assert k["efecto_usado"] == pytest.approx(0.042) and b < 0.5
    b2, _ = PZ.potencia_lapiz(0, 900, 0.10, 1.0, 1, publicado=None)
    assert b2 > b
    assert PZ.bruto_esperado(0.10, True) == pytest.approx(0.042)
