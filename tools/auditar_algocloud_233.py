#!/usr/bin/env python3
"""Auditor completo de los 233 bloques AlgoCloud (CustomBlocksImport.xml y RandomGroupsImport.xml).

Parsea la estructura exacta XML (formulas recursivas, parametros por defecto, Shift=1 vs Shift=0,
dependencia de benchmark/chart2, grupos aleatorios) y genera el inventario JSON + informe tecnico
AUDITORIA_PROFUNDA_233_BLOQUES.md clasificando en Tiers segun leyes empiricas de EdgeLab.
"""
from __future__ import annotations

import argparse
import collections
import json
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_XML_DIR = Path(r"C:\StrategyQuantX145\user\extend\AlgoCloud Building Blocks")
OUT_DIR = ROOT / "docs/research/algocloud_233_bloques_20261206"

TIERS_POR_CATEGORIA: dict[str, tuple[str, str]] = {
    "SCORES": ("TIER_1_EXPLOTAR", "Rankings cross-sectional (Shift=1) ideales para Cripto PIT / rotación multi-activo."),
    "ENTRY_BO": ("TIER_1_EXPLOTAR", "Rupturas de rango/canal (Keltner, Donchian, InsideBar) alineadas con motor STOP K40."),
    "ENTRY_VOL": ("TIER_1_EXPLOTAR", "Compresión/expansión de volatilidad (NR7, WR7, ATR Expanding) con alta asimetría de colas."),
    "ORDERS": ("TIER_1_EXPLOTAR_PARCIAL", "Usar solo ORDERS STOP (KC/BB/High+ATR/Breakout) en futuros/FX; descartar ORDERS LIMIT por F-SELECCION-ADVERSA-PASIVA."),
    "FILTER_VOL": ("TIER_2_FILTRO_REGIMEN", "Filtros NATR / ATR/Close útiles como gates causales de volatilidad/squeeze."),
    "FILTER_TREND": ("TIER_2_FILTRO_REGIMEN", "Filtros EMA/KAMA/ADX útiles en niveles altos o cruzando contra benchmark."),
    "FILTER_SEAS": ("TIER_2_FILTRO_REGIMEN", "Turn of Month (ya validado en MetaSimu V3-T TOM); Nov-Apr / DoW son específicos de equities."),
    "ENTRY_TF": ("TIER_2_SEGUIMIENTO", "Seguimiento de tendencia clásico D1 (SAR, Aroon, TRIX, HH+HL); menor densidad STOP que ENTRY_BO."),
    "ENTRY_MOM": ("TIER_2_SEGUIMIENTO", "Condiciones binarias de momentum (LinRegSlope, 52wHigh, ROC accel); versiones continuas ya viven en SCORES."),
    "ENTRY_PB": ("TIER_3_PRECAUCION", "Pullbacks limitados; útiles sólo dentro de tendencia y evitando fills limit pasivos ciegos."),
    "FILTER_STOCK": ("TIER_3_DESCARTAR", "Supuestos específicos de equities/AWCloud (Min Price $5, Volume > Avg stock)."),
    "ENTRY_MR": ("TIER_3_DESCARTAR_PARCIAL", "Mean reversion de corto plazo: frágil a selección adversa pasiva salvo como factor rank (-RSI2) en universo líquido."),
    "ENTRY_CDL": ("TIER_3_DESCARTAR", "Patrones de vela discreta (18 bloques): sobreajustan ruido intrabarra sin prima estructural."),
    "EXIT_TREND": ("TIER_3_DESCARTAR", "Salidas discretas por cruce de indicador; inferiores a trailing/TP amplio STOP en SQX y MetaSimu."),
    "EXIT_MOM": ("TIER_3_DESCARTAR", "Salidas discretas de momentum: cortan ganadores prematuramente en sistemas breakout/trend."),
    "EXIT_MR": ("TIER_3_DESCARTAR", "Salidas MR (18 bloques): redundantes fuera de sistemas MR puros."),
    "EXIT_CDL": ("TIER_3_DESCARTAR", "Salidas por patrón de vela (12 bloques): ruido puro en H1/D1."),
    "EXIT_VOL": ("TIER_3_DESCARTAR", "Clímax de volumen como salida discreta; requiere calibración por instrumento."),
}


