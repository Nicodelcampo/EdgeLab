"""Enmienda MDE-A1 (2026-12-12): potencia antes de la confirmación, MDE publicado sin veto."""
import json

import numpy as np
import pandas as pd
import pytest

from edgelab.research import analizar_tabla as AT
from edgelab.research import plantilla_tabla as P


def test_potencia_replica_mitad_del_efecto_y_minimo_util():
    a = AT.potencia_replica(0.40, 1.0, 400, k=1)
    assert a["efecto_supuesto"] == pytest.approx(0.20) and a["alfa"] == pytest.approx(0.10)
    b = AT.potencia_replica(0.05, 1.0, 400, k=1)                        # un efecto chico no baja el supuesto de UTIL_R
    assert b["efecto_supuesto"] == pytest.approx(AT.UTIL_R)
    assert AT.potencia_replica(0.25, 1.0, 600, k=3)["plan"] == "CONFIRMABLE"
    assert AT.potencia_replica(0.25, 1.0, 100, k=3)["plan"] == "SOLO_VALOR_ESPERADO"
    assert AT.potencia_replica(0.25, 1.0, 600, k=10)["alfa"] < AT.potencia_replica(0.25, 1.0, 600, k=1)["alfa"]


class _Reg:
    def ensure(self, *a): return True


def test_congelar_clasifica_sin_frenar_y_marca_lo_no_declarado(tmp_path):
    base = dict(defn="def_m3", ejec="M_sl0.5_tp1.0_N", filtro="todos")
    d = AT.congelar(P, [dict(base, efecto_desarrollo=0.2, sd_op=1.0, ops_confirmacion=50)], "PLANTILLA", tmp_path / "d", [], _Reg())
    hd = json.loads(d.read_text())["hipotesis"][0]                    # sin potencia no se descarta: se clasifica
    assert hd["plan_replica"] == "SOLO_VALOR_ESPERADO" and hd["potencia_replica"]["potencia"] < AT.POTENCIA_MIN
    p = AT.congelar(P, [dict(base, efecto_desarrollo=0.2, sd_op=1.0, ops_confirmacion=2000)], "PLANTILLA", tmp_path, [], _Reg())
    h = json.loads(p.read_text())["hipotesis"][0]
    assert h["plan_replica"] == "CONFIRMABLE" and h["potencia_replica"]["potencia"] >= AT.POTENCIA_MIN
    q = AT.congelar(P, [base], "PLANTILLA", tmp_path / "b", [], _Reg())
    assert json.loads(q.read_text())["hipotesis"][0]["plan_replica"] == "SIN_DECLARAR"


def test_campanas_congeladas_antes_se_leen_con_su_regla():
    assert AT.regla_de({"ts": "2026-12-11T23:59:59Z"}) == "cadena_2026"
    assert AT.regla_de({"ts": "2026-12-12T00:00:00Z"}) == "MDE-A1"
    with pytest.raises(ValueError):
        AT.confirmar(P, pd.DataFrame(), "x.json", regla="otra")
