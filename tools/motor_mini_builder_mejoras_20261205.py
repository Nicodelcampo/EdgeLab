"""MOTOR_MINI_BUILDER_MEJORAS (EF2, sólo DESC): variantes del motor Mini-Builder en índices, desarrollo DESC-A → evaluación DESC-B.

Pre-registro: docs/research/motor_mini_builder_mejoras_20261205/PREREGISTRO.md (4 variantes × 1 prueba combinada = 4 pruebas).
- DESC de A5 (NQ, ES, YM; M1NT8 1h, 2008-01 → 2025-07) se parte por meses DESC alternados: A (pares) elige, B (impares) evalúa.
  REP, HOLDOUT y TERMINAL no se leen.
- Por índice: 1 corrida real + N nulas (`generar_precio_nulo_bloques_dias`, bloques de 5 días, semillas 1..N) sobre A.
- Variantes (lo que cambia del motor):
  V0  motor congelado (Top-30 por pctl_nulo, delta_t, t_real; selección cruza huecos entre meses).
  V1  V0 sin cruzar huecos al elegir (`bloques_salida.CORTAR_HUECOS`).
  V2  V1 + selección diversificada: se recorre el ranking y se toma una regla sólo si su señal diaria en A tiene |ρ| ≤ 0,5 con las ya
      tomadas; K = 10.
  V3  V1 + ranking conjunto de los tres índices (misma regla en NQ, ES y YM; orden por la media de pctl_nulo y delta_t), Top-30.
- Evaluación en B con la Fase 2 calibrada (trailing 2 ATR, 48 barras, sin cruzar huecos), fricción canónica: estadístico = R/op neto de la
  canasta (suma de R / suma de operaciones de las K reglas); p por índice = rango de la real entre sus nulas; Fisher entre índices.

Uso: MINI_ENTRADA=data/m1nt8 python tools/motor_mini_builder_mejoras_20261205.py correr <SIMBOLO> [--nulos 19]
     python tools/motor_mini_builder_mejoras_20261205.py resumir
"""
from __future__ import annotations

import argparse
import json
import math
import os
import pickle
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]
from tools.kaggle_mini_builder import bloques_salida, compositor, fase2_cpu_numba  # noqa: E402
from tools.kaggle_mini_builder.bloques_base import DatosMercado, REGISTRO_SALIDAS  # noqa: E402
from tools.kaggle_mini_builder.contratos import cargar_catalogo  # noqa: E402
from tools.kaggle_mini_builder.loader_datos import (  # noqa: E402
    cargar_desde_m1nt8, generar_nulos_con_tendencia, generar_precio_nulo_bloques_dias)
from tools.kaggle_mini_builder.run_kaggle_mini_builder import (  # noqa: E402
    BARRAS_POR_MES_FREQ, CATALOGO_DEFECTO, _aplicar_fdr_bh, _bloque_dias_salida, _reconstruir_senal_desde_firma)
from tools.kaggle_mini_builder.run_motor_mini_builder import MAX_BARRAS_EVAL, _mascara_cruce_huecos  # noqa: E402

OUT = ROOT / "docs/research/motor_mini_builder_mejoras_20261205"
PRE = OUT / "PREREGISTRO.md"
CACHE = OUT / "_cache"
SIMBOLOS = ("NQ", "ES", "YM")
VARIANTES = ("V0", "V1", "V2", "V3")
K_TOP, K_DIV, RHO_DIV, OPS_MES_MIN, NULOS_INTERNOS = 30, 10, 0.5, 2.0, 5


def subconjunto(d: DatosMercado, m: np.ndarray) -> DatosMercado:
    return DatosMercado(timestamps=d.timestamps[m], open=d.open[m], high=d.high[m], low=d.low[m], close=d.close[m],
                        volume=d.volume[m], cross_asset={k: np.asarray(v)[m] for k, v in d.cross_asset.items()})


