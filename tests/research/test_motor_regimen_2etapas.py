"""Tests unitarios de `edgelab/research/motor_regimen_2etapas.py`."""
from __future__ import annotations

import datetime as dt

import numpy as np
import pytest

from edgelab import holdout
from edgelab.research import motor_regimen_2etapas as MR


def _fechas_habiles(n: int, inicio: dt.date = dt.date(2016, 1, 4)) -> np.ndarray:
    out = []
    d = inicio
    while len(out) < n:
        if d.weekday() < 5:
            out.append(int(d.strftime("%Y%m%d")))
        d += dt.timedelta(days=1)
    return np.asarray(out, dtype=np.int64)


def _fechas_a5_limpias(n: int, inicio: dt.date = dt.date(2015, 1, 2)) -> np.ndarray:
    out = []
    d = inicio
    while len(out) < n:
        if d.weekday() < 5:
            td = int(d.strftime("%Y%m%d"))
            if holdout.a5_bloque(td) in ("DESC", "REP"):
                out.append(td)
        d += dt.timedelta(days=1)
    return np.asarray(out, dtype=np.int64)


def test_ruido_puro_no_engana_al_nulo():
    rng = np.random.default_rng(123)
    d, m = 900, 40
    fechas = _fechas_habiles(d)
    R = rng.normal(0.0, 1.0, size=(d, m))
    C = np.ones((d, m), dtype=np.float32)
    u = MR.UniversoDiario(
        fechas=fechas,
        R=R,
        C=C,
        nombres=[f"S{j}" for j in range(m)],
        familias=[f"F{j % 5}" for j in range(m)],
        instrumentos=["NQ"] * m,
    )
    wf = MR.ejecutar_walk_forward(
        u, w_is=180, w_rep=80, paso=40, k_top=10,
        min_ops_is=20, min_dias_is=20, min_ops_rep=10, min_dias_rep=10,
        min_meseta=0.0, max_por_grupo=2, alpha_bh=0.15,
    )
    nulo = MR.nulo_volteo_sesion(
        u, wf, B=40, seed=7, w_is=180, w_rep=80, paso=40, k_top=10,
        min_ops_is=20, min_dias_is=20, min_ops_rep=10, min_dias_rep=10,
        min_meseta=0.0, max_por_grupo=2, alpha_bh=0.15,
    )
    assert nulo["p_regimen_sharpe"] > 0.05
    assert abs(wf["cartera_uncond"]["motor_2etapas"]["r_medio_dia"]) < 0.15


def test_regimen_rotativo_supera_estatico_y_nulo():
    rng = np.random.default_rng(42)
    d, m = 1100, 36
    fechas = _fechas_habiles(d)
    R = rng.normal(0.0, 1.0, size=(d, m))
    # Bloques consecutivos donde un grupo distinto tiene edge real ~15 meses (~315 días) y luego muere
    R[0:320, 0:3] += 0.45
    R[300:640, 6:9] += 0.45
    R[620:960, 12:15] += 0.45
    R[900:1100, 18:21] += 0.45
    # Vecindad de a 3 celdas por familia
    vecinos = []
    for j in range(m):
        grp_base = (j // 3) * 3
        vecinos.append([v for v in range(grp_base, grp_base + 3) if v != j])

    C = np.ones((d, m), dtype=np.float32)
    u = MR.UniversoDiario(
        fechas=fechas,
        R=R,
        C=C,
        nombres=[f"STR_{j}" for j in range(m)],
        familias=[f"FAM_{j // 3}" for j in range(m)],
        instrumentos=["NQ"] * m,
        vecinos=vecinos,
    )
    wf = MR.ejecutar_walk_forward(
        u, w_is=160, w_rep=80, paso=21, meses_decay=10, dias_mes=21, k_top=8,
        min_ops_is=20, min_dias_is=20, min_ops_rep=10, min_dias_rep=10,
        min_meseta=0.5, max_por_grupo=2, alpha_bh=0.15,
    )
    nulo = MR.nulo_volteo_sesion(
        u, wf, B=40, seed=99, w_is=160, w_rep=80, paso=21, k_top=8,
        min_ops_is=20, min_dias_is=20, min_ops_rep=10, min_dias_rep=10,
        min_meseta=0.5, max_por_grupo=2, alpha_bh=0.15,
    )
    sh_2et = wf["cartera_uncond"]["motor_2etapas"]["sharpe_anual"]
    sh_est = wf["cartera_uncond"]["ctrl_estatico_match"]["sharpe_anual"]
    assert sh_2et > 1.0
    assert sh_2et > sh_est
    assert nulo["p_regimen_sharpe"] <= 0.05
    assert wf["media_surv_por_fold"] > nulo["null_surv_por_fold_media"]


def test_cero_lookahead_y_frontera_holdout():
    rng = np.random.default_rng(11)
    d, m = 400, 12
    fechas = _fechas_a5_limpias(d)
    R = rng.normal(0.05, 1.0, size=(d, m))
    C = np.ones((d, m), dtype=np.float32)
    u1 = MR.UniversoDiario(fechas=fechas, R=R.copy(), C=C.copy(),
                           nombres=[f"A{i}" for i in range(m)],
                           familias=["F"] * m, instrumentos=["NQ"] * m)
    R2 = R.copy()
    R2[260:, :] = -50.0  # mutación masiva en el futuro
    u2 = MR.UniversoDiario(fechas=fechas, R=R2, C=C.copy(),
                           nombres=[f"A{i}" for i in range(m)],
                           familias=["F"] * m, instrumentos=["NQ"] * m)

    e1_a = MR.seleccionar_etapa1(u1, 0, 180, min_meseta=0.0, max_por_grupo=5)
    e1_b = MR.seleccionar_etapa1(u2, 0, 180, min_meseta=0.0, max_por_grupo=5)
    assert e1_a["indices"] == e1_b["indices"]

    e2_a = MR.replicar_etapa2(u1, e1_a["indices"], 180, 260)
    e2_b = MR.replicar_etapa2(u2, e1_b["indices"], 180, 260)
    assert e2_a["sobrevivientes"] == e2_b["sobrevivientes"]
    assert e2_a["p_simes"] == e2_b["p_simes"]

    # Holdout terminal bloqueado
    f_bad = fechas.copy()
    f_bad[-1] = 20261001
    u_bad = MR.UniversoDiario(fechas=f_bad, R=R, C=C,
                              nombres=[f"A{i}" for i in range(m)],
                              familias=["F"] * m, instrumentos=["NQ"] * m)
    with pytest.raises(ValueError):
        MR.validar_universo_sin_holdout(u_bad, exigir_a5=False)

    # Fecha HOLDOUT A5 bloqueada si exigir_a5=True
    f_a5_bad = _fechas_habiles(d, inicio=dt.date(2020, 1, 2))
    u_a5_bad = MR.UniversoDiario(fechas=f_a5_bad, R=R, C=C,
                                 nombres=[f"A{i}" for i in range(m)],
                                 familias=["F"] * m, instrumentos=["NQ"] * m)
    with pytest.raises(ValueError):
        MR.validar_universo_sin_holdout(u_a5_bad, exigir_a5=True)
