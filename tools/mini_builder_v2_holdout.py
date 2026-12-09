#!/usr/bin/env python3
"""MINI_BUILDER_V2_CONGELADO: apertura única del HOLDOUT A5 del conjunto de firmas v2 del Mini-Builder, congelado tal como se publicó
(docs/research/motor_mini_builder_20261204/v2/MOTOR_MINI_BUILDER_{ES,NQ,YM}.json), con el roll de NT8 ajustado por suma (K68).

Pre-registro: docs/research/mini_builder_v2_holdout_20261209/PREREGISTRO.md.

  python tools/mini_builder_v2_holdout.py potencia   # sólo REP (desarrollo): frecuencia, desvío mensual y plan de potencia
  python tools/mini_builder_v2_holdout.py leer       # registra la lectura informativa A6-2 ANTES de cargar el HOLDOUT; lee una vez

Serie de decisión: canasta de igual riesgo de las 90 firmas; R del mes = suma de R neto de las operaciones que ENTRAN ese mes / 90.
Pregunta 1: media mensual > 0, t unilateral sobre los meses HOLDOUT, α 0,05. Pregunta 2 (de dónde): las mismas firmas con el lado
invertido (placebo de dirección, mismo momento) y las señales corridas 20 veces a una sesión al azar del mismo mes (placebo de momento).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from statistics import NormalDist

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]

from tools.kaggle_mini_builder import fase2_cpu_numba, loader_datos  # noqa: E402
from tools.kaggle_mini_builder import run_motor_mini_builder as R  # noqa: E402
from tools.kaggle_mini_builder.run_kaggle_mini_builder import _reconstruir_senal_desde_firma  # noqa: E402

FAM = "MINI_BUILDER_V2_CONGELADO"
CID = "MINI_BUILDER_V2_CONGELADO_HOLDOUT_A5_20261209"
OUT = ROOT / "docs/research/mini_builder_v2_holdout_20261209"
PRE = "docs/research/mini_builder_v2_holdout_20261209/PREREGISTRO.md"
SIMBOLOS = ("ES", "NQ", "YM")
FIRMAS_DIR = ROOT / "docs/research/motor_mini_builder_20261204/v2"
N_FIRMAS = 90
SEMILLA = 20261209


def firmas(s: str) -> list[str]:
    return json.loads((FIRMAS_DIR / f"MOTOR_MINI_BUILDER_{s}.json").read_text(encoding="utf-8"))["real"]["firmas"]


def _sim(D, atr, S, fric):
    S = S.copy(); S[R._mascara_cruce_huecos(D.timestamps, R.MAX_BARRAS_EVAL)] = 0
    sim = fase2_cpu_numba.simular_estado_cpu(D.open, D.high, D.low, D.close, atr, S, sl_atr=2.0, tp_atr=0.0,
                                             max_barras=R.MAX_BARRAS_EVAL, friccion=fric, trail_atr=2.0)
    return np.asarray(sim["pnl_R"], float), np.asarray(sim["n_trades"], int)


def mensual(s: str, bloque: str, variante: str = "real", rng=None) -> pd.DataFrame:
    """R neto y operaciones por mes de entrada (suma sobre las 30 firmas del índice)."""
    D, fric = loader_datos.cargar_desde_m1nt8(s, freq="1h", bloque_a5=bloque, entrada=str(ROOT / "data/m1nt8"), ajuste_roll="suma")
    atr = D.atr(20)
    S0 = np.column_stack([_reconstruir_senal_desde_firma(D, f) for f in firmas(s)]).astype(np.int8)
    if variante == "direccion":
        S0 = -S0
    mes = D.timestamps.to_period("M")
    filas = []
    for m in mes.unique():
        en = np.asarray(mes == m)
        S = S0.copy()
        if variante == "momento":                  # mismas señales del mes, corridas a una sesión al azar del mismo mes
            dias = D.timestamps[en].normalize().unique()
            if len(dias) > 1:
                k = int(rng.integers(1, len(dias)))
                ix = np.flatnonzero(en)
                S[ix] = np.roll(S0[ix], int(round(k * len(ix) / len(dias))), axis=0)
        S[~en] = 0
        pnl, n = _sim(D, atr, S, fric)
        filas.append(dict(mes=str(m), R=float(pnl.sum()), ops=int(n.sum())))
    return pd.DataFrame(filas)


def canasta(bloque: str, variante: str = "real", rng=None) -> pd.DataFrame:
    T = None
    for s in SIMBOLOS:
        x = mensual(s, bloque, variante, rng).set_index("mes").add_suffix(f"_{s}")
        T = x if T is None else T.join(x, how="outer")
    T = T.fillna(0.0)
    T["R_canasta"] = sum(T[f"R_{s}"] for s in SIMBOLOS) / N_FIRMAS
    T["ops"] = sum(T[f"ops_{s}"] for s in SIMBOLOS)
    return T


def t_unilateral(x: np.ndarray) -> tuple[float, float, float]:
    m, se = float(x.mean()), float(x.std(ddof=1) / np.sqrt(len(x)))
    t = m / se if se > 0 else 0.0
    return m, t, 1 - NormalDist().cdf(t)


def potencia() -> None:
    from edgelab.research import holdout_ventanas as HV
    T = canasta("REP")
    m, t, p = t_unilateral(T.R_canasta.to_numpy())
    efecto = m / 2                                         # encogimiento por selección (mitad del de desarrollo)
    meses_h = 57
    plan = HV.plan_potencia("fijo", efecto, float(T.R_canasta.std(ddof=1)), n=meses_h,
                            fuente_efecto=f"REP ajustado: media mensual canasta {m:.4f} (t {t:.2f}); se usa la mitad")
    res = dict(meses_REP=len(T), ops_mes_REP=float(T.ops.mean()), ops_mes_por_indice={s: float(T[f'ops_{s}'].mean()) for s in SIMBOLOS},
               media_mensual_REP=m, t_REP=t, sd_mensual_REP=float(T.R_canasta.std(ddof=1)), plan=plan)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "POTENCIA.json").write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(res, indent=2, ensure_ascii=False))


def leer() -> None:
    from registro_global import exigir_contada
    from edgelab.research import holdout_ventanas as HV
    exigir_contada(PRE)
    pot = json.loads((OUT / "POTENCIA.json").read_text(encoding="utf-8"))
    HV.registrar_apertura_a6(FAM, CID, 20080101, 57, plan=pot["plan"], informativa=True,   # A6-2, ANTES de cargar el HOLDOUT
                             ancestros=("MOTOR_MINI_BUILDER", "MOTOR_MINI_BUILDER_K68"))
    loader_datos.habilitar_holdout_registrado(FAM, CID)
    T = canasta("HOLDOUT")
    T.to_csv(OUT / "SERIE_HOLDOUT_MENSUAL.csv")
    x = T.R_canasta.to_numpy(); m, t, p = t_unilateral(x)
    rng = np.random.default_rng(SEMILLA)
    Td = canasta("HOLDOUT", "direccion")
    md = float(Td.R_canasta.mean()); dif = x - Td.R_canasta.to_numpy(); _, td, pd_ = t_unilateral(dif)
    mom = [float(canasta("HOLDOUT", "momento", rng).R_canasta.mean()) for _ in range(20)]
    sin3 = np.sort(x)[:-3]
    res = dict(cid=CID, meses=len(T), ops_total=int(T.ops.sum()), ops_mes=float(T.ops.mean()),
               ops_mes_por_indice={s: float(T[f"ops_{s}"].mean()) for s in SIMBOLOS},
               R_op_por_indice={s: float(T[f"R_{s}"].sum() / max(T[f"ops_{s}"].sum(), 1)) for s in SIMBOLOS},
               media_mensual=m, t=t, p=p, meses_positivos=int((x > 0).sum()),
               sharpe_anual=float(m / x.std(ddof=1) * np.sqrt(12)), media_sin_3_mejores=float(sin3.mean()),
               pregunta1="CONFIRMA" if p < 0.05 else "NO_CONFIRMA",
               placebo_direccion=dict(media=md, dif_t=td, dif_p=pd_),
               placebo_momento=dict(medias=mom, percentil_real=float(np.mean(np.array(mom) < m))))
    (OUT / "HOLDOUT.json").write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(res, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    {"potencia": potencia, "leer": leer}[sys.argv[1]]()