def partir_desc(d: DatosMercado) -> tuple[DatosMercado, DatosMercado]:
    mes = d.timestamps.year * 12 + d.timestamps.month
    orden = {m: i for i, m in enumerate(sorted(set(mes)))}
    par = np.array([orden[m] % 2 == 0 for m in mes])
    return subconjunto(d, par), subconjunto(d, ~par)


def ranking(d: DatosMercado, fric: float, cortar: bool) -> list[tuple[str, float, float, float]]:
    """Todas las firmas con ops/mes ≥ 2, ordenadas como el motor: (firma, pctl_nulo, delta_t, t_real)."""
    bloques_salida.CORTAR_HUECOS = cortar
    try:
        cat = cargar_catalogo(CATALOGO_DEFECTO)
        cache = compositor.construir_matriz_ctx_gat(d, CATALOGO_DEFECTO)
        todos = []
        for sb in [b for b in cat["salidas"] if b.get("fase_compatible") == "gpu_matricial"]:
            for sp in compositor.expandir_celdas(sb.get("parametros")):
                info = REGISTRO_SALIDAS[sb["id"]](d, sp, fric)
                nul = generar_nulos_con_tendencia(np.nan_to_num(info["retornos_brutos"]), d.timestamps, n_nulos=NULOS_INTERNOS,
                                                  bloque_dias=_bloque_dias_salida(sb["id"], sp))
                todos.extend(compositor.ejecutar_fase1(d, CATALOGO_DEFECTO, salida_id=sb["id"], salida_params=sp, friccion=fric,
                                                       nulos_retornos_NT=nul, barras_por_mes=BARRAS_POR_MES_FREQ["1h"],
                                                       usar_gpu=False, cache_ctx_gat=cache))
    finally:
        bloques_salida.CORTAR_HUECOS = False
    todos = [r for r in _aplicar_fdr_bh(todos) if r.ops_mes >= OPS_MES_MIN]
    todos.sort(key=lambda r: (r.pctl_nulo, r.delta_t, r.t_real), reverse=True)
    return [(r.firma, float(r.pctl_nulo), float(r.delta_t), float(r.t_real)) for r in todos]


def diversificar(d: DatosMercado, rank: list, k: int = K_DIV, rho: float = RHO_DIV, tope: int = 300) -> list[str]:
    dias = d.timestamps.normalize()
    out, series = [], []
    for f, *_ in rank[:tope]:
        s = _reconstruir_senal_desde_firma(d, f).astype(float)
        sd = np.bincount(np.unique(dias, return_inverse=True)[1], weights=s)
        if sd.std() == 0:
            continue
        if all(abs(np.corrcoef(sd, x)[0, 1]) <= rho for x in series):
            out.append(f)
            series.append(sd)
            if len(out) == k:
                break
    return out


def evaluar(d: DatosMercado, firmas: list[str], fric: float) -> dict:
    if not firmas:
        return {"R_op": 0.0, "n": 0, "R_total": 0.0}
    S = np.column_stack([_reconstruir_senal_desde_firma(d, f) for f in firmas]).astype(np.int8)
    S[_mascara_cruce_huecos(d.timestamps, MAX_BARRAS_EVAL)] = 0
    sim = fase2_cpu_numba.simular_estado_cpu(d.open, d.high, d.low, d.close, d.atr(20), S, sl_atr=2.0, tp_atr=0.0,
                                             max_barras=MAX_BARRAS_EVAL, friccion=fric, trail_atr=2.0)
    n, r = int(sim["n_trades"].sum()), float(sim["pnl_R"].sum())
    return {"R_op": r / n if n else 0.0, "n": n, "R_total": r, "R_por_regla": [float(x) for x in sim["pnl_R"]],
            "n_por_regla": [int(x) for x in sim["n_trades"]]}


