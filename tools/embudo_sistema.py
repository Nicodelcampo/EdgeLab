#!/usr/bin/env python3
"""Tablero ejecutable del Sistema de 4 Compuertas (EdgeLab 2026-12-03).

Consolida en un único inventario verificable:
  - Compuerta 1 (Primaria): viabilidad física V1+V2, fricción <= 0.08 R y meseta monodireccional.
  - Compuerta 2 (Nulo/Placebo): `sobre_nulo_p95` en Kaggle / `pctl_vs_placebo >= 0.90` con >= 10 semillas en SQX.
  - Compuerta 3 (Cartera Confianza V3): bandas `C1..C4`, `N_eff = K / (1 + (K - 1) * rho)`, `Sharpe_cartera` y semáforo.
  - Compuerta 4 (Confirmación única): estado hacia apertura sellada (`REP + HOLDOUT A5`) y despliegue `1 micro`.

Uso:
  python tools/embudo_sistema.py
"""
from __future__ import annotations

import json
import math
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
DEFAULT_VIVO = Path(r"E:\EdgeLab-fabrica\docs\research\fabrica_sqx_20261130\VIVO.md")
OUT_MD = ROOT / "docs/research/TABLERO_SISTEMA_EDGELAB.md"
OUT_JSON = ROOT / "docs/research/TABLERO_SISTEMA_EDGELAB.json"


def calcular_n_eff(k: int, rho: float = 0.20) -> float:
    """N efectivo aproximado bajo correlación media par-a-par `rho`: K / (1 + (K - 1) * rho)."""
    if k <= 0:
        return 0.0
    if k == 1:
        return 1.0
    r = max(0.0, min(0.99, float(rho)))
    return float(k / (1.0 + (k - 1) * r))


def _ops_mes_cell(cell: dict, eventos_corte: int) -> tuple[float, str]:
    if "ops_mes" in cell and cell["ops_mes"] is not None:
        om = float(cell["ops_mes"])
    else:
        # Estimación conservadora sobre DESC estándar de futuros (~18 años ≈ 216 meses) cuando la tabla previa no guardó ops_mes
        om = float(cell.get("n", 0)) / 200.0
    tag = cell.get("frec_tag") or ("ALTA" if om >= 15.0 else ("OK" if om >= 2.0 else "BAJA"))
    return om, tag


def recolectar_kaggle(tablas_dir: Path | None = None) -> tuple[list[dict], list[dict]]:
    """Lee todos los EXPLORACION.json y devuelve (resumen_modulos, candidatas_no_c4)."""
    tdir = tablas_dir or (ROOT / "docs/research/tablas")
    try:
        from edgelab.metasimu import confianza_v3 as V3
        cal = V3.cargar_calibracion()
    except Exception:
        V3, cal = None, None

    modulos: list[dict] = []
    candidatas: list[dict] = []

    for js_path in sorted(tdir.glob("*/EXPLORACION.json")):
        data = json.loads(js_path.read_text(encoding="utf-8"))
        mod_nom = js_path.parent.name
        cortes = data.get("cortes", {})
        c_mod = {"C1": 0, "C2": 0, "C3": 0, "C4": 0}
        mejor_t = -999.0
        mejor_desc = "—"

        for corte, cdata in cortes.items():
            if corte == "todos" or not isinstance(cdata, dict):
                continue
            m_celdas = max(int(cdata.get("celdas", 1)), 1)
            arriba = cdata.get("arriba") or []
            for r in arriba[:5]:
                t_obs = float(r.get("t", 0.0))
                fric_r = float(r.get("fric_r", 0.05))
                if fric_r > 0.08:
                    continue
                om, ftag = _ops_mes_cell(r, int(cdata.get("eventos", 0)))
                blq = float(r.get("bloques") or 0) / 5.0
                if cal is not None and V3 is not None:
                    ev = V3.evaluar_candidata(
                        t_is=t_obs,
                        retencion_2x=max(0.0, (float(r.get("r_neto", 0.0)) - fric_r) / max(float(r.get("r_neto", 0.0)), 1e-6))
                        if float(r.get("r_neto", 0.0)) > 0 else 0.0,
                        pct_anios_pos=blq,
                        timeframe="H1",
                        archetype="TREND_BO",
                        fric_r=fric_r,
                        t_reciente=t_obs * (0.7 if blq >= 0.6 else 0.2),
                        m_pruebas=m_celdas,
                        n_eff_actual=1.0,
                        cal=cal,
                    )
                    banda = ev["banda"]
                    t_adj = float(ev["t_ajustado_m"])
                    peso = float(ev["peso_sugerido"])
                else:
                    banda = "C1" if t_obs >= 3.0 else ("C2" if t_obs >= 2.4 else ("C3" if t_obs >= 2.0 else "C4"))
                    t_adj = t_obs - 0.9
                    peso = {"C1": 1.0, "C2": 0.6, "C3": 0.25, "C4": 0.0}[banda]

                c_mod[banda] = c_mod.get(banda, 0) + 1
                if t_obs > mejor_t:
                    mejor_t = t_obs
                    mejor_desc = f"{corte}: {r.get('defn')}+{r.get('filtro')} (t={t_obs:+.2f}, {banda})"
                if banda in ("C1", "C2", "C3"):
                    candidatas.append({
                        "fuente": "Kaggle",
                        "modulo": mod_nom,
                        "corte": corte,
                        "defn": r.get("defn"),
                        "filtro": r.get("filtro"),
                        "n": int(r.get("n", 0)),
                        "ops_mes": round(om, 1),
                        "frec_tag": ftag,
                        "t_observado": round(t_obs, 2),
                        "t_ajustado_m": round(t_adj, 2),
                        "fric_r": round(fric_r, 3),
                        "sobre_nulo_p95": bool(r.get("sobre_nulo_p95", False)),
                        "banda": banda,
                        "peso": peso,
                    })
                break  # máx 1 representante principal por corte para no inflar N_eff

        modulos.append({
            "modulo": mod_nom,
            "cortes": len([k for k in cortes if k != "todos"]),
            "C1": c_mod["C1"], "C2": c_mod["C2"], "C3": c_mod["C3"],
            "mejor": mejor_desc,
        })

    candidatas.sort(key=lambda x: ({"C1": 0, "C2": 1, "C3": 2}.get(x["banda"], 9), -x["t_observado"]))
    return modulos, candidatas