def _render_item(el: ET.Element, parent_params: dict[str, str] | None = None, depth: int = 0) -> tuple[str, list[int]]:
    """Convierte recursivamente un <Item> XML en formula legible + recolecta valores de Shift."""
    if depth > 12:
        return "...", []
    key = el.attrib.get("key", el.tag)
    pp = parent_params or {}
    params: dict[str, str] = {}
    for p in el.findall("Param"):
        pkey = p.attrib.get("key", "")
        pval_attr = (p.attrib.get("value") or "").strip()
        raw_val = (p.text or "").strip()
        if pval_attr.startswith("#") and pval_attr in pp:
            params[pkey] = pp[pval_attr]
        elif raw_val.startswith("#") and raw_val in pp:
            params[pkey] = pp[raw_val]
        elif raw_val and not raw_val.startswith("#"):
            params[pkey] = raw_val
        else:
            params[pkey] = p.attrib.get("defaultValue") or ""

    shifts: list[int] = []
    if "#Shift#" in params:
        try:
            shifts.append(int(float(params["#Shift#"])))
        except ValueError:
            pass

    blocks = el.findall("Block")
    sub_exprs: list[str] = []
    for b in blocks:
        bkey = b.attrib.get("key", "")
        b_items = b.findall("Item")
        if b_items:
            parts = []
            for sub in b_items:
                s_txt, s_sh = _render_item(sub, pp, depth + 1)
                parts.append(s_txt)
                shifts.extend(s_sh)
            sub_exprs.append(f"{bkey}:{' & '.join(parts)}" if bkey in ("#Left#", "#Right#") else " & ".join(parts))

    if key in ("AND", "OR") and sub_exprs:
        return f"({' ; '.join(sub_exprs)})", shifts
    if key in ("IsGreater", "IsLower", "IsGreaterOrEqual", "IsLowerOrEqual", "Plus", "Minus", "Multiplication", "Division"):
        ops = {
            "IsGreater": ">",
            "IsLower": "<",
            "IsGreaterOrEqual": ">=",
            "IsLowerOrEqual": "<=",
            "Plus": "+",
            "Minus": "-",
            "Multiplication": "*",
            "Division": "/",
        }
        left = next((s.split(":", 1)[1] for s in sub_exprs if s.startswith("#Left#:")), "?")
        right = next((s.split(":", 1)[1] for s in sub_exprs if s.startswith("#Right#:")), "?")
        return f"({left} {ops[key]} {right})", shifts
    if key == "Number":
        return str(params.get("#Number#", params.get("value", "N"))), shifts
    if key.startswith("talib_"):
        ind = key.replace("talib_", "")
        tp = params.get("#TimePeriod#") or params.get("#FastPeriod#") or ""
        if "#SlowPeriod#" in params:
            tp = f"{tp},{params['#SlowPeriod#']}"
        ch = f"C{params['#Chart#']}" if params.get("#Chart#", "0") != "0" else ""
        sh = f"[s{params['#Shift#']}]" if params.get("#Shift#", "1") != "1" else ""
        return f"{ind}({tp}{',' + ch if ch else ''}){sh}", shifts
    if key in ("Close", "High", "Low", "Open", "Volume"):
        ch = f"C{params['#Chart#']}" if params.get("#Chart#", "0") != "0" else ""
        sh = params.get("#Shift#", "1")
        return f"{key}[{ch + ',' if ch else ''}s{sh}]", shifts
    p_short = ",".join(f"{k}={v}" for k, v in params.items() if k not in ("#ComputedFrom#", "#Chart#") and v)
    return f"{key}({p_short})" + (f"[{';'.join(sub_exprs)}]" if sub_exprs else ""), shifts


