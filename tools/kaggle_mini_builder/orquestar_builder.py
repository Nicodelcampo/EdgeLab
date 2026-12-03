#!/usr/bin/env python3
"""Orquestador CLI del Mini-Builder Kaggle (validación de catálogo y dimensionamiento)."""
from __future__ import annotations

import argparse
import itertools
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.kaggle_mini_builder.contratos import cargar_catalogo, validar_catalogo  # noqa: E402

CATALOGO_DEFECTO = ROOT / "config" / "mini_builder" / "catalogo_bloques.json"


def _contar_celdas(bloque: dict) -> int:
    params = bloque.get("parametros") or {}
    if not params:
        return 1
    listas = [v if isinstance(v, list) else [v] for v in params.values()]
    return sum(1 for _ in itertools.product(*listas))


def cmd_validar(args: argparse.Namespace) -> int:
    ok, errores = validar_catalogo(args.catalogo)
    if ok:
        cat = cargar_catalogo(args.catalogo)
        print(
            json.dumps(
                {
                    "ok": True,
                    "estado": cat.get("estado"),
                    "contextos": len(cat.get("contextos", [])),
                    "gatillos": len(cat.get("gatillos", [])),
                    "salidas": len(cat.get("salidas", [])),
                    "lista_negra": len(cat.get("lista_negra", [])),
                },
                ensure_ascii=False,
            )
        )
        return 0
    for err in errores:
        print(f"ERROR: {err}", file=sys.stderr)
    return 1


def cmd_planear(args: argparse.Namespace) -> int:
    ok, errores = validar_catalogo(args.catalogo)
    if not ok:
        for err in errores:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1
    cat = cargar_catalogo(args.catalogo)
    n_ctx = sum(_contar_celdas(b) for b in cat["contextos"])
    n_gat = sum(_contar_celdas(b) for b in cat["gatillos"])
    n_sal_gpu = sum(_contar_celdas(b) for b in cat["salidas"] if b.get("fase_compatible") == "gpu_matricial")
    n_sal_cpu = sum(_contar_celdas(b) for b in cat["salidas"] if b.get("fase_compatible") == "cpu_numba")
    combos_gpu = n_ctx * n_gat * n_sal_gpu
    combos_cpu = n_ctx * n_gat * n_sal_cpu
    print(
        json.dumps(
            {
                "estado": cat.get("estado"),
                "celdas_contexto": n_ctx,
                "celdas_gatillo": n_gat,
                "celdas_salida_gpu": n_sal_gpu,
                "celdas_salida_cpu": n_sal_cpu,
                "combinaciones_fase1_gpu": combos_gpu,
                "combinaciones_fase2_cpu": combos_cpu,
                "n_nulos_min": cat.get("reglas", {}).get("n_nulos_min", 5),
            },
            indent=2,
            ensure_ascii=False,
        )
    )
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)

    for nombre, fn in (("validar", cmd_validar), ("planear", cmd_planear)):
        p = sub.add_parser(nombre)
        p.add_argument("--catalogo", type=Path, default=CATALOGO_DEFECTO)
        p.set_defaults(func=fn)

    args = ap.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
