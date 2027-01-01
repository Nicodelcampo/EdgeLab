"""Radar de factores y datasets sin explorar (`python -m edgelab radar`).

Resume en una pantalla:
1. Top pistas vivas / en seguimiento (sin descartar nunca ideas rentables de baja frecuencia:
   se etiquetan como `BAJA_FREC_CAPITAL_PROPIO_O_CARTERA`).
2. Familias saturadas (`NO_REPETIR`) donde no conviene insistir igual.
3. Símbolos ya subidos a Kaggle (`config/kaggle_catalog.json`) con baja o nula cobertura.
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path
from typing import Any

from edgelab.research.kaggle_catalog import cargar_catalogo

ROOT = Path(__file__).resolve().parents[2]


def _cargar_factores(root: Path) -> list[dict[str, Any]]:
    p = root / "docs" / "research" / "FACTORES.jsonl"
    if not p.exists():
        return []
    return [json.loads(ln) for ln in p.read_text(encoding="utf-8").splitlines() if ln.strip()]


def _etiquetar_frecuencia(efecto: str, donde: str) -> str:
    txt = f"{efecto} {donde}".lower()
    if any(k in txt for k in ("1 op/mes", "1,6", "2,5", "~1 op", "12 ops/ano", "12 ops/año", "7 ops/ano", "7 ops/año", "0,65", "baja frecuencia", "eom")):
        return "BAJA_FREC_CAPITAL_PROPIO_O_CARTERA"
    return "FREC_MEDIA_O_NO_SPEC"


def construir_radar(*, cuenta: str | None = None, top: int = 8, root: Path | None = None) -> dict[str, Any]:
    base = Path(root) if root else ROOT
    factores = _cargar_factores(base)
    cat = cargar_catalogo(base)
    reemplazados = {f["reemplaza"] for f in factores if f.get("reemplaza")}
    vigentes = [f for f in factores if f.get("id") not in reemplazados]

    est_cnt = Counter(f.get("estado", "?") for f in vigentes)
    activas = [f for f in vigentes if f.get("estado") in ("CONFIRMADO", "PISTA_VIVA", "EN_SEGUIMIENTO")]

    # Ordenar por recencia y estado (CONFIRMADO > PISTA_VIVA > EN_SEGUIMIENTO)
    prio = {"CONFIRMADO": 3, "PISTA_VIVA": 2, "EN_SEGUIMIENTO": 1}
    if cuenta:
        ck = cuenta.lower()
        activas_ord = sorted(
            activas,
            key=lambda f: (
                1 if ck in (f.get("donde", "") + " " + f.get("siguiente", "") + " " + f.get("familia", "")).lower() else 0,
                prio.get(f.get("estado", ""), 0),
                f.get("fecha", ""),
            ),
            reverse=True,
        )
    else:
        activas_ord = sorted(activas, key=lambda f: (f.get("fecha", ""), prio.get(f.get("estado", ""), 0)), reverse=True)

    top_out = [
        {
            "id": f.get("id"),
            "fecha": f.get("fecha"),
            "estado": f.get("estado"),
            "familia": f.get("familia", "-"),
            "etiqueta": _etiquetar_frecuencia(f.get("efecto", ""), f.get("donde", "")),
            "resumen": str(f.get("factor", ""))[:110],
        }
        for f in activas_ord[:top]
    ]

    sat = Counter(f.get("familia", "sin_familia") for f in vigentes if f.get("estado") == "NO_REPETIR")
    familias_saturadas = [{"familia": k, "no_repetir": v} for k, v in sat.most_common(8)]

    texto_factores = " ".join((f.get("factor", "") + " " + f.get("donde", "")).upper() for f in vigentes)
    poco_explorados = []
    for sym, info in sorted(cat.get("simbolos", {}).items()):
        menciones = texto_factores.count(sym.upper())
        if menciones <= 2:
            poco_explorados.append({"simbolo": sym, "clase": info.get("clase"), "menciones_factores": menciones})

    return {
        "total_factores": len(factores),
        "vigentes": len(vigentes),
        "por_estado": dict(est_cnt),
        "top_pistas": top_out,
        "familias_saturadas": familias_saturadas,
        "simbolos_poco_explorados": poco_explorados[:15],
    }


def formatear_radar(r: dict[str, Any]) -> str:
    lines = [
        f"RADAR EDGELAB — {r['vigentes']} factores vigentes (total {r['total_factores']}) | {r['por_estado']}",
        "",
        "== Top pistas vigentes (baja frecuencia NO se descarta: etiqueta informativa) ==",
    ]
    for p in r["top_pistas"]:
        lines.append(f"  [{p['estado']}] {p['fecha']} {p['id']} ({p['familia']} | {p['etiqueta']})\n      {p['resumen']}")
    lines.append("\n== Familias saturadas (NO_REPETIR) ==")
    lines.append("  " + ", ".join(f"{x['familia']}={x['no_repetir']}" for x in r["familias_saturadas"]))
    lines.append("\n== Símbolos en Kaggle con <= 2 menciones en FACTORES ==")
    if r["simbolos_poco_explorados"]:
        lines.append("  " + ", ".join(f"{x['simbolo']}({x['clase']}:{x['menciones_factores']})" for x in r["simbolos_poco_explorados"]))
    else:
        lines.append("  (ninguno)")
    return "\n".join(lines)
