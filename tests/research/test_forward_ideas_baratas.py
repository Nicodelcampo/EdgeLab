"""Lectores del forward de la cartera débil del lote 7: misma regla que el lote 6/7 y filas que no cambian al llegar más días."""
import datetime as dt
import importlib.util
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from edgelab.generador_prior import forward_ideas_baratas as FW
from edgelab.research import catalogo_condiciones as CC

ROOT = Path(__file__).resolve().parents[2]
FRIC = {"base": 0.5, "adverso": 0.75}


def _m1(n_ses=170, semilla=7, cambio=90):
    rng = np.random.default_rng(semilla)
    dias, d = [], dt.date(2026, 10, 1)
    while len(dias) < n_ses:
        if d.weekday() < 5 and d != dt.date(2026, 11, 26):
            dias.append(d)
        d += dt.timedelta(days=1)
    horas = ["18:05", "22:00", "03:00", "09:00", "09:30"] + [f"{h:02d}:{m:02d}" for h in range(9, 16) for m in range(0, 60, 5)
                                                           if (h, m) > (9, 30)] + ["16:00", "16:30"]
    filas, px = [], 6000.0
    for i, dia in enumerate(dias):
        k = "ESZ6" if i < cambio else "ESH7"
        if i == cambio:
            px += 40.0
        for hh in horas:
            h, m = map(int, hh.split(":"))
            base = dia - dt.timedelta(days=1 if h >= 18 else 0)
            o = px; px += rng.normal(0, 3.0)
            filas.append((pd.Timestamp(dt.datetime(base.year, base.month, base.day, h, m)), o, max(o, px) + abs(rng.normal(0, 1)),
                          min(o, px) - abs(rng.normal(0, 1)), px, k))
    M = pd.DataFrame(filas, columns=["t", "o", "h", "l", "c", "contrato"]).set_index("t")
    return M


def _referencia():
    """Las funciones del texto del lote 6/7, tal cual corrieron en Kaggle."""
    spec = importlib.util.spec_from_file_location("_kib", ROOT / "tools/kaggle_ideas_baratas_desc_20261212.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    src = m.CUERPO
    txt = src[src.index("def atr_previo"):src.index("def direcciones")] + src[src.index("_GEOM = {}"):src.index("def reglas_ventana")]
    txt += src[src.index("def _semana"):src.index("def rolo")] + src[src.index("def ibs("):src.index("def placebo_momento")]
    ns = dict(np=np, pd=pd, dt=dt, CC=CC, FRIC={"ES": FRIC}, IBS_TOPE=FW.IBS_TOPE)
    exec(txt, ns)
    return ns


@pytest.mark.parametrize("semilla", [3, 7, 11])
def test_misma_regla_que_el_lote(semilla):
    R = _referencia()
    M = _m1(semilla=semilla)
    S, T = FW.sesiones(M, FW.saltos_por_contrato(M))
    assert S["empalme"].sum() == 1
    atr = R["atr_previo"](S); R["geometria"](S)
    assert np.allclose(atr, FW.atr_previo(S), equal_nan=True)
    T_ref = R["con_ibs"](M, S)
    assert np.allclose(T_ref.to_numpy(float), T.to_numpy(float), equal_nan=True)
    assert R["ibs"]("ES", S, T, atr) == FW.ops_ibs(S, T, FRIC)
    assert R["temporada"]("ES", S, atr) == FW.ops_temporada(S, FRIC)
    assert len(FW.ops_ibs(S, T, FRIC)) > 3 and len(FW.ops_temporada(S, FRIC)[0]) > 2


@pytest.mark.parametrize("celda", sorted(FW.CELDAS))
def test_filas_publicadas_no_cambian(celda):
    M = _m1(semilla=5)
    fechas = sorted(set(CC.fecha_operativa(pd.DatetimeIndex(M.index))))
    final = FW.operaciones(celda, M, fechas[0], fechas[-1], FRIC)
    for corte in fechas[20::7]:
        parcial = FW.operaciones(celda, M, fechas[0], corte, FRIC)
        assert parcial == final[:len(parcial)], corte


def test_sin_fuente_de_futuros_lo_dice():
    class F:  # las Fuentes del forward de ETF, sin futuros
        pass
    with pytest.raises(LookupError, match="FALTA_FUENTE_FUTUROS"):
        FW.ibs_es(F(), 20261001, 20261231)


def test_celdas_congelar_cubren_la_cartera_del_lote7():
    c = json.loads((ROOT / "docs/research/ideas_baratas_20261212/RESULTADO_LOTE7_REP_cartera.json").read_text(encoding="utf-8"))
    opera = {f["id"] for f in c["cartera_desc_rep"] if f["opera"]}
    cel = FW.celdas_congelar()
    assert set(cel) == opera
    for v in cel.values():
        assert callable(getattr(FW, v["funcion"])) and (ROOT / v["preregistro"]).exists()