def parsear_algocloud_xml(xml_dir: Path = DEFAULT_XML_DIR) -> dict:
    """Lee CustomBlocksImport.xml y RandomGroupsImport.xml y devuelve inventario completo."""
    cb_path = xml_dir / "CustomBlocksImport.xml"
    rg_path = xml_dir / "RandomGroupsImport.xml"
    if not cb_path.exists() or not rg_path.exists():
        raise FileNotFoundError(f"No existen XMLs de AlgoCloud en {xml_dir}")

    cb_root = ET.parse(cb_path).getroot()
    rg_root = ET.parse(rg_path).getroot()

    grupos_por_key: dict[str, list[str]] = collections.defaultdict(list)
    grupos_resumen = []
    for gr in rg_root.findall("Group"):
        gname = gr.attrib.get("name", "")
        gcat = gr.attrib.get("category", "")
        keys = [it.attrib.get("key", "") for it in gr.findall("Item") if it.attrib.get("key")]
        grupos_resumen.append({"category": gcat, "name": gname, "n_items": len(keys)})
        for k in keys:
            grupos_por_key[k].append(gname)

    bloques = []
    n_shift0 = 0
    for it in cb_root.findall("Item"):
        cat = it.attrib.get("category", "")
        name = it.attrib.get("name", "")
        key = it.attrib.get("key", "")
        help_txt = it.attrib.get("help", "")
        rt = it.attrib.get("returnType", "")
        btype = it.attrib.get("type", "")
        opp = it.attrib.get("oppositeBlockKey", "")
        params = {p.attrib.get("key", ""): p.attrib.get("defaultValue", "") for p in it.findall("Param")}
        contents = it.find("Contents")
        formula_parts = []
        shifts: list[int] = []
        if contents is not None:
            for c_it in contents.findall("Item"):
                f_str, sh_list = _render_item(c_it, params)
                formula_parts.append(f_str)
                shifts.extend(sh_list)
        if any(s == 0 for s in shifts):
            n_shift0 += 1
        tier, justif = TIERS_POR_CATEGORIA.get(cat, ("TIER_2_SEGUIMIENTO", "Sin clasificar"))
        if cat == "ORDERS" and "LIMIT" in " ".join(grupos_por_key.get(key, [])):
            tier = "TIER_3_DESCARTAR_PARCIAL"
        bloques.append({
            "name": name,
            "key": key,
            "category": cat,
            "return_type": rt,
            "type": btype,
            "opposite": opp,
            "help": help_txt,
            "formula": " & ".join(formula_parts),
            "shifts_detectados": sorted(set(shifts)),
            "uses_chart2": ("C1" in " ".join(formula_parts)) or (params.get("#Chart2#") == "1"),
            "params_default": params,
            "random_groups": grupos_por_key.get(key, []),
            "tier": tier,
            "evaluacion_edgelab": justif,
        })

    return {
        "n_bloques": len(bloques),
        "n_grupos": len(grupos_resumen),
        "n_con_shift0": n_shift0,
        "conteo_categorias": dict(collections.Counter(b["category"] for b in bloques).most_common()),
        "conteo_tiers": dict(collections.Counter(b["tier"] for b in bloques).most_common()),
        "bloques": bloques,
        "random_groups": grupos_resumen,
    }


