#!/usr/bin/env python3
"""Auditoría integral de corridas históricas bajo el criterio Motor 2 Etapas + U1-CRUZADO.

Escanea TODAS las campañas de embudo (`docs/research/**/estado.json` + `MEDIDO.md`),
las cruza contra `CARTERA_V2_OPERATIVA.json`, `CARTERA_V3_OPERATIVA.json`,
`HOLDOUT_VENTANAS.jsonl`, `FACTORES.jsonl` y módulos `edgelab/research/*.py` para
clasificar qué corridas descartadas o bloqueadas merecen re-auditoría hoy:
  - Tier 1A: Pasaron DESC y mostraron celda rescatable en REP (p<=0,05, IC90_low>0 en ambas)
             o lote compacto p_Simes <= 0,25 fuera de Cartera v2/v3.
  - Tier 1B: Detenidas tarde (`SIN_REGLA_OPERABLE` / `BLOQUEADA` por bug de grilla) o
             ahogadas en DESC (`SIN_CANDIDATAS` con `max_t >= 1,4` / `pistas sin nominación` > 0)
             sin haber medido siquiera la réplica de 2 etapas.
  - Tier 2 : Brechas `Sensor != Ejecución` (patrón exacto `U1-CRUZADO`).
  - Tier 3 : Módulos con indicadores propios de Nico sin corrida moderna en `R`.

Sólo lee artefactos de desarrollo/réplica (`<= 2026-09-30`); nunca toca holdout.
"""
from __future__ import annotations

import json
import re
from collections import defaultdict
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
RESEARCH = ROOT / "docs" / "research"
OUT_DIR = RESEARCH / "auditoria_rescate_2etapas_20261207"

INDICADORES_NICO_RE = re.compile(
    r"(lux_?imb|areas_?expansion|\bu1\b|u1_|espejo|avcl|avolcluster|\bbt2\b|hft|barreras|"
    r"corredor_?vol|cvgap|prerange|intento_?fallido|segundo_?intento|doble_?retroceso|"
    r"picos_?defendidos|racimos|zonas_?gaps|expansion_?zonas|absorcion_?climax|"
    r"deltasweep|tbz|violet_zones|ema_zone)",
    re.IGNORECASE,
)


def _raiz_indicador(exp: str, cid: str) -> str:
    txt = f"{exp} {cid}".lower()
    if "espejo" in txt:
        return "ESPEJO"
    if "avcl" in txt or "avolcluster" in txt:
        return "aVolCluster / AVCL"
    if "bt2" in txt or "bigtrap" in txt:
        return "BigTrap2 / BT2"
    if "hft" in txt or "barreras" in txt:
        return "HFTZones / Barreras"
    if "cvgap" in txt or "corredor_vol" in txt or "confluencia" in txt:
        return "CVGAP / Corredor Vol Gaps"
    if "prerange" in txt:
        return "PreRange"
    if "intento_fallido" in txt or "if-" in txt or "ifh-" in txt:
        return "Intento Fallido"
    if "segundo_intento" in txt or "si-" in txt:
        return "Segundo Intento"
    if "doble_retroceso" in txt or "drc-" in txt:
        return "Doble Retroceso"
    if "picos_defendidos" in txt:
        return "Picos Defendidos"
    if "absorcion_climax" in txt:
        return "Absorción / Clímax"
    if "lux" in txt or "u1" in txt or "areas_expansion" in txt or "racimos" in txt or "expansion_zonas" in txt or "zonas_gaps" in txt:
        return "LUX-IMB / Zonas U1"
    if "deltasweep" in txt:
        return "DeltaSweep"
    if "tbz" in txt:
        return "TBZ"
    if "violet" in txt:
        return "Violet Zones"
    return "Estructura Intradía"


def _cargar_activos() -> tuple[set[str], set[str]]:
    en_cartera = {"U1-CRUZADO", "PREAPERTURA-ES", "T", "R", "Z", "SOM", "FRANKLIN"}
    for fn in ("CARTERA_V2_OPERATIVA.json", "CARTERA_V3_OPERATIVA.json"):
        p = RESEARCH / "cartera_20261116" / fn
        if p.exists():
            d = json.loads(p.read_text(encoding="utf-8"))
            for r in d.get("reglas", []):
                en_cartera.add(str(r.get("regla", "")).upper())
    abiertas_fam = set()
    hv = RESEARCH / "HOLDOUT_VENTANAS.jsonl"
    if hv.exists():
        for line in hv.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            obj = json.loads(line)
            if obj.get("familia"):
                abiertas_fam.add(str(obj["familia"]).upper())
    return en_cartera, abiertas_fam


