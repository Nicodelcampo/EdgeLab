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


def test_medido_no_deja_pasar_nan():
    pre = "Encaje: cuenta=swing_prop; ops_mes=6; ops_rep=200"
    assert E.verificar_medido(pre, float("nan"), 200)
    assert E.verificar_medido(pre, 6, float("inf"))


def test_archivo_desc_separa_fechas_y_capacidad(tmp_path, capsys):
    import gzip
    from edgelab.cli_workflow import main
    archivo = tmp_path / "ops.csv.gz"
    with gzip.open(archivo, "wt") as f:
        f.write("regla,sesion,salida,mercado,completo\n"
                "a,20200107,20200109,YM,False\n"
                "a,20200106,20200107,ES,True\n"
                "a,20200106,20200108,NQ,True\n"
                "b,20200106,20200108,NQ,True\n")
    r = E.proyectar_operaciones(archivo, "2020-01", "2020-03", ["regla=a"])
    assert (r["completas"], r["incompletas"], r["fechas"], r["simultaneas"]) == (2, 1, 1, 3)
    assert r["ops_mes"] == 1 and r["fechas_mes"] == .5
    args = ["encaje", "--cuenta", "swing_prop", "--ops-desc", str(archivo), "--periodo-a5", "2020-01", "2020-03"]
    assert main(args) == 2
    assert "mezclan variantes" in capsys.readouterr().out
    assert main(args + ["--filtro", "regla=a"]) == 1
    assert "Operaciones completas: 2. Fechas: 1" in capsys.readouterr().out
    assert main(args + ["--filtro", "regla=c"]) == 2


def test_archivo_desc_rechaza_solapes_huecos_y_fechas_invalidas(tmp_path):
    import pytest
    archivo = tmp_path / "ops.csv"
    for registro in ["20200106,20200107,ES,True", "20200107,20200108,es,False",
                     "20200108,20200303,NQ,True", "20200203,20200204,NQ,True",
                     "20200112,20200114,NQ,True", "20200109,20200108,ES,True",
                     "20200108,20200109,ES,?", "20200108,20200109,,1",
                     "20260108,20260109,NQ,1", "20200108,20200109,NQ"]:
        archivo.write_text("sesion,salida,mercado,completo\n20200106,20200107,ES,True\n" + registro)
        with pytest.raises(ValueError):
            E.proyectar_operaciones(archivo, "2020-01", "2020-03", [])

def test_preregistro_rep_y_holdout_baja_frecuencia_rechazados(tmp_path):
    """Regresión WMR_1600UK EOM: ningún PREREGISTRO_REP/HOLDOUT de baja frecuencia (o sin Encaje:) pasa sin excepción."""
    sin_encaje = tmp_path / "lote_wmr" / "PREREGISTRO_REP.md"
    sin_encaje.parent.mkdir(parents=True)
    sin_encaje.write_text("# Pre-registro REP\nEstado: `PREREGISTRO_REP`\n", encoding="utf-8")
    assert any("falta la línea «Encaje:" in x for x in E.errores_preregistro_archivo(sin_encaje))

    baja_frec = tmp_path / "lote_wmr" / "PREREGISTRO_HOLDOUT.md"
    baja_frec.write_text(
        "# Pre-registro HOLDOUT\nFecha: 2026-12-31\nEstado: `PREREGISTRO_HOLDOUT`\n"
        "Encaje: cuenta=intradia_prop; ops_mes=1.0; ops_rep=18; potencia_rep=0.21; bruto_sd=0.3\n",
        encoding="utf-8",
    )
    errs = E.errores_preregistro_archivo(baja_frec)
    assert any("operaciones por mes" in x for x in errs)
    assert any("no se puede confirmar" in x for x in errs)


def test_preregistro_rep_alta_frecuencia_pasa(tmp_path):
    p = tmp_path / "lote_hf" / "PREREGISTRO_REP.md"
    p.parent.mkdir(parents=True)
    p.write_text(
        "# Pre-registro REP: lote_hf\nFecha: 2026-12-31\nEstado: `PREREGISTRO_REP`\n"
        "Encaje: cuenta=intradia_prop; ops_mes=5.0; ops_rep=120; bruto_sd=0.25\n",
        encoding="utf-8",
    )
    assert E.errores_preregistro_archivo(p) == []
