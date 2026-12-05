#!/usr/bin/env python3
"""Validador del Mini-Builder como MOTOR (pre-registrable): Real vs >=39 corridas nulas por bloques de días.

Diseño (docs/research/motor_builder_20261204/MINI_BUILDER_COMO_MOTOR.md):
  1. Sobre `DESC`: el motor congelado (6,930 combos + nulos internos) elige Top-K reglas
     en la corrida `REAL` y en cada corrida sintética `NULO_1..NULO_M` (permutación por bloques de días).
  2. Sobre `REP` REAL (sin haberla mirado antes): todas las reglas elegidas (de REAL y de cada NULO)
     se simulan con `fase2_cpu_numba.simular_estado_cpu` (calibrado K28) en unidades de riesgo `R`.
  3. Estadístico del proceso: mediana de `R/op` neto en `REP` de las K reglas elegidas por `REAL`,
     comparada contra las medianas de las `M` corridas nulas (`p = (1 + #{nulo >= real}) / (1 + M)`).
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.kaggle_mini_builder import compositor, fase2_cpu_numba  # noqa: E402
from tools.kaggle_mini_builder.bloques_base import REGISTRO_SALIDAS  # noqa: E402
from tools.kaggle_mini_builder.contratos import cargar_catalogo  # noqa: E402
from tools.kaggle_mini_builder.loader_datos import (  # noqa: E402
    cargar_desde_m1nt8,
    generar_nulos_con_tendencia,
    generar_precio_nulo_bloques_dias,
)
from tools.kaggle_mini_builder.run_kaggle_mini_builder import (  # noqa: E402
    BARRAS_POR_MES_FREQ,
    CATALOGO_DEFECTO,
    _aplicar_fdr_bh,
    _bloque_dias_salida,
    _reconstruir_senal_desde_firma,
)


def _seleccionar_top_k_en_desc(
    datos_desc,
    catalogo_path: Path,
    fric: float,
    freq: str,
    nulos_internos: int,
    top_k: int,
    ops_mes_min: float,
    activos: set[str] | None = None,
    usar_gpu: bool = False,
) -> list[str]:
    """Ejecuta el motor congelado sobre `datos_desc` y devuelve las Top-K firmas elegidas."""
    cat = cargar_catalogo(catalogo_path)
    barras_mes = BARRAS_POR_MES_FREQ.get(freq, 440.0)
    cache = compositor.construir_matriz_ctx_gat(datos_desc, catalogo_path, activos=activos)
    salidas_gpu = [b for b in cat["salidas"] if b.get("fase_compatible") == "gpu_matricial" and (activos is None or b["id"] in activos)]
    if not salidas_gpu:
        salidas_gpu = [b for b in cat["salidas"] if b.get("fase_compatible") == "gpu_matricial"]

    todos = []
    for sb in salidas_gpu:
        sid = sb["id"]
        for s_params in compositor.expandir_celdas(sb.get("parametros")):
            sal_info = REGISTRO_SALIDAS[sid](datos_desc, s_params, fric)
            blq = _bloque_dias_salida(sid, s_params)
            nulos_NT = generar_nulos_con_tendencia(
                sal_info["retornos_brutos"], datos_desc.timestamps, n_nulos=nulos_internos, bloque_dias=blq
            )
            nulos_corto_NT = (generar_nulos_con_tendencia(sal_info["retornos_corto"], datos_desc.timestamps, n_nulos=nulos_internos, bloque_dias=blq)
                              if "retornos_corto" in sal_info else None)
            res = compositor.ejecutar_fase1(
                datos_desc,
                catalogo_path,
                salida_id=sid,
                salida_params=s_params,
                friccion=fric,
                activos=activos,
                nulos_retornos_NT=nulos_NT,
                nulos_retornos_corto_NT=nulos_corto_NT,
                barras_por_mes=barras_mes,
                usar_gpu=usar_gpu,
                cache_ctx_gat=cache,
            )
            todos.extend(res)

    todos = _aplicar_fdr_bh(todos)
    elegibles = [r for r in todos if r.ops_mes >= ops_mes_min]
    elegibles.sort(key=lambda r: (r.pctl_nulo, r.delta_t, r.t_real), reverse=True)
    return [r.firma for r in elegibles[:top_k]]


MAX_BARRAS_EVAL = 48
HUECO_MIN = pd.Timedelta(days=4)


def _mascara_cruce_huecos(ts: pd.DatetimeIndex, max_barras: int) -> np.ndarray:
    """True en las barras cuya entrada podría seguir abierta al saltar un hueco entre bloques A5 (> 4 días).

    Corrección del 2026-12-05: REP (y DESC) son meses sueltos concatenados; una operación abierta al final de un mes se
    cerraba meses después con todo el movimiento del hueco (ES real: +1,48 R/op con cruces, −0,07 sin ellos). Con salida
    a lo sumo en `max_barras` barras, anular las señales de las `max_barras + 1` barras previas a cada hueco basta.
    """
    ts = pd.DatetimeIndex(ts)
    m = np.zeros(len(ts), dtype=bool)
    if len(ts) < 2:
        return m
    hueco = np.flatnonzero((ts[1:] - ts[:-1]) > HUECO_MIN)
    for i in hueco:
        m[max(0, i - max_barras): i + 1] = True
    return m


def _evaluar_firmas_en_rep(
    datos_rep,
    atr_rep: np.ndarray,
    firmas: list[str],
    fric: float,
    min_trades: int = 10,
) -> dict[str, Any]:
    """Evalúa una lista de firmas congeladas en `datos_rep` con Fase 2 (R, Trailing 2 ATR)."""
    if not firmas:
        return {"n_firmas": 0, "mediana_R_op": 0.0, "mediana_t": 0.0, "mediana_pnl_R": 0.0, "n_trades_tot": 0}
    cols = [_reconstruir_senal_desde_firma(datos_rep, f) for f in firmas]
    S = np.column_stack(cols).astype(np.int8)
    S[_mascara_cruce_huecos(datos_rep.timestamps, MAX_BARRAS_EVAL)] = 0
    sim = fase2_cpu_numba.simular_estado_cpu(
        datos_rep.open, datos_rep.high, datos_rep.low, datos_rep.close, atr_rep, S,
        sl_atr=2.0, tp_atr=0.0, max_barras=MAX_BARRAS_EVAL, friccion=fric, trail_atr=2.0,
    )
    r_ops = []
    t_vals = []
    pnl_rs = []
    tot_n = 0
    for i in range(len(firmas)):
        n_tr = int(sim["n_trades"][i])
        tot_n += n_tr
        if n_tr >= min_trades:
            pnl = float(sim["pnl_R"][i])
            r_ops.append(pnl / n_tr)
            t_vals.append(float(sim["t_trade"][i]))
            pnl_rs.append(pnl)
    if not r_ops:
        return {"n_firmas": len(firmas), "evaluables": 0, "mediana_R_op": 0.0, "mediana_t": 0.0, "mediana_pnl_R": 0.0, "n_trades_tot": tot_n}
    return {
        "n_firmas": len(firmas),
        "evaluables": len(r_ops),
        "mediana_R_op": float(np.median(r_ops)),
        "mediana_t": float(np.median(t_vals)),
        "mediana_pnl_R": float(np.median(pnl_rs)),
        "n_trades_tot": int(tot_n),
    }


def correr_motor(
    simbolo: str,
    freq: str = "1h",
    catalogo: Path = CATALOGO_DEFECTO,
    n_motor_nulos: int = 39,
    nulos_internos: int = 5,
    top_k: int = 30,
    ops_mes_min: float = 2.0,
    activos: set[str] | None = None,
    datos_desc_override=None,
    datos_rep_override=None,
    fric_override: float | None = None,
    out_dir: Path | None = None,
) -> dict[str, Any]:
    t0 = time.time()
    if datos_desc_override is not None and datos_rep_override is not None:
        datos_desc, datos_rep = datos_desc_override, datos_rep_override
        fric = float(fric_override or 0.0)
    else:
        datos_desc, fric = cargar_desde_m1nt8(simbolo, freq=freq, bloque_a5="DESC", entrada=os.environ.get("MINI_ENTRADA", "/kaggle/input"))
        datos_rep, _ = cargar_desde_m1nt8(simbolo, freq=freq, bloque_a5="REP", entrada=os.environ.get("MINI_ENTRADA", "/kaggle/input"))

    atr_rep = datos_rep.atr(20)
    firmas_real = _seleccionar_top_k_en_desc(
        datos_desc, catalogo, fric, freq, nulos_internos, top_k, ops_mes_min, activos=activos
    )
    ev_real = _evaluar_firmas_en_rep(datos_rep, atr_rep, firmas_real, fric)

    ev_nulos = []
    for seed in range(1, int(n_motor_nulos) + 1):
        d_nulo = generar_precio_nulo_bloques_dias(datos_desc, seed=seed, bloque_dias=5)
        f_nulo = _seleccionar_top_k_en_desc(
            d_nulo, catalogo, fric, freq, nulos_internos, top_k, ops_mes_min, activos=activos
        )
        ev = _evaluar_firmas_en_rep(datos_rep, atr_rep, f_nulo, fric)
        ev["seed"] = seed
        ev_nulos.append(ev)

    r_real = ev_real["mediana_R_op"]
    r_nulos = [e["mediana_R_op"] for e in ev_nulos]
    n_ge = sum(1 for rn in r_nulos if rn >= r_real)
    p_motor = (1.0 + n_ge) / (1.0 + len(ev_nulos))

    resumen = {
        "simbolo": simbolo,
        "freq": freq,
        "friccion": fric,
        "n_dias_desc": int(datos_desc.timestamps.normalize().nunique()),
        "n_dias_rep": int(datos_rep.timestamps.normalize().nunique()),
        "top_k": top_k,
        "n_motor_nulos": n_motor_nulos,
        "nulos_internos": nulos_internos,
        "real": {**ev_real, "firmas": firmas_real},
        "nulos": ev_nulos,
        "mediana_R_op_nulos": float(np.median(r_nulos)) if r_nulos else 0.0,
        "max_R_op_nulos": float(np.max(r_nulos)) if r_nulos else 0.0,
        "p_motor": float(p_motor),
        "duracion_s": round(time.time() - t0, 2),
    }

    if out_dir is not None:
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / f"MOTOR_MINI_BUILDER_{simbolo}.json").write_text(
            json.dumps(resumen, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        lineas = [
            f"# MOTOR_MINI_BUILDER — {simbolo} ({freq})",
            "",
            f"- Días DESC: `{resumen['n_dias_desc']}` | Días REP (lectura única): `{resumen['n_dias_rep']}` | Duración: `{resumen['duracion_s']} s`",
            f"- Top-K elegido en DESC: `{top_k}` | Corridas nulas por bloques: `{n_motor_nulos}` (con `{nulos_internos}` placebos internos)",
            f"- **REAL en REP:** mediana `R/op = {ev_real['mediana_R_op']:+.4f}`, `t = {ev_real['mediana_t']:+.2f}`, `PnL = {ev_real['mediana_pnl_R']:+.1f}R` (`{ev_real['n_trades_tot']}` trades)",
            f"- **NULOS en REP:** mediana `R/op = {resumen['mediana_R_op_nulos']:+.4f}`, máx `= {resumen['max_R_op_nulos']:+.4f}`",
            f"- **p-valor del motor:** **`{p_motor:.4f}`** (`{n_ge}/{n_motor_nulos}` nulos >= real)",
        ]
        (out_dir / f"MOTOR_MINI_BUILDER_{simbolo}.md").write_text("\n".join(lineas) + "\n", encoding="utf-8")
    return resumen


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--simbolos", default=os.environ.get("MINI_SIMBOLOS", "NQ,ES,YM"))
    ap.add_argument("--freq", default=os.environ.get("MINI_FREQ", "1h"))
    ap.add_argument("--catalogo", type=Path, default=Path(os.environ.get("MINI_CATALOGO", str(CATALOGO_DEFECTO))))
    ap.add_argument("--nulos-motor", type=int, default=int(os.environ.get("MINI_NULOS_MOTOR", "39")))
    ap.add_argument("--nulos-internos", type=int, default=int(os.environ.get("MINI_NULOS", "5")))
    ap.add_argument("--top-k", type=int, default=int(os.environ.get("MINI_TOP_K", "30")))
    default_out = "/kaggle/working" if Path("/kaggle/working").exists() else str(ROOT / "docs" / "research" / "motor_mini_builder_local")
    ap.add_argument("--out-dir", type=Path, default=Path(os.environ.get("MINI_OUT_DIR", default_out)))
    ap.add_argument("--preregistro", type=Path, default=None,
                    help="Pre-registro contado: exige el conteo global y habilita los spreads ESTIMADOS que declara (K33)")
    args = ap.parse_args(argv)

    import contextlib
    ctx = contextlib.nullcontext()
    if args.preregistro is not None:
        sys.path.insert(0, str(ROOT / "tools"))
        from registro_global import exigir_contada  # noqa: PLC0415
        from edgelab import costos  # noqa: PLC0415
        exigir_contada(args.preregistro)
        ctx = costos.estimados_permitidos(str(args.preregistro))
    with ctx:
        return _correr_todos(args)


def _correr_todos(args) -> int:
    syms = [s.strip().upper() for s in args.simbolos.split(",") if s.strip()]
    res_all = {}
    for sym in syms:
        print(f"[MOTOR_MINI_BUILDER] corriendo {sym} (1 real + {args.nulos_motor} nulas)...", flush=True)
        res_all[sym] = correr_motor(
            sym,
            freq=args.freq,
            catalogo=args.catalogo,
            n_motor_nulos=args.nulos_motor,
            nulos_internos=args.nulos_internos,
            top_k=args.top_k,
            out_dir=args.out_dir,
        )
        r = res_all[sym]
        if args.preregistro is not None:
            from edgelab import costos  # noqa: PLC0415
            esperado = float(costos.friccion_rt_puntos(sym))
            if abs(r["friccion"] - esperado) > 1e-12:
                raise RuntimeError(f"{sym}: fricción {r['friccion']} distinta de la canónica {esperado} (no se usa la tabla local)")
        print(f"  -> {sym} listo en {r['duracion_s']}s | R/op REAL={r['real']['mediana_R_op']:+.4f} vs NULO={r['mediana_R_op_nulos']:+.4f} | p={r['p_motor']:.4f}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
