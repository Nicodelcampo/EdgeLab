#!/usr/bin/env python3
"""§3.4 — Emisor diario de boleta operativa para el Núcleo 3P (`IBKR + SGOV + Lighter/Binance`).

Uso:
  python tools/boleta_diaria_nucleo3p.py --capital 25000 --modo etf --fecha 2026-09-30
  python tools/boleta_diaria_nucleo3p.py --capital 100000 --modo futuros --fecha 2026-09-30
  python tools/boleta_diaria_nucleo3p.py --capital 100000 --vivo [--registrar]      # señal de hoy; nunca manda órdenes
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from edgelab.live_swing.senales import estado_senales_fecha  # noqa: E402
from edgelab.live_swing.sizing_boleta import construir_boleta_nucleo3p, formatear_boleta_md  # noqa: E402

PAPEL = ROOT / "docs" / "forward" / "PAPEL_NUCLEO3P.jsonl"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Emite boleta operativa diaria del Núcleo 3P.")
    ap.add_argument("--capital", type=float, required=True, help="Capital total en USD")
    ap.add_argument("--modo", choices=("etf", "futuros"), default="etf")
    ap.add_argument("--fecha", default="", help="YYYY-MM-DD (<= 2026-09-30 para prueba en seco; con --vivo, hoy o los 4 días previos)")
    ap.add_argument("--vivo", action="store_true", help="Lee precios de estos días sólo para la señal (AMENDMENT_BOLETA-VIVA_2026-12-24)")
    ap.add_argument("--registrar", action="store_true", help="Con --vivo, anota el día en docs/forward/PAPEL_NUCLEO3P.jsonl")
    ap.add_argument("--incluir-ibs11", action="store_true", help="Incluye blend 50/50 con IBS_U20_SECTORES_11ETF en modo etf")
    ap.add_argument("--incluir-cripto-taker", action="store_true", help="Lista XS_TAKER_FLOW_7D_DB en papel (pista, peso 0)")
    ap.add_argument("--nucleo-3p-plus", action="store_true", help="Núcleo 3P + IBS_11ETF, con CRIPTO_TAKER_7D sólo en papel (peso 0)")
    ap.add_argument("--out-md", default="", help="Ruta opcional para guardar la boleta en Markdown")
    ap.add_argument("--out-json", default="", help="Ruta opcional para guardar la boleta en JSON")
    args = ap.parse_args(argv)

    extras = args.incluir_ibs11 or args.incluir_cripto_taker or args.nucleo_3p_plus
    if args.vivo:
        if extras: ap.error("--vivo sólo emite el Núcleo 3P, sin patas extra")
        from edgelab.live_swing import vivo
        sen = vivo.estado_vivo(dt.date.fromisoformat(args.fecha) if args.fecha else dt.datetime.now(dt.timezone.utc).date(), vivo.leer_papel(PAPEL))
    else:
        if not args.fecha or args.registrar: ap.error("sin --vivo hace falta --fecha y no se registra")
        sen = estado_senales_fecha(
            args.fecha,
            incluir_ibs11=args.incluir_ibs11 or args.nucleo_3p_plus,
            incluir_cripto_taker=args.incluir_cripto_taker or args.nucleo_3p_plus,
        )
    bol = construir_boleta_nucleo3p(args.capital, args.modo, sen)
    md = formatear_boleta_md(bol)
    print(md)
    if args.out_md:
        Path(args.out_md).write_text(md, encoding="utf-8")
    if args.out_json:
        Path(args.out_json).write_text(json.dumps(bol, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if args.registrar: print("Registro en papel:", "anotado" if vivo.registrar(PAPEL, vivo.fila_papel(sen)) else "ese día ya estaba")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
