"""Generador viable (2026-12-01): vocabulario, relojes de sesión, compuertas y deduplicación, con fixtures chicos y deterministas."""
import numpy as np
import pandas as pd

from edgelab.research import generador_viable as G


def test_min_r_reloj_de_sesion():
    assert G._min_r("09:30", "NY") == 570
    assert G._min_r("18:30", "NY") == 18 * 60 + 30 - 1440          # ya es la sesión siguiente
    assert G._min_r("15:00", "LD") == 900


def test_expandir_ids_unicos_por_instrumento_y_celda():
    P = [{"id": "X", "mecanismo": "m", "instrumentos": ["NQ", "ES"], "cond": {"tipo": "mov", "t0": "09:30", "t1": "10:30", "u": 0.2},
          "lado": "cont", "entrada": "13:30", "salida": "15:55", "stop_atr": 0.75, "grilla": {"cond.u": [0.2, 0.4]}}]
    R = G.expandir(P, ["NQ", "ES", "YM"])
    assert len(R) == 4 and len({r["id"] for r in R}) == 4
    assert {r["cond"]["u"] for r in R} == {0.2, 0.4} and {r["inst"] for r in R} == {"NQ", "ES"}


def test_seleccionar_descarta_duplicadas_y_respeta_topes():
    V = pd.DataFrame(dict(id=["a", "b", "c"], mecanismo=["m1", "m2", "m1"], inst=["NQ"] * 3, viable=[True] * 3, mde_R=[0.03, 0.04, 0.05],
                          G1=[True] * 3, G2=[True] * 3, G3=[True] * 3, G4=[True] * 3, G5=[True] * 3, G6=[True] * 3))
    V.attrs["dias"] = {"a": {(1, 1), (2, 1), (3, 1)}, "b": {(1, 1), (2, 1), (3, 1)}, "c": {(9, -1)}}
    S = G.seleccionar(V, presupuesto=10, tope_mecanismo=1)
    assert S.set_index("id").elegida.to_dict() == {"a": True, "b": False, "c": False}
    assert S.set_index("id").motivo["b"].startswith("repite") and S.set_index("id").motivo["c"] == "tope de mecanismo"


def test_eventos_salida_por_hora_y_sin_holdout():
    # 120 sesiones sintéticas (fechas reales de 2010) de 1.380 minutos desde las 18:00 NY
    filas = []
    for d in pd.bdate_range("2010-01-04", periods=120):
        ini = (pd.Timestamp(d) - pd.Timedelta(hours=6)).tz_localize("America/New_York").tz_convert("UTC")
        t = int(ini.timestamp()) + 60 * np.arange(1, 1381)                   # cierre de cada M1, en segundos UTC
        filas.append(pd.DataFrame(dict(t=t, ses=int(d.strftime("%Y%m%d")))))
    D = pd.concat(filas, ignore_index=True); n = len(D)
    rng = np.random.default_rng(0); c = 100 + np.cumsum(rng.normal(0, 0.1, n))
    ctx = dict(t=D.t.to_numpy(), o=c, h=c + 0.05, l=c - 0.05, c=c, ses=D.ses.to_numpy())
    r = dict(id="R", mecanismo="m", inst="NQ", reloj="NY", cond={"tipo": "siempre"}, lado=1, entrada="10:00", salida="11:00", stop_atr=0.75)
    E = G.eventos_de([r], ctx)
    from edgelab.holdout import a5_bloque
    assert len(E) > 0 and (E.fin_t - ctx["t"][E.k]).eq(60 * 60).all()      # decide al cierre de las 10:00, sale al de las 11:00, sin mirar velas futuras
    assert {a5_bloque(int(x)) for x in ctx["ses"][E.k]} <= {"DESC", "REP"}  # el HOLDOUT ni se calcula


