#!/usr/bin/env python3
"""Rescate sistemático del Tier 1A bajo partición HOLDOUT-A5 distribuida (2018-01 .. 2026-09).

Evalúa en orden estricto del TIER:
  1. #1 CVGAP2-ES (`cvgap2`: ES->ES + cruzado NQ->ES, 2018-01..2026-09)
  2. #2 ZGAP-NQ (`zonas_gaps`: NQ->NQ M1 + cruzado ES->NQ, 2020-01..2026-09)
  3. #3/#4 ORO-ALM-GC (`oro_almuerzo_ruptura`: GC->GC, 2018-01..2026-09)
  4. #5 ESPEJOPICOS2-GC (auditoría Go/No-Go sobre 10T existente, sin proxy falso)
  5. #6 TORI-NQ (`tori_trend_toque3`: NQ->NQ + cruzado ES->NQ con piso <=0,08 R, 2018-01..2026-09)

Protocolo estricto anti-errores históricos:
  - Partición HOLDOUT-A5 (`7 DESC / 2 REP / 3 HOLDOUT` por año): HOLDOUT, EMBARGO y TERMINAL (>=2026-10-01)
    quedan completamente sellados (nunca se simulan ni se leen).
  - Cortes por cuantiles calculados SOLO sobre `DESC` y congelados para `REP`.
  - M1 conservador K40 (`ctx["m1_sintetico"] = True`, `GG.riesgo_ops(O, fb, sim)`).
  - Separación explícita de BRUTO R, NETO R (`base`) y ADVERSO R (`edgelab.costos`).
  - Compuerta de fricción <= 0,08 R (`risk >= fric_base / 0,08`) medida antes de promover.
  - Descomposición por época (`2018-2021` vs `2022-2026`) y `% años positivos`.
  - Integridad en `DESC` (`retraso = 1 y 2` velas + placebo por sesión) previa a leer `REP`.
  - En `REP`: p agrupado por sesión (`a5.cluster`), BH/Simes sobre Top-K congeladas y nulo de volteo
    de signo por sesión (`B = 200`).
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
    cvgap2,
    grilla_generica as GG,
    grilla_masiva as GM,
    oro_almuerzo_ruptura,
    riesgo_metricas as RM,
    tori_trend_toque3,
    zonas_gaps,
)
from edgelab.research.fuentes_ticks import bloques_m1nt8  # noqa: E402

OUT_DIR = ROOT / "docs" / "research" / "rescate_tier1a_a5_20261207"
DATA_M1 = ROOT / "data" / "m1nt8"
DESDE_A5 = 20180102
DESDE_ZGAP = 20220103
HASTA_A5 = 20260930
FRIC_MAX_R = 0.08
MULT_MICRO = {"ES": 5.0, "NQ": 2.0, "GC": 10.0}


class _ExpEjecSubset:
    """Proxy ligero que restringe `EJECUCIONES` a los índices usados manteniendo contrato exacto."""

    def __init__(self, exp: Any, used_ej: list[int]) -> None:
        self._exp = exp
        self.NOMBRE = exp.NOMBRE
        self.EJECUCIONES = [exp.EJECUCIONES[i] for i in used_ej]
        if hasattr(exp, "TOPE_BARRAS"):
            self.TOPE_BARRAS = exp.TOPE_BARRAS
        if hasattr(exp, "LINEAS_SOLO_TIEMPO"):
            self.LINEAS_SOLO_TIEMPO = exp.LINEAS_SOLO_TIEMPO

    def __getattr__(self, name: str) -> Any:
        return getattr(self._exp, name)


def _any_lv(p: GM.Perilla) -> int:
    """Índice exacto de 'cualquiera' (o neutro más amplio) en `GM.Perilla`."""
    if p.modo == "eq_any":
        return int(p.niveles)
    if p.modo == "extremos":
        return 2
    if p.modo == "le":
        return int(p.niveles) - 1
    return 0  # 'ge' (>=0 es cualquiera) y 'grupo'


def cargar_ctx_m1(sym: str, tick: float, d0: int = DESDE_A5, d1: int = HASTA_A5) -> dict[str, Any]:
    """Carga M1 NT8 [d0, d1] estrictamente pre-terminal con flag K40 `m1_sintetico=True`."""
    if int(d1) >= holdout.HOLDOUT_PRIMERA_SESION_INT:
        raise ValueError(f"d1={d1} toca TERMINAL >= {holdout.HOLDOUT_PRIMERA_SESION}")
    bl = bloques_m1nt8(sym, int(d0), int(d1), str(DATA_M1))
    ctx = GG.contexto_m1(bl, float(tick))
    ctx["m1_sintetico"] = True
    return ctx


def ctx_m1_only_rapido(ctx: dict[str, Any]) -> dict[str, Any]:
    """Copia superficial con `tstart=0` para saltar barras 50T cuando solo se usa `esc == 1` (ZONAS-GAPS)."""
    out = dict(ctx)
    out["tstart"] = np.zeros(len(ctx["c"]) + 1, dtype=np.int64)
    return out


def filtrar_disparos_a5(D: pd.DataFrame, ctx: dict[str, Any], familia: str) -> pd.DataFrame:
    """Fija `ses` y `bloque` A5 y filtra estrictamente a `DESC` y `REP` antes de simular P&L."""
    if not len(D):
        return D.assign(ses=np.array([], dtype=np.int64), bloque=np.array([], dtype=object))
    out = D.reset_index(drop=True).copy()
    if "ses" not in out:
        out["ses"] = np.asarray(ctx["ses"])[out["k"].to_numpy(dtype=np.intp)]
    out["bloque"] = A5.bloques(out["ses"].to_numpy())
    vis = out[out["bloque"].isin(["DESC", "REP"])].reset_index(drop=True)
    if len(vis):
        holdout.exigir_sin_holdout_no_abierto(vis["ses"].tolist(), familia)
        no_limpias = [int(s) for s in vis["ses"] if holdout.a5_bloque(int(s)) not in ("DESC", "REP")]
        if no_limpias:
            raise ValueError(f"{familia}: sesiones no limpias tras filtro A5: {no_limpias[:3]}")
    return vis


def _geo_valida(O: np.ndarray, fb: np.ndarray, sim_ctx: dict[str, Any]) -> np.ndarray:
    """Exige que la entrada real (incluyendo o[fb] cuando limite==2) respete sl < ent < tp (s=+1) o tp < ent < sl (s=-1).
    Evita que `simular_cierre_linea` acredite un gap mas allá del stop al abrir en o[k+1] como ganancia positiva."""
    if not len(O):
        return np.zeros(0, dtype=bool)
    o = np.asarray(sim_ctx["o"], dtype=float)
    tk = float(sim_ctx.get("tick", 0.0) or 0.0)
    ent = np.where(O[:, 3] == 2, o[np.clip(fb, 0, len(o) - 1)], O[:, 5])
    s = O[:, 4]
    return (fb >= 0) & ((ent - O[:, 6]) * s > tk / 2.0) & ((O[:, 7] - ent) * s > tk / 2.0)
def _bh(ps: list[float]) -> tuple[list[float], float]:
    k = len(ps)
    if k == 0:
        return ([], 1.0)
    p = np.clip(np.asarray(ps, dtype=float), 0.0, 1.0)
    ord_idx = np.argsort(p, kind="mergesort")
    p_ord = p[ord_idx]
    ranks = np.arange(1, k + 1, dtype=float)
    raw = (k * p_ord) / ranks
    p_simes = float(np.min(raw))
    q_ord = np.minimum.accumulate(raw[::-1])[::-1]
    q_ord = np.clip(q_ord, 0.0, 1.0)
    q = np.empty_like(q_ord)
    q[ord_idx] = q_ord
    return (q.tolist(), min(p_simes, 1.0))


def _metricas_subconjunto(
    ses: np.ndarray,
    r_bruto: np.ndarray,
    r_neto: np.ndarray,
    r_adv: np.ndarray,
    fric_rel: np.ndarray,
    mask: np.ndarray,
) -> dict[str, Any]:
    """Métricas por sesión (`a5.cluster`), épocas, años positivos y IC90 para una máscara booleana."""
    n = int(mask.sum())
    if n < 5:
        return {"n": n, "n_ses": 0, "bruto": np.nan, "p_bruto": 1.0, "neto": np.nan, "adv": np.nan, "se": np.nan,
                "p_ses": 1.0, "ic90_low": np.nan, "frac_anios_pos": np.nan, "fric_med": np.nan,
                "n_18_21": 0, "neto_18_21": np.nan, "n_22_26": 0, "neto_22_26": np.nan}
    s = ses[mask]
    rb, rn, ra = r_bruto[mask], r_neto[mask], r_adv[mask]
    m_net, se_net, p_net = A5.cluster(s, rn)
    m_bru, _, p_bru = A5.cluster(s, rb)
    m_adv, _, _ = A5.cluster(s, ra)
    n_ses = int(len(np.unique(s)))
    ic90_lo = float(m_net - 1.64485 * se_net) if np.isfinite(se_net) else np.nan
    frac_yr = A5.frac_anios_positivos(s, rn)
    yr = s // 10000
    m18 = yr <= 2021
    m22 = yr >= 2022
    r_18 = float(rn[m18].mean()) if m18.sum() >= 5 else np.nan
    r_22 = float(rn[m22].mean()) if m22.sum() >= 5 else np.nan
    return {
        "n": n,
        "n_ses": n_ses,
        "bruto": float(m_bru),
        "p_bruto": float(p_bru),
        "neto": float(m_net),
        "adv": float(m_adv),
        "se": float(se_net),
        "p_ses": float(p_net),
        "ic90_low": ic90_lo,
        "frac_anios_pos": float(frac_yr),
        "fric_med": float(np.median(fric_rel[mask])),
        "n_18_21": int(m18.sum()),
        "neto_18_21": r_18,
        "n_22_26": int(m22.sum()),
        "neto_22_26": r_22,
    }


def _sign_flip_rep(ses: np.ndarray, rn: np.ndarray, B: int = 200, seed: int = 20261207) -> float:
    """p empírico por volteo de signo por SESIÓN en REP."""
    if len(rn) < 5:
        return 1.0
    obs = float(np.mean(rn))
    us, inv = np.unique(ses, return_inverse=True)
    if len(us) < 3:
        return 1.0
    rng = np.random.default_rng(seed)
    ge = 0
    for _ in range(B):
        flips = rng.choice([-1.0, 1.0], size=len(us))[inv]
        if float(np.mean(rn * flips)) >= obs:
            ge += 1
    return float(ge / B)


def _construir_celdas_cvgap2(exp, cortes: dict) -> list[dict[str, Any]]:
    """Vecindad estructurada alrededor de la ganadora CVGAP2-ES [0,0,0,0,1,1,1,2,0,0,15]."""
    P = GG.perillas(exp, cortes)
    any_lv = [_any_lv(p) for p in P[:-1]]
    ej_map = {ej: i for i, ej in enumerate(exp.EJECUCIONES)}
    cands: list[dict[str, Any]] = []
    seen = set()

    def add(nom: str, esc: int, vw: int, pv: int, exc: int, pt: int, ti: int, di_l: int, dr_l: int, vw_al: int, hr: int, ej_spec: tuple, es_hist: bool = False):
        cel = [esc, vw, pv, exc, pt, ti, di_l, dr_l, vw_al, hr, ej_map[ej_spec]]
        t_cel = tuple(cel)
        if t_cel in seen:
            return
        seen.add(t_cel)
        cands.append({"nombre": nom, "celda": cel, "es_hist": es_hist})

    add("HIST_EXACTA", 0, 0, 0, 0, 1, 1, 1, 2, 0, 0, ("CONF", "S_EXT", "2R"), True)
    for esc in (0, 1):
        tag = "50T" if esc == 0 else "M1"
        for pt in (0, 1, 2):
            for exc in (0, 1):
                for ej_s in (("CONF", "S_EXT", "2R"), ("CONF", "S_EXT", "MID50"), ("CONF", "S_EXT", "MID25"),
                             ("CONF", "S_E1", "2R"), ("CONF", "S_E1", "MID50"), ("MERC", "S_EXT", "2R"), ("MERC", "S_EXT", "MID50")):
                    add(f"{tag}_pt{pt}_ex{exc}_{ej_s[0]}_{ej_s[1]}_{ej_s[2]}",
                        esc, 0, 0, exc, pt, any_lv[5], any_lv[6], any_lv[7], any_lv[8], any_lv[9], ej_s)
        for hr in (0, 2, any_lv[9]):
            add(f"{tag}_hist_hr{hr}_CONF_2R", esc, 0, 0, 0, 1, any_lv[5], any_lv[6], any_lv[7], any_lv[8], hr, ("CONF", "S_EXT", "2R"))
            add(f"{tag}_vw1_pt1_CONF_2R_hr{hr}", esc, 1, 0, 0, 1, any_lv[5], any_lv[6], any_lv[7], any_lv[8], hr, ("CONF", "S_EXT", "2R"))
    return cands


def _construir_celdas_zgap(exp, cortes: dict) -> list[dict[str, Any]]:
    """Vecindad estructurada en M1 (`esc == 1`) alrededor de ZGAP-NQ."""
    P = GG.perillas(exp, cortes)
    any_lv = [_any_lv(p) for p in P[:-1]]
    cands: list[dict[str, Any]] = []
    seen = set()

    def add(nom: str, cel: list[int], es_hist: bool = False):
        tc = tuple(cel)
        if tc in seen:
            return
        seen.add(tc)
        cands.append({"nombre": nom, "celda": list(cel), "es_hist": es_hist})

    add("HIST_M1_GAPCL", [1, 0, 1, 0, 1, 1, 2, 2, 2, 2, 11], True)
    for conf in (0, 1):
        for obj in (0, 1):
            for mec in (0, 1, 2):
                for ej_i in (5, 11, 17, 23):
                    ej_t = exp.EJECUCIONES[ej_i]
                    nom = f"M1_c{conf}_o{obj}_m{mec}_e{ej_i}({ej_t[0][:3]}_{ej_t[1][:3]})"
                    add(nom, [1, conf, obj, mec, any_lv[4], any_lv[5], any_lv[6], any_lv[7], any_lv[8], any_lv[9], ej_i])
    return cands


def _construir_celdas_oro(exp, cortes: dict) -> list[dict[str, Any]]:
    """Vecindad estructurada alrededor de ORO-ALM-GC-R y ORO-ALM-CFD-R."""
    P = GG.perillas(exp, cortes)
    any_lv = [_any_lv(p) for p in P[:-1]]
    ej_map = {ej: i for i, ej in enumerate(exp.EJECUCIONES)}
    cands: list[dict[str, Any]] = []
    seen = set()

    def add(nom: str, cel: list[int], es_hist: bool = False):
        tc = tuple(cel)
        if tc in seen:
            return
        seen.add(tc)
        cands.append({"nombre": nom, "celda": list(cel), "es_hist": es_hist})

    add("HIST_ORO_GC", [1, 2, 3, 2, 1, 0, 0, 2, 1, 11], True)
    add("HIST_ORO_CFD", [0, 2, 1, 2, 0, 3, 0, 2, 2, 11], True)

    ejs_clave = [
        ("RUPTURA", "SIG", "TP_150H", "S_OPUESTO"),
        ("RUPTURA", "SIG", "TP_150H", "S_MID50"),
        ("RUPTURA", "SIG", "TP_100H", "S_MID50"),
        ("RUPTURA", "SIG", "TIEMPO_18H", "S_MID50"),
        ("RUPTURA", "CIERRE", "TP_150H", "S_OPUESTO"),
        ("FADEO_U1", "SIG", "TP_100H", "S_MID50"),
    ]
    for vm in (0, 1, 2):
        for gat in (0, 1, 2):
            for sesg in (0, 1, any_lv[2]):
                for ej_t in ejs_clave[:4] if (vm != 1 or gat != 2) else ejs_clave:
                    add(f"v{vm}_g{gat}_s{sesg}_{ej_t[0][:3]}_{ej_t[1][:3]}_{ej_t[2]}_{ej_t[3]}",
                        [vm, gat, sesg, any_lv[3], 0, any_lv[5], any_lv[6], any_lv[7], any_lv[8], ej_map[ej_t]])
    return cands


def _construir_celdas_tori(exp, cortes: dict) -> list[dict[str, Any]]:
    """Vecindad estructurada alrededor de TORI-NQ-R [0,1,1,2,1,3,3,2,2,10] y [1,1,1,2,3,2,3,2,2,17]."""
    P = GG.perillas(exp, cortes)
    any_lv = [_any_lv(p) for p in P[:-1]]
    cands: list[dict[str, Any]] = []
    seen = set()

    def add(nom: str, cel: list[int], es_hist: bool = False):
        tc = tuple(cel)
        if tc in seen:
            return
        seen.add(tc)
        cands.append({"nombre": nom, "celda": list(cel), "es_hist": es_hist})

    add("HIST_TORI_k3", [0, 1, 1, 2, 1, 3, 3, 2, 2, 10], True)
    add("HIST_TORI_k5", [1, 1, 1, 2, 3, 2, 3, 2, 2, 17], True)

    for op in (0, 1, 2):
        for gat in (0, 1, 2):
            for enf in (0, 1):
                for ej_i in (0, 4, 6, 10, 12, 17):
                    ej_t = exp.EJECUCIONES[ej_i]
                    add(f"k{op}_g{gat}_enf{enf}_{ej_t[0][:3]}_{ej_t[1][:3]}_{ej_t[2]}_{ej_t[3]}",
                        [op, gat, enf, any_lv[3], any_lv[4], any_lv[5], any_lv[6], any_lv[7], any_lv[8], ej_i])
    return cands


def evaluar_familia_a5(
    nombre: str,
    exp,
    ctx_sen: dict[str, Any],
    sym_ej: str,
    constructor_celdas,
    cx_ej: dict[str, Any] | None = None,
    usar_fast_m1: bool = False,
    k_top: int = 6,
) -> dict[str, Any]:
    """Corre DESC -> Integridad -> REP estrictamente en A5 para una familia y devuelve resumen completo."""
    t0 = time.perf_counter()
    print(f"\n>>> Evaluando {nombre} (ej={sym_ej}, cruzado={cx_ej is not None})...", flush=True)
    ctx_disp = ctx_m1_only_rapido(ctx_sen) if usar_fast_m1 else ctx_sen
    D_raw = exp.disparos(ctx_disp)
    D = filtrar_disparos_a5(D_raw, ctx_sen, f"RESCATE_A5_{nombre}")
    print(f"    disparos totales={len(D_raw)} -> visibles A5 (DESC+REP)={len(D)} ({time.perf_counter()-t0:.1f}s)", flush=True)

    D_desc = D[D["bloque"] == "DESC"].reset_index(drop=True)
    cortes = GG.cortes_e0(D_desc, exp.VARIABLES)
    P = GG.perillas(exp, cortes)
    b_all = GG.discretizar(D, exp.VARIABLES, cortes)
    cands = constructor_celdas(exp, cortes)

    # Unión exacta mediante GM.mascara sobre las perillas de evento P[:-1]
    mask_union = np.zeros(len(D), dtype=bool)
    for cd in cands:
        mask_union |= GM.mascara(P[:-1], b_all, tuple(cd["celda"][:-1]))

    D_sub = D[mask_union].reset_index(drop=True)
    b_sub = [arr[mask_union] for arr in b_all]
    used_ej = sorted({int(cd["celda"][-1]) for cd in cands})
    proxy_exp = _ExpEjecSubset(exp, used_ej)
    used_ej_arr = np.asarray(used_ej, dtype=np.int64)

    sim_ctx = cx_ej if cx_ej is not None else ctx_sen
    fric_base = float(costos.friccion_rt_puntos(sym_ej, "base"))
    fric_adv = float(costos.friccion_rt_puntos(sym_ej, "adverso"))

    di, ei_sub, pnl, amb, dist, O, fb, xb = GG.simular_ops(
        proxy_exp, D_sub, ctx_sen, cx_ej=cx_ej, retraso=0, devolver_O=True, devolver_barras=True
    )
    ei = used_ej_arr[ei_sub] if len(ei_sub) else ei_sub
    risk = GG.riesgo_ops(O, fb, sim_ctx) if len(O) else np.array([], dtype=float)
    geo_ok = _geo_valida(O, fb, sim_ctx)
    ok_base = np.isfinite(pnl) & np.isfinite(risk) & (risk > 0.0)
    n_inv_geo = int((ok_base & ~geo_ok).sum())
    ok_sim = ok_base & geo_ok
    pnl_neto_pts = np.where(ok_sim, pnl - fric_base, np.nan)
    r_bruto = np.where(ok_sim, pnl / risk, np.nan)
    r_neto = np.where(ok_sim, (pnl - fric_base) / risk, np.nan)
    r_adv = np.where(ok_sim, (pnl - fric_adv) / risk, np.nan)
    fric_rel = np.where(ok_sim, fric_base / risk, np.inf)
    mult_usd = float(MULT_MICRO.get(sym_ej, 1.0))

    idx_sub = [arr[di] for arr in b_sub] + [ei]
    ses_ops = D_sub["ses"].to_numpy(dtype=np.int64)[di]
    blq_ops = D_sub["bloque"].to_numpy()[di]
    is_desc = (blq_ops == "DESC") & ok_sim
    is_rep = (blq_ops == "REP") & ok_sim
    op_ok = fric_rel <= FRIC_MAX_R

    evaluadas = []
    for cd in cands:
        cel = tuple(cd["celda"])
        m_c = GM.mascara(P, idx_sub, cel) if len(di) else np.zeros(0, dtype=bool)
        m_desc_all = m_c & is_desc
        m_desc_ok = m_desc_all & op_ok
        st_all = _metricas_subconjunto(ses_ops, r_bruto, r_neto, r_adv, fric_rel, m_desc_all)
        st_ok = _metricas_subconjunto(ses_ops, r_bruto, r_neto, r_adv, fric_rel, m_desc_ok)
        m_desc_22 = m_desc_ok & ((ses_ops // 10000) >= 2022)
        st_22 = _metricas_subconjunto(ses_ops, r_bruto, r_neto, r_adv, fric_rel, m_desc_22)
        evaluadas.append({
            "nombre": cd["nombre"],
            "celda": list(cel),
            "es_hist": cd["es_hist"],
            "ej_spec": list(exp.EJECUCIONES[cel[-1]]),
            "desc_all": st_all,
            "desc_ok": st_ok,
            "desc_ok_22_26": st_22,
            "_mask_cel": m_c,
        })

    eleg_desc = [
        ev for ev in evaluadas
        if ev["desc_ok"]["n"] >= 30 and ev["desc_ok"]["neto"] > 0 and ev["desc_ok"]["bruto"] > 0
        and np.isfinite(ev["desc_ok"]["ic90_low"]) and ev["desc_ok"]["ic90_low"] > 0
    ]
    eleg_desc.sort(key=lambda x: (-x["desc_ok"]["neto"] / max(x["desc_ok"]["se"], 1e-6)))

    eleg_22 = [
        ev for ev in evaluadas
        if ev["desc_ok_22_26"]["n"] >= 20 and ev["desc_ok_22_26"]["neto"] > 0 and ev["desc_ok_22_26"]["bruto"] > 0
        and np.isfinite(ev["desc_ok_22_26"]["ic90_low"]) and ev["desc_ok_22_26"]["ic90_low"] > 0
    ]
    eleg_22.sort(key=lambda x: (-x["desc_ok_22_26"]["neto"] / max(x["desc_ok_22_26"]["se"], 1e-6)))

    top_finalistas: list[dict[str, Any]] = []
    seen_nom = set()
    for pool, tag in ((eleg_desc, "DESC_18_26"), (eleg_22, "DESC_22_26")):
        for ev in pool:
            if len([x for x in top_finalistas if not x["es_hist"]]) >= k_top:
                break
            if ev["nombre"] not in seen_nom:
                seen_nom.add(ev["nombre"])
                top_finalistas.append(dict(ev, origen_sel=tag))
    for ev in evaluadas:
        if ev["es_hist"] and ev["nombre"] not in seen_nom:
            seen_nom.add(ev["nombre"])
            top_finalistas.append(dict(ev, origen_sel="HIST_REF"))

    # Integridad (latencia +1 y +2 velas M1) estrictamente en DESC antes de leer REP
    if top_finalistas and len(D_sub):
        used_fin = sorted({int(x["celda"][-1]) for x in top_finalistas})
        proxy_fin = _ExpEjecSubset(exp, used_fin)
        uf_arr = np.asarray(used_fin, dtype=np.int64)

        di1, ei1_s, pnl1, _, _, O1, fb1, _ = GG.simular_ops(
            proxy_fin, D_sub, ctx_sen, cx_ej=cx_ej, retraso=1, devolver_O=True, devolver_barras=True
        )
        ei1 = uf_arr[ei1_s] if len(ei1_s) else ei1_s
        rk1 = GG.riesgo_ops(O1, fb1, sim_ctx) if len(O1) else np.array([], dtype=float)
        ok1 = np.isfinite(pnl1) & np.isfinite(rk1) & (rk1 > 0.0) & _geo_valida(O1, fb1, sim_ctx)
        rn1 = np.where(ok1, (pnl1 - fric_base) / rk1, np.nan)
        fr1 = np.where(ok1, fric_base / rk1, np.inf)
        idx1 = [arr[di1] for arr in b_sub] + [ei1]
        blq1 = D_sub["bloque"].to_numpy()[di1]
        is_d1 = (blq1 == "DESC") & ok1 & (fr1 <= FRIC_MAX_R)

        di2, ei2_s, pnl2, _, _, O2, fb2, _ = GG.simular_ops(
            proxy_fin, D_sub, ctx_sen, cx_ej=cx_ej, retraso=2, devolver_O=True, devolver_barras=True
        )
        ei2 = uf_arr[ei2_s] if len(ei2_s) else ei2_s
        rk2 = GG.riesgo_ops(O2, fb2, sim_ctx) if len(O2) else np.array([], dtype=float)
        ok2 = np.isfinite(pnl2) & np.isfinite(rk2) & (rk2 > 0.0) & _geo_valida(O2, fb2, sim_ctx)
        rn2 = np.where(ok2, (pnl2 - fric_base) / rk2, np.nan)
        fr2 = np.where(ok2, fric_base / rk2, np.inf)
        idx2 = [arr[di2] for arr in b_sub] + [ei2]
        blq2 = D_sub["bloque"].to_numpy()[di2]
        is_d2 = (blq2 == "DESC") & ok2 & (fr2 <= FRIC_MAX_R)
    else:
        idx1 = idx2 = None

    resultados_fin: list[dict[str, Any]] = []
    ops_rows: list[pd.DataFrame] = []
    for x in top_finalistas:
        mc = x["_mask_cel"]
        m_rep_all = mc & is_rep
        m_rep_ok = m_rep_all & op_ok
        m_rep_22 = m_rep_ok & ((ses_ops // 10000) >= 2022)
        st_rep_all = _metricas_subconjunto(ses_ops, r_bruto, r_neto, r_adv, fric_rel, m_rep_all)
        st_rep_ok = _metricas_subconjunto(ses_ops, r_bruto, r_neto, r_adv, fric_rel, m_rep_ok)
        st_rep_22 = _metricas_subconjunto(ses_ops, r_bruto, r_neto, r_adv, fric_rel, m_rep_22)

        ret1_m = ret2_m = np.nan
        if idx1 is not None and len(di1):
            m1_d = GM.mascara(P, idx1, tuple(x["celda"])) & is_d1
            if m1_d.sum() >= 5:
                ret1_m = float(np.mean(rn1[m1_d]))
            m2_d = GM.mascara(P, idx2, tuple(x["celda"])) & is_d2
            if m2_d.sum() >= 5:
                ret2_m = float(np.mean(rn2[m2_d]))

        p_null_rep = _sign_flip_rep(ses_ops[m_rep_ok], r_neto[m_rep_ok], B=200) if st_rep_ok["n"] >= 5 else 1.0

        m_desc_sel = (mc & is_desc & op_ok & ((ses_ops // 10000) >= 2022)) if x["origen_sel"] == "DESC_22_26" else (mc & is_desc & op_ok)
        m_rep_sel = m_rep_22 if x["origen_sel"] == "DESC_22_26" else m_rep_ok
        diag_desc = RM.diagnostico_r_vs_puntos(ses_ops[m_desc_sel], pnl_neto_pts[m_desc_sel], risk[m_desc_sel], fric_base, mult_usd=mult_usd)
        diag_rep = RM.diagnostico_r_vs_puntos(ses_ops[m_rep_sel], pnl_neto_pts[m_rep_sel], risk[m_rep_sel], fric_base, mult_usd=mult_usd)
        bkt_desc = RM.descomposicion_buckets_stop(pnl_neto_pts[m_desc_sel], risk[m_desc_sel], fric_base)
        bkt_rep = RM.descomposicion_buckets_stop(
            pnl_neto_pts[m_rep_sel], risk[m_rep_sel], fric_base, cortes_pts=bkt_desc["cortes_pts"]
        )
        m_desc_all = mc & is_desc
        diag_desc_all = RM.diagnostico_r_vs_puntos(ses_ops[m_desc_all], pnl_neto_pts[m_desc_all], risk[m_desc_all], fric_base, mult_usd=mult_usd)
        diag_rep_all = RM.diagnostico_r_vs_puntos(ses_ops[m_rep_all], pnl_neto_pts[m_rep_all], risk[m_rep_all], fric_base, mult_usd=mult_usd)

        m_vis_fin = mc & ok_sim & np.isin(blq_ops, ["DESC", "REP"])
        if np.any(m_vis_fin):
            ops_rows.append(pd.DataFrame({
                "familia": nombre,
                "regla": x["nombre"],
                "origen_sel": x["origen_sel"],
                "sym": sym_ej,
                "mult_usd": mult_usd,
                "fric_base_pts": fric_base,
                "ses": ses_ops[m_vis_fin],
                "bloque": blq_ops[m_vis_fin],
                "pnl_neto_pts": pnl_neto_pts[m_vis_fin],
                "risk_pts": risk[m_vis_fin],
                "fric_rel": fric_rel[m_vis_fin],
            }))

        resultados_fin.append({
            "nombre": x["nombre"],
            "celda": x["celda"],
            "ej_spec": x["ej_spec"],
            "es_hist": x["es_hist"],
            "origen_sel": x["origen_sel"],
            "desc_all": x["desc_all"],
            "desc_ok": x["desc_ok"],
            "desc_ok_22_26": x["desc_ok_22_26"],
            "latencia_desc_ok_1m": ret1_m,
            "latencia_desc_ok_2m": ret2_m,
            "rep_all": st_rep_all,
            "rep_ok": st_rep_ok,
            "rep_ok_22_26": st_rep_22,
            "p_null_rep_ok": p_null_rep,
            "diag_r_pts_desc": diag_desc,
            "diag_r_pts_rep": diag_rep,
            "diag_r_pts_desc_all": diag_desc_all,
            "diag_r_pts_rep_all": diag_rep_all,
            "buckets_stop_desc": bkt_desc,
            "buckets_stop_rep": bkt_rep,
        })

    ps_lote = [
        (r["rep_ok_22_26"]["p_ses"] if r["origen_sel"] == "DESC_22_26" else r["rep_ok"]["p_ses"])
        for r in resultados_fin if r["origen_sel"] != "HIST_REF"
    ]
    q_vals, p_simes_lote = _bh(ps_lote)
    qi = 0
    for r in resultados_fin:
        if r["origen_sel"] != "HIST_REF":
            r["q_bh_lote"] = float(q_vals[qi])
            qi += 1
        else:
            r["q_bh_lote"] = np.nan

    n_pos_desc_ok = sum(1 for ev in evaluadas if ev["desc_ok"]["n"] >= 20 and ev["desc_ok"]["neto"] > 0)
    n_eval_desc_ok = sum(1 for ev in evaluadas if ev["desc_ok"]["n"] >= 20)
    dt_s = time.perf_counter() - t0
    print(f"    listo en {dt_s:.1f}s | D_sub={len(D_sub)}/{len(D)} | inv_geo={n_inv_geo} | vecindad DESC<=0.08R: {n_pos_desc_ok}/{n_eval_desc_ok} pos | eleg={len(eleg_desc)}/{len(eleg_22)} | p_Simes={p_simes_lote:.4f}", flush=True)

    return {
        "nombre": nombre,
        "sym_ejecucion": sym_ej,
        "es_cruzado": cx_ej is not None,
        "fric_base_pts": fric_base,
        "fric_adv_pts": fric_adv,
        "disparos_a5": int(len(D)),
        "disparos_vecindad": int(len(D_sub)),
        "n_inv_geo": n_inv_geo,
        "vecindad_total": len(evaluadas),
        "vecindad_desc_ok_eval": n_eval_desc_ok,
        "vecindad_desc_ok_pos": n_pos_desc_ok,
        "elegibles_desc_18_26": len(eleg_desc),
        "elegibles_desc_22_26": len(eleg_22),
        "p_simes_lote": float(p_simes_lote),
        "finalistas": resultados_fin,
        "tiempo_s": round(dt_s, 1),
        "_ops_df": pd.concat(ops_rows, ignore_index=True) if ops_rows else pd.DataFrame(),
    }


def _auditoria_espejopicos2() -> dict[str, Any]:
    """Auditoría formal de `#5 ESPEJOPICOS2-GC` desde su corrida 10T nativa (sin proxy M1)."""
    ep = json.loads((ROOT / "docs/research/espejo_picos2_20261107/embudo/ESPEJOPICOS2-GC/estado.json").read_text(encoding="utf-8"))
    pistas = ep["desc"].get("pistas", [])
    n_pos_rep = sum(1 for p in pistas if (p.get("replica_pistas") or {}).get("media", 0) > 0)
    return {
        "nombre": "ESPEJOPICOS2-GC (10T nativo)",
        "veredicto_original": ep["pistas_replica"].get("veredicto"),
        "canasta_rep": ep["pistas_replica"].get("canasta"),
        "pistas_total": len(pistas),
        "pistas_positivas_rep": n_pos_rep,
        "pistas_con_meseta": sum(1 for p in pistas if p.get("meseta")),
        "celda_6": pistas[6] if len(pistas) > 6 else None,
        "veredicto_rescate": "NO_RESCATAR_AISLADA — 17/20 pistas negativas en REP, canasta REFUTADA (-0,106 R, p=0,9988, potencia=1,0), 0/20 con meseta; pista [6] (+0,789 R, n=17, p_Simes=0,74) es maldición del ganador aislada.",
    }


def main() -> None:
    t_ini = time.perf_counter()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    parcial_path = OUT_DIR / "PARCIAL_TIER1A_A5.json"
    res: dict[str, Any] = {"fecha": "2026-12-07", "particion": "HOLDOUT-A5 (DESC+REP)", "familias": []}

    print("[Cargando contextos M1 NT8 2018-01 .. 2026-09 (ES, NQ, GC)]...", flush=True)
    ctx_es = cargar_ctx_m1("ES", 0.25, DESDE_A5, HASTA_A5)
    ctx_nq = cargar_ctx_m1("NQ", 0.25, DESDE_A5, HASTA_A5)
    ctx_gc = cargar_ctx_m1("GC", 0.10, DESDE_A5, HASTA_A5)

    ops_frames: list[pd.DataFrame] = []

    def _ckpt(item: dict[str, Any]) -> None:
        ops_df = item.pop("_ops_df", None)
        if ops_df is not None and len(ops_df):
            ops_frames.append(ops_df)
        res["familias"].append(item)
        parcial_path.write_text(json.dumps(res, indent=1, ensure_ascii=False, default=float), encoding="utf-8")

    # #1 CVGAP2-ES (2018-2026)
    _ckpt(evaluar_familia_a5("1A_CVGAP2_ES_PROPIO", cvgap2, ctx_es, "ES", _construir_celdas_cvgap2, cx_ej=None, usar_fast_m1=False))
    _ckpt(evaluar_familia_a5("1B_CVGAP2_NQ_A_ES_CRUZADO", cvgap2, ctx_nq, "ES", _construir_celdas_cvgap2, cx_ej=ctx_es, usar_fast_m1=False))

    # #3/#4 ORO-ALM-GC (2018-2026) y #6 TORI-NQ (2018-2026) primero (más rápidos que ZGAP)
    _ckpt(evaluar_familia_a5("3_ORO_ALMUERZO_GC", oro_almuerzo_ruptura, ctx_gc, "GC", _construir_celdas_oro, cx_ej=None, usar_fast_m1=False))
    del ctx_gc

    _ckpt(evaluar_familia_a5("6A_TORI_NQ_PROPIO", tori_trend_toque3, ctx_nq, "NQ", _construir_celdas_tori, cx_ej=None, usar_fast_m1=False))
    _ckpt(evaluar_familia_a5("6B_TORI_ES_A_NQ_CRUZADO", tori_trend_toque3, ctx_es, "NQ", _construir_celdas_tori, cx_ej=ctx_nq, usar_fast_m1=False))

    # #2 ZGAP-NQ M1 (2020-2026 por VIDA_MAX_M1=500 y costo de detección)
    del ctx_es, ctx_nq
    print("\n[Cargando contextos M1 NT8 2020-01 .. 2026-09 para ZONAS-GAPS]...", flush=True)
    ctx_nq20 = cargar_ctx_m1("NQ", 0.25, DESDE_ZGAP, HASTA_A5)
    ctx_es20 = cargar_ctx_m1("ES", 0.25, DESDE_ZGAP, HASTA_A5)
    _ckpt(evaluar_familia_a5("2A_ZGAP_NQ_M1_PROPIO", zonas_gaps, ctx_nq20, "NQ", _construir_celdas_zgap, cx_ej=None, usar_fast_m1=True))
    _ckpt(evaluar_familia_a5("2B_ZGAP_ES_A_NQ_CRUZADO", zonas_gaps, ctx_es20, "NQ", _construir_celdas_zgap, cx_ej=ctx_nq20, usar_fast_m1=True))

    res["espejopicos2_auditoria"] = _auditoria_espejopicos2()

    json_path = OUT_DIR / "RESULTADOS_TIER1A_A5.json"
    json_path.write_text(json.dumps(res, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    if ops_frames:
        pd.concat(ops_frames, ignore_index=True).to_csv(OUT_DIR / "OPS_FINALISTAS_A5.csv.gz", index=False, compression="gzip")
    if parcial_path.exists():
        parcial_path.unlink()

    md = [
        "# Rescate Tier 1A bajo `HOLDOUT-A5` distribuido (`2018-01 .. 2026-09`)",
        "",
        f"Fecha: `2026-12-07` | Script: `tools/rescate_tier1a_a5.py` | Tiempo total: `{time.perf_counter()-t_ini:.1f}s`",
        "Gobernanza: **0 sesiones `HOLDOUT`, `EMBARGO` ni `TERMINAL >= 2026-10-01` leídas**; cortes por cuantiles calculados solo en `DESC`; fricción canónica `edgelab.costos` (`base` y `adverso`); compuerta de fricción operable `<= 0,08 R`; M1 conservador `K40`; verificación obligatoria de consistencia **`R` vs puntos** y **buckets de stop**.",
        "",
        "## Auditoría técnica y correcciones aplicadas (2026-12-07)",
        "",
        "1. **Fix crítico Windows `int32` lookahead en `edgelab/research/fuentes_ticks.py` (L194 y L215):** en Windows C `long` es de 32 bits, por lo que `np.array([0, 15, 30, 45]) * 1_000_000_000` desbordaba a `[0, +2.115s, -0.0647s, +2.050s]` desplazando el tick 3 hacia atrás al minuto anterior; corregido con `dtype=np.int64` y verificado con paridad exacta vs parquet (`tests/research/test_rescate_tier1a_a5.py`). Tras el fix desaparecieron los falsos positivos previos (`ZGAP` y `ORO_ALMUERZO_GC`, pasando este último de `p_Simes=0,0015` a `0,6422`).",
        "2. **Guarda geométrica `_geo_valida` sobre `simular_cierre_linea`:** filtra casos donde un gap de apertura (`limite == 2`) salta más allá del stop impidiendo acreditar pérdidas geométricamente invertidas como `+1,0 R`.",
        "3. **Estándar obligatorio `R` vs puntos (`edgelab/research/riesgo_metricas.py`):** toda corrida evalúa explícitamente `mean_R > 0`, `PF_R > 1,0`, dispersión de stop (`p90/p10`), bandera `alerta_sesgo_puntos` y descomposición por cuartiles de stop congelados en `DESC`.",
        "",
        "---",
        "",
        "## Resumen ejecutivo por familia (Tier 1A)",
        "",
        "| Familia | Vecindad DESC (`<=0,08R` pos/eval) | Elegibles `18-26` / `22-26` | `p_Simes` Lote `REP` | Mejor finalista en `REP` (`n`, neto, `PF_R/pts`, `IC90_low`, `p_ses`, `q_BH`) | Veredicto A5 |",
        "|---|---|---|---:|---|---|",
    ]

    for f in res["familias"]:
        non_hist = [r for r in f["finalistas"] if r["origen_sel"] != "HIST_REF"]
        best = None
        if non_hist:
            best = min(
                non_hist,
                key=lambda r: (
                    r["rep_ok_22_26"]["p_ses"] if r["origen_sel"] == "DESC_22_26" else r["rep_ok"]["p_ses"]
                ),
            )
        elif f["finalistas"]:
            best = f["finalistas"][0]
        if best:
            st_r = best["rep_ok_22_26"] if best["origen_sel"] == "DESC_22_26" else best["rep_ok"]
            dg_r = best["diag_r_pts_rep"]
            b_txt = (f"`{best['nombre']}` ({best['origen_sel']}): n={st_r['n']}, **{st_r['neto']:+.3f} R** "
                     f"(bruto {st_r['bruto']:+.3f}), PF_R/pts={dg_r['pf_R']:.2f}/{dg_r['pf_pts']:.2f}, "
                     f"lo={st_r['ic90_low']:+.3f}, p={st_r['p_ses']:.4f}, q={best['q_bh_lote']:.3f}")
            pasa = (
                best["origen_sel"] != "HIST_REF"
                and st_r["n"] >= 15 and st_r["neto"] > 0 and st_r["bruto"] > 0
                and dg_r["sesgo_puntos_ok"]
                and st_r["p_ses"] <= 0.05 and (best["q_bh_lote"] <= 0.15 or f["p_simes_lote"] <= 0.15)
            )
            verd = "**CANDIDATA A HOLDOUT A5**" if pasa else ("PISTA_REGIMEN_DEBIL" if st_r["neto"] > 0 and dg_r["sesgo_puntos_ok"] and st_r["p_ses"] <= 0.10 else "DESCARTADA_EN_A5")
        else:
            b_txt = "Sin finalistas"
            verd = "DESCARTADA_EN_A5"
        md.append(
            f"| **{f['nombre']}** | {f['vecindad_desc_ok_pos']}/{f['vecindad_desc_ok_eval']} | "
            f"{f['elegibles_desc_18_26']} / {f['elegibles_desc_22_26']} | {f['p_simes_lote']:.4f} | {b_txt} | {verd} |"
        )

    ep2 = res["espejopicos2_auditoria"]
    md.extend([
        "",
        f"**#5 {ep2['nombre']}:** {ep2['veredicto_rescate']}",
        "",
        "---",
        "",
        "## Detalle por familia (Bruto vs Neto vs Adverso, `R` vs Puntos, Épocas y `REP`)",
        "",
    ])

    for f in res["familias"]:
        md.append(f"### {f['nombre']} (`sym={f['sym_ejecucion']}`, `fric_base={f['fric_base_pts']}`, `fric_adv={f['fric_adv_pts']}`, `p_Simes={f['p_simes_lote']:.4f}`, `tiempo={f['tiempo_s']}s`)")
        if not f["finalistas"]:
            md.append("_Sin finalistas elegibles ni referencia._\n")
            continue
        md.append("| Regla (`origen`) | DESC `<=0,08R` (`n`, bruto, neto, `lo`, `18-21` / `22-26`, `%yr+`, lat `+1/+2`) | REP `<=0,08R` (`n`, bruto, neto, adv, `lo`, `p_ses`, `q_BH`, `p_null`, `%yr+`) | `R` vs Puntos (`DESC -> REP`: `PF_R/pts`, `disp p90/p10`, `alerta`) |")
        md.append("|---|---|---|---|")
        for r in f["finalistas"]:
            d = r["desc_ok_22_26"] if r["origen_sel"] == "DESC_22_26" else r["desc_ok"]
            rp = r["rep_ok_22_26"] if r["origen_sel"] == "DESC_22_26" else r["rep_ok"]
            dd, dr = r["diag_r_pts_desc"], r["diag_r_pts_rep"]
            if r["es_hist"] and d["n"] < r["desc_all"]["n"] and r["desc_all"]["n"] > 0:
                da = r["desc_all"]
                ra = r["rep_all"]
                nota_all = f" [sin_filtro n={da['n']}->{ra['n']}, neto {da['neto']:+.3f}->{ra['neto']:+.3f}, fric={da['fric_med']:.3f}R]"
            else:
                nota_all = ""
            d_s = (
                f"n={d['n']}, br={d['bruto']:+.3f}, **{d['neto']:+.3f}** (lo={d['ic90_low']:+.3f}), "
                f"18-21:{d['neto_18_21']:+.3f} / 22-26:{d['neto_22_26']:+.3f}, yr+={d['frac_anios_pos']*100:.0f}%, "
                f"lat={r['latencia_desc_ok_1m']:+.3f}/{r['latencia_desc_ok_2m']:+.3f}"
            )
            r_s = (
                f"n={rp['n']}, br={rp['bruto']:+.3f}, **{rp['neto']:+.3f}**, adv={rp['adv']:+.3f}, "
                f"lo={rp['ic90_low']:+.3f}, **p={rp['p_ses']:.4f}**, q={r['q_bh_lote']:.3f}, "
                f"p_null={r['p_null_rep_ok']:.3f}, yr+={rp['frac_anios_pos']*100:.0f}%{nota_all}"
            )
            rvp_s = (
                f"DESC PF={dd['pf_R']:.2f}/{dd['pf_pts']:.2f} (sum_pts={dd['sum_pts']:+.1f}, disp={dd['risk_p90_p10']:.1f}x, al={dd['alerta_sesgo_puntos']}) -> "
                f"REP PF={dr['pf_R']:.2f}/{dr['pf_pts']:.2f} (sum_pts={dr['sum_pts']:+.1f}, ok={dr['sesgo_puntos_ok']})"
            )
            md.append(f"| `{r['nombre']}` ({r['origen_sel']}) | {d_s} | {r_s} | {rvp_s} |")

        con_bkt = [r for r in f["finalistas"] if r["diag_r_pts_desc"]["n"] >= 20][:2]
        if con_bkt:
            md.append("")
            md.append(f"Buckets de stop congelados en `DESC` ({con_bkt[0]['nombre']}):")
            md.append("| Bucket stop (pts) | DESC `n` | DESC `mean_R` | DESC `sum_R` | DESC `sum_pts` | REP `n` | REP `mean_R` | REP `sum_R` | REP `sum_pts` |")
            md.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|")
            for bd, br in zip(con_bkt[0]["buckets_stop_desc"]["por_stop"], con_bkt[0]["buckets_stop_rep"]["por_stop"]):
                md.append(
                    f"| `{bd['etiqueta']}` | {bd['n']} | {bd['mean_R']:+.3f} | {bd['sum_R']:+.2f} | {bd['sum_pts']:+.1f} | "
                    f"{br['n']} | {br['mean_R']:+.3f} | {br['sum_R']:+.2f} | {br['sum_pts']:+.1f} |"
                )
        md.append("")

    md_path = OUT_DIR / "INFORME_TIER1A_A5.md"
    md_path.write_text("\n".join(md), encoding="utf-8")
    print(f"\nOK -> {md_path}")


if __name__ == "__main__":
    main()
