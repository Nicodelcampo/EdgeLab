"""Cierre y auditoría automática de corridas exploratorias `DESC` (`python -m edgelab cerrar-desc`).

Verifica cero fugas post-2026-09-30 en metadatos, calcula BH-FDR sobre las celdas no-control,
chequea meseta vecina y opcionalmente escribe `AUDITORIA_DESC_AUTO.md` en la carpeta de la campaña.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from edgelab.sdk.cloud_kit import bh_fdr_desde_t, chequear_meseta

ROOT = Path(__file__).resolve().parents[2]
_CTRL_TAGS = ("CTRL", "PLACEBO", "INV_", "NON_EOM", "SWEEP_CONT", "MOM_EQUITY", "NO_SWEEP")


def _es_control(fila: dict[str, Any]) -> bool:
    texto = " ".join(
        str(fila.get(k, ""))
        for k in ("bloque", "grupo", "regla", "regimen", "gatillo", "mecanica")
    ).upper()
    return any(tag in texto for tag in _CTRL_TAGS)


def _extraer_filas(doc: dict[str, Any]) -> list[dict[str, Any]]:
    filas: list[dict[str, Any]] = []
    for key in ("rows", "baskets", "per_symbol"):
        val = doc.get(key)
        if isinstance(val, list):
            filas.extend(x for x in val if isinstance(x, dict))
    return filas


def _metrica_t(fila: dict[str, Any]) -> tuple[str, float | None, float | None]:
    # Soporta esquemas de Puntos 1-4 y binarias
    if isinstance(fila.get("LIM_FILLED"), dict):
        lf = fila["LIM_FILLED"]
        return "lim_net_bps", lf.get("net_bps"), lf.get("t_net")
    for mk, tk in (("net_bps", "t_net"), ("ev80_pct", "t_ev80"), ("ev90_pct", "t_ev90")):
        if mk in fila and tk in fila and fila.get(tk) is not None:
            return mk, fila.get(mk), fila.get(tk)
    return "n/a", None, None


def _etiqueta(fila: dict[str, Any]) -> str:
    partes = [str(fila.get(k)) for k in ("bloque", "simbolo", "evento", "grupo", "regimen", "regla", "gatillo") if fila.get(k)]
    if "lat_s" in fila:
        partes.append(f"lat={fila['lat_s']}s")
    if "h_s" in fila:
        partes.append(f"h={fila['h_s']}s")
    if "k_range" in fila:
        partes.append(f"k={fila['k_range']}")
    return " · ".join(partes) if partes else "fila"


def _chequear_fuga_fechas(doc: dict[str, Any]) -> list[str]:
    alertas: list[str] = []
    for sec in ("symbols_meta", "coverage"):
        val = doc.get(sec)
        if isinstance(val, list):
            for it in val:
                mx = it.get("max_ymd") or it.get("max")
                if mx and str(mx).replace("-", "") > "20260930":
                    alertas.append(f"{it.get('sym')}: fecha max {mx} > 2026-09-30")
        elif isinstance(val, dict):
            for sym, it in val.items():
                if isinstance(it, dict):
                    mx = it.get("max_ymd") or it.get("max")
                    if mx and str(mx).replace("-", "") > "20260930":
                        alertas.append(f"{sym}: fecha max {mx} > 2026-09-30")
    return alertas


def analizar_carpeta_desc(camp_dir: Path | str, *, top: int = 10, root: Path | None = None) -> dict[str, Any]:
    base = Path(root) if root else ROOT
    p_dir = Path(camp_dir)
    if not p_dir.is_absolute():
        cand = base / "docs" / "research" / p_dir
        p_dir = cand if cand.exists() else (base / p_dir)
    res_p = p_dir / "RESULTADOS.json"
    if not res_p.exists():
        raise FileNotFoundError(f"No se encontró {res_p}")
    doc = json.loads(res_p.read_text(encoding="utf-8"))
    alertas_fuga = _chequear_fuga_fechas(doc)
    raw = _extraer_filas(doc)
    no_ctrl = [f for f in raw if not _es_control(f)]
    t_list: list[float] = []
    enr: list[dict[str, Any]] = []
    for f in no_ctrl:
        mk, mv, tv = _metrica_t(f)
        if tv is None:
            continue
        t_list.append(float(tv))
        enr.append({"label": _etiqueta(f), "metrica": mk, "valor": mv, "t": float(tv), "n": f.get("n") or f.get("n_filled")})
    qs = bh_fdr_desde_t(t_list, two_sided=True)
    for item, q in zip(enr, qs):
        item["q_bh"] = q
    enr_ord = sorted(enr, key=lambda x: x["t"], reverse=True)
    top_items = enr_ord[:top]
    pasan_bh10 = [x for x in enr_ord if x["q_bh"] <= 0.10 and x["t"] > 0]
    meseta_top = chequear_meseta([x["valor"] for x in top_items[:5] if x["valor"] is not None])
    return {
        "carpeta": p_dir.name,
        "corte_declarado": doc.get("corte_estricto", ""),
        "alertas_fuga": alertas_fuga,
        "total_filas": len(raw),
        "filas_no_control_con_t": len(enr),
        "pasan_bh_q10_pos": len(pasan_bh10),
        "meseta_top5": meseta_top,
        "top": top_items,
    }


def formatear_markdown(rep: dict[str, Any]) -> str:
    lines = [
        f"# Auditoría automática DESC — `{rep['carpeta']}`",
        "",
        f"- **Corte declarado:** `{rep['corte_declarado']}`",
        f"- **Alertas de fuga (`> 2026-09-30`):** `{len(rep['alertas_fuga'])}` " + (f"({'; '.join(rep['alertas_fuga'])})" if rep["alertas_fuga"] else "(OK)"),
        f"- **Filas totales / no-control con `t`:** `{rep['total_filas']} / {rep['filas_no_control_con_t']}`",
        f"- **Celdas positivas que pasan BH-FDR (`q <= 0,10`):** **`{rep['pasan_bh_q10_pos']}`**",
        f"- **Meseta top-5:** `{rep['meseta_top5']}`",
        "",
        "| # | Celda | Métrica | Valor | `t` | `q_BH` | `n` |",
        "|---:|---|---|---:|---:|---:|---:|",
    ]
    for i, it in enumerate(rep["top"], 1):
        lines.append(f"| {i} | `{it['label']}` | `{it['metrica']}` | `{it['valor']}` | `{it['t']:+.3f}` | `{it['q_bh']:.4f}` | `{it['n']}` |")
    return "\n".join(lines) + "\n"
