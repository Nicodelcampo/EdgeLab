#!/usr/bin/env python3
"""Evaluación única confirmatoria en HOLDOUT A5 de `T3_2A_SEGUNDO_INTENTO_NQ` (2018-01 .. 2026-09).

Gobernanza:
  - `TERMINAL >= 2026-10-01` permanece 100% SELLADO (`d1 = 20260930`).
  - Verifica `holdout_ventanas.problemas("SEGUNDO_INTENTO_NQ", ...)` y registra la apertura única en
    `docs/research/HOLDOUT_VENTANAS.jsonl` ANTES de leer `HOLDOUT A5`.
  - Cortes de cuantiles congelados exclusivamente sobre `DESC`; reglas congeladas en `PREREGISTRO.md`.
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

from edgelab import costos, holdout  # noqa: E402
from edgelab.research import a5 as A5  # noqa: E402
from edgelab.research import (  # noqa: E402
    grilla_generica as GG,
    grilla_masiva as GM,
    holdout_ventanas as HV,
    regimen_meseta as RG,
    riesgo_metricas as RM,
    segundo_intento,
)
from tools import rescate_tier1a_a5 as RT1A  # noqa: E402

FAMILIA = "SEGUNDO_INTENTO_NQ"
CID = "SEGUNDO_INTENTO_NQ::holdout_a5_20261208"
OUT_DIR = ROOT / "docs" / "research" / "holdout_a5_segundo_intento_20261208"
DESDE = 20180102
HASTA = 20260930
FRIC_MAX_R = 0.08
MULT_USD = 2.0

REGLAS_CONGELADAS = [
    {"nombre": "N2_r1_ah0_d0_CONF_Z1", "celda": [2, 1, 0, 0, 0], "rol": "PRIMARIA"},
    {"nombre": "N0_r2_ah2_d0_CONF_2R", "celda": [0, 2, 2, 0, 3], "rol": "PAR_DECORR"},
]


def _registrar_apertura_si_falta() -> None:
    probs = HV.problemas(FAMILIA, DESDE, CID)
    if probs:
        raise RuntimeError(f"Apertura HOLDOUT bloqueada para {CID}: {probs}")
    vig = [r for r in HV.aperturas_vigentes(FAMILIA) if r.get("cid") == CID]
    if vig:
        return
    row = {
        "tipo": "apertura",
        "familia": FAMILIA,
        "cid": CID,
        "desde": DESDE,
        "hasta": HASTA,
        "ts": time.time(),
        "autorizacion": "Nico, 2026-12-08, chat: 'las dos cosas' tras pasar DESC+REP p_Simes=0.0001 y p_null=0.005; TERMINAL >= 2026-10-01 sigue sellado.",
        "preregistro": "docs/research/holdout_a5_segundo_intento_20261208/PREREGISTRO.md",
    }
    with HV.LIBRO.open("a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")


def _sign_flip(ses: np.ndarray, r: np.ndarray, B: int = 500, seed: int = 20261208) -> float:
    if len(r) < 5:
        return 1.0
    obs = float(np.mean(r))
    us, inv = np.unique(ses, return_inverse=True)
    if len(us) < 3:
        return 1.0
    rng = np.random.default_rng(seed)
    ge = 0
    for _ in range(B):
        flips = rng.choice([-1.0, 1.0], size=len(us))[inv]
        if float(np.mean(r * flips)) >= obs:
            ge += 1
    return float(ge / B)


def _metricas_particion(ses, pnl_neto, r_bruto, r_neto, r_adv, risk, fric_base, mask) -> dict[str, Any]:
    n = int(np.sum(mask))
    if n == 0:
        return {"n": 0, "n_ses": 0, "bruto_R": np.nan, "neto_R": np.nan, "adv_R": np.nan, "p_ses": 1.0, "p_null": 1.0, "diag": {}}
    s = ses[mask]
    rn = r_neto[mask]
    m_b, _, _ = A5.cluster(s, r_bruto[mask])
    m_n, se_n, p_n = A5.cluster(s, rn)
    m_a, _, _ = A5.cluster(s, r_adv[mask])
    diag = RM.diagnostico_r_vs_puntos(s, pnl_neto[mask], risk[mask], fric_base, mult_usd=MULT_USD)
    return {
        "n": n,
        "n_ses": int(len(np.unique(s))),
        "bruto_R": float(m_b),
        "neto_R": float(m_n),
        "adv_R": float(m_a),
        "se_R": float(se_n),
        "p_ses": float(p_n),
        "p_null": _sign_flip(s, rn, B=500),
        "frac_anios_pos": float(A5.frac_anios_positivos(s, rn)),
        "diag": diag,
    }


def main() -> None:
    t0 = time.perf_counter()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    _registrar_apertura_si_falta()

    print("[HOLDOUT A5] Cargando NQ M1 NT8 2018-01 .. 2026-09 (TERMINAL >= 2026-10-01 sellado)...", flush=True)
    ctx_nq = RT1A.cargar_ctx_m1("NQ", 0.25, DESDE, HASTA)
    D_raw = segundo_intento.disparos(ctx_nq)
    D = D_raw.reset_index(drop=True).copy()
    if "ses" not in D:
        D["ses"] = np.asarray(ctx_nq["ses"])[D["k"].to_numpy(dtype=np.intp)]
    # Bloquear TERMINAL fail-closed aunque cargar_ctx_m1 ya corta en HASTA=20260930
    bad_term = [int(s) for s in D["ses"] if holdout.es_holdout_trade_date(int(s))]
    if bad_term:
        raise ValueError(f"Contiene TERMINAL: {bad_term[:3]}")

    D["bloque"] = A5.bloques(D["ses"].to_numpy())
    D = D[D["bloque"].isin(["DESC", "REP", "HOLDOUT"])].reset_index(drop=True)

    # Cortes congelados SOLO en DESC
    D_desc = D[D["bloque"] == "DESC"].reset_index(drop=True)
    cortes = GG.cortes_e0(D_desc, segundo_intento.VARIABLES)
    P = GG.perillas(segundo_intento, cortes)
    b_all = GG.discretizar(D, segundo_intento.VARIABLES, cortes)

    mask_union = np.zeros(len(D), dtype=bool)
    for rg in REGLAS_CONGELADAS:
        mask_union |= GM.mascara(P[:-1], b_all, tuple(rg["celda"][:-1]))

    D_sub = D[mask_union].reset_index(drop=True)
    b_sub = [arr[mask_union] for arr in b_all]
    used_ej = sorted({int(rg["celda"][-1]) for rg in REGLAS_CONGELADAS})
    proxy = RT1A._ExpEjecSubset(segundo_intento, used_ej)
    uf_arr = np.asarray(used_ej, dtype=np.int64)

    di, ei_s, pnl, _, _, O, fb, _ = GG.simular_ops(proxy, D_sub, ctx_nq, retraso=0, devolver_O=True, devolver_barras=True)
    ei = uf_arr[ei_s] if len(ei_s) else ei_s
    risk = GG.riesgo_ops(O, fb, ctx_nq) if len(O) else np.array([], dtype=float)
    geo_ok = RT1A._geo_valida(O, fb, ctx_nq)
    ok_sim = np.isfinite(pnl) & np.isfinite(risk) & (risk > 0.0) & geo_ok

    fric_base = float(costos.friccion_rt_puntos("NQ", "base"))
    fric_adv = float(costos.friccion_rt_puntos("NQ", "adverso"))
    pnl_neto = np.where(ok_sim, pnl - fric_base, np.nan)
    r_bruto = np.where(ok_sim, pnl / risk, np.nan)
    r_neto = np.where(ok_sim, (pnl - fric_base) / risk, np.nan)
    r_adv = np.where(ok_sim, (pnl - fric_adv) / risk, np.nan)
    fric_rel = np.where(ok_sim, fric_base / risk, np.inf)
    op_ok = ok_sim & (fric_rel <= FRIC_MAX_R)

    idx_sub = [arr[di] for arr in b_sub] + [ei]
    ses_ops = D_sub["ses"].to_numpy(dtype=np.int64)[di]
    blq_ops = D_sub["bloque"].to_numpy()[di]
    tab_reg = RG.cargar_tabla_regimenes_causales()

    out_reglas: list[dict[str, Any]] = []
    series_ho_22: dict[str, dict[int, float]] = {}

    for rg in REGLAS_CONGELADAS:
        mc = GM.mascara(P, idx_sub, tuple(rg["celda"])) & op_ok
        particiones = {}
        for tag, m_p in (
            ("DESC_18_26", mc & (blq_ops == "DESC")),
            ("DESC_22_26", mc & (blq_ops == "DESC") & (ses_ops >= 20220101)),
            ("REP_18_26", mc & (blq_ops == "REP")),
            ("REP_22_26", mc & (blq_ops == "REP") & (ses_ops >= 20220101)),
            ("HOLDOUT_A5_18_26", mc & (blq_ops == "HOLDOUT")),
            ("HOLDOUT_A5_22_26", mc & (blq_ops == "HOLDOUT") & (ses_ops >= 20220101)),
        ):
            particiones[tag] = _metricas_particion(ses_ops, pnl_neto, r_bruto, r_neto, r_adv, risk, fric_base, m_p)

        # Buckets congelados en DESC -> HOLDOUT
        m_d = mc & (blq_ops == "DESC")
        m_h = mc & (blq_ops == "HOLDOUT")
        bkt_d = RM.descomposicion_buckets_stop(pnl_neto[m_d], risk[m_d], fric_base)
        bkt_h = RM.descomposicion_buckets_stop(pnl_neto[m_h], risk[m_h], fric_base, cortes_pts=bkt_d["cortes_pts"])

        # Sizing en HOLDOUT A5 (2018-26 y 2022-26)
        m_h22 = m_h & (ses_ops >= 20220101)
        sz_fijo = RM.simular_sizing_operaciones(ses_ops[m_h], pnl_neto[m_h], risk[m_h], MULT_USD, "fijo_1m", 200.0)
        sz_inv = RM.simular_sizing_operaciones(ses_ops[m_h], pnl_neto[m_h], risk[m_h], MULT_USD, "inv_stop_floor_min1", 200.0)
        sz_fijo.pop("pnl_diario", None)
        sz_inv.pop("pnl_diario", None)

        reg_h = RG.analizar_regimenes_estrategia(ses_ops[m_d], r_neto[m_d], ses_ops[m_h], r_neto[m_h], "NQ", tab_reg, min_n_bucket=10)
        ep_all = RG.gestor_eprocess_regimen(ses_ops[mc], r_neto[mc])

        # Serie diaria en HOLDOUT 2018-26 en R para verificar par decorrelacionado
        if np.any(m_h):
            s_grp = pd.Series(r_neto[m_h]).groupby(ses_ops[m_h], sort=True).sum()
            series_ho_22[rg["nombre"]] = {int(k): float(v) for k, v in s_grp.items()}
        else:
            series_ho_22[rg["nombre"]] = {}

        out_reglas.append({
            "nombre": rg["nombre"],
            "rol": rg["rol"],
            "celda": rg["celda"],
            "particiones": particiones,
            "buckets_desc": bkt_d,
            "buckets_holdout": bkt_h,
            "sizing_holdout_18_26": {"fijo_1m": sz_fijo, "inv_stop_floor_min1": sz_inv},
            "regimenes_desc_vs_holdout": reg_h,
            "eprocess_total": ep_all,
        })

    # Verificación del par decorrelacionado en HOLDOUT A5
    n1, n2 = REGLAS_CONGELADAS[0]["nombre"], REGLAS_CONGELADAS[1]["nombre"]
    all_ho_ses = sorted(set(series_ho_22[n1]) | set(series_ho_22[n2]))
    par_ho = {}
    if len(all_ho_ses) >= 5:
        x1 = np.array([series_ho_22[n1].get(s, 0.0) for s in all_ho_ses], dtype=float)
        x2 = np.array([series_ho_22[n2].get(s, 0.0) for s in all_ho_ses], dtype=float)
        s1, s2 = np.std(x1, ddof=1), np.std(x2, ddof=1)
        corr_ho = float(np.corrcoef(x1, x2)[0, 1]) if s1 > 1e-12 and s2 > 1e-12 else 0.0
        combo = 0.5 * x1 + 0.5 * x2
        mdd_c = RM._mdd_desde_serie(combo)
        par_ho = {
            "n_ses_activas": len(all_ho_ses),
            "corr_holdout": corr_ho,
            "sum_R_primaria": float(np.sum(x1)),
            "sum_R_par": float(np.sum(x2)),
            "sum_R_combo": float(np.sum(combo)),
            "mdd_R_combo": float(mdd_c),
            "ret_mdd_combo": float(np.sum(combo) / mdd_c) if mdd_c > 1e-12 else 0.0,
        }

    prim_22 = out_reglas[0]["particiones"]["HOLDOUT_A5_22_26"]
    prim_18 = out_reglas[0]["particiones"]["HOLDOUT_A5_18_26"]
    ok_22 = (
        prim_22["n"] >= 10 and prim_22["neto_R"] > 0 and prim_22["adv_R"] > 0
        and prim_22["p_ses"] <= 0.05 and prim_22["diag"].get("sesgo_puntos_ok", False)
    )
    ok_18 = (
        prim_18["n"] >= 15 and prim_18["neto_R"] > 0 and prim_18["adv_R"] > 0
        and prim_18["p_ses"] <= 0.05 and prim_18["diag"].get("sesgo_puntos_ok", False)
    )
    veredicto = "**APROBADA_HOLDOUT_A5**" if (ok_22 or ok_18) else ("PISTA_POSITIVA_NO_SIGNIFICATIVA" if prim_18["neto_R"] > 0 or prim_22["neto_R"] > 0 else "RECHAZADA_EN_HOLDOUT_A5")

    res = {
        "fecha": "2026-12-08",
        "cid": CID,
        "tiempo_s": round(time.perf_counter() - t0, 1),
        "veredicto": veredicto,
        "reglas": out_reglas,
        "par_decorrelacionado_holdout": par_ho,
    }
    (OUT_DIR / "RESULTADO_HOLDOUT_A5.json").write_text(
        json.dumps(res, indent=1, ensure_ascii=False, default=float), encoding="utf-8"
    )

    md = [
        f"# Resultado Apertura Única `HOLDOUT A5` — `{FAMILIA}`",
        "",
        f"Fecha: `2026-12-08` | `cid`: `{CID}` | Tiempo: `{res['tiempo_s']}s` | **Veredicto Final: {veredicto}**",
        "Gobernanza: cortes calculados SOLO en `DESC`; `HOLDOUT_VENTANAS.jsonl` registrado antes de leer `HOLDOUT A5`; **`TERMINAL >= 2026-10-01` 100% SELLADO**.",
        "",
        "## Resultados congelados por partición (`DESC` -> `REP` -> `HOLDOUT A5`)",
        "",
    ]
    for rg in out_reglas:
        md.append(f"### `{rg['nombre']}` ({rg['rol']}, celda=`{rg['celda']}`)")
        md.append("| Partición | `n` (`ses`) | Bruto `R` | Neto `R` | Adv `R` | `p_ses` | `p_null (B=500)` | `PF_R / PF_pts` | `%yr+` | `sesgo_pts_ok` |")
        md.append("|---|---:|---:|---:|---:|---:|---:|---|---:|---|")
        for ptag in ("DESC_18_26", "DESC_22_26", "REP_18_26", "REP_22_26", "HOLDOUT_A5_18_26", "HOLDOUT_A5_22_26"):
            pt = rg["particiones"][ptag]
            dg = pt.get("diag") or {}
            md.append(
                f"| `{ptag}` | {pt['n']} ({pt['n_ses']}) | {pt['bruto_R']:+.3f} | **{pt['neto_R']:+.3f}** | {pt['adv_R']:+.3f} | "
                f"**{pt['p_ses']:.4f}** | {pt['p_null']:.3f} | {dg.get('pf_R', 0):.2f} / {dg.get('pf_pts', 0):.2f} | "
                f"{pt.get('frac_anios_pos', 0)*100:.0f}% | {dg.get('sesgo_puntos_ok', False)} |"
            )
        sz_f = rg["sizing_holdout_18_26"]["fijo_1m"]
        sz_i = rg["sizing_holdout_18_26"]["inv_stop_floor_min1"]
        ep = rg["eprocess_total"]
        md.extend([
            "",
            f"- Sizing en `HOLDOUT A5 (18-26)` (`MNQ $2/pt`): `1 MNQ fijo` = **${sz_f['sum_usd']:+,.0f}** (`MDD ${sz_f['mdd_usd']:,.0f}`, `Ret/MDD={sz_f['ret_mdd']:.2f}`) vs `inv_stop_floor (1R=$200)` = **${sz_i['sum_usd']:+,.0f}** (`MDD ${sz_i['mdd_usd']:,.0f}`, `Ret/MDD={sz_i['ret_mdd']:.2f}`).",
            f"- E-Process (`DESC+REP+HO`): base `Ret/MDD={ep['base']['ret_mdd']:.2f}` (`MDD={ep['base']['mdd_R']:.2f}R`) -> gestionado **`{ep['gestionada']['ret_mdd']:.2f}`** (`MDD={ep['gestionada']['mdd_R']:.2f}R`), estado `{ep['estado_final']}`.",
            "",
        ])

    if par_ho:
        md.extend([
            "## Verificación del Par Decorrelacionado en `HOLDOUT A5` (`N2_r1_ah0_d0_CONF_Z1 + N0_r2_ah2_d0_CONF_2R`)",
            "",
            f"- Sesiones activas en `HOLDOUT A5`: `{par_ho['n_ses_activas']}` | `corr_HOLDOUT` = **`{par_ho['corr_holdout']:+.3f}`**",
            f"- Suma `R` primaria = `{par_ho['sum_R_primaria']:+.2f} R` | Suma `R` secundaria = `{par_ho['sum_R_par']:+.2f} R` | Combo 50/50 = **`{par_ho['sum_R_combo']:+.2f} R`** (`MDD={par_ho['mdd_R_combo']:.2f} R`, **`Ret/MDD={par_ho['ret_mdd_combo']:.2f}`**).",
            "",
        ])

    md_path = OUT_DIR / "RESULTADO_HOLDOUT_A5.md"
    md_path.write_text("\n".join(md), encoding="utf-8")
    print(f"OK -> {md_path} | veredicto={veredicto}")


if __name__ == "__main__":
    main()
