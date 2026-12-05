#!/usr/bin/env python3
"""Runner extremo-a-extremo del Mini-Builder Kaggle (Fase 1 diaria + 20 Nulos por bloque -> Fase 2 CPU Numba).

Uso local (smoke test sobre CSV/Parquet):
  python tools/kaggle_mini_builder/run_kaggle_mini_builder.py --csv ruta.csv --out-dir salida

Uso en Kaggle (historia larga M1NT8 2008-2025, 17 años):
  python tools/kaggle_launch.py --slug nicolasbuttaro/mini-builder-m1nt8-nq-v1 \
    --script tools/kaggle_mini_builder/mini_builder_kaggle_bundle.py \
    --extra-dataset nicolasbuttaro/edgelab-nt8-m1-futuros \
    --env MINI_FUENTE=M1NT8:NQ --env MINI_FREQ=1h
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from dataclasses import asdict, replace
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.kaggle_mini_builder import compositor, fase2_cpu_numba  # noqa: E402
from tools.kaggle_mini_builder.bloques_base import REGISTRO_CONTEXTOS, REGISTRO_GATILLOS, REGISTRO_SALIDAS  # noqa: E402
from tools.kaggle_mini_builder.contratos import cargar_catalogo  # noqa: E402
from tools.kaggle_mini_builder.loader_datos import (  # noqa: E402
    cargar_desde_edgelab_data,
    cargar_desde_m1nt8,
    construir_datos_desde_df,
    friccion_canonica,
    generar_nulos_con_tendencia,
    generar_precio_nulo_bloques_dias,
)

CATALOGO_DEFECTO = ROOT / "config" / "mini_builder" / "catalogo_bloques.json"
# 2026-12-03 (paso 4 tras la v2): con 6.930 cruces el FDR exige z > 4,2 sobre el placebo con tendencia y ninguna ventaja realista llega.
# Una corrida que nomina candidatas tiene a lo sumo 30 hipótesis, cada una con su mecanismo declarado en el pre-registro; más que eso es
# exploración masiva y sólo da diagnóstico.
MAX_HIPOTESIS = 30
BARRAS_POR_MES_FREQ = {"1h": 440.0, "60min": 440.0, "15min": 1760.0, "5min": 5280.0, "1D": 21.0, "1d": 21.0}


def _bloque_dias_salida(salida_id: str, salida_params: dict[str, Any]) -> int:
    """Garantiza que el bloque del sign-flip nulo sea >= horizonte de la salida (evita sesgo)."""
    if salida_id == "SAL_SEMANAL_VIERNES":
        return 5
    if salida_id == "SAL_HORIZONTE_FIJO_N_BARRAS" and int(salida_params.get("barras", 4)) >= 24:
        return 5
    if salida_id in ("SAL_SL_TP_ATR_DIR", "SAL_TRAILING_ATR_DIR") and int(salida_params.get("max_barras", 24)) >= 24:
        return 5
    return 1


def _reconstruir_senal_desde_firma(datos, firma: str) -> np.ndarray:
    """Reconstruye el vector int8 de señales [T] para la parte `ctx|gat` de una firma."""
    partes = firma.split("|")
    if len(partes) < 2:
        return np.zeros(datos.n, dtype=np.int8)

    def _parse(bloque_tag: str) -> tuple[str, dict[str, Any]]:
        if "(" not in bloque_tag:
            return bloque_tag, {}
        bid, resto = bloque_tag.split("(", 1)
        resto = resto.rstrip(")")
        params: dict[str, Any] = {}
        for item in resto.split(","):
            if "=" not in item:
                continue
            k, v = item.split("=", 1)
            try:
                val: Any = int(v)
            except ValueError:
                try:
                    val = float(v)
                except ValueError:
                    val = v
            params[k.strip()] = val
        return bid.strip(), params

    cid, c_params = _parse(partes[0])
    gid, g_params = _parse(partes[1])
    c_mask = np.asarray(REGISTRO_CONTEXTOS[cid](datos, c_params), dtype=bool)
    g_sig = np.asarray(REGISTRO_GATILLOS[gid](datos, g_params), dtype=np.int8)
    return np.where(c_mask, g_sig, 0).astype(np.int8)


def _aplicar_fdr_bh(resultados: list[Any]) -> list[Any]:
    """Aplica corrección Benjamini-Hochberg por tasa de descubrimiento falso sobre `p_valor`."""
    m = len(resultados)
    if m == 0:
        return []
    orden = sorted(range(m), key=lambda i: resultados[i].p_valor)
    qs = [1.0] * m
    acum_min = 1.0
    for rank_inv in range(m - 1, -1, -1):
        idx = orden[rank_inv]
        p = float(resultados[idx].p_valor)
        cand = min(1.0, (m * p) / float(rank_inv + 1))
        if cand < acum_min:
            acum_min = cand
        qs[idx] = acum_min
    return [replace(r, q_fdr=float(qs[i])) for i, r in enumerate(resultados)]


def _escribir_markdown(resumen: dict[str, Any], out_md: Path) -> None:
    lineas = [
        f"# Mini-Builder Kaggle — {resumen['fuente']} ({resumen['freq']}, solo DESC)",
        "",
        f"- Rango DESC: `{resumen['fecha_ini']} .. {resumen['fecha_fin']}` | Días hábiles DESC: `{resumen['n_dias_desc']}` | Barras: `{resumen['n_barras']}` | Cross-asset: `{resumen['cross_asset']}`",
        f"- Fricción: `{resumen['friccion']}` pts | Nulos (`{resumen['modo_nulo']}`): `{resumen['n_nulos']}` | Tiempo: `{resumen['duracion_s']:.1f} s`",
        f"- Combinaciones Fase 1: `{resumen['total_fase1']}` | Sobrevivientes (`t >= {resumen['t_min']}`, `delta_t >= {resumen['delta_t_min']}`, `pctl >= {resumen['pctl_min']:.2f}`, `q_fdr <= {resumen['q_fdr_max']:.2f}`, `ops/mes >= {resumen['ops_mes_min']}`): `{resumen['n_sobrevivientes']}`",
        "",
        "## Top mecanismos (Fase 1 norm ATR vs nulo con tendencia + FDR + Fase 2 en R)",
        "| Firma | t_atr | t_max_nulo | delta_t | pctl_nulo | q_fdr | ops/mes | Estado | F2 SL/TP R (n / t / MaxDD) | F2 Trail R (n / t / MaxDD) |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: | ---: |",
    ]
    for fila in resumen["top_mecanismos"]:
        f2_sl = fila.get("fase2_sltp", {})
        f2_tr = fila.get("fase2_trail", {})
        s_sl = (
            f"{f2_sl.get('pnl_R', 0.0):+.1f}R ({f2_sl.get('n_trades', 0)} / t={f2_sl.get('t_trade', 0.0):+.2f} / DD={f2_sl.get('max_dd_R', 0.0):.1f}R)"
            if f2_sl
            else "—"
        )
        s_tr = (
            f"{f2_tr.get('pnl_R', 0.0):+.1f}R ({f2_tr.get('n_trades', 0)} / t={f2_tr.get('t_trade', 0.0):+.2f} / DD={f2_tr.get('max_dd_R', 0.0):.1f}R)"
            if f2_tr
            else "—"
        )
        lineas.append(
            f"| `{fila['firma']}` | {fila['t_real']:+.2f} | {fila['t_max_nulo']:+.2f} | **{fila['delta_t']:+.2f}** | "
            f"{fila['pctl_nulo']:.2f} | {fila['q_fdr']:.3f} | {fila['ops_mes']:.1f} | `{fila['estado']}` | {s_sl} | {s_tr} |"
        )
    out_md.write_text("\n".join(lineas) + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--fuente", default=os.environ.get("MINI_FUENTE", ""), help="Ej: M1NT8:NQ (historia larga) o vacío para --inst")
    ap.add_argument("--inst", default=os.environ.get("MINI_INST", "NQ"))
    ap.add_argument("--start", default=os.environ.get("MINI_START", "2008-01-02"))
    ap.add_argument("--end", default=os.environ.get("MINI_END", "2025-07-31"))
    ap.add_argument("--freq", default=os.environ.get("MINI_FREQ", "1h"))
    ap.add_argument("--csv", type=Path, default=None, help="CSV/Parquet local opcional")
    ap.add_argument("--friccion", type=float, default=None)
    ap.add_argument("--catalogo", type=Path, default=Path(os.environ.get("MINI_CATALOGO", str(CATALOGO_DEFECTO))))
    ap.add_argument("--activos", default=os.environ.get("MINI_ACTIVOS", ""), help="Lista separada por comas de bloques ON")
    ap.add_argument("--nulos", type=int, default=int(os.environ.get("MINI_NULOS", "20")))
    ap.add_argument("--t-min", type=float, default=1.5)
    ap.add_argument("--delta-t-min", type=float, default=0.5)
    ap.add_argument("--pctl-min", type=float, default=0.90)
    ap.add_argument("--q-fdr-max", type=float, default=0.10)
    ap.add_argument("--ops-mes-min", type=float, default=2.0)
    ap.add_argument("--rho-max", type=float, default=0.20)
    ap.add_argument("--min-trades-f2", type=int, default=30)
    ap.add_argument("--top-fase2", type=int, default=20)
    ap.add_argument("--max-hipotesis", type=int, default=MAX_HIPOTESIS,
                    help="Más combinaciones que esto = exploración masiva: no nomina candidatas (F-MINI-BUILDER-GRILLA-MASIVA-NQ-SIN-EXCESO)")
    ap.add_argument("--corrida-nula", type=int, default=None, help="Semilla para correr el motor sobre serie sintética por bloques de días")
    ap.add_argument("--sin-gpu", action="store_true")
    default_out = "/kaggle/working" if Path("/kaggle/working").exists() else str(ROOT / "docs" / "research" / "mini_builder_local")
    ap.add_argument("--out-dir", type=Path, default=Path(os.environ.get("MINI_OUT_DIR", default_out)))
    args = ap.parse_args(argv)

    t0 = time.time()
    fuente_etq = args.fuente.strip() or args.inst
    if args.csv is not None:
        df = pd.read_parquet(args.csv) if args.csv.suffix.lower() == ".parquet" else pd.read_csv(args.csv)
        datos = construir_datos_desde_df(df, freq=args.freq, solo_desc=True)
        fric = float(args.friccion) if args.friccion is not None else friccion_canonica(args.inst)
    elif args.fuente.upper().startswith("M1NT8:"):
        sym = args.fuente.split(":", 1)[1].strip().upper()
        datos, fric_auto = cargar_desde_m1nt8(sym, start=args.start, end=args.end, freq=args.freq)
        fric = float(args.friccion) if args.friccion is not None else fric_auto
    else:
        datos, fric_auto = cargar_desde_edgelab_data(args.inst, args.start, args.end, freq=args.freq)
        fric = float(args.friccion) if args.friccion is not None else fric_auto

    if args.corrida_nula is not None:
        datos = generar_precio_nulo_bloques_dias(datos, seed=int(args.corrida_nula))

    activos = {x.strip() for x in args.activos.split(",") if x.strip()} if args.activos.strip() else None
    cat = cargar_catalogo(args.catalogo)
    barras_mes = BARRAS_POR_MES_FREQ.get(args.freq, 440.0)

    todos_f1 = []
    salidas_gpu = [b for b in cat["salidas"] if b.get("fase_compatible") == "gpu_matricial" and (activos is None or b["id"] in activos)]
    if not salidas_gpu:
        salidas_gpu = [b for b in cat["salidas"] if b.get("fase_compatible") == "gpu_matricial"]

    for sb in salidas_gpu:
        sid = sb["id"]
        for s_params in compositor.expandir_celdas(sb.get("parametros")):
            sal_info = REGISTRO_SALIDAS[sid](datos, s_params, fric)
            blq = _bloque_dias_salida(sid, s_params)
            nulos_NT = generar_nulos_con_tendencia(
                sal_info["retornos_brutos"], datos.timestamps, n_nulos=args.nulos, bloque_dias=blq
            )
            nulos_corto_NT = (generar_nulos_con_tendencia(sal_info["retornos_corto"], datos.timestamps, n_nulos=args.nulos, bloque_dias=blq)
                              if "retornos_corto" in sal_info else None)
            res = compositor.ejecutar_fase1(
                datos,
                args.catalogo,
                salida_id=sid,
                salida_params=s_params,
                friccion=fric,
                activos=activos,
                nulos_retornos_NT=nulos_NT,
                nulos_retornos_corto_NT=nulos_corto_NT,
                barras_por_mes=barras_mes,
                usar_gpu=not args.sin_gpu,
            )
            todos_f1.extend(res)

    todos_f1 = _aplicar_fdr_bh(todos_f1)
    todos_f1.sort(key=lambda r: (r.pctl_nulo, r.delta_t, r.t_real), reverse=True)
    sobrevivientes = [
        r for r in todos_f1
        if r.t_real >= args.t_min
        and r.delta_t >= args.delta_t_min
        and r.pctl_nulo >= args.pctl_min
        and r.q_fdr <= args.q_fdr_max
        and r.ops_mes >= args.ops_mes_min
        and abs(r.rho_canasta) <= args.rho_max
    ]
    exploracion_masiva = len(todos_f1) > args.max_hipotesis
    if exploracion_masiva:
        sobrevivientes = []                                   # sólo diagnóstico: no se nomina nada con más de MAX_HIPOTESIS pruebas
    a_evaluar_f2 = sobrevivientes[: args.top_fase2] if sobrevivientes else todos_f1[: min(args.top_fase2, len(todos_f1))]
    sobrev_f1_set = {r.firma for r in sobrevivientes}

    top_filas: list[dict[str, Any]] = []
    if a_evaluar_f2:
        senales_cols = [_reconstruir_senal_desde_firma(datos, r.firma) for r in a_evaluar_f2]
        S_top = np.column_stack(senales_cols).astype(np.int8)
        atr20 = datos.atr(20)
        f2_sl = fase2_cpu_numba.simular_estado_cpu(
            datos.open, datos.high, datos.low, datos.close, atr20, S_top,
            sl_atr=1.5, tp_atr=3.0, max_barras=24, friccion=fric, trail_atr=0.0,
        )
        f2_tr = fase2_cpu_numba.simular_estado_cpu(
            datos.open, datos.high, datos.low, datos.close, atr20, S_top,
            sl_atr=2.0, tp_atr=0.0, max_barras=48, friccion=fric, trail_atr=2.0,
        )
        for i, r in enumerate(a_evaluar_f2):
            d = asdict(r)
            sl_dict = {
                "unidad": "R",
                "pnl_total": float(f2_sl["pnl_total"][i]),
                "pnl_R": float(f2_sl["pnl_R"][i]),
                "n_trades": int(f2_sl["n_trades"][i]),
                "t_trade": float(f2_sl["t_trade"][i]),
                "max_dd": float(f2_sl["max_dd"][i]),
                "max_dd_R": float(f2_sl["max_dd_R"][i]),
            }
            tr_dict = {
                "unidad": "R",
                "pnl_total": float(f2_tr["pnl_total"][i]),
                "pnl_R": float(f2_tr["pnl_R"][i]),
                "n_trades": int(f2_tr["n_trades"][i]),
                "t_trade": float(f2_tr["t_trade"][i]),
                "max_dd": float(f2_tr["max_dd"][i]),
                "max_dd_R": float(f2_tr["max_dd_R"][i]),
            }
            pasa_sl = sl_dict["n_trades"] >= args.min_trades_f2 and sl_dict["t_trade"] >= 1.5 and sl_dict["pnl_R"] > 0.0
            pasa_tr = tr_dict["n_trades"] >= args.min_trades_f2 and tr_dict["t_trade"] >= 1.5 and tr_dict["pnl_R"] > 0.0
            if r.firma not in sobrev_f1_set:
                d["estado"] = "SOLO_DIAGNOSTICO"
            elif pasa_sl or pasa_tr:
                d["estado"] = "CANDIDATO_F2_R"
            else:
                d["estado"] = "DESCARTADO_F2"
            d["fase2_sltp"] = sl_dict
            d["fase2_trail"] = tr_dict
            top_filas.append(d)

    args.out_dir.mkdir(parents=True, exist_ok=True)
    n_dias_desc = int(datos.timestamps.normalize().nunique())
    resumen = {
        "fuente": fuente_etq,
        "freq": args.freq,
        "fecha_ini": str(datos.timestamps[0].date()),
        "fecha_fin": str(datos.timestamps[-1].date()),
        "n_dias_desc": n_dias_desc,
        "n_barras": datos.n,
        "cross_asset": sorted(datos.cross_asset.keys()),
        "friccion": fric,
        "n_nulos": args.nulos,
        "modo_nulo": "circular_con_tendencia",
        "corrida_nula_seed": args.corrida_nula,
        "unidad_f2": "R",
        "t_min": args.t_min,
        "delta_t_min": args.delta_t_min,
        "pctl_min": args.pctl_min,
        "q_fdr_max": args.q_fdr_max,
        "ops_mes_min": args.ops_mes_min,
        "min_trades_f2": args.min_trades_f2,
        "rho_max": args.rho_max,
        "total_fase1": len(todos_f1),
        "n_sobrevivientes": len(sobrevivientes),
        "modo": "EXPLORACION_MASIVA_SOLO_DIAGNOSTICO" if exploracion_masiva else "HIPOTESIS_PREREGISTRADAS",
        "n_hipotesis": len(todos_f1),
        "max_hipotesis": args.max_hipotesis,
        "duracion_s": round(time.time() - t0, 2),
        "top_mecanismos": top_filas,
    }
    out_json = args.out_dir / "MINI_BUILDER_RESULTADOS.json"
    out_md = args.out_dir / "MINI_BUILDER_RESULTADOS.md"
    out_json.write_text(json.dumps(resumen, indent=2, ensure_ascii=False), encoding="utf-8")
    _escribir_markdown(resumen, out_md)
    print(f"escrito {out_json} ({len(todos_f1)} combos F1, {len(sobrevivientes)} sobrevivientes, {n_dias_desc} dias DESC)", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