def escribir_auditoria(inv: dict, out_dir: Path = OUT_DIR) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "INVENTARIO_233_BLOQUES.json").write_text(
        json.dumps(inv, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    by_cat: dict[str, list[dict]] = collections.defaultdict(list)
    for b in inv["bloques"]:
        by_cat[b["category"]].append(b)

    md = [
        "# Auditoría Profunda de los `233` Bloques AlgoCloud (2026-12-06)",
        "",
        f"Fuente inspeccionada: `{DEFAULT_XML_DIR}` (`{inv['n_bloques']}` bloques en `CustomBlocksImport.xml`, `{inv['n_grupos']}` grupos en `RandomGroupsImport.xml`).",
        "",
        f"> **Hallazgo crítico de causalidad (`Shift=0` en `{inv['n_con_shift0']}/{inv['n_bloques']}` bloques):** AlgoCloud (`strategyType=\"AWCloud\"`) mezcla `Close[0]/High[0]/Low[0]` con indicadores en `Shift=1` porque asume ejecución diaria EOD (cierre→siguiente apertura). **Regla obligatoria EdgeLab:** importar estos bloques en SQX intrabarra sin normalizar `Shift=0 → Shift=1` introduce look-ahead; toda traducción a Python/EdgeLab (`Cripto` o `MetaSimu`) fuerza desplazamiento estricto `t-1`.",
        "",
        "## 1. Veredicto Honesto por Tier y Categoría",
        "",
        "| Categoría | Cantidad | Tier EdgeLab | Diagnóstico de expectativa real |",
        "| :--- | :---: | :--- | :--- |",
    ]
    for cat, cnt in sorted(inv["conteo_categorias"].items()):
        tier, justif = TIERS_POR_CATEGORIA.get(cat, ("TIER_2", ""))
        md.append(f"| `{cat}` | `{cnt}` | `{tier}` | {justif} |")

    md.extend([
        "",
        "## 2. Tier 1 — Bloques de Mayor Expectativa y Fórmula Exacta",
        "",
        "### A. `SCORES (22)` — Factores continuos cross-sectional",
        "Todos operan como valores continuos comparables entre activos (`Shift=1`). Mapeo directo a Cripto PIT (`226` monedas) / ETFs / Futuros:",
        "",
        "| Bloque (`SCORES`) | Fórmula XML exacta | Parámetros default | Arquetipo / Comentario |",
        "| :--- | :--- | :--- | :--- |",
    ])
    for b in by_cat["SCORES"]:
        p = ", ".join(f"{k}={v}" for k, v in b["params_default"].items() if k != "#Chart1#")
        md.append(f"| **`{b['name']}`** | `{b['formula']}` | `{p or '-'}` | {b['help']} |")

    md.extend([
        "",
        "### B. `ENTRY_BO (6)` + `ENTRY_VOL (5)` + `ORDERS STOP (10)` — Ruptura estructural",
        "",
        "| Categoría | Bloque | Fórmula XML exacta |",
        "| :--- | :--- | :--- |",
    ])
    for cat in ("ENTRY_BO", "ENTRY_VOL", "ORDERS"):
        for b in by_cat[cat]:
            if cat == "ORDERS" and "LIMIT" in " ".join(b["random_groups"]):
                continue
            if cat == "ORDERS" and b["return_type"] == "number":
                continue
            md.append(f"| `{cat}` | **`{b['name']}`** | `{b['formula']}` |")

    md.extend([
        "",
        "## 3. Tier 2 y Tier 3 — Qué conservar como filtro y qué descartar",
        "",
        "- **Conservar como filtros causales (`TIER_2`):** `FILTER_VOL (4)` (`ATR/Close`, `NATR` como gate de volatilidad/squeeze), `lc Turn of Month` (`FILTER_SEAS`, mecanismo ya confirmado en MetaSimu V3-T `TOM`), y `FILTER_TREND (10)` sólo para desactivar shorts contra tendencia secular o cruzar contra benchmark BTC/SPY.",
        "- **Descartar (`TIER_3`, ~145/233 bloques):** `EXIT_TREND (21)`, `EXIT_MOM (14)`, `EXIT_MR (18)`, `EXIT_CDL (12)` (`65` salidas por indicador/vela que mutilan la asimetría derecha de breakouts), `ENTRY_CDL (18)` (velas discretas), `FILTER_STOCK (4)` (precio mínimo / volumen de acciones US) y la combinación `ENTRY_MR + ORDERS LIMIT` en ejecuciones pasivas por selección adversa (`F-SELECCION-ADVERSA-PASIVA`, `CM-FILLS-PASIVOS`).",
        "",
        "**Aporte al referente:** separa quirúrgicamente los ~`35–40` bloques útiles (`SCORES` continuos, `ENTRY_BO`, `ENTRY_VOL`, `ORDERS STOP` y filtros `NATR`/`TOM`) del ~`80%` restante del paquete `AlgoCloud` que replica supuestos de acciones US, velas discretas o órdenes límite vulnerables a selección adversa.",
    ])
    (out_dir / "AUDITORIA_PROFUNDA_233_BLOQUES.md").write_text("\n".join(md) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--xml-dir", type=Path, default=DEFAULT_XML_DIR)
    parser.add_argument("--out-dir", type=Path, default=OUT_DIR)
    args = parser.parse_args()
    inv = parsear_algocloud_xml(args.xml_dir)
    escribir_auditoria(inv, args.out_dir)
    print(f"Auditoria lista: {inv['n_bloques']} bloques, {inv['n_grupos']} grupos, shift0={inv['n_con_shift0']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