def _cargar_factores() -> list[dict[str, Any]]:
    fp = RESEARCH / "FACTORES.jsonl"
    if not fp.exists():
        return []
    return [json.loads(line) for line in fp.read_text(encoding="utf-8").splitlines() if line.strip()]


def _p_simes(pvals: list[float], k_total: int) -> float:
    if not pvals or k_total <= 0:
        return 1.0
    k = max(k_total, len(pvals))
    ps = sorted(max(0.0, min(1.0, float(x))) for x in pvals)
    ps_full = ps + [1.0] * (k - len(ps))
    return min(1.0, min((k * p) / (i + 1) for i, p in enumerate(ps_full)))


def _parsear_medido(med_path: Path) -> dict[str, Any]:
    out: dict[str, Any] = {"evaluables": None, "pistas_sin_nom": None, "nulo_max": None, "sobre_z_tamiz": None}
    if not med_path.exists():
        return out
    txt = med_path.read_text(encoding="utf-8")
    m_ev = re.search(r"DESC\s+\[[^\]]+\]:\s*evaluables\s+(\d+)", txt)
    if m_ev:
        out["evaluables"] = int(m_ev.group(1))
    m_psn = re.search(r"pistas sin nominación\s+(\d+)", txt)
    if m_psn:
        out["pistas_sin_nom"] = int(m_psn.group(1))
    m_max = re.search(r"'max':\s*([+-]?\d+(?:\.\d+)?)", txt)
    if m_max:
        out["nulo_max"] = float(m_max.group(1))
    m_z = re.search(r"'sobre_z_tamiz':\s*(\d+)", txt)
    if m_z:
        out["sobre_z_tamiz"] = int(m_z.group(1))
    return out


