"""CLI transaccional unificado de EdgeLab (`python -m edgelab`).

Subcomandos:
  - `doctor-datos`   Audita disponibilidad de datasets locales sin tocar rutas selladas.
  - `nueva-campana`  Consulta antecedentes y crea `PREREGISTRO.md` validado.
  - `bloquear`       Valida, commitea aislado y registra pruebas (global o `--shard`).
  - `auditar`        Corre diagnóstico forense rápido sobre CSV/JSON de resultados.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from edgelab.research import diagnostico_grilla as DG
from edgelab.research.memoria_activa import detectar_colisiones
from edgelab.sdk.cartera import estres_episodios_mensual
from edgelab.sdk.datos import inventario_datos
from edgelab.sdk.gobernanza import bloquear_campana, plantilla_preregistro, verificar_preregistro

ROOT = Path(__file__).resolve().parents[1]


def cmd_doctor_datos(as_json: bool = False) -> int:
    items = inventario_datos(ROOT)
    if as_json:
        print(json.dumps(items, indent=2, ensure_ascii=False))
        return 0
    print(f"{'ID':30} | {'EXISTE':6} | {'ITEMS':6} | {'ACCESO':28} | RUTA")
    print("-" * 110)
    for it in items:
        c = "-" if it["conteo_elementos"] is None else str(it["conteo_elementos"])
        print(f"{it['id'][:30]:30} | {str(it['existe']):6} | {c:6} | {it['acceso_agente'][:28]:28} | {it['ruta']}")
    return 0


def cmd_nueva_campana(camp_id: str, familia: str, idea: str, n_pruebas: int = 1) -> int:
    carpeta = ROOT / "docs" / "research" / camp_id
    carpeta.mkdir(parents=True, exist_ok=True)
    prereg = carpeta / "PREREGISTRO.md"
    if prereg.exists():
        raise SystemExit(f"Ya existe {prereg}")

    col = detectar_colisiones(idea, familia=familia, root=ROOT)
    no_rep = ", ".join(x["id"] for x in col.get("colisiones_no_repetir", [])[:5]) or "ninguno directo"
    inv = ", ".join(col.get("nodos_invalidados", [])[:5]) or "ninguna"

    txt = plantilla_preregistro(
        titulo=f"{camp_id} (`{familia}`, `{n_pruebas}` pruebas)",
        fecha="2026-12-14",
        etapa="EF2/EF3 (`DESC` y `REP` de A5; `HOLDOUT` y `TERMINAL >= 2026-10-01` sellados).",
        antecedentes=f"`memoria_activa`: NO_REPETIR=[{no_rep}]; nodos_invalidados=[{inv}].",
        potencia_previa="por completar con estimación `potencia_lapiz` antes de bloquear (`DESC+REP`, ≥ 60 ops).",
        justificacion_economica=idea,
        como_refutarse="si en DESC o REP rinde neto <= 0, se anula bajo costo adverso o no supera su placebo de momento.",
        pregunta_1=f"serie neta mensual en DESC y REP con BH (q = 0,10) sobre {n_pruebas} pruebas.",
        pregunta_2="exceso frente a placebo de momento (B = 400) y contribución marginal sobre la cartera vigente.",
        frecuencia="declarar ops/mes esperadas y reporte de R/mes antes de correr.",
        root=ROOT,
    )
    prereg.write_text(txt, encoding="utf-8")
    errs = verificar_preregistro(prereg, exigir_commit=False, root=ROOT)
    print(f"creado {prereg.relative_to(ROOT).as_posix()} (errs={errs})")
    return 1 if errs else 0


def cmd_bloquear(camp_id: str, familia: str, n_pruebas: int, shard: bool = False) -> int:
    rel = f"docs/research/{camp_id}/PREREGISTRO.md"
    dest = bloquear_campana(camp_id, familia, n_pruebas, rel, shard=shard, root=ROOT)
    print(f"bloqueado {camp_id} -> {dest}")
    return 0


def cmd_auditar(ruta: str) -> int:
    p = Path(ruta)
    if not p.is_absolute():
        p = ROOT / p
    if not p.exists():
        raise SystemExit(f"Archivo inexistente: {p}")
    if p.suffix == ".json":
        data: Any = json.loads(p.read_text(encoding="utf-8"))
        print(json.dumps(data, indent=2, ensure_ascii=False)[:1500])
        return 0
    df = pd.read_csv(p)
    col_r = "R" if "R" in df.columns else ("r_neto" if "r_neto" in df.columns else df.select_dtypes(include=[np.number]).columns[-1])
    col_m = "mes" if "mes" in df.columns else "entrada"
    df_ep = pd.DataFrame({"R": df[col_r].astype(float), "mes": (df[col_m].astype(int) // 100 if col_m == "entrada" else df[col_m]).astype(str)})
    ep = DG.episodios(df_ep, valor="R", mes="mes")
    s_m = df_ep.groupby("mes")["R"].sum()
    print(ep["linea"])
    print(json.dumps(estres_episodios_mensual(s_m), indent=2))
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m edgelab", description="CLI transaccional unificado de EdgeLab.")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_doc = sub.add_parser("doctor-datos", help="Audita datasets locales sin tocar sellados.")
    p_doc.add_argument("--json", action="store_true")

    p_nc = sub.add_parser("nueva-campana", help="Genera PREREGISTRO.md validado con antecedentes.")
    p_nc.add_argument("camp_id")
    p_nc.add_argument("--familia", required=True)
    p_nc.add_argument("--idea", required=True)
    p_nc.add_argument("--n-pruebas", type=int, default=1)

    p_blq = sub.add_parser("bloquear", help="Valida, commitea y registra pruebas (global o shard).")
    p_blq.add_argument("camp_id")
    p_blq.add_argument("--familia", required=True)
    p_blq.add_argument("--n-pruebas", type=int, default=1)
    p_blq.add_argument("--shard", action="store_true")

    p_aud = sub.add_parser("auditar", help="Diagnóstico forense de episodios y Sharpe sobre CSV/JSON.")
    p_aud.add_argument("ruta")

    p_rec = sub.add_parser("recursos", help="Mapa vivo de SDK, datasets, condiciones y ejecutores.")
    p_rec.add_argument("--json", action="store_true")

    args = ap.parse_args(argv)
    if args.cmd == "doctor-datos":
        return cmd_doctor_datos(as_json=args.json)
    if args.cmd == "nueva-campana":
        return cmd_nueva_campana(args.camp_id, args.familia, args.idea, args.n_pruebas)
    if args.cmd == "bloquear":
        return cmd_bloquear(args.camp_id, args.familia, args.n_pruebas, shard=args.shard)
    if args.cmd == "auditar":
        return cmd_auditar(args.ruta)
    if args.cmd == "recursos":
        from edgelab.research import catalogo_condiciones as CC
        datos = {
            "sdk": ["datos", "indicadores", "costos_swap", "stats", "cartera", "gobernanza"],
            "datasets": inventario_datos(ROOT),
            "condiciones_base": len(CC.CONDICIONES),
            "condiciones_perfil_rvol": list(CC.CONDICIONES_PERFIL_RVOL),
            "directorio_md": "docs/RECURSOS_EDGELAB.md",
        }
        if args.json:
            print(json.dumps(datos, indent=2, ensure_ascii=False))
        else:
            print("SDK: edgelab.sdk.{" + ",".join(datos["sdk"]) + "}")
            print(f"Datasets declarados: {len(datos['datasets'])} | Condiciones: {datos['condiciones_base']} + {len(datos['condiciones_perfil_rvol'])} perfil/RVOL")
            print("Directorio completo: docs/RECURSOS_EDGELAB.md | Quickstart: docs/SDK_QUICKSTART.md")
        return 0
    return 2
