#!/usr/bin/env python3
"""Calibración causal del Generador de Regímenes bajo `HOLDOUT-A5` (2019-07 .. 2026-09).

Compara 4 arquitecturas sobre exactamente las mismas fechas VIVO (`t >= 315` en `DESC+REP` unificado, 142 estrategias):
  - G1_2ET_BASE:                2 Etapas (`w_is=189, w_rep=84, alpha_bh=0.15, min_meseta=0.35, max_corr=0.45`)
  - G2_2ET_CALIBRADO_A5:        2 Etapas calibrado para A5 (`w_is=189, w_rep=126, alpha_bh=0.25, min_meseta=0.25, max_corr=0.45`)
  - G3_1ET_MESETA_DECORR:       1 Etapa con meseta + filtro de correlación (`w_is=189, k_top=10, min_meseta=0.35, max_corr=0.45`)
  - G4_1ET_MESETA_DECORR_EPROC: G3 + E-process causal individual por estrategia (`lam=0.35, sonda=0.25x si <=0.25 pico`)

Evalúa cada arquitectura con Control Nulo de volteo de signo por sesión (`B=60`), perfil de regímenes macro (`VOL/ESTRES/TASAS/EVENTO`),
E-process de cartera y genera el Tablero de Candidatos HOY (`<= 2026-09-30`) de la arquitectura ganadora.

Salidas:
  - docs/research/calibracion_generador_20261208/INFORME_CALIBRACION_GENERADOR.md
  - docs/research/calibracion_generador_20261208/RESULTADOS_CALIBRACION_GENERADOR.json
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from edgelab.research import motor_regimen_2etapas as MR  # noqa: E402
from edgelab.research import regimen_meseta as RG  # noqa: E402
from edgelab.research import riesgo_metricas as RM  # noqa: E402
from tools import motor_regimen_unificado_a5 as MRU  # noqa: E402

OUT_DIR = ROOT / "docs" / "research" / "calibracion_generador_20261208"
T_INICIO = 189 + 126  # 315: ventana común exacta para comparar 2-etapas w_rep=126 y 1-etapa


def _correr_variante(u: MR.UniversoDiario, cfg: dict[str, Any], paso: int = 21) -> dict[str, Any]:
    """Ejecuta walk-forward causal desde T_INICIO para una variante de selección + opcional E-process individual."""
    d_total, m = u.R.shape
    usar_e2 = bool(cfg["usar_e2"])
    usar_eproc_ind = bool(cfg["usar_eproc_ind"])

    # Estado causal del E-process individual por estrategia
    e_val = np.ones(m, dtype=float)
    e_pico = np.ones(m, dtype=float)
    e_valle = np.ones(m, dtype=float)
    activo = np.ones(m, dtype=bool)
    lam, umb_off, umb_on, sonda = 0.35, 0.25, 1.50, 0.25

    r_vivo_dias: list[float] = []
    ses_vivo: list[int] = []
    surv_counts: list[int] = []
    ultimos_eleg: list[int] = []

    fold_stops = list(range(T_INICIO, d_total, paso))
    fold_idx = 0
    elegidos_cur: list[int] = []

    for t in range(T_INICIO, d_total):
        if fold_idx < len(fold_stops) and t == fold_stops[fold_idx]:
            if usar_e2:
                s0, s1 = t - cfg["w_rep"] - cfg["w_is"], t - cfg["w_rep"]
                r0, r1 = t - cfg["w_rep"], t
                e1 = MR.seleccionar_etapa1(
                    u, s0, s1, k_top=cfg["k_top"], min_ops_is=15, min_dias_is=15,
                    max_friccion_rel=0.08, min_meseta=cfg["min_meseta"], max_por_grupo=2,
                    max_corr_mismo_grupo=cfg["max_corr"],
                )
                e2 = MR.replicar_etapa2(
                    u, e1["indices"], r0, r1, min_ops_rep=8, min_dias_rep=8, alpha_bh=cfg["alpha_bh"]
                )
                elegidos_cur = list(e2["sobrevivientes"])
            else:
                s0, s1 = t - cfg["w_is"], t
                e1 = MR.seleccionar_etapa1(
                    u, s0, s1, k_top=cfg["k_top"], min_ops_is=15, min_dias_is=15,
                    max_friccion_rel=0.08, min_meseta=cfg["min_meseta"], max_por_grupo=2,
                    max_corr_mismo_grupo=cfg["max_corr"],
                )
                elegidos_cur = list(e1["indices"])
            surv_counts.append(len(elegidos_cur))
            ultimos_eleg = elegidos_cur
            fold_idx += 1

        if elegidos_cur:
            if usar_eproc_ind:
                w = np.array([1.0 if activo[j] else sonda for j in elegidos_cur], dtype=float)
                val = float(np.sum(w * u.R[t, elegidos_cur]) / max(np.sum(w), 1e-9))
            else:
                val = float(np.mean(u.R[t, elegidos_cur]))
        else:
            val = 0.0

        r_vivo_dias.append(val)
        ses_vivo.append(int(u.fechas[t]))

        if usar_eproc_ind:
            act_t = u.C[t] > 0.0
            if np.any(act_t):
                rc = np.clip(u.R[t, act_t], -2.0, 2.0)
                mult = np.maximum(0.10, 1.0 + lam * rc)
                e_val[act_t] *= mult
                ix_a = np.flatnonzero(act_t)
                for j in ix_a:
                    if activo[j]:
                        if e_val[j] > e_pico[j]:
                            e_pico[j] = e_val[j]
                        elif e_val[j] / max(e_pico[j], 1e-12) <= umb_off:
                            activo[j] = False
                            e_valle[j] = e_val[j]
                    else:
                        if e_val[j] < e_valle[j]:
                            e_valle[j] = e_val[j]
                        elif e_val[j] / max(e_valle[j], 1e-12) >= umb_on:
                            activo[j] = True
                            e_pico[j] = e_val[j]

    r_arr = np.asarray(r_vivo_dias, dtype=float)
    s_arr = np.asarray(ses_vivo, dtype=np.int64)
    res_d = MR._resumen_serie_diaria(r_arr)
    mdd = float(abs(res_d["mdd_r"]))
    ret_mdd = float(res_d["r_total"] / mdd) if mdd > 1e-9 else 0.0
    return {
        "dias": int(len(r_arr)),
        "folds_totales": len(surv_counts),
        "folds_activos": int(sum(1 for c in surv_counts if c > 0)),
        "media_elegidos": float(np.mean(surv_counts)) if surv_counts else 0.0,
        "r_total": float(res_d["r_total"]),
        "r_medio_dia": float(res_d["r_medio_dia"]),
        "sharpe_anual": float(res_d["sharpe_anual"]),
        "mdd_r": float(res_d["mdd_r"]),
        "ret_mdd": ret_mdd,
        "_ses_vivo": s_arr,
        "_r_vivo": r_arr,
        "_ultimos_eleg": ultimos_eleg,
        "_activo_eproc": activo.copy(),
    }


def _nulo_variante(u: MR.UniversoDiario, obs_sh: float, obs_r: float, cfg: dict[str, Any], B: int = 60, seed: int = 20261208) -> dict[str, float]:
    rng = np.random.default_rng(seed)
    d = len(u.fechas)
    sh_n = np.zeros(B, dtype=float)
    r_n = np.zeros(B, dtype=float)
    el_n = np.zeros(B, dtype=float)
    for b in range(B):
        sgn = rng.choice([-1.0, 1.0], size=d)[:, None]
        u_b = MR.UniversoDiario(
            fechas=u.fechas, R=u.R * sgn, C=u.C, nombres=u.nombres,
            familias=u.familias, instrumentos=u.instrumentos, sensores=u.sensores,
            es_cruzado=u.es_cruzado, vecinos=u.vecinos, friccion_rel=u.friccion_rel,
        )
        out_b = _correr_variante(u_b, cfg)
        sh_n[b] = out_b["sharpe_anual"]
        r_n[b] = out_b["r_medio_dia"]
        el_n[b] = out_b["media_elegidos"]
    return {
        "p_regimen_sharpe": float(np.mean(sh_n >= obs_sh)),
        "p_regimen_r_medio": float(np.mean(r_n >= obs_r)),
        "null_sharpe_med": float(np.median(sh_n)),
        "null_eleg_media": float(np.mean(el_n)),
    }


def main() -> None:
    t0 = time.perf_counter()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    univ, cal_df, _ = MRU.construir_universo_unificado(incluir_ops=True)
    tab_reg = RG.cargar_tabla_regimenes_causales()

    variantes = [
        ("G1_2ET_BASE", dict(usar_e2=True, usar_eproc_ind=False, w_is=189, w_rep=84, k_top=15, alpha_bh=0.15, min_meseta=0.35, max_corr=0.45)),
        ("G2_2ET_CALIBRADO_A5", dict(usar_e2=True, usar_eproc_ind=False, w_is=189, w_rep=126, k_top=15, alpha_bh=0.25, min_meseta=0.25, max_corr=0.45)),
        ("G3_1ET_MESETA_DECORR", dict(usar_e2=False, usar_eproc_ind=False, w_is=189, w_rep=0, k_top=10, alpha_bh=1.0, min_meseta=0.35, max_corr=0.45)),
        ("G4_1ET_MESETA_DECORR_EPROC", dict(usar_e2=False, usar_eproc_ind=True, w_is=189, w_rep=0, k_top=10, alpha_bh=1.0, min_meseta=0.35, max_corr=0.45)),
    ]

    resultados: list[dict[str, Any]] = []
    mejor_out = None
    mejor_score = -1e9

    for nom, cfg in variantes:
        print(f">>> Corriendo {nom}...", flush=True)
        out = _correr_variante(univ, cfg)
        nulo = _nulo_variante(univ, out["sharpe_anual"], out["r_medio_dia"], cfg, B=60)
        sv, rv = out.pop("_ses_vivo"), out.pop("_r_vivo")
        ult, act_ep = out.pop("_ultimos_eleg"), out.pop("_activo_eproc")
        mitad = len(sv) // 2
        reg_v = RG.analizar_regimenes_estrategia(sv[:mitad], rv[:mitad], sv[mitad:], rv[mitad:], "NQ", tab_reg, min_n_bucket=25)
        ep_v = RG.gestor_eprocess_regimen(sv, rv)

        item = {
            "nombre": nom,
            "config": cfg,
            "metricas": out,
            "nulo": nulo,
            "regimen_vivo_perfil": reg_v.get("perfil", "-"),
            "regimen_vivo_base1": reg_v.get("base_desc", {}).get("mean_R"),
            "regimen_vivo_base2": reg_v.get("base_rep", {}).get("mean_R"),
            "eprocess_cartera": ep_v,
        }
        resultados.append(item)
        sc = out["sharpe_anual"] - 2.0 * nulo["p_regimen_sharpe"]
        if sc > mejor_score:
            mejor_score = sc
            mejor_out = {"nombre": nom, "cfg": cfg, "ultimos_eleg": ult, "act_ep": act_ep}

    # Tablero de candidatos HOY (`<= 2026-09-30`) de la arquitectura ganadora + G3/G4 última ventana
    m_desc = (cal_df["bloque"] == "DESC").to_numpy()
    m_rep = (cal_df["bloque"] == "REP").to_numpy()
    d_total = len(univ.fechas)
    cfg_top = mejor_out["cfg"]
    e1_hoy = MR.seleccionar_etapa1(
        univ, d_total - cfg_top["w_is"], d_total, k_top=12, min_ops_is=15, min_dias_is=15,
        max_friccion_rel=0.08, min_meseta=cfg_top["min_meseta"], max_por_grupo=2,
        max_corr_mismo_grupo=cfg_top["max_corr"],
    )
    st_hoy = e1_hoy["stats"]
    tablero_hoy: list[dict[str, Any]] = []
    for j in e1_hoy["indices"]:
        r_j = univ.R[:, j]
        m_act = np.abs(r_j) > 1e-12
        ep_j = RG.gestor_eprocess_regimen(univ.fechas[m_act], r_j[m_act])
        rg_j = RG.analizar_regimenes_estrategia(
            univ.fechas[m_desc & m_act], r_j[m_desc & m_act],
            univ.fechas[m_rep & m_act], r_j[m_rep & m_act],
            univ.instrumentos[j], tab_reg, min_n_bucket=15,
        )
        tablero_hoy.append({
            "nombre": univ.nombres[j],
            "familia": univ.familias[j],
            "instrumento": univ.instrumentos[j],
            "n_ops_reciente": int(st_hoy["n_ops"][j]),
            "mu_r_reciente": float(st_hoy["mu"][j]),
            "t_ses_reciente": float(st_hoy["t_ses"][j]),
            "meseta": float(e1_hoy["meseta"][j]),
            "regimen_perfil": rg_j.get("perfil", "-"),
            "eprocess_estado": ep_j["estado_final"],
            "eprocess_ret_mdd": ep_j["gestionada"]["ret_mdd"],
        })

    final = {
        "fecha": "2026-12-08",
        "tiempo_s": round(time.perf_counter() - t0, 1),
        "ventana_vivo": [int(univ.fechas[T_INICIO]), int(univ.fechas[-1])],
        "variantes": resultados,
        "ganadora": mejor_out["nombre"],
        "tablero_hoy": tablero_hoy,
    }
    (OUT_DIR / "RESULTADOS_CALIBRACION_GENERADOR.json").write_text(
        json.dumps(final, indent=1, ensure_ascii=False, default=float), encoding="utf-8"
    )

    md = [
        "# Calibración del Generador de Regímenes bajo `HOLDOUT-A5`",
        "",
        f"Fecha: `2026-12-08` | Script: `tools/calibrar_generador_a5.py` | Ventana `VIVO` común: `{final['ventana_vivo']}` (`n={d_total - T_INICIO}` días) | Tiempo: `{final['tiempo_s']}s`",
        "Gobernanza: **0 sesiones `HOLDOUT A5`, `EMBARGO` ni `TERMINAL >= 2026-10-01` leídas**; nulo `B=60` por volteo de sesión.",
        "",
        "## Comparación justa sobre idénticos días `VIVO` (`t >= 315`)",
        "",
        "| Variante | Folds act. | Eleg./fold | `R` Total | Sharpe | `MDD_R` | `Ret/MDD` | `p_regimen_Sh` (`nulo med`) | Perfil `VIVO` | E-Process Cartera |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---|---|",
    ]
    for it in resultados:
        mt, nl, ep = it["metricas"], it["nulo"], it["eprocess_cartera"]
        md.append(
            f"| **`{it['nombre']}`** | {mt['folds_activos']}/{mt['folds_totales']} | {mt['media_elegidos']:.1f} | "
            f"{mt['r_total']:+.2f} | **{mt['sharpe_anual']:.2f}** | {mt['mdd_r']:.2f} | **{mt['ret_mdd']:.2f}** | "
            f"**{nl['p_regimen_sharpe']:.4f}** (`{nl['null_sharpe_med']:.2f}`) | `{it['regimen_vivo_perfil']}` | "
            f"{ep['base']['ret_mdd']:.2f} -> {ep['gestionada']['ret_mdd']:.2f} (`{ep['estado_final']}`) |"
        )

    md.extend([
        "",
        f"## Tablero de Candidatos Activos (`<= 2026-09-30`) — Arquitectura Ganadora: **`{mejor_out['nombre']}`**",
        "",
        "| Candidato | Familia | Inst. | `n_ops` (`189d`) | `mu_R` (`t_ses`) | Meseta | Perfil Régimen | E-Process (`Ret/MDD`) |",
        "|---|---|---|---:|---:|---:|---|---|",
    ])
    for row in tablero_hoy:
        md.append(
            f"| `{row['nombre']}` | `{row['familia']}` | {row['instrumento']} | {row['n_ops_reciente']} | "
            f"{row['mu_r_reciente']:+.3f} (`{row['t_ses_reciente']:.2f}`) | {row['meseta']:.2f} | "
            f"`{row['regimen_perfil']}` | `{row['eprocess_estado']}` ({row['eprocess_ret_mdd']:.2f}) |"
        )

    md_path = OUT_DIR / "INFORME_CALIBRACION_GENERADOR.md"
    md_path.write_text("\n".join(md), encoding="utf-8")
    print(f"OK -> {md_path}")


if __name__ == "__main__":
    main()