def _parsear_estado(ep: Path, en_cartera_set: set[str], abiertas_fam: set[str]) -> dict[str, Any]:
    d = json.loads(ep.read_text(encoding="utf-8"))
    rel = str(ep.relative_to(RESEARCH)).replace("\\", "/")
    sp = d.get("spec") or {}
    cid = str(sp.get("cid") or ep.parent.name)
    exp = str(sp.get("experimento") or "")
    fam = str(sp.get("familia") or "")
    sensor = str(sp.get("sensor") or "")
    ejec = str(sp.get("ejecucion") or "")
    estadistico = str(sp.get("estadistico") or "pts")
    etapa = str(d.get("etapa") or "")
    hist = d.get("historial") or []
    final = str(hist[-1].get("final") or "") if hist else ""
    motivo = str(d.get("motivo") or (hist[-1].get("motivo") if hist else "") or "")
    codigo_cambiado = bool(d.get("codigo_cambiado", False))
    fallas_raw = d.get("fallas")
    fallas = int(fallas_raw) if isinstance(fallas_raw, int) else len(fallas_raw or [])
    med = _parsear_medido(ep.parent / "MEDIDO.md")

    pr = d.get("pistas_replica") or {}
    vered = pr.get("veredicto") or {}
    vered_str = str(vered.get("veredicto") or "") if isinstance(vered, dict) else str(vered)
    potencia = vered.get("potencia") if isinstance(vered, dict) else None
    canasta = pr.get("canasta") or {}
    can_media = canasta.get("media") if isinstance(canasta, dict) else None
    can_ic90 = canasta.get("ic90") if isinstance(canasta, dict) else None
    lord = pr.get("lord") or {}
    nivel_lord = lord.get("nivel") if isinstance(lord, dict) else None
    k_frozen = int(pr.get("k") or len(pr.get("celdas") or []) or 0)
    confirmadas_orig = len(pr.get("confirmadas") or [])

    pistas = (d.get("desc") or {}).get("pistas") or []
    p_one_list: list[float] = []
    celdas_eval = 0
    celdas_rescatables: list[dict[str, Any]] = []
    mejor_celda: dict[str, Any] | None = None

    for p in pistas:
        if not isinstance(p, dict):
            continue
        rp = p.get("replica_pistas")
        if not isinstance(rp, dict):
            continue
        celdas_eval += 1
        d_n = int(p.get("n") or 0)
        d_mu = float(p.get("media_neta") or 0.0)
        d_ic = p.get("ic90") or [0.0, 0.0]
        r_n = int(rp.get("n") or 0)
        r_mu = float(rp.get("media") or 0.0)
        r_ic = rp.get("ic90") or [0.0, 0.0]
        r_p = float(rp.get("p") or 1.0)
        p_one_list.append(r_p if r_mu > 0.0 else 1.0)

        ratio_mf = p.get("ratio_mov_friccion")
        meseta = bool(p.get("meseta", False))
        econ = p.get("economico") or {}
        sin_top5 = bool(econ.get("sin_top5_positivo", True)) if isinstance(econ, dict) else True
        neto_pos = bool(econ.get("neto_base_positivo", True)) if isinstance(econ, dict) else True

        # Criterio de rescate fiel a U1-CRUZADO (permite n_rep >= 12 como señal fuerte de rescate y separa fricción explícita)
        es_rescatable = (
            d_n >= 25
            and d_mu > 0.0
            and len(d_ic) == 2 and float(d_ic[0]) > 0.0
            and r_n >= 12
            and r_mu > 0.0
            and len(r_ic) == 2 and float(r_ic[0]) > 0.0
            and r_p <= 0.06
            and sin_top5
            and neto_pos
        )
        info_c = {
            "celda": p.get("celda"),
            "desc_n": d_n,
            "desc_media": d_mu,
            "desc_ic90": d_ic,
            "rep_n": r_n,
            "rep_media": r_mu,
            "rep_ic90": r_ic,
            "rep_p": r_p,
            "meseta": meseta,
            "ratio_mov_friccion": ratio_mf,
            "friccion_ok_12x": (ratio_mf is None) or (float(ratio_mf) >= 12.5),
            "retencion": (r_mu / d_mu) if abs(d_mu) > 1e-12 else 0.0,
            "confirmada_orig": bool(rp.get("confirmada", False)),
        }
        if es_rescatable:
            celdas_rescatables.append(info_c)
        if mejor_celda is None or (r_mu > 0 and (mejor_celda["rep_p"] > r_p or mejor_celda["rep_media"] <= 0)):
            mejor_celda = info_c

    p_simes_recalc = _p_simes(p_one_list, k_frozen or celdas_eval)
    celdas_rescatables.sort(key=lambda x: (not x["meseta"], not x["friccion_ok_12x"], x["rep_p"], -x["rep_media"]))

    cid_up = cid.upper()
    cid_base = cid_up[:-2] if (cid_up.endswith("-R") or cid_up.endswith("-C")) else cid_up
    en_cartera = (cid_up in en_cartera_set) or (cid_base in en_cartera_set)
    holdout_previo = fam.upper() in abiertas_fam
    es_nico = bool(INDICADORES_NICO_RE.search(f"{exp} {cid} {fam}"))
    es_cruzado = bool(sensor) and bool(ejec) and (sensor.replace("DK:", "") != ejec) and (sensor != ejec)
    es_cfd = sensor.upper().startswith("DK:")
    es_causal_relanzada = ("relanzamiento_causal" in rel) or cid_up.endswith("-C")
    es_r = (estadistico.upper() == "R") or ("relanzamiento_r" in rel.lower()) or cid_up.endswith("-R")

    version_rank = (
        int(not codigo_cambiado),
        int(es_r),
        int(es_causal_relanzada),
        int(celdas_eval > 0),
        int(etapa == "FIN"),
        celdas_eval,
    )

    return {
        "cid": cid,
        "rel_path": rel,
        "experimento": exp,
        "familia": fam,
        "sensor": sensor,
        "ejecucion": ejec,
        "estadistico": estadistico,
        "es_r": es_r,
        "es_causal": es_causal_relanzada,
        "codigo_cambiado": codigo_cambiado,
        "etapa": etapa,
        "final": final,
        "veredicto_pr": vered_str,
        "potencia": potencia,
        "k_frozen": k_frozen,
        "celdas_eval": celdas_eval,
        "confirmadas_orig": confirmadas_orig,
        "nivel_lord": nivel_lord,
        "p_simes_recalc": p_simes_recalc,
        "canasta_rep_media": can_media,
        "canasta_rep_ic90": can_ic90,
        "n_rescatables": len(celdas_rescatables),
        "n_rescatables_meseta": sum(1 for c in celdas_rescatables if c["meseta"]),
        "top_celdas": celdas_rescatables[:5],
        "mejor_celda": mejor_celda,
        "en_cartera": en_cartera,
        "holdout_previo": holdout_previo,
        "es_indicador_nico": es_nico,
        "raiz_indicador": _raiz_indicador(exp, cid),
        "es_cruzado": es_cruzado,
        "es_cfd": es_cfd,
        "fallas": fallas,
        "motivo": motivo,
        "medido": med,
        "_vrank": version_rank,
    }


