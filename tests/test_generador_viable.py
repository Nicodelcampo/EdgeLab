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
