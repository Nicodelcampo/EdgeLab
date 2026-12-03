#!/usr/bin/env python3
"""CLI del Calibrador Histórico de Canastas por Nivel de Confianza (V3).

Uso:
  python tools/calibrar_confianza_v3.py correr
  python tools/calibrar_confianza_v3.py evaluar --t 2.2 --ret2x 0.72 --anios-pos 0.65 --tf H1 --arq TREND_BO --m 8 --neff 6
  python tools/calibrar_confianza_v3.py resumen
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from edgelab.metasimu import confianza_v3 as V3  # noqa: E402
from tools.registro_global import exigir_contada  # noqa: E402


def cmd_correr() -> int:
    exigir_contada(V3.PRE_PATH)
    res = V3.ejecutar_calibracion_v3()
    V3.CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
    V3.CONFIG_PATH.write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    V3.OUT_DIR.mkdir(parents=True, exist_ok=True)
    (V3.OUT_DIR / "RESULTADO.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    (V3.OUT_DIR / "RESULTADO.md").write_text(V3.generar_markdown(res), encoding="utf-8")
    print("escrito", V3.CONFIG_PATH.relative_to(ROOT))
    print("escrito", (V3.OUT_DIR / "RESULTADO.md").relative_to(ROOT))
    print(V3.resumen_linea(res))
    return 0


def cmd_evaluar(args: argparse.Namespace) -> int:
    out = V3.evaluar_candidata(
        t_is=args.t,
        retencion_2x=args.ret2x,
        pct_anios_pos=args.anios_pos,
        timeframe=args.tf,
        archetype=args.arq,
        fric_r=args.fric,
        t_reciente=args.t_rec,
        multiasset_pass_rate=args.multi_rate,
        n_assets_rule=args.n_assets,
        m_pruebas=args.m,
        n_eff_actual=args.neff,
    )
    print(json.dumps(out, indent=2, ensure_ascii=False))
    return 0


def cmd_resumen() -> int:
    print(V3.resumen_linea())
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Calibrador Histórico de Confianza V3")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("correr", help="Corre la calibración sobre universo_v2.npz (DESC+REP)")
    sub.add_parser("resumen", help="Imprime el resumen vigente de calibración V3")
    ev = sub.add_parser("evaluar", help="Evalúa una estrategia contra las bandas V3")
    ev.add_argument("--t", type=float, required=True, help="t-stat IS neto (1x)")
    ev.add_argument("--ret2x", type=float, default=0.65, help="Retención a fricción 2x (Sh_2x / Sh_1x)")
    ev.add_argument("--anios-pos", type=float, default=0.60, help="Fracción de años positivos (0..1)")
    ev.add_argument("--tf", default="H1", choices=("D1", "H1"), help="Timeframe equivalente")
    ev.add_argument("--arq", default="TREND_BO", help="Arquetipo (TREND_BO, MEAN_REV, VOL_REGIME, CALENDAR_SESS, CROSS_ASSET)")
    ev.add_argument("--fric", type=float, default=0.04, help="Fricción relativa en R")
    ev.add_argument("--t-rec", type=float, default=None, help="t-stat tramo reciente (opcional)")
    ev.add_argument("--multi-rate", type=float, default=0.5, help="Tasa de pase entre activos (0..1)")
    ev.add_argument("--n-assets", type=int, default=1, help="Cantidad de activos evaluados para la regla")
    ev.add_argument("--m", type=int, default=1, help="Presión de búsqueda M_efectivo (celdas/pruebas)")
    ev.add_argument("--neff", type=float, default=1.0, help="N_eff actual de la cartera")

    args = p.parse_args(argv)
    if args.cmd == "correr":
        return cmd_correr()
    if args.cmd == "resumen":
        return cmd_resumen()
    return cmd_evaluar(args)


if __name__ == "__main__":
    raise SystemExit(main())