def test_eventos_no_filtra_holdout_ni_terminal_por_defecto():
    """Sin `calibracion=True`, las fechas > FIN_ANALISIS conservan su bloque A5 real (HOLDOUT y TERMINAL no se filtran como DESC)."""
    from edgelab.holdout import a5_bloque
    # Elegir fechas reales 2025-07 (DESC/REP), 2026-01 (HOLDOUT/EMB/DESC segun A5) y >= 2026-10-01 (TERMINAL)
    fechas = pd.bdate_range("2025-06-02", "2026-10-15")
    blo_map = {int(d.strftime("%Y%m%d")): a5_bloque(int(d.strftime("%Y%m%d"))) for d in fechas}
    filas = []
    for d in fechas:
        ini = (pd.Timestamp(d) - pd.Timedelta(hours=6)).tz_localize("America/New_York").tz_convert("UTC")
        t = int(ini.timestamp()) + 60 * np.arange(1, 1381)
        filas.append(pd.DataFrame(dict(t=t, ses=int(d.strftime("%Y%m%d")))))
    D = pd.concat(filas, ignore_index=True); n = len(D)
    rng = np.random.default_rng(1); c = 100 + np.cumsum(rng.normal(0, 0.1, n))
    ctx = dict(t=D.t.to_numpy(), o=c, h=c + 0.05, l=c - 0.05, c=c, ses=D.ses.to_numpy())
    r = dict(id="R", mecanismo="m", inst="NQ", reloj="NY", cond={"tipo": "siempre"}, lado=1, entrada="10:00", salida="11:00", stop_atr=0.75)

    E_def = G.eventos_de([r], ctx, solo_bloques=("DESC",))
    ses_def = set(ctx["ses"][E_def.k].tolist())
    assert all(s < 20261001 for s in ses_def)
    assert all(blo_map[s] == "DESC" for s in ses_def)

    # Incluso con calibracion=True, TERMINAL >= 20261001 sigue bloqueado
    E_cal = G.eventos_de([r], ctx, solo_bloques=("DESC",), calibracion=True)
    ses_cal = set(ctx["ses"][E_cal.k].tolist())
    assert all(s < 20261001 for s in ses_cal)


def test_falso_quiebre_exige_vela_posterior():
    """Una mecha en una única vela M1 (rompe arriba y cierra dentro en la misma vela) no dispara falso_quiebre en esa vela."""
    n = 400
    mins = np.arange(n)
    o = np.full(n, 100.0); h = np.full(n, 101.0); l = np.full(n, 99.0); c = np.full(n, 100.0)
    # Vela q=150 tiene mecha arriba 105 (> 101) y cierra dentro 100.5; velas 151.. quedan fuera en 102.5 -> NO debe disparar
    h[150] = 105.0; c[150] = 100.5
    h[151:] = 103.0; l[151:] = 101.5; c[151:] = 102.5
    R = dict(mins=mins, wd=np.zeros(n), reloj="NY")
    cd = {"tipo": "falso_quiebre", "t0": "09:30", "t1": "10:30", "t2": "12:00"}
    orig_mr = G._min_r
    try:
        G._min_r = lambda T, rj="NY": {"09:30": 60, "10:30": 120, "12:00": 200}[T]
        ok, _ = G._cond(cd, R, 20200102, 0, 0, n, 1.0, 1.0, c, o, h, l)
        assert not ok, "Mecha en una sola vela sin cierre posterior adentro no debe disparar falso_quiebre"
        # Si una vela posterior q=155 cierra de vuelta dentro del rango -> dispara recién en q=155
        l[155] = 99.5; c[155] = 100.0
        ok2, sg2 = G._cond(cd, R, 20200102, 0, 0, n, 1.0, 1.0, c, o, h, l)
        assert ok2 and sg2 == 1 and R["k_cond"] == 155
    finally:
        G._min_r = orig_mr


def test_viabilidad_sin_tope_1R_en_salida_por_hora():
    """Con `objetivo=None` (salida por hora), `media_abs_R` no se trunca artificialmente a 1.0."""
    filas = []
    for d in pd.bdate_range("2010-01-04", periods=80):
        ini = (pd.Timestamp(d) - pd.Timedelta(hours=6)).tz_localize("America/New_York").tz_convert("UTC")
        t = int(ini.timestamp()) + 60 * np.arange(1, 1381)
        filas.append(pd.DataFrame(dict(t=t, ses=int(d.strftime("%Y%m%d")))))
    D = pd.concat(filas, ignore_index=True); n = len(D)
    rng = np.random.default_rng(3); c = 5000.0 + np.cumsum(rng.normal(0, 2.0, n))
    ctx = dict(t=D.t.to_numpy(), o=c, h=c + 0.5, l=c - 0.5, c=c, ses=D.ses.to_numpy())
    # Stop muy chico (0.05 ATR) frente a 6 horas de movimiento -> |mov|/r >> 1
    r = dict(id="SIN_TP", mecanismo="m_test", inst="NQ", reloj="NY", cond={"tipo": "siempre"},
             lado=1, entrada="10:00", salida="16:00", stop_atr=0.05, objetivo=None)
    V = G.viabilidad([r], ctx, "NQ")
    assert float(V.loc[0, "media_abs_R"]) > 1.05