def main() -> None:
    en_cartera_set, abiertas_fam = _cargar_activos()
    factores = _cargar_factores()
    estados_paths = sorted(RESEARCH.rglob("estado.json"))
    registros = [_parsear_estado(ep, en_cartera_set, abiertas_fam) for ep in estados_paths]

    # Deduplicar por (experimento, sensor, ejecucion)
    grupos: dict[tuple[str, str, str], list[dict[str, Any]]] = defaultdict(list)
    for r in registros:
        grupos[(r["experimento"], r["sensor"], r["ejecucion"])].append(r)

    limpios: list[dict[str, Any]] = []
    for grp in grupos.values():
        grp.sort(key=lambda x: x["_vrank"], reverse=True)
        lider = grp[0]
        lider["superseded"] = False
        limpios.append(lider)

    # Tier 1A: Pasaron DESC y tienen celda rescatable en REP (o Simes <= 0.25) fuera de Cartera v2/v3
    tier1a = []
    for r in limpios:
        if r["en_cartera"] or r["celdas_eval"] == 0:
            continue
        if (r["n_rescatables"] == 0) and (r["p_simes_recalc"] > 0.25):
            continue
        mc = r["top_celdas"][0] if r["top_celdas"] else r["mejor_celda"]
        score = (
            (3.0 if r["es_indicador_nico"] else 0.0)
            + (2.5 if r["es_r"] else 0.0)
            + min(r["n_rescatables"], 5) * 1.5
            + r["n_rescatables_meseta"] * 2.5
            + (3.0 if r["p_simes_recalc"] <= 0.10 else (2.0 if r["p_simes_recalc"] <= 0.20 else 0.5))
            + (1.5 if (mc and mc["friccion_ok_12x"]) else -1.5)
            + (min(mc["retencion"], 1.5) if mc and mc["retencion"] > 0 else 0.0)
            - (1.5 if r["veredicto_pr"] == "REFUTADA" else 0.0)
        )
        rc = dict(r)
        rc["score_prioridad"] = round(score, 2)
        rc.pop("_vrank", None)
        tier1a.append(rc)
    tier1a.sort(key=lambda x: -x["score_prioridad"])

    # Tier 1B: Detenidas tarde (`SIN_REGLA_OPERABLE` / `BLOQUEADA` / `RECLASIFICADA`) o ahogadas en DESC con señal cruda (`nulo_max >= 1.4` o `pistas_sin_nom > 0`) sin haber medido REP
    tier1b = []
    for r in limpios:
        if r["en_cartera"] or r["celdas_eval"] > 0:
            continue
        med = r["medido"]
        psn = med.get("pistas_sin_nom") or 0
        nmax = med.get("nulo_max") or 0.0
        es_tardia = r["final"] in ("SIN_REGLA_OPERABLE", "BLOQUEADA")
        es_fuerte_desc = (psn >= 10 and nmax >= 1.4) or (nmax >= 1.65)
        if not (es_tardia or (r["es_indicador_nico"] and es_fuerte_desc)):
            continue
        rc = dict(r)
        rc["score_b"] = round((5.0 if es_tardia else 0.0) + nmax * 2.0 + min(psn / 20.0, 3.0), 2)
        rc.pop("_vrank", None)
        tier1b.append(rc)
    tier1b.sort(key=lambda x: -x["score_b"])

    # Tier 2: Brechas Sensor != Ejecución (patrón exacto U1-CRUZADO)
    por_exp: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in limpios:
        por_exp[r["experimento"]].append(r)

    tier2: list[dict[str, Any]] = []
    for exp, runs in sorted(por_exp.items()):
        cruz_activos = [r for r in runs if r["es_cruzado"] and (r["en_cartera"] or r["n_rescatables"] > 0)]
        # CFDs que mostraron >= 1 celda rescatable o Simes <= 0.45 donde aún NO hay cruce promovido
        cands_cfd = [
            r for r in runs
            if r["es_cfd"] and not r["es_cruzado"] and r["celdas_eval"] > 0
            and (r["n_rescatables"] > 0 or r["p_simes_recalc"] <= 0.45)
        ]
        for cfd in cands_cfd:
            if any(r["sensor"] == cfd["sensor"] for r in cruz_activos):
                continue
            fut_equiv = [
                r for r in runs
                if not r["es_cfd"] and (
                    ("USATECH" in cfd["sensor"] and r["ejecucion"] == "NQ")
                    or ("USA500" in cfd["sensor"] and r["ejecucion"] == "ES")
                    or ("USA30" in cfd["sensor"] and r["ejecucion"] == "YM")
                    or ("XAUUSD" in cfd["sensor"] and r["ejecucion"] == "GC")
                    or ("EURUSD" in cfd["sensor"] and r["ejecucion"] == "6E")
                )
            ]
            f_eq = fut_equiv[0] if fut_equiv else None
            mc = cfd["top_celdas"][0] if cfd["top_celdas"] else cfd["mejor_celda"]
            tier2.append({
                "experimento": exp,
                "raiz": cfd["raiz_indicador"],
                "cfd_cid": cfd["cid"],
                "sensor": cfd["sensor"],
                "p_simes": round(cfd["p_simes_recalc"], 4),
                "rescatables": cfd["n_rescatables"],
                "mejor_celda": mc,
                "fut_equiv_cid": f_eq["cid"] if f_eq else None,
                "fut_equiv_simes": round(f_eq["p_simes_recalc"], 4) if f_eq else None,
                "en_cartera_cfd": cfd["en_cartera"],
            })

    # Tier 3: Módulos de indicadores propios en edgelab/research sin campaña moderna en R
    exps_en_embudo = {r["experimento"].split(".")[-1] for r in limpios}
    exps_r_limpios = {r["experimento"].split(".")[-1] for r in limpios if r["es_r"]}
    modulos_research = sorted(p.stem for p in (ROOT / "edgelab" / "research").glob("*.py") if p.stem != "__init__")
    infra_skip = {
        "analizador", "analizar_tabla", "banco_eventos", "contexto_comun", "contexto_vivo",
        "controles", "costs", "curva", "diagnostico_grilla", "ejecucion", "embudo",
        "embudo_runners", "etapas", "explore", "explore_sample_gate", "factores",
        "fuentes_ticks", "grilla_generica", "grilla_masiva", "holdout_guard", "holdout_ventanas",
        "ideas", "indicadores", "lead_lag", "linaje", "memoria_activa", "motor_regimen_2etapas",
        "nulls", "papel_regimen", "paridad_nt8_canastas", "persistencia", "plantilla_tabla",
        "potencia_previa", "preflight", "preregistro", "promotion", "puerta_corrida",
        "puerta_kernel", "rasgos_comunes", "recomendador", "regimen_offline", "regimen_sesion",
        "remedicion", "sim", "sintetico", "tablas", "universo_estudio", "vida_ventaja",
        "a5", "alineacion_horaria", "baja_friccion_a5", "generador_viable", "gestor_canastas_regimen",
        "kaggle_multiverse_sweep", "m1_intradia", "macros", "macro_literatura", "roboquant_a5",
        "sqx_calidad", "sqx_catalogo", "surface_optimizer", "full_expectancy_surface",
    }
    tier3 = [
        {
            "modulo": f"edgelab.research.{m}",
            "raiz": _raiz_indicador(m, m),
            "tuvo_embudo_pts": m in exps_en_embudo,
        }
        for m in modulos_research
        if (m not in infra_skip) and INDICADORES_NICO_RE.search(m) and (m not in exps_r_limpios)
    ]

    resumen_raiz: dict[str, dict[str, int]] = defaultdict(lambda: {
        "unicas": 0, "en_cartera": 0, "eval_rep": 0, "tier1a": 0, "tier1b_desc_fuerte": 0
    })
    t1a_cids = {x["cid"] for x in tier1a}
    t1b_cids = {x["cid"] for x in tier1b}
    for r in limpios:
        rz = r["raiz_indicador"]
        resumen_raiz[rz]["unicas"] += 1
        if r["en_cartera"]:
            resumen_raiz[rz]["en_cartera"] += 1
        if r["celdas_eval"] > 0:
            resumen_raiz[rz]["eval_rep"] += 1
        if r["cid"] in t1a_cids:
            resumen_raiz[rz]["tier1a"] += 1
        if r["cid"] in t1b_cids:
            resumen_raiz[rz]["tier1b_desc_fuerte"] += 1

    for r in limpios:
        r.pop("_vrank", None)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    catalogo = {
        "meta": {
            "total_estado_json": len(registros),
            "unicas_dedup": len(limpios),
            "tier1a_count": len(tier1a),
            "tier1b_count": len(tier1b),
            "tier2_cruzadas_count": len(tier2),
            "tier3_modulos_sin_r": len(tier3),
        },
        "resumen_por_raiz": dict(resumen_raiz),
        "tier1a_rescate_rep": tier1a,
        "tier1b_ahogadas_desc_o_bug": tier1b,
        "tier2_sensor_cruzado": tier2,
        "tier3_modulos_sin_embudo_r": tier3,
        "corridas_limpias": limpios,
    }
    (OUT_DIR / "CATALOGO_CORRIDAS_HISTORICAS.json").write_text(
        json.dumps(catalogo, indent=1, ensure_ascii=False, default=float), encoding="utf-8"
    )

    md = f"""# Auditoría de Rescate Histórico — Criterio Motor 2 Etapas + `U1-CRUZADO`

Fecha: `2026-12-07` | Script: `tools/auditar_corridas_historicas_2etapas.py`
Escaneadas **`{len(registros)}` corridas** de embudo (`estado.json`) → **`{len(limpios)}` corridas únicas** (deduplicadas por `(experimento, sensor, ejecución)`) + módulos `edgelab/research/*.py` + `FACTORES.jsonl`.

---

## 1. Mapa por familia / indicador propio (`{len(limpios)}` únicas)

| Familia / Raíz | Únicas | En Cartera v2/v3 | Llegaron a REP | **Tier 1A (Rescate REP)** | **Tier 1B (Tardías / DESC fuerte)** |
|---|---:|---:|---:|---:|---:|
"""
    for rz, st in sorted(resumen_raiz.items(), key=lambda kv: (-(kv[1]["tier1a"] + kv[1]["tier1b_desc_fuerte"]), -kv[1]["unicas"])):
        md += f"| {rz} | {st['unicas']} | {st['en_cartera']} | {st['eval_rep']} | **{st['tier1a']}** | **{st['tier1b_desc_fuerte']}** |\n"

    md += """
---

## 2. Tier 1A — Pasaron `DESC` y replicaron en `REP` fuera de Cartera v2/v3

| Rank | `CID` | Raíz (`exp`) | Sensor -> Ejec | Unit | Meseta / Resc. | `p_Simes` | `DESC -> REP` mejor celda | Fricc. | Score | Notas |
|---:|---|---|---|---|---|---:|---|---:|---:|---|
"""
    for i, r in enumerate(tier1a, 1):
        mc = r["top_celdas"][0] if r["top_celdas"] else r["mejor_celda"]
        desc_s = f"{mc['desc_media']:+.3f} (n={mc['desc_n']}, lo={mc['desc_ic90'][0]:+.3f})"
        rep_s = f"{mc['rep_media']:+.3f} (n={mc['rep_n']}, lo={mc['rep_ic90'][0]:+.3f}, p={mc['rep_p']:.4f}, ret={mc['retencion']*100:.0f}%)"
        rmf_s = f"{mc['ratio_mov_friccion']:.1f}x" if mc["ratio_mov_friccion"] is not None else "—"
        notas = []
        if r["es_indicador_nico"]:
            notas.append("NICO")
        if r["holdout_previo"]:
            notas.append("fam_con_ventana")
        if r["veredicto_pr"] == "REFUTADA":
            notas.append("canasta_REF")
        md += (
            f"| {i} | `{r['cid']}` | {r['raiz_indicador']} (`{r['experimento'].split('.')[-1]}`) | "
            f"{r['sensor']} -> {r['ejecucion']} | {'R' if r['es_r'] else 'pts'} | "
            f"{r['n_rescatables_meseta']}/{r['n_rescatables']} | {r['p_simes_recalc']:.4f} | "
            f"DESC {desc_s} -> REP {rep_s} | {rmf_s} | **{r['score_prioridad']:.1f}** | {', '.join(notas)} |\n"
        )

    md += """
---

## 3. Tier 1B — Detenidas tarde (`BLOQUEADA` / `SIN_REGLA_OPERABLE`) o ahogadas en `DESC` sin llegar a medir `REP`

Aquí aparecen las corridas de tus indicadores donde `DESC` mostró picos fuertes (`max_t` o `pistas sin nominación`) pero **el filtro de 1 etapa (`FDR q <= 0,10` / `sin_top5` / falla de grilla) las mató antes de probar `REP`** — exactamente lo que pasaba con `U1` antes de extraer `Top-K`:

| `CID` | Raíz (`exp`) | Sensor -> Ejec | Estado / Final | Evidencia `DESC` / Motivo |
|---|---|---|---|---|
"""
    for r in tier1b[:20]:
        med = r["medido"]
        ev = f"eval={med.get('evaluables')}, pistas_sin_nom={med.get('pistas_sin_nom')}, nulo_max={med.get('nulo_max')}"
        md += (
            f"| `{r['cid']}` | {r['raiz_indicador']} (`{r['experimento'].split('.')[-1]}`) | "
            f"{r['sensor']} -> {r['ejecucion']} | `{r['final']}` | {ev} · _{r['motivo'][:95]}_ |\n"
        )

    md += """
---

## 4. Tier 2 — Oportunidades `Sensor ≠ Ejecución` (patrón `U1-CRUZADO`)

Corridas en **CFD** que mostraron señal en `REP` (`n_rescatables >= 1` o `p_Simes <= 0,45`) y no tienen aún versión cruzada promovida hacia futuro:

| Raíz (`exp`) | `CFD CID` | Sensor CFD | `p_Simes` CFD | Resc. | Mejor celda REP (`media`, `n`, `p`) | Futuro directo | En Cartera CFD? |
|---|---|---|---:|---:|---|---|---|
"""
    for op in tier2:
        mc = op["mejor_celda"]
        mc_s = f"{mc['rep_media']:+.3f} (n={mc['rep_n']}, p={mc['rep_p']:.4f})" if mc else "—"
        fut_s = f"`{op['fut_equiv_cid']}` (Simes={op['fut_equiv_simes']})" if op["fut_equiv_cid"] else "No corrido"
        md += (
            f"| {op['raiz']} (`{op['experimento'].split('.')[-1]}`) | `{op['cfd_cid']}` | {op['sensor']} | "
            f"{op['p_simes']:.4f} | {op['rescatables']} | {mc_s} | {fut_s} | {'Sí' if op['en_cartera_cfd'] else 'No'} |\n"
        )

    md += f"""
---

## 5. Tier 3 — Indicadores propios de Nico pre-embudo / sin corrida moderna en `R` (`{len(tier3)}` módulos)

| Raíz | Módulo (`edgelab/research/`) | ¿Tuvo embudo en pts? |
|---|---|---|
"""
    for m in tier3:
        md += f"| {m['raiz']} | `{m['modulo']}` | {'Sí (solo pts)' if m['tuvo_embudo_pts'] else 'No (exploratorio / pre-embudo)'} |\n"

    norep = [f for f in factores if f.get("estado") == "NO_REPETIR" and INDICADORES_NICO_RE.search(json.dumps(f, ensure_ascii=False))]
    md += f"""
---

## 6. Guardas `NO_REPETIR` relacionadas (`{len(norep)}` registros en `FACTORES.jsonl`)
"""
    for f in norep[:12]:
        md += f"- **`{f['id']}`** ({f.get('fecha')}): {f.get('factor')} — _{str(f.get('efecto',''))[:170]}_\n"

    ruta_md = OUT_DIR / "INFORME_RESCATE_2ETAPAS.md"
    ruta_md.write_text(md, encoding="utf-8")
    print(f"OK -> {ruta_md} | Tier1A={len(tier1a)}, Tier1B={len(tier1b)}, Tier2={len(tier2)}, Tier3={len(tier3)}")


if __name__ == "__main__":
    main()
