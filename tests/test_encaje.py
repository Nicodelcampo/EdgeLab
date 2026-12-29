"""Encaje con las necesidades de Nico (config/necesidades.json): ideas que no sirven a sus cuentas no llegan a gastar pruebas."""
from edgelab.research import encaje as E


def test_post_fomc_no_encaja_y_deriva_europea_si():
    assert E.evaluar("swing_prop", 1.5, 35, 0.25)["veredicto"] == "NO_ENCAJA"
    r = E.evaluar("intradia_prop", 22, 869, bruto_sd=0.36)
    assert r["veredicto"] == "ENCAJA" and r["linea"].startswith("Encaje: cuenta=intradia_prop")


def test_intradia_exige_movimiento_y_cuenta_conocida():
    assert any("movimiento" in m for m in E.evaluar("intradia_prop", 20, 500)["motivos"])
    assert any("desconocida" in m for m in E.evaluar("apex", 20, 500, bruto_sd=0.2)["motivos"])
    assert any("desvíos" in m for m in E.evaluar("intradia_prop", 20, 500, bruto_sd=0.9)["motivos"])


def test_potencia_reemplaza_ops_rep():
    assert E.evaluar("swing_prop", 6, 40, 0.7)["veredicto"] == "ENCAJA"


def test_preregistro_desde_vigencia():
    viejo = "Fecha: 2026-12-17\n"
    assert E.errores_preregistro(viejo) == []
    nuevo = "Fecha: 2026-12-18\n"
    assert any("falta la línea «Encaje:" in x for x in E.errores_preregistro(nuevo))
    malo = nuevo + "Encaje: cuenta=swing_prop; ops_mes=1.5; ops_rep=35\n"
    assert any("no encaja" in x for x in E.errores_preregistro(malo))
    bueno = nuevo + "Encaje: cuenta=intradia_prop; ops_mes=22; ops_rep=869; bruto_sd=0.36\n"
    assert E.errores_preregistro(bueno) == []


def test_lo_medido_manda_sobre_lo_declarado():
    pre = "Fecha: 2026-12-18\nEncaje: cuenta=swing_prop; ops_mes=6; ops_rep=200\n"
    assert any("operaciones/mes" in x for x in E.verificar_medido(pre, 1.2, 40))
    assert E.verificar_medido(pre, 6.0, 300) == []
    assert E.verificar_medido("Fecha: 2026-12-10\n", 1.0, 5) == []                # pre-registro viejo, sin «Encaje:»


def test_excepcion_de_frecuencia_vale_solo_para_la_campana_autorizada():
    cuerpo = "\nFecha: 2026-12-26\nEncaje: cuenta=intradia_prop; ops_mes=1.6; ops_rep=67; potencia_rep={}; bruto_sd=0.2\n"
    si, otra = "# Pre-registro: yen_pago_rep_20261226 (`X`)", "# Pre-registro: yen_pago_holdout_20261226 (`X`)"
    assert E.errores_preregistro(si + cuerpo.format(0.87)) == [] and E.verificar_medido(si + cuerpo.format(0.87), 1.6, 67) == []
    assert any("operaciones por mes" in x for x in E.errores_preregistro(otra + cuerpo.format(0.87))) and E.verificar_medido(otra + cuerpo.format(0.87), 1.6, 67)
    assert any("potencia" in x for x in E.errores_preregistro(si + cuerpo.format(0.3)))      # los otros mínimos siguen


def test_conteo_a5_incluye_meses_sin_senal():
    import pytest
    r = E.proyectar_a5(187, "2020-01", "2026-09")
    assert r["meses_desc"] == 46 and r["meses_rep"] == 14
    assert r["ops_mes"] == 187/46 and r["ops_rep"] == 187*14/46
    assert E.evaluar("intradia_prop", r["ops_mes"], r["ops_rep"], bruto_sd=.2)["veredicto"] == "NO_ENCAJA"
    for args in [(-1, "2020-01", "2020-12"), (3, "2020-13", "2021-03"),
                 (3, "2020-02", "2020-01"), (2, "2020-01", "2026-10")]:
        with pytest.raises(ValueError):
            E.proyectar_a5(*args)


def test_encaje_descarta_numeros_invalidos():
    for valor in (float("nan"), float("inf"), -1):
        assert E.evaluar("intradia_prop", valor, 200, bruto_sd=.2)["veredicto"] == "NO_ENCAJA"
        assert E.evaluar("intradia_prop", 6, 200, bruto_sd=valor)["veredicto"] == "NO_ENCAJA"
    assert E.evaluar("swing_prop", 6, 20, 1.1)["veredicto"] == "NO_ENCAJA"


def test_cli_conteo_proyecta_sin_leer_precios(capsys):
    from edgelab.cli_workflow import main
    args = ["encaje", "--cuenta", "intradia_prop", "--bruto-sd", "0.2",
            "--periodo-a5", "2020-01", "2026-09", "--conteo-desc"]
    assert main(args + ["187"]) == 1
    assert "46 meses DESC, 14 meses REP" in capsys.readouterr().out
    assert main(args + ["394"]) == 0
    assert main(args + ["394", "--ops-rep", "500"]) == 2