def correr(sym: str, nulos: int) -> None:
    from registro_global import exigir_contada
    from edgelab import costos
    exigir_contada(PRE)
    d, fric = cargar_desde_m1nt8(sym, freq="1h", bloque_a5="DESC", entrada=os.environ.get("MINI_ENTRADA", "/kaggle/input"))
    assert abs(fric - costos.friccion_rt_puntos(sym)) < 1e-12, "fricción no canónica"
    CACHE.mkdir(parents=True, exist_ok=True)
    for semilla in range(0, nulos + 1):
        dest = CACHE / f"{sym}_s{semilla}.pkl"
        if dest.exists():
            continue
        dd = d if semilla == 0 else generar_precio_nulo_bloques_dias(d, seed=semilla, bloque_dias=5)
        A, _ = partir_desc(dd)
        _, B_real = partir_desc(d)                       # la evaluación es SIEMPRE sobre B real
        r0, r1 = ranking(A, fric, False), ranking(A, fric, True)
        sel = {"V0": [f for f, *_ in r0[:K_TOP]], "V1": [f for f, *_ in r1[:K_TOP]], "V2": diversificar(A, r1)}
        ev = {v: evaluar(B_real, f, fric) for v, f in sel.items()}
        pickle.dump({"sym": sym, "semilla": semilla, "fric": fric, "rank_v1": r1, "sel": sel, "ev": ev}, dest.open("wb"))
        print(sym, semilla, {v: round(e["R_op"], 4) for v, e in ev.items()}, flush=True)


def _fisher(ps: list[float]) -> float:
    x, k = -2 * sum(math.log(p) for p in ps), len(ps)
    return math.exp(-x / 2) * sum((x / 2) ** i / math.factorial(i) for i in range(k))


def resumir() -> None:
    datos = {s: {} for s in SIMBOLOS}
    for p in sorted(CACHE.glob("*.pkl")):
        z = pickle.load(p.open("rb"))
        datos[z["sym"]][z["semilla"]] = z
    semillas = sorted(set.intersection(*[set(v) for v in datos.values()]))
    assert 0 in semillas and len(semillas) >= 20, f"faltan corridas: {semillas}"
    # V3: ranking conjunto por semilla (misma semilla en los tres índices)
    for s in semillas:
        pos = {}
        for sym in SIMBOLOS:
            for f, pc, dt, _ in datos[sym][s]["rank_v1"]:
                pos.setdefault(f, []).append((pc, dt))
        comunes = sorted((f for f, v in pos.items() if len(v) == 3),
                         key=lambda f: (np.mean([a for a, _ in pos[f]]), np.mean([b for _, b in pos[f]])), reverse=True)[:K_TOP]
        for sym in SIMBOLOS:
            datos[sym][s]["sel"]["V3"] = comunes
    if "V3" not in datos[SIMBOLOS[0]][0]["ev"]:
        for sym in SIMBOLOS:
            d, fric = cargar_desde_m1nt8(sym, freq="1h", bloque_a5="DESC", entrada=os.environ.get("MINI_ENTRADA", "/kaggle/input"))
            _, B = partir_desc(d)
            for s in semillas:
                datos[sym][s]["ev"]["V3"] = evaluar(B, datos[sym][s]["sel"]["V3"], fric)
    res = {"semillas_nulas": len(semillas) - 1, "variantes": {}}
    for v in VARIANTES:
        fila, ps = {}, []
        for sym in SIMBOLOS:
            real = datos[sym][0]["ev"][v]["R_op"]
            nul = [datos[sym][s]["ev"][v]["R_op"] for s in semillas if s]
            p = (1 + sum(x >= real for x in nul)) / (1 + len(nul))
            ps.append(p)
            fila[sym] = dict(R_op_real=round(real, 4), n_real=datos[sym][0]["ev"][v]["n"], mediana_nula=round(float(np.median(nul)), 4),
                             p=round(p, 4), reglas=len(datos[sym][0]["sel"][v]))
        res["variantes"][v] = dict(por_indice=fila, p_fisher=round(_fisher(ps), 4))
    (OUT / "RESULTADO.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(res, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("accion", choices=["correr", "resumir"])
    ap.add_argument("simbolo", nargs="?")
    ap.add_argument("--nulos", type=int, default=19)
    a = ap.parse_args()
    correr(a.simbolo.upper(), a.nulos) if a.accion == "correr" else resumir()