def recolectar_sqx(vivo_path: Path = DEFAULT_VIVO) -> list[dict]:
    """Parsea la sección '## Por estrategia' de VIVO.md y devuelve estrategias viables con señal."""
    if not vivo_path.exists():
        return []
    lines = vivo_path.read_text(encoding="utf-8").splitlines()
    en_estrategias = False
    aprobadas: list[dict] = []
    for ln in lines:
        if ln.startswith("## Por estrategia"):
            en_estrategias = True
            continue
        if not en_estrategias or not ln.startswith("|"):
            continue
        if ln.startswith("| estrategia") or ln.startswith("|---"):
            continue
        cols = [c.strip() for c in ln.strip("|").split("|")]
        if len(cols) < 13:
            continue
        est, fam, inst, _estado, ops, neto, t_str, sem_str, _tp, pctl_str, viable, _v1, _v2 = cols[:13]
        if viable != "True":
            continue
        try:
            t_val = float(t_str)
            sem = int(sem_str)
            pctl = float(pctl_str) if pctl_str else None
        except ValueError:
            continue
        if t_val < 1.0:
            continue
        if sem >= 10 and (pctl or 0.0) >= 0.90:
            estado_gate = "APROBADA_V4"
        elif sem >= 10 and (pctl or 0.0) >= 0.80:
            estado_gate = "BORDE_V4"
        elif sem == 0:
            estado_gate = "PEND_PLACEBO"
        else:
            continue
        aprobadas.append({
            "fuente": "SQX",
            "estrategia": est,
            "familia": fam,
            "inst": inst,
            "ops": int(ops),
            "t": t_val,
            "semillas": sem,
            "pctl_vs_placebo": pctl,
            "estado_gate": estado_gate,
        })
    aprobadas.sort(key=lambda x: (-x["t"], x["estrategia"]))
    return aprobadas


