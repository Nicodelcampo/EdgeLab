#!/usr/bin/env python3
"""Compuerta pre-corrida y almacén componible de conocimiento para agentes y corridas EdgeLab.

100 % stdlib (+ `edgelab.research.encaje`). Conecta en una sola interfaz:
  - `config/hechos_mercado.json` (spreads reales, mecanismos físicos, notas/trampas de datos, compuertas)
  - `docs/research/FACTORES.jsonl` (NO_REPETIR, PISTA_VIVA, PALANCA_DE_DISENO)
  - `config/datasets_locales.json` y `config/kaggle_catalog.json`
  - `config/contexto_agentes.json` (`lecturas_gastadas`)

Uso CLI:
  python tools/indagar_previo.py buscar <kw1> [kw2 ...]
  python tools/indagar_previo.py brief <kw1> [kw2 ...] [--json | --md]
  python tools/indagar_previo.py presupuesto <SIMBOLO> [--ventana 0800_1700_UK] [--payout 0.80]
  python tools/indagar_previo.py auditar <archivo.md> [--estricto]
  python tools/indagar_previo.py verificar-hechos
  python tools/indagar_previo.py registrar-hecho (--json-file path | --id ID --veredicto V --resumen TXT --fuente PATH)
  python tools/indagar_previo.py nuevo-e0 <carpeta> --cuenta <cuenta> --keywords <kw1> [kw2 ...] [--simbolo SYM]
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
import unicodedata
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from edgelab.research import encaje  # noqa: E402

FECHA_RX = r"^Fecha:\s*(\d{4}-\d{2}-\d{2})"
CAMPOS_FICHA = (
    ("Mecanismo", "quién está obligado a operar y por qué"),
    ("Placebo", "control emparejado que comparte todo salvo la causa"),
    ("Presupuesto_friccion", "costo 1x/2x y bruto mínimo B/C >= 3x o WR >= BE + 4 pp"),
    ("E0_previo", "diagnóstico sin P&L previo a cualquier grilla"),
)
VACIOS_E0 = {"", "ninguno", "ninguna", "n/a", "na", "no", "pendiente", "tbd", "-"}
VEREDICTOS_VALIDOS = {
    "CONFIRMADO_HOLDOUT",
    "PISTA_VIVA",
    "NO_REPETIR",
    "PALANCA_DE_DISENO",
    "REP_NO_CONCLUYENTE",
}
K_GRILLA_RX = re.compile(r"\bK\s*=\s*(\d+)\b", re.I)
CELDA_GRILLA_RX = re.compile(r"\bgrilla\b[^\n]{0,40}\b(\d+)\s*celdas?\b", re.I)
PAIR_SLASH_RX = re.compile(r"\b([a-z]{3})/([a-z]{3})\b")


def _norm(texto: str) -> str:
    """Normaliza a minúsculas sin tildes y unifica pares con barra (`EUR/JPY` -> `eurjpy`)."""
    s = unicodedata.normalize("NFKD", str(texto)).encode("ascii", "ignore").decode("ascii").lower()
    s = PAIR_SLASH_RX.sub(r"\1\2", s)
    return re.sub(r"\s+", " ", s).strip()


def _norm_kws(palabras_clave: list[str]) -> list[str]:
    out = []
    seen = set()
    for kw in palabras_clave:
        n = _norm(kw)
        if n and n not in seen:
            out.append(n)
            seen.add(n)
    return out


def _score(kws: list[str], texto: str, exact_tokens: tuple[str, ...] = ()) -> float:
    """Puntaje de relevancia: exacto (+10), todas las keywords (+6), proporción (+3 * hits/n)."""
    if not kws:
        return 0.0
    nt = _norm(texto)
    hits = sum(1 for kw in kws if kw in nt)
    if hits == 0:
        return 0.0
    sc = 3.0 * (hits / len(kws))
    if hits == len(kws):
        sc += 6.0
    norm_exact = {_norm(t) for t in exact_tokens if t}
    if any(kw in norm_exact for kw in kws):
        sc += 10.0
    # Bonus por match de palabra completa o sub-token separado por _ o -
    tokens = set(re.split(r"[^a-z0-9]+", nt))
    if any(kw in tokens for kw in kws):
        sc += 2.0
    return round(sc, 3)


def _cargar_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def _cargar_factores(root: Path | None = None) -> list[dict[str, Any]]:
    p = (root or ROOT) / "docs/research/FACTORES.jsonl"
    if not p.exists():
        return []
    return [json.loads(line) for line in p.read_text(encoding="utf-8").splitlines() if line.strip()]


def cargar_hechos(root: Path | None = None) -> dict[str, Any]:
    """Carga `config/hechos_mercado.json` (spreads reales, mecanismos físicos, notas y compuertas)."""
    return _cargar_json((root or ROOT) / "config/hechos_mercado.json")


def errores_hechos(hechos: dict[str, Any] | None = None, root: Path | None = None) -> list[str]:
    """Valida integridad de `config/hechos_mercado.json`: esquema, IDs únicos, veredictos y rutas."""
    base = root or ROOT
    data = cargar_hechos(base) if hechos is None else hechos
    errs: list[str] = []
    if not data:
        return ["config/hechos_mercado.json vacío o inexistente"]
    for req in ("version", "reglas_compuerta", "spreads_reales_bps", "mecanismos_fisicos", "notas_datos"):
        if req not in data:
            errs.append(f"falta clave raíz «{req}»")

    # Validar spreads_reales_bps
    for sym, info in (data.get("spreads_reales_bps") or {}).items():
        if not isinstance(info, dict) or not info.get("ventanas"):
            errs.append(f"spreads_reales_bps.{sym}: faltan ventanas")
        fuente = info.get("fuente", "") if isinstance(info, dict) else ""
        if fuente and not (base / fuente).exists():
            errs.append(f"spreads_reales_bps.{sym}: fuente inexistente «{fuente}»")

    # Validar mecanismos_fisicos
    seen_ids: set[str] = set()
    for m in data.get("mecanismos_fisicos") or []:
        mid = str(m.get("id", "")).strip()
        if not mid:
            errs.append("mecanismos_fisicos: entrada sin id")
        elif mid in seen_ids:
            errs.append(f"mecanismos_fisicos: id duplicado «{mid}»")
        seen_ids.add(mid)
        ver = str(m.get("veredicto", "")).strip()
        if ver not in VEREDICTOS_VALIDOS:
            errs.append(f"mecanismos_fisicos.{mid}: veredicto inválido «{ver}» (válidos: {sorted(VEREDICTOS_VALIDOS)})")
        fuente = str(m.get("fuente", "")).strip()
        if not fuente:
            errs.append(f"mecanismos_fisicos.{mid}: falta fuente")
        elif not (base / fuente).exists():
            errs.append(f"mecanismos_fisicos.{mid}: fuente inexistente «{fuente}»")

    # Validar notas_datos
    seen_notas: set[str] = set()
    for n in data.get("notas_datos") or []:
        nid = str(n.get("id", "")).strip()
        if not nid:
            errs.append("notas_datos: entrada sin id")
        elif nid in seen_notas:
            errs.append(f"notas_datos: id duplicado «{nid}»")
        seen_notas.add(nid)
        fuente = str(n.get("fuente", "")).strip()
        if fuente and not (base / fuente).exists():
            errs.append(f"notas_datos.{nid}: fuente inexistente «{fuente}»")

    # Validar pistas_listas_para_decision
    for p in data.get("pistas_listas_para_decision") or []:
        fuente = str(p.get("fuente", "")).strip()
        if fuente and not (base / fuente).exists():
            errs.append(f"pistas_listas_para_decision.{p.get('id', '?')}: fuente inexistente «{fuente}»")
    return errs


def registrar_mecanismo(item: dict[str, Any], root: Path | None = None) -> None:
    """Upsert atómico de un mecanismo físico en `config/hechos_mercado.json`, validado antes de escribir."""
    base = root or ROOT
    path = base / "config/hechos_mercado.json"
    data = cargar_hechos(base)
    if not data:
        raise ValueError("config/hechos_mercado.json no existe o está vacío")
    mid = str(item.get("id", "")).strip()
    if not mid:
        raise ValueError("item['id'] es obligatorio")
    mecs = list(data.get("mecanismos_fisicos", []))
    replaced = False
    for i, m in enumerate(mecs):
        if m.get("id") == mid:
            mecs[i] = item
            replaced = True
            break
    if not replaced:
        mecs.append(item)
    data["mecanismos_fisicos"] = mecs
    data["actualizado"] = dt.date.today().isoformat()
    errs = errores_hechos(data, root=base)
    if errs:
        raise ValueError("Validación fallida de hechos_mercado.json: " + "; ".join(errs))
    tmp = path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(path)


def spread_real_bps(
    simbolo: str,
    ventana: str = "0800_1700_UK",
    root: Path | None = None,
) -> float | None:
    """Devuelve el spread medio real bid/ask (bps) registrado para `simbolo` y `ventana`, o `None`."""
    sym = _norm(simbolo).upper()
    hechos = cargar_hechos(root)
    entry = hechos.get("spreads_reales_bps", {}).get(sym)
    if not isinstance(entry, dict):
        return None
    val = entry.get("ventanas", {}).get(ventana)
    if isinstance(val, dict):
        val = val.get("mean_bps")
    return float(val) if isinstance(val, (int, float)) else None


def presupuesto_friccion(
    simbolo: str,
    ventana: str = "0800_1700_UK",
    payout_binaria: float = 0.80,
    pen_bps: float = 0.25,
    root: Path | None = None,
) -> dict[str, Any]:
    """Calcula umbrales mínimos de fricción/WR usando spreads reales de `config/hechos_mercado.json`."""
    sym = _norm(simbolo).upper()
    hechos = cargar_hechos(root)
    rc = hechos.get("reglas_compuerta", {})
    bc_min = float(rc.get("bruto_costo_min_lineal", 3.0))
    wr_margen = float(rc.get("wr_margen_pp_binarias", 4.0))
    entry = hechos.get("spreads_reales_bps", {}).get(sym, {})
    spr = spread_real_bps(sym, ventana=ventana, root=root)
    vent_usada = ventana
    if spr is None and isinstance(entry, dict) and entry.get("ventanas"):
        first_k = next(iter(entry["ventanas"]))
        raw = entry["ventanas"][first_k]
        spr = float(raw["mean_bps"] if isinstance(raw, dict) else raw)
        vent_usada = f"{first_k} (fallback)"
    wr_be = 100.0 / (1.0 + payout_binaria)
    out: dict[str, Any] = {
        "simbolo": sym,
        "ventana": vent_usada,
        "spread_real_bps": round(spr, 3) if spr is not None else None,
        "costo_rt_1x_bps": round(spr, 3) if spr is not None else None,
        "costo_rt_2x_bps": round(2.0 * spr, 3) if spr is not None else None,
        "bruto_min_lineal_bps": round(bc_min * spr, 3) if spr is not None else None,
        "payout_binaria": payout_binaria,
        "pen_strike_bps": pen_bps,
        "wr_breakeven_pct": round(wr_be, 2),
        "wr_min_objetivo_pct": round(wr_be + wr_margen, 2),
        "fuente": entry.get("fuente", "") if isinstance(entry, dict) else "",
    }
    return out


def buscar_antecedentes(palabras_clave: list[str], root: Path | None = None) -> dict[str, Any]:
    """Busca y rankea colisiones en `docs/research/FACTORES.jsonl` clasificadas por estado."""
    kws = _norm_kws(palabras_clave)
    buckets: dict[str, list[dict[str, Any]]] = {
        "no_repetir": [],
        "pista_viva": [],
        "palanca_de_diseno": [],
        "otros": [],
    }
    if not kws:
        return {"keywords": kws, "total": 0, "alerta_bloqueante": False, **buckets}

    for r in _cargar_factores(root):
        texto = " ".join(str(r.get(c, "")) for c in ("id", "factor", "efecto", "donde", "familia"))
        sc = _score(kws, texto, exact_tokens=(str(r.get("id", "")), str(r.get("familia", ""))))
        if sc <= 0:
            continue
        item = {
            "id": str(r.get("id", "")),
            "estado": str(r.get("estado", "")),
            "familia": str(r.get("familia", "")),
            "score": sc,
            "factor": str(r.get("factor", ""))[:180],
        }
        est = item["estado"].upper()
        if est == "NO_REPETIR":
            buckets["no_repetir"].append(item)
        elif est == "PISTA_VIVA":
            buckets["pista_viva"].append(item)
        elif est == "PALANCA_DE_DISENO":
            buckets["palanca_de_diseno"].append(item)
        else:
            buckets["otros"].append(item)

    for k in buckets:
        buckets[k].sort(key=lambda x: (-x["score"], x["id"]))

    total = sum(len(v) for v in buckets.values())
    return {
        "keywords": kws,
        "total": total,
        "alerta_bloqueante": len(buckets["no_repetir"]) > 0,
        **buckets,
    }


def verificar_no_repetir(palabras_clave: list[str], root: Path | None = None) -> tuple[bool, list[dict[str, Any]]]:
    """Chequeo de 1 línea para scripts/agentes: `(hay_no_repetir, lista_colisiones)`."""
    res = buscar_antecedentes(palabras_clave, root=root)
    return bool(res["alerta_bloqueante"]), res["no_repetir"]


def armar_brief(palabras_clave: list[str], root: Path | None = None) -> dict[str, Any]:
    """Ensambla hechos cuantitativos, notas de datos, FACTORES.jsonl, datasets locales/Kaggle y lecturas gastadas."""
    base = root or ROOT
    kws = _norm_kws(palabras_clave)

    hechos = cargar_hechos(base)
    spreads_hit: dict[str, Any] = {}
    for sym, data in (hechos.get("spreads_reales_bps") or {}).items():
        if _score(kws, f"{sym} {json.dumps(data, ensure_ascii=False)}", exact_tokens=(sym,)) > 0:
            spreads_hit[sym] = data

    def _ranked_list(items: list[dict[str, Any]], exact_key: str = "id") -> list[dict[str, Any]]:
        scored = []
        for it in items:
            sc = _score(kws, json.dumps(it, ensure_ascii=False), exact_tokens=(str(it.get(exact_key, "")),))
            if sc > 0:
                scored.append({**it, "_score": sc})
        scored.sort(key=lambda x: (-x["_score"], str(x.get(exact_key, ""))))
        for s in scored:
            s.pop("_score", None)
        return scored

    mec_hit = _ranked_list(hechos.get("mecanismos_fisicos") or [])
    notas_hit = _ranked_list(hechos.get("notas_datos") or [])
    pistas_hit = _ranked_list(hechos.get("pistas_listas_para_decision") or [])
    ant = buscar_antecedentes(palabras_clave, root=base)

    ds_hit: list[dict[str, Any]] = []
    for d in _cargar_json(base / "config/datasets_locales.json").get("datasets", []):
        sc = _score(kws, json.dumps(d, ensure_ascii=False), exact_tokens=(str(d.get("id", "")),))
        if sc > 0:
            ds_hit.append({
                "id": d.get("id", ""),
                "ruta": d.get("ruta", ""),
                "kaggle": d.get("kaggle", ""),
                "corte_temporal": d.get("corte_temporal", ""),
                "score": sc,
            })
    ds_hit.sort(key=lambda x: (-x["score"], x["id"]))

    kg_hit: list[dict[str, Any]] = []
    for d in _cargar_json(base / "config/kaggle_catalog.json").get("datasets", []):
        sc = _score(kws, f"{d.get('ref', '')} {d.get('title', '')}", exact_tokens=(str(d.get("ref", "")),))
        if sc > 0:
            kg_hit.append({
                "ref": d.get("ref", ""),
                "title": d.get("title", ""),
                "bytes": d.get("bytes", 0),
                "score": sc,
            })
    kg_hit.sort(key=lambda x: (-x["score"], x["ref"]))

    gastadas_hit = [
        str(g)
        for g in _cargar_json(base / "config/contexto_agentes.json").get("lecturas_gastadas", [])
        if _score(kws, str(g)) > 0
    ]

    return {
        "keywords": kws,
        "alerta_bloqueante": bool(ant["alerta_bloqueante"]),
        "reglas_compuerta": hechos.get("reglas_compuerta", {}),
        "spreads_reales_bps": spreads_hit,
        "mecanismos_fisicos": mec_hit,
        "notas_datos": notas_hit,
        "pistas_listas_para_decision": pistas_hit,
        "factores": {
            "no_repetir": ant["no_repetir"],
            "pista_viva": ant["pista_viva"],
            "palanca_de_diseno": ant["palanca_de_diseno"],
            "otros": ant["otros"],
        },
        "datasets_locales": ds_hit,
        "kaggle_datasets": kg_hit,
        "lecturas_gastadas": gastadas_hit,
    }


def resumen_compacto_md(palabras_clave: list[str], max_chars: int = 2400, root: Path | None = None) -> str:
    """Genera un bloque Markdown compacto listo para embeber en `IDEAS.md` sin inflar el contexto."""
    res = armar_brief(palabras_clave, root=root)
    lines = [f"- **Keywords:** `{', '.join(res['keywords'])}` | **Alerta `NO_REPETIR`:** `{'SÍ' if res['alerta_bloqueante'] else 'NO'}`"]
    if res["spreads_reales_bps"]:
        for sym, info in list(res["spreads_reales_bps"].items())[:4]:
            vs = ", ".join(f"{k}={v['mean_bps'] if isinstance(v, dict) else v}bp" for k, v in info.get("ventanas", {}).items())
            lines.append(f"- **Spread real `{sym}`:** {vs} (`{info.get('fuente', '')}`)")
    if res["notas_datos"]:
        for n in res["notas_datos"][:4]:
            lines.append(f"- **Trampa dato `{n['id']}`:** {n['nota']}")
    if res["mecanismos_fisicos"]:
        for m in res["mecanismos_fisicos"][:4]:
            lines.append(f"- **Hecho `{m['id']}` ({m['veredicto']}):** {m['resumen']}")
    if res["lecturas_gastadas"]:
        lines.append("- **Lecturas gastadas coincidentes:** " + "; ".join(f"`{g[:60]}`" for g in res["lecturas_gastadas"][:4]))
    if res["factores"]["no_repetir"]:
        lines.append("- **`NO_REPETIR` (justificar cambio de sensor/resolución/venue):** " + ", ".join(f"`{x['id']}`" for x in res["factores"]["no_repetir"][:6]))
    if res["factores"]["pista_viva"]:
        lines.append("- **`PISTA_VIVA`:** " + ", ".join(f"`{x['id']}`" for x in res["factores"]["pista_viva"][:6]))
    if res["kaggle_datasets"]:
        lines.append("- **Kaggle datasets:** " + ", ".join(f"`{d['ref']}`" for d in res["kaggle_datasets"][:5]))
    txt = "\n".join(lines)
    return txt[:max_chars] + ("…" if len(txt) > max_chars else "")


def _extraer_campo(texto: str, nombre: str) -> str | None:
    m = re.search(rf"^{re.escape(nombre)}:\s*(.*)$", texto, re.M)
    return m.group(1).strip() if m else None


def _max_k_declarado(texto: str) -> int:
    valores = [int(m.group(1)) for m in K_GRILLA_RX.finditer(texto)]
    valores.extend(int(m.group(1)) for m in CELDA_GRILLA_RX.finditer(texto))
    return max(valores, default=0)


def auditar_ficha_indagacion(
    path: Path,
    root: Path | None = None,
    fecha_corte: str = "2027-01-01",
    estricto: bool = False,
) -> list[str]:
    """Audita la ficha de indagación y encaje de un `IDEAS.md` o `PREREGISTRO*.md`."""
    p = Path(path)
    texto = p.read_text(encoding="utf-8")
    errores: list[str] = []

    m_fecha = re.search(FECHA_RX, texto, re.M)
    aplica = estricto or bool(m_fecha and m_fecha.group(1) >= fecha_corte)
    if not aplica:
        return []

    valores: dict[str, str | None] = {}
    for campo, desc in CAMPOS_FICHA:
        val = _extraer_campo(texto, campo)
        valores[campo] = val
        if not val:
            errores.append(f"falta el campo obligatorio «{campo}:» ({desc})")

    e0_val = (valores.get("E0_previo") or "").strip().lower().rstrip(".")
    max_k = _max_k_declarado(texto)
    max_k_cfg = int((cargar_hechos(root).get("reglas_compuerta") or {}).get("max_k_sin_e0", 12))
    if max_k > max_k_cfg and (e0_val in VACIOS_E0 or e0_val.startswith("sin ")):
        errores.append(
            f"declara grilla grande (K={max_k} > {max_k_cfg}) sin «E0_previo:» válido "
            "(prohibido saltar directo a P&L; F-CHECKLIST-PRE-CORRIDA)"
        )

    errores.extend(encaje.errores_preregistro_archivo(p, root=root))
    return errores


def nuevo_e0(
    carpeta: Path,
    cuenta: str,
    keywords: list[str],
    simbolo: str | None = None,
    fecha: str | None = None,
    root: Path | None = None,
) -> Path:
    """Genera `<carpeta>/IDEAS.md` prellenado con brief ensamblado y presupuesto real."""
    base = root or ROOT
    carpeta.mkdir(parents=True, exist_ok=True)
    fecha_s = fecha or dt.date.today().isoformat()
    brief_md = resumen_compacto_md(keywords, root=base)
    if simbolo:
        pf = presupuesto_friccion(simbolo, root=base)
        if pf["spread_real_bps"] is not None:
            pres_txt = (
                f"spread real {pf['simbolo']} ({pf['ventana']}) = {pf['spread_real_bps']} bp "
                f"(2x={pf['costo_rt_2x_bps']} bp); bruto lineal min B/C>=3x = {pf['bruto_min_lineal_bps']} bp; "
                f"binaria {int(pf['payout_binaria']*100)}% WR min = {pf['wr_min_objetivo_pct']}% tras {pf['pen_strike_bps']} bp."
            )
        else:
            pres_txt = f"sin spread registrado para {pf['simbolo']} en hechos_mercado.json; medir spread real en E0 (B/C >= 3x o WR >= BE + 4 pp)."
    else:
        pres_txt = "TODO completar costo 1x/2x del activo/venue y exigir B/C >= 3x en lineal o WR >= BE + 4 pp en binarias."

    out = carpeta / "IDEAS.md"
    contenido = (
        f"# Pre-registro DESC: `{carpeta.name}`\n\n"
        "Estado: `PREREGISTRO_DESC` (**sólo `DESC` A5**, `< 2026-09-30T22:00:00Z`; **cero `REP`, cero `HOLDOUT`, cero `HOLDOUT_SELLADO`**).\n"
        f"Fecha: `{fecha_s}`\n"
        f"Encaje: cuenta={cuenta}; ops_mes=12.0; ops_rep=300; potencia_rep=0.80; bruto_sd=0.20\n"
        "Mecanismo: TODO quién está obligado a operar y por qué no puede esperar (revisar NO_REPETIR abajo).\n"
        "Placebo: TODO control emparejado que comparte todo salvo la causa.\n"
        f"Presupuesto_friccion: {pres_txt}\n"
        "E0_previo: Este documento define el diagnóstico E0 sin grilla (K<=6) antes de cualquier prueba de P&L.\n\n"
        "## 0. Contexto ensamblado (`tools/indagar_previo.py`)\n\n"
        f"{brief_md}\n\n"
        "## 1. Protocolo E0 (`SOLO DESC` A5)\n"
        "- Definir medición física sin retornos/grilla, frecuencia esperada y kill gate.\n"
    )
    out.write_text(contenido, encoding="utf-8")
    return out


# ---------------------------------------------------------------------------- CLI
def _cmd_buscar(args: argparse.Namespace) -> int:
    res = buscar_antecedentes(args.keywords)
    print(f"Keywords: {', '.join(res['keywords'])} | Coincidencias totales: {res['total']}")
    if res["alerta_bloqueante"]:
        print("ALERTA_BLOQUEANTE: hay antecedentes NO_REPETIR (exige justificar cambio de sensor/resolución/venue).")
    for clave, titulo in (
        ("no_repetir", "NO_REPETIR"),
        ("pista_viva", "PISTA_VIVA"),
        ("palanca_de_diseno", "PALANCA_DE_DISENO"),
        ("otros", "OTROS"),
    ):
        items = res[clave]
        print(f"\n=== {titulo} ({len(items)}) ===")
        for it in items[:20]:
            print(f"- [{it['id']}] ({it['estado']}, sc={it['score']}) {it['factor']}")
        if len(items) > 20:
            print(f"  ... y {len(items) - 20} más")
    return 0


def _cmd_brief(args: argparse.Namespace) -> int:
    if args.md:
        print(resumen_compacto_md(args.keywords))
        return 0
    res = armar_brief(args.keywords)
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0
    print(f"BRIEF pre-corrida | keywords: {', '.join(res['keywords'])}")
    if res["alerta_bloqueante"]:
        print("ALERTA_BLOQUEANTE: hay NO_REPETIR en FACTORES.jsonl (justificar cambio de sensor/resolución/venue).")
    if res["reglas_compuerta"]:
        rc = res["reglas_compuerta"]
        print(f"Compuerta: B/C>={rc.get('bruto_costo_min_lineal')}x | WR>=BE+{rc.get('wr_margen_pp_binarias')}pp | K_max_sin_E0={rc.get('max_k_sin_e0')} | ops/m>={rc.get('ops_mes_min')}")

    print(f"\n=== HECHOS / SPREADS REALES ({len(res['spreads_reales_bps'])}) ===")
    for sym, info in res["spreads_reales_bps"].items():
        vs = ", ".join(f"{k}={v['mean_bps'] if isinstance(v, dict) else v}bp" for k, v in info.get("ventanas", {}).items())
        print(f"- {sym}: {vs} ({info.get('fuente', '')})")

    print(f"\n=== NOTAS / TRAMPAS DE DATOS ({len(res['notas_datos'])}) ===")
    for n in res["notas_datos"]:
        print(f"- [{n.get('id')}] {n.get('nota')} ({n.get('fuente', '')})")

    print(f"\n=== MECANISMOS FISICOS ({len(res['mecanismos_fisicos'])}) ===")
    for m in res["mecanismos_fisicos"]:
        print(f"- [{m.get('id')}] ({m.get('veredicto')}) {m.get('resumen')} [{m.get('fuente', '')}]")

    print(f"\n=== PISTAS / DECISIONES PENDIENTES ({len(res['pistas_listas_para_decision'])}) ===")
    for p in res["pistas_listas_para_decision"]:
        print(f"- [{p.get('id')}] ({p.get('estado_rep')}) {p.get('resumen')}")

    print(f"\n=== LECTURAS YA GASTADAS ({len(res['lecturas_gastadas'])}) ===")
    for g in res["lecturas_gastadas"]:
        print(f"- {g}")

    print(f"\n=== DATASETS LOCALES ({len(res['datasets_locales'])}) ===")
    for d in res["datasets_locales"][:8]:
        print(f"- [{d['id']}] {d['ruta'] or d['kaggle']} | corte: {d['corte_temporal']}")

    print(f"\n=== KAGGLE CATALOG ({len(res['kaggle_datasets'])}) ===")
    for d in res["kaggle_datasets"][:8]:
        print(f"- [{d['ref']}] {d['title']}")

    for clave, titulo in (
        ("no_repetir", "FACTORES NO_REPETIR"),
        ("pista_viva", "FACTORES PISTA_VIVA"),
        ("palanca_de_diseno", "FACTORES PALANCA_DE_DISENO"),
    ):
        items = res["factores"][clave]
        print(f"\n=== {titulo} ({len(items)}) ===")
        for it in items[:10]:
            print(f"- [{it['id']}] (sc={it['score']}) {it['factor']}")
    return 0


def _cmd_presupuesto(args: argparse.Namespace) -> int:
    pf = presupuesto_friccion(args.simbolo, ventana=args.ventana, payout_binaria=args.payout, pen_bps=args.pen)
    print(json.dumps(pf, ensure_ascii=False, indent=2))
    return 0


def _cmd_auditar(args: argparse.Namespace) -> int:
    errs = auditar_ficha_indagacion(Path(args.archivo), estricto=args.estricto)
    if errs:
        print(f"FALLO auditoría pre-corrida en {args.archivo}:")
        for e in errs:
            print(f"  - {e}")
        return 1
    print(f"OK auditoría pre-corrida: {args.archivo}")
    return 0


def _cmd_verificar_hechos(_args: argparse.Namespace) -> int:
    errs = errores_hechos()
    if errs:
        print("FALLO config/hechos_mercado.json:")
        for e in errs:
            print(f"  - {e}")
        return 1
    h = cargar_hechos()
    print(
        f"OK config/hechos_mercado.json: {len(h.get('spreads_reales_bps', {}))} spreads, "
        f"{len(h.get('mecanismos_fisicos', []))} mecanismos, "
        f"{len(h.get('notas_datos', []))} notas de datos, "
        f"{len(h.get('pistas_listas_para_decision', []))} pistas"
    )
    return 0


def _cmd_registrar_hecho(args: argparse.Namespace) -> int:
    if args.json_file:
        item = json.loads(Path(args.json_file).read_text(encoding="utf-8"))
    else:
        if not (args.id and args.veredicto and args.resumen and args.fuente):
            print("ERROR: se requiere --json-file o (--id, --veredicto, --resumen, --fuente)")
            return 2
        item = {
            "id": args.id,
            "veredicto": args.veredicto,
            "resumen": args.resumen,
            "fuente": args.fuente,
            "particion": args.particion or "DESC A5 (< 2026-09-30T22:00:00Z)",
            "tags": [t.strip() for t in (args.tags or "").split(",") if t.strip()],
        }
    registrar_mecanismo(item)
    print(f"OK registrado en config/hechos_mercado.json: {item['id']}")
    return 0


def _cmd_nuevo_e0(args: argparse.Namespace) -> int:
    out = nuevo_e0(Path(args.carpeta), args.cuenta, args.keywords, simbolo=args.simbolo)
    print(f"Creado {out}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Compuerta pre-corrida y almacén de hechos EdgeLab.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_b = sub.add_parser("buscar", help="Busca y rankea colisiones en FACTORES.jsonl")
    p_b.add_argument("keywords", nargs="+", help="Palabras clave a buscar")
    p_b.set_defaults(func=_cmd_buscar)

    p_br = sub.add_parser("brief", help="Ensambla hechos, trampas de datos, factores y datasets")
    p_br.add_argument("keywords", nargs="+", help="Palabras clave a ensamblar")
    g_br = p_br.add_mutually_exclusive_group()
    g_br.add_argument("--json", action="store_true", help="Salida en JSON estructurado")
    g_br.add_argument("--md", action="store_true", help="Bloque Markdown compacto para IDEAS.md")
    p_br.set_defaults(func=_cmd_brief)

    p_pr = sub.add_parser("presupuesto", help="Calcula B/C mínimo y WR objetivo usando spread real")
    p_pr.add_argument("simbolo", help="Símbolo (ej: GBPJPY)")
    p_pr.add_argument("--ventana", default="0800_1700_UK")
    p_pr.add_argument("--payout", type=float, default=0.80)
    p_pr.add_argument("--pen", type=float, default=0.25)
    p_pr.set_defaults(func=_cmd_presupuesto)

    p_a = sub.add_parser("auditar", help="Audita un IDEAS.md o PREREGISTRO*.md")
    p_a.add_argument("archivo", help="Ruta al archivo markdown")
    p_a.add_argument("--estricto", action="store_true", help="Aplica aunque Fecha < 2027-01-01")
    p_a.set_defaults(func=_cmd_auditar)

    p_vh = sub.add_parser("verificar-hechos", help="Valida integridad de config/hechos_mercado.json")
    p_vh.set_defaults(func=_cmd_verificar_hechos)

    p_rh = sub.add_parser("registrar-hecho", help="Upsert atómico de un mecanismo en hechos_mercado.json")
    p_rh.add_argument("--json-file")
    p_rh.add_argument("--id")
    p_rh.add_argument("--veredicto")
    p_rh.add_argument("--resumen")
    p_rh.add_argument("--fuente")
    p_rh.add_argument("--particion")
    p_rh.add_argument("--tags")
    p_rh.set_defaults(func=_cmd_registrar_hecho)

    p_ne = sub.add_parser("nuevo-e0", help="Crea carpeta/IDEAS.md prellenado con brief y presupuesto")
    p_ne.add_argument("carpeta")
    p_ne.add_argument("--cuenta", required=True, choices=["intradia_prop", "swing_prop", "capital_propio"])
    p_ne.add_argument("--keywords", nargs="+", required=True)
    p_ne.add_argument("--simbolo")
    p_ne.set_defaults(func=_cmd_nuevo_e0)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
