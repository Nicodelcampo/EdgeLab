#!/usr/bin/env python3
"""Runner extremo-a-extremo del Mini-Builder Kaggle (Fase 1 GPU + 5 Nulos -> Fase 2 CPU Numba).

Uso local (smoke test sobre CSV/Parquet):
  python tools/kaggle_mini_builder/run_kaggle_mini_builder.py --csv ruta.csv --out-dir salida

Uso en Kaggle (vía tools/kaggle_launch.py --gpu --env MINI_INST=MNQ --env MINI_FREQ=1h):
  python tools/kaggle_mini_builder/run_kaggle_mini_builder.py --inst MNQ --start 2012-02-01 --end 2026-09-29
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from dataclasses import asdict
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
    construir_datos_desde_df,
    friccion_canonica,
    generar_nulos_retornos_barras,
)

CATALOGO_DEFECTO = ROOT / "config" / "mini_builder" / "catalogo_bloques.json"
BARRAS_POR_MES_FREQ = {"1h": 440.0, "60min": 440.0, "15min": 1760.0, "5min": 5280.0, "1D": 21.0, "1d": 21.0}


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


def _escribir_markdown(resumen: dict[str, Any], out_md: Path) -> None:
    lineas = [
        f"# Mini-Builder Kaggle — {resumen['instrumento']} ({resumen['freq']}, solo DESC)",
        "",
        f"- Barras DESC: `{resumen['n_barras']}` | Fricción: `{resumen['friccion']}` | Nulos: `{resumen['n_nulos']}` | Tiempo: `{resumen['duracion_s']:.1f} s`",
        f"- Combinaciones Fase 1 evaluadas: `{resumen['total_fase1']}` | Sobrevivientes filtro (`lift >= {resumen['lift_min']}x`, `ops/mes >= {resumen['ops_mes_min']}`): `{resumen['n_sobrevivientes']}`",
        "",
        "## Top mecanismos (Fase 1 GPU + Fase 2 CPU Numba)",
        "| Firma | t_real | ops/mes | rho_canasta | t_max_nulo | Lift vs max | Estado | F2 SL/TP PnL (trades) | F2 Trail PnL (trades) |",
        "| --- | ---: | ---: | ---: | ---: | ---: | --- | ---: | ---: |",
    ]
    for fila in resumen["top_mecanismos"]:
        f2_sl = fila.get("fase2_sltp", {})
        f2_tr = fila.get("fase2_trail", {})
        s_sl = f"{f2_sl.get('pnl_total', 0.0):+.2f} ({f2_sl.get('n_trades', 0)})" if f2_sl else "—"
        s_tr = f"{f2_tr.get('pnl_total', 0.0):+.2f} ({f2_tr.get('n_trades', 0)})" if f2_tr else "—"
        lineas.append(
            f"| `{fila['firma']}` | {fila['t_real']:+.2f} | {fila['ops_mes']:.1f} | {fila['rho_canasta']:+.2f} | "
            f"{fila['t_max_nulo']:+.2f} | **{fila['lift_vs_max_nulo']:.2f}x** | `{fila['estado']}` | {s_sl} | {s_tr} |"
        )
    out_md.write_text("\n".join(lineas) + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--inst", default=os.environ.get("MINI_INST", "MNQ"))
    ap.add_argument("--start", default=os.environ.get("MINI_START", "2012-02-01"))
    ap.add_argument("--end", default=os.environ.get("MINI_END", "2026-09-29"))
    ap.add_argument("--freq", default=os.environ.get("MINI_FREQ", "1h"))
    ap.add_argument("--csv", type=Path, default=None, help="CSV/Parquet local opcional en vez de edgelab_data")
    ap.add_argument("--friccion", type=float, default=None)
    ap.add_argument("--catalogo", type=Path, default=Path(os.environ.get("MINI_CATALOGO", str(CATALOGO_DEFECTO))))
    ap.add_argument("--activos", default=os.environ.get("MINI_ACTIVOS", ""), help="Lista separada por comas de bloques ON")
    ap.add_argument("--nulos", type=int, default=int(os.environ.get("MINI_NULOS", "5")))
    ap.add_argument("--lift-min", type=float, default=2.0)
    ap.add_argument("--ops-mes-min", type=float, default=2.0)
    ap.add_argument("--rho-max", type=float, default=0.20)
    ap.add_argument("--top-fase2", type=int, default=20)
    ap.add_argument("--sin-gpu", action="store_true")
    default_out = "/kaggle/working" if Path("/kaggle/working").exists() else str(ROOT / "docs" / "research" / "mini_builder_local")
    ap.add_argument("--out-dir", type=Path, default=Path(os.environ.get("MINI_OUT_DIR", default_out)))
    args = ap.parse_args(argv)

    t0 = time.time()
    if args.csv is not None:
        df = pd.read_parquet(args.csv) if args.csv.suffix.lower() == ".parquet" else pd.read_csv(args.csv)
        datos = construir_datos_desde_df(df, freq=args.freq, solo_desc=True)
        fric = float(args.friccion) if args.friccion is not None else friccion_canonica(args.inst)
    else:
        datos, fric_auto = cargar_desde_edgelab_data(args.inst, args.start, args.end, freq=args.freq)
        fric = float(args.friccion) if args.friccion is not None else fric_auto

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
            nulos_NT = generar_nulos_retornos_barras(sal_info["retornos_brutos"], datos.timestamps, n_nulos=args.nulos)
            res = compositor.ejecutar_fase1(
                datos,
                args.catalogo,
                salida_id=sid,
                salida_params=s_params,
                friccion=fric,
                activos=activos,
                nulos_retornos_NT=nulos_NT,
                barras_por_mes=barras_mes,
                usar_gpu=not args.sin_gpu,
            )
            todos_f1.extend(res)

    todos_f1.sort(key=lambda r: (r.lift_vs_max_nulo, r.t_real), reverse=True)
    sobrevivientes = [
        r for r in todos_f1
        if r.lift_vs_max_nulo >= args.lift_min and r.ops_mes >= args.ops_mes_min and abs(r.rho_canasta) <= args.rho_max
    ]
    a_evaluar_f2 = sobrevivientes[: args.top_fase2] if sobrevivientes else todos_f1[: min(args.top_fase2, len(todos_f1))]
    estado_default = "CANDIDATO_F1" if sobrevivientes else "SOLO_DIAGNOSTICO"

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
            d["estado"] = estado_default
            d["fase2_sltp"] = {"pnl_total": float(f2_sl["pnl_total"][i]), "n_trades": int(f2_sl["n_trades"][i])}
            d["fase2_trail"] = {"pnl_total": float(f2_tr["pnl_total"][i]), "n_trades": int(f2_tr["n_trades"][i])}
            top_filas.append(d)

    args.out_dir.mkdir(parents=True, exist_ok=True)
    resumen = {
        "instrumento": args.inst,
        "freq": args.freq,
        "n_barras": datos.n,
        "friccion": fric,
        "n_nulos": args.nulos,
        "lift_min": args.lift_min,
        "ops_mes_min": args.ops_mes_min,
        "rho_max": args.rho_max,
        "total_fase1": len(todos_f1),
        "n_sobrevivientes": len(sobrevivientes),
        "duracion_s": round(time.time() - t0, 2),
        "top_mecanismos": top_filas,
    }
    out_json = args.out_dir / "MINI_BUILDER_RESULTADOS.json"
    out_md = args.out_dir / "MINI_BUILDER_RESULTADOS.md"
    out_json.write_text(json.dumps(resumen, indent=2, ensure_ascii=False), encoding="utf-8")
    _escribir_markdown(resumen, out_md)
    print(f"escrito {out_json} ({len(todos_f1)} combos F1, {len(sobrevivientes)} sobrevivientes)", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