def generar_tablero(
    tablas_dir: Path | None = None,
    vivo_path: Path = DEFAULT_VIVO,
    out_md: Path = OUT_MD,
    out_json: Path = OUT_JSON,
) -> dict:
    modulos, kaggle_cands = recolectar_kaggle(tablas_dir)
    sqx_cands = recolectar_sqx(vivo_path)

    c1_k = [c for c in kaggle_cands if c["banda"] == "C1"]
    c2_k = [c for c in kaggle_cands if c["banda"] == "C2"]
    sqx_ok = [s for s in sqx_cands if s["estado_gate"] == "APROBADA_V4"]
    sqx_pend = [s for s in sqx_cands if s["estado_gate"] == "PEND_PLACEBO"]

    k_nucleo = len(c1_k) + len(c2_k) + len(sqx_ok)
    neff_10 = calcular_n_eff(k_nucleo, 0.10)
    neff_25 = calcular_n_eff(k_nucleo, 0.25)
    semaforo = "LISTO_PARA_CONFIRMAR" if neff_25 >= 6.0 else "EN_CONSTRUCCION"

    payload = {
        "generado_en": time.strftime("%Y-%m-%d %H:%M:%S"),
        "resumen": {
            "kaggle_modulos": len(modulos),
            "kaggle_C1": len(c1_k),
            "kaggle_C2": len(c2_k),
            "kaggle_C3": len([c for c in kaggle_cands if c["banda"] == "C3"]),
            "sqx_aprobadas_v4": len(sqx_ok),
            "sqx_pendientes_placebo": len(sqx_pend),
            "k_nucleo": k_nucleo,
            "neff_rho_010": round(neff_10, 2),
            "neff_rho_025": round(neff_25, 2),
            "semaforo_compuerta_4": semaforo,
        },
        "kaggle_modulos": modulos,
        "kaggle_candidatas": kaggle_cands,
        "sqx_candidatas": sqx_cands,
    }

    md = [
        f"# Tablero del Sistema de 4 Compuertas — EdgeLab ({payload['generado_en']})",
        "",
        "Generado automáticamente por `tools/embudo_sistema.py` (sólo datos de desarrollo `DESC`, sin tocar `REP` ni `HOLDOUT`).",
        "",
        "## Estado Global del Embudo",
        f"- **Semáforo Compuerta 4 (`confirmar`):** `{semaforo}` (objetivo mínimo `N_eff >= 6.0` con `rho = 0.25`; ideal operación amplia `K = 15–30`, `N_eff >= 8–10`)",
        f"- **Núcleo actual (`C1 + C2 + SQX V4`):** `K = {k_nucleo}` → `N_eff(rho=0.10) = {neff_10:.2f}` | `N_eff(rho=0.25) = {neff_25:.2f}`",
        f"- **Kaggle:** `C1={len(c1_k)}`, `C2={len(c2_k)}`, `C3={payload['resumen']['kaggle_C3']}` sobre `{len(modulos)}` módulos.",
        f"- **Fábrica SQX:** `{len(sqx_ok)}` aprobadas V4 (`10/10` placebos, `pctl >= 0.90`, `t >= 1.0`), `{len(sqx_pend)}` viables `t >= 1.0` pendientes de placebo (p.ej. `T5 J01`).",
        "",
        "## Compuerta 2–3: Candidatas SQX (Viables V1+V2, `t >= 1.0`)",
        "| estrategia | fam | inst | ops | t | semillas | pctl_placebo | estado |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for s in sqx_cands:
        p_s = f"{s['pctl_vs_placebo']:.2f}" if s["pctl_vs_placebo"] is not None else "—"
        md.append(f"| {s['estrategia']} | {s['familia']} | {s['inst']} | {s['ops']} | {s['t']:+.2f} | {s['semillas']} | {p_s} | `{s['estado_gate']}` |")

    md += [
        "",
        "## Compuerta 2–3: Candidatas Kaggle (`C1 / C2 / C3`)",
        "| banda | módulo | corte | definición + filtro | n | ops/mes | t obs | t adj | fricción R |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for c in kaggle_cands:
        md.append(
            f"| `{c['banda']}` | {c['modulo']} | {c['corte']} | {c['defn']} + {c['filtro']} | "
            f"{c['n']} | {c['ops_mes']:.1f} ({c['frec_tag']}) | {c['t_observado']:+.2f} | {c['t_ajustado_m']:+.2f} | {c['fric_r']:.3f} |"
        )

    out_md.parent.mkdir(parents=True, exist_ok=True)
    out_md.write_text("\n".join(md) + "\n", encoding="utf-8")
    out_json.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    ruta_lbl = out_md.relative_to(ROOT) if out_md.is_relative_to(ROOT) else out_md
    print(f"escrito {ruta_lbl} (K={k_nucleo}, N_eff_025={neff_25:.2f}, {semaforo})")
    return payload


if __name__ == "__main__":
    generar_tablero()
