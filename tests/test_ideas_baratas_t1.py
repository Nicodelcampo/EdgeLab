"""Tanda T1 de ideas baratas (2026-12-12): la definición congelada y sus cuentas no cambian sin nuevo pre-registro."""
from edgelab.generador_prior import ideas_baratas_t1 as T


def test_conteos_congelados():
    I = T.evaluar()
    assert len(I) == 77
    assert len({i.id for i in I}) == 77
    el = [i for i in I if i.calc["decision"] != "COSTO_ALTO"]
    assert len(el) == 40


def test_ninguna_confirmable_y_desc_mirado_solo_rep():
    for i in T.evaluar():
        assert not i.calc["confirmable"]
        if i.desc_ya_mirado:
            assert i.calc["n_desc"] == 0


def test_tanda_2_congelada():
    from edgelab.generador_prior import ideas_baratas_t2 as T2
    I = T2.evaluar()
    assert len(I) == 145 and len({i.id for i in I}) == 145
    assert sum(i.calc["decision"] != "COSTO_ALTO" for i in I) == 72
    assert not any(i.mercado in T2.INDICES and ("GAP" in i.id or "FUERA_RANGO" in i.id) for i in I)
    assert not any(i.calc["confirmable"] for i in I)


def test_tanda_3_cripto_congelada():
    from edgelab.generador_prior import ideas_baratas_t3 as T3
    I = T3.evaluar()
    assert len(I) == 64 and len({i.id for i in I}) == 64
    el = sorted(i.id for i in I if i.calc["decision"] != "COSTO_ALTO")
    assert el == ["CME_HUECO_K3__MAYORES", "LISTADO_CORTO_K10__NUEVOS", "LISTADO_CORTO_K20__NUEVOS"]
    assert not any(i.calc["confirmable"] for i in I)
    assert all(i.calc["decision"] == "COSTO_ALTO" for i in I if i.lote == "B3")


def test_cuaderno_t3_filtra_dentro_y_sin_palabras_vedadas():
    import importlib.util
    from pathlib import Path
    from edgelab.holdout import a5_bloque
    p = Path(__file__).resolve().parents[1] / "tools" / "kaggle_ideas_t3_cripto.py"
    spec = importlib.util.spec_from_file_location("kt3", p)
    K = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(K)
    for fase in ("DESC", "REP"):
        dias = K.dias_fase(fase)
        assert dias and all(a5_bloque(d) == fase for d in dias)
        txt = K.armar(fase)
        assert not K.VEDADAS.search(txt) and "pc.is_in" in txt and "assert all" in txt


def test_tanda_4_cruces_congelada():
    from edgelab.generador_prior import ideas_baratas_t4 as T4
    out = T4.pares()
    R = T4.resumen(out)
    assert R["cruces"] == 198 and R["se_miden"] == 87 and R["confirmables"] == 0
    assert R["por_decision"] == {"SE_MIDE": 87, "CASI_LA_MADRE": 3, "NO_SE_DECLARA": 44, "RARO": 64}
    med = [d for d in out if d["decision"] == "SE_MIDE"]
    assert all(d["rho_madre"] <= T4.RHO_MAX and d["ev_mes"] >= T4.EV_MIN for d in med)
    assert not any(d["cond"] == "vix_invertido" for d in out)          # NO_REPETIR del libro
    assert not any(d["cond"] in T4.DISPARA[d["regla"]] for d in med)   # nunca la condición que define a la madre
    assert 40 < R["n_ef_agregado"] < R["se_miden"]


def test_lote8_estrategias_congelado():
    from edgelab.generador_prior import lote8_estrategias as L8
    sel = L8.seleccion()
    ids = [e.id for e in sel]
    assert len(sel) == 10 and L8.pruebas_nuevas() == 7
    assert ids[:3] == ["IBS_US__SALIDA_APERTURA", "IBS_US__VOL_ALTA", "IBS_US__TENDENCIA"]
    assert "IBS_US__CFD_SWAP" in ids and all(e.neto_r > 0 for e in sel)
    fuera = {e.id for e in L8.pozo() if e.motivo_fuera}
    assert fuera == {"GOTOBI__CRUCES_YEN", "GOTOBI_REVERSO__USDJPY", "U1_CRUZADO__ES", "TT__DE40"} and not fuera & set(ids)
    assert all(e.entrada and e.salida and e.stop and e.horario and e.costo and e.datos for e in sel)
    assert not any("YEN" in i or "USDJPY" in i for i in ids)          # el gotobi no paga 2 × costo


def test_lote9_intradia_congelado():
    """Lote 9 (2026-12-12): siete estrategias intradía sin IBS, 6 pruebas nuevas; los descartes por NO_REPETIR quedan con su motivo."""
    from edgelab.generador_prior import lote9_intradia as L
    sel = L.seleccion()
    ids = [e.id for e in sel]
    assert len(sel) == 7 and L.pruebas_nuevas() == 6
    assert ids[:3] == ["T__ES_YM", "FRANKLIN__EMD_COSTO_REAL", "R_ATRPHASE__ES_YM"]
    assert not any("IBS" in i for i in ids)
    fuera = {e.id: e.motivo_fuera for e in L.pozo() if e.motivo_fuera}
    for i, f in (("MOMENTUM_ULTIMA_MEDIA_HORA", "F-EOD-MOM-M1-FRICCION"), ("Z__RTY_REP", "F-Z-RTY-REP-COLAPSA"),
                 ("FRANKLIN__VOL_ALTA", "F-FRANKLIN-FILTRO-ATR-NO-SIRVE-POR-MES"), ("ORB30_TRAS_NR7", "F-MOTOR-PROP-RETIROS"),
                 ("INTRADIA_EUROPA_ASIA", "F-TR-NO-TRANSFIERE-EUROPA"),
                 ("LUXIMB_FADE__STOP_AMPLIO", "F-LUXIMB-EJECUCION-TIMING")):
        assert f in fuera[i]
    for e in sel:
        assert all(getattr(e, c) for c in ("mercado", "senal", "entrada", "salida", "stop", "horario", "costo", "datos", "lectura"))
    assert {e.id for e in sel if e.datos.startswith("forward")} == {"C2VZ_GLOBEX__STOP_ANCHO"}
