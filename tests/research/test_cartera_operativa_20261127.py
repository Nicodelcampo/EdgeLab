"""Invariantes de PLAN_ESPIRAL #6 (cartera_operativa_20261127)."""
import json
from pathlib import Path

from edgelab.funnel.secuencial import EProceso

ROOT = Path(__file__).resolve().parents[2]
DIR = ROOT / "docs/research/cartera_operativa_20261127"


def test_artefactos_y_corte_sin_terminal():
    res = json.loads((DIR / "RESUMEN_SIMULACIONES.json").read_text(encoding="utf-8"))
    spec = json.loads((DIR / "ESPECIFICACION_OPERATIVA.json").read_text(encoding="utf-8"))
    assert (DIR / "cartera_operativa_20261127.png").exists()
    assert res["fecha_corte_datos"] <= "2026-09-30"
    assert spec["fecha_corte_datos"] <= "2026-09-30"
    assert spec["terminal_sellado"] is True


def test_telescopico_mtm_carril2():
    res = json.loads((DIR / "RESUMEN_SIMULACIONES.json").read_text(encoding="utf-8"))
    diag = res["carril2_diag"]
    assert diag["n_trades"] == 3740
    assert diag["err_telescopico_ops"] < 1e-6
    assert diag["err_telescopico_canonica"] < 1e-3


def test_pesos_suman_uno_y_eproceso_valido():
    spec = json.loads((DIR / "ESPECIFICACION_OPERATIVA.json").read_text(encoding="utf-8"))
    for key in ("conservadora_4F", "kelly_bayesiano_4F"):
        w = spec["cartera_maestra_recomendada"][key]
        assert abs(sum(w.values()) - 1.0) < 1e-3
        assert all(v >= 0.0 for v in w.values())

    for p in spec["protocolo_forward_eproceso"]["patas_mensuales"]:
        assert p["piso"] < p["mu0"] < p["mu_util"] < p["techo"]
        ep = EProceso(p["mu0"], p["piso"], p["techo"], "mayor")
        fu = EProceso(p["mu_util"], p["piso"], p["techo"], "menor")
        assert ep.e_valor == 1.0 and fu.e_valor == 1.0


def test_monotonia_simulaciones_por_cuenta():
    res = json.loads((DIR / "RESUMEN_SIMULACIONES.json").read_text(encoding="utf-8"))

    ftmo_200 = {r["sh_vivo"]: r for r in res["ftmo_swing_100k"]["tabla"] if r["R_base_usd"] == 200}
    assert ftmo_200[0.65]["ev_neto"] > ftmo_200[0.35]["ev_neto"]

    lucid_i8 = {r["sh_vivo"]: r for r in res["lucidflex_150k"]["filas"] if r["plan"] == "INTRA8_2m"}
    assert lucid_i8[0.80]["ev_mes_ext"] > lucid_i8[0.00]["ev_mes_ext"]

    maestra = {r["cartera"]: r for r in res["cartera_maestra"]["resultados"] if r["escenario"] == "base"}
    assert maestra["Maestra_Conservadora_4F"]["sh_esperado_vivo"] > maestra["Solo_Carril2"]["sh_esperado_vivo"]
