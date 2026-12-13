#!/usr/bin/env python3
"""Lectura única HOLDOUT A5 bajo A6-2 para `IBS (YM, RTY, EMD)` y `DONCH-GC` (pre-registro 2026-12-12).

Gobernanza:
  - `TERMINAL >= 2026-10-01` permanece 100% SELLADO (`< HOLDOUT_APERTURA_UTC_NS` y check `es_holdout_trade_date`).
  - Excluye `ES` y `NQ` de IBS (ya consumidos en `CARRIL2`).
  - Registra las aperturas A6-2 (`IDEAS_BARATAS_T1` y `ATH_PLANTILLAS`) en `docs/research/HOLDOUT_VENTANAS.jsonl`
    ANTES de calcular P&L de `HOLDOUT A5`.
  - Pre-registro: `docs/research/holdout_a6_ibs_donch_20261212/PREREGISTRO.md`.
"""
from __future__ import annotations

import datetime as dt
import json
import math
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

import ath_lote2 as AL2  # noqa: E402
import ath_plantillas as AP  # noqa: E402
from edgelab import costos, holdout  # noqa: E402
from edgelab.metasimu import roll_nt8 as RN  # noqa: E402
from edgelab.research import (  # noqa: E402
    catalogo_condiciones as CC,
    diagnostico_grilla as DG,
    holdout_ventanas as HV,
    lectura_dos_preguntas as LDP,
)
from edgelab.research.m1_intradia import leer_m1nt8  # noqa: E402

OUT_DIR = ROOT / "docs" / "research" / "holdout_a6_ibs_donch_20261212"
DATOS = ROOT / "data" / "m1nt8"
CID_IBS = "IDEAS_BARATAS_T1::holdout_a5_ym_rty_emd_20261212"
CID_DONCH = "ATH_PLANTILLAS::holdout_a5_donch_gc_20261212"
IBS_SYMS = ("YM", "RTY", "EMD")
IBS_TOPE = 10
REPS_PLACEBO = 300
RNG = np.random.default_rng(20261212)

FRIC_IBS: dict[str, dict[str, float]] = {}


def _bh(ps: list[float], q: float = 0.10) -> tuple[list[bool], list[float]]:
    k = len(ps)
    p = np.clip(np.asarray(ps, dtype=float), 0.0, 1.0)
    ord_i = np.argsort(p, kind="mergesort")
    p_ord = p[ord_i]
    ranks = np.arange(1, k + 1, dtype=float)
    q_ord = np.minimum.accumulate(np.clip((k * p_ord) / ranks, 0.0, 1.0)[::-1])[::-1]
    q_vals = np.empty_like(q_ord)
    q_vals[ord_i] = q_ord
    pasa = (q_vals <= q).tolist()
    return pasa, q_vals.tolist()


def _boot_p(m: np.ndarray, reps: int = 10000, seed: int = 20261212) -> float:
    m = np.asarray(m, dtype=float)
    if len(m) < 3 or np.std(m, ddof=1) == 0.0:
        return 1.0
    rng = np.random.default_rng(seed)
    b = rng.choice(m - m.mean(), size=(int(reps), len(m))).mean(1)
    return float((b >= m.mean()).mean())


def _sharpe_ic90(m: np.ndarray, reps: int = 2000, bloque: int = 3, seed: int = 20261212) -> tuple[float, list[float]]:
    m = np.asarray(m, dtype=float)
    n = len(m)
    if n < 3 or m.std(ddof=1) == 0.0:
        return 0.0, [0.0, 0.0]
    rng = np.random.default_rng(seed)
    sh = []
    for _ in range(reps):
        idx = []
        i = int(rng.integers(n))
        while len(idx) < n:
            idx.append(i)
            i = int(rng.integers(n)) if rng.random() < 1.0 / bloque else (i + 1) % n
        x = m[idx]
        sd = x.std(ddof=1)
        sh.append(0.0 if sd == 0.0 else float(x.mean() / sd * math.sqrt(12.0)))
    return float(m.mean() / m.std(ddof=1) * math.sqrt(12.0)), [float(np.quantile(sh, 0.05)), float(np.quantile(sh, 0.95))]


def _preparar_ibs(sym: str) -> dict[str, Any]:
    """Prepara tabla diaria y entradas HOLDOUT sin calcular P&L todavía."""
    D = leer_m1nt8(DATOS / f"{sym}_M1_nonadj_utc.parquet")
    fechas_m1 = CC.fecha_operativa(D.index)
    mal_term = [int(f) for f in np.unique(fechas_m1) if holdout.es_holdout_trade_date(int(f))]
    if mal_term:
        raise ValueError(f"{sym}: contiene sesiones TERMINAL >= {holdout.HOLDOUT_PRIMERA_SESION}: {mal_term[:3]}")

    # Empalmes y resumen sobre sesiones HOLDOUT (estrictamente < 2026-10-01)
    u_fe = np.unique(fechas_m1)
    blq_map = {int(f): holdout.a5_bloque(int(f)) for f in u_fe}
    blq_m1 = np.array([blq_map[int(f)] for f in fechas_m1])
    M = D[blq_m1 == "HOLDOUT"].sort_index()
    saltos = CC.saltos_por_empalme(M, sym, RN)
    S = CC.resumen_sesiones(M, saltos)
    h, l, c = S["h"].to_numpy(float), S["l"].to_numpy(float), S["c"].to_numpy(float)
    cp = CC._previo(c)
    ok_c = S["contigua"].to_numpy(bool) & np.isfinite(cp)
    tr = np.where(ok_c, np.maximum(h, cp) - np.minimum(l, cp), h - l)
    atr = CC._previo(pd.Series(tr).rolling(CC.VENTANA_ATR, min_periods=15).mean().to_numpy())

    idx = pd.DatetimeIndex(M.index)
    f_op = CC.fecha_operativa(idx)
    mi = idx.hour * 60 + idx.minute
    Df = pd.DataFrame(dict(f=f_op, h=M["h"].to_numpy(float), l=M["l"].to_numpy(float), c=M["c"].to_numpy(float), m=np.asarray(mi)))
    Df = Df[(Df["m"] > 9 * 60 + 30) & (Df["m"] <= 15 * 60 + 55)]
    g = Df.groupby("f")
    T = pd.DataFrame(dict(p1555=g["c"].last(), rh=g["h"].max(), rl=g["l"].min())).reindex(S.index)
    off = (S["c"] - S["c_crudo"]).to_numpy(float)
    for k in T.columns:
        T[k] = T[k].to_numpy(float) + off

    bloques_s = CC._bloques(S)
    emp = S["empalme"].to_numpy(bool)
    p = T["p1555"].to_numpy(float)
    rg = (T["rh"] - T["rl"]).to_numpy(float)
    v = np.where(rg > 0, (p - T["rl"].to_numpy(float)) / np.where(rg > 0, rg, 1.0), np.nan)
    fe = S.index.to_numpy(dtype=np.int64)

    def _vok(d: int, e: int) -> bool:
        if e >= len(S) or d < 0:
            return False
        if bloques_s[e] != bloques_s[d] or emp[d : e + 1].any():
            return False
        return bool(np.isfinite(p[d]) and np.isfinite(p[e]) and np.isfinite(atr[d]) and atr[d] > 0.0)

    pares = []
    d = 0
    while d < len(S):
        if not (np.isfinite(v[d]) and v[d] < 0.10):
            d += 1
            continue
        e = next((j for j in range(d + 1, min(d + IBS_TOPE, len(S) - 1) + 1) if np.isfinite(v[j]) and v[j] > 0.50), d + IBS_TOPE)
        if _vok(d, e):
            pares.append((d, e))
            d = e + 1
        else:
            d += 1

    meses = sorted({int(x // 100) for x in fe})
    return dict(sym=sym, S=S, p=p, v=v, atr=atr, fe=fe, meses=meses, pares=pares, vok=_vok)


def _evaluar_ibs_prepped(prep: dict[str, Any]) -> dict[str, Any]:
    sym = prep["sym"]
    p, v, atr, fe, meses = prep["p"], prep["v"], prep["atr"], prep["fe"], prep["meses"]
    fb, fa = FRIC_IBS[sym]["base"], FRIC_IBS[sym]["adverso"]
    ops = []
    for d, e in prep["pares"]:
        bruto = float((p[e] - p[d]) / atr[d])
        ops.append({
            "mercado": sym,
            "entrada": int(fe[d]),
            "salida": int(fe[e]),
            "mes": str(int(fe[d]) // 100),
            "R_bruto": bruto,
            "R": float(bruto - fb / atr[d]),
            "R_adverso": float(bruto - fa / atr[d]),
            "fric_R": float(fb / atr[d]),
        })
    df_ops = pd.DataFrame(ops)
    if not len(df_ops):
        return {"celda": f"IBS__{sym}", "n": 0, "p_mes": 1.0, "ops": df_ops}

    # Serie mensual en meses HOLDOUT del mercado
    mes_s = df_ops.groupby(df_ops["entrada"] // 100)["R"].sum().reindex(meses).fillna(0.0)
    mes_a = df_ops.groupby(df_ops["entrada"] // 100)["R_adverso"].sum().reindex(meses).fillna(0.0)
    m_arr = mes_s.to_numpy(dtype=float)
    sh, ic90 = _sharpe_ic90(m_arr)
    p_boot = _boot_p(m_arr)
    sd_m = float(m_arr.std(ddof=1)) if len(m_arr) > 1 else 0.0
    t_m = float(m_arr.mean() / (sd_m / math.sqrt(len(m_arr)))) if sd_m > 1e-12 else 0.0

    # Placebo de momento (días HOLDOUT con IBS >= 0,10)
    cand = [i for i in range(len(fe)) if np.isfinite(v[i]) and v[i] >= 0.10]
    plac_means = []
    vok = prep["vok"]
    if len(cand) >= len(df_ops):
        pares_c = []
        for idx_c in cand:
            e_c = next((j for j in range(idx_c + 1, min(idx_c + IBS_TOPE, len(fe) - 1) + 1) if np.isfinite(v[j]) and v[j] > 0.50), idx_c + IBS_TOPE)
            if vok(idx_c, e_c):
                pares_c.append((idx_c, e_c, float((p[e_c] - p[idx_c] - fb) / atr[idx_c])))
        if len(pares_c) >= len(df_ops):
            vals_c = np.array([x[2] for x in pares_c], dtype=float)
            for _ in range(REPS_PLACEBO):
                pick = RNG.choice(vals_c, size=len(df_ops), replace=False)
                plac_means.append(float(np.mean(pick)))
    pm_arr = np.asarray(plac_means, dtype=float)
    r_obs = float(df_ops["R"].mean())
    p_pm = float((pm_arr >= r_obs).mean()) if len(pm_arr) else float("nan")
    pm_med = float(pm_arr.mean()) if len(pm_arr) else float("nan")

    m_18 = df_ops["entrada"] >= 20180101
    frec = DG.frecuencia(df_ops[["R", "mes"]].copy(), meses_totales=len(meses))
    epis = DG.episodios(df_ops[["R", "mes"]].copy(), valor="R", mes="mes")
    return {
        "celda": f"IBS__{sym}",
        "mercado": sym,
        "n": int(len(df_ops)),
        "meses": int(len(meses)),
        "ops_mes": float(len(df_ops) / len(meses)),
        "R_bruto": float(df_ops["R_bruto"].mean()),
        "R": r_obs,
        "R_adverso": float(df_ops["R_adverso"].mean()),
        "R_mes": float(m_arr.mean()),
        "R_mes_adverso": float(mes_a.mean()),
        "t_mensual": t_m,
        "p_boot_mes": p_boot,
        "sharpe_mensual": sh,
        "ic90_sharpe": ic90,
        "pct_meses_pos": float((m_arr > 0.0).mean()),
        "R_2018_mas": float(df_ops.loc[m_18, "R"].mean()) if m_18.any() else float("nan"),
        "n_2018_mas": int(m_18.sum()),
        "placebo_momento_media": pm_med,
        "p_placebo_momento": p_pm,
        "frecuencia_linea": frec["linea"],
        "episodios_linea": epis["linea"],
        "mes_serie": {int(k): float(val) for k, val in mes_s.items()},
        "ops": df_ops,
    }


def main() -> None:
    t0 = time.perf_counter()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    with costos.estimados_permitidos(OUT_DIR / "PREREGISTRO.md"):
        for s_k in IBS_SYMS:
            FRIC_IBS[s_k] = {
                "base": float(costos.friccion_rt_puntos(s_k, "base")),
                "adverso": float(costos.friccion_rt_puntos(s_k, "adverso")),
            }

    # Verificar que ni IDEAS_BARATAS_T1 ni ATH_PLANTILLAS hayan abierto aún su holdout
    if HV.aperturas_vigentes("IDEAS_BARATAS_T1"):
        raise RuntimeError(f"IDEAS_BARATAS_T1 ya tiene apertura vigente: {HV.aperturas_vigentes('IDEAS_BARATAS_T1')}")
    if HV.aperturas_vigentes("ATH_PLANTILLAS"):
        raise RuntimeError(f"ATH_PLANTILLAS ya tiene apertura vigente: {HV.aperturas_vigentes('ATH_PLANTILLAS')}")

    print("[1/4] Preparando conteo target-free (antes de registrar apertura A6)...", flush=True)
    ibs_preps = {sym: _preparar_ibs(sym) for sym in IBS_SYMS}
    n_ho_ibs = sum(len(v["pares"]) for v in ibs_preps.values())

    B_gc = dict(AL2.base("GC"))
    bad_gc = [int(d.strftime("%Y%m%d")) for d in pd.DatetimeIndex(np.unique(B_gc["ses"])) if holdout.es_holdout_trade_date(int(d.strftime("%Y%m%d")))]
    if bad_gc:
        raise ValueError(f"GC contiene TERMINAL: {bad_gc[:3]}")
    B_gc["ok"] = B_gc["blq"] == "HOLDOUT"
    X_donch = AL2.regla_donch(B_gc, "HOLDOUT")
    n_ho_donch = int(len(X_donch))

    # Plan de potencia estrictamente pre-holdout (mitad del efecto DESC+REP)
    plan_ibs = HV.plan_potencia(
        "fijo",
        efecto=0.050,   # mitad de +0.100 R/op en DESC+REP (YM+RTY+EMD)
        sd_op=0.90,
        n=n_ho_ibs,
        fuente_efecto="mitad DESC+REP IBS (YM, RTY, EMD) de LOTE6+LOTE7 (informativa A6-2)",
        alfa=0.05,
    )
    plan_donch = HV.plan_potencia(
        "fijo",
        efecto=0.0535,  # mitad de +0.107 R/op DESC+REP de CONFIANZA_SIN_MAS_DATOS.md
        sd_op=1.00,
        n=n_ho_donch,
        fuente_efecto="mitad DESC+REP DONCH-GC de CONFIANZA_SIN_MAS_DATOS.md (informativa A6-2)",
        alfa=0.05,
    )

    print(f"[2/4] Registrando aperturas A6-2 en HOLDOUT_VENTANAS.jsonl (n_ibs={n_ho_ibs}, n_donch={n_ho_donch})...", flush=True)
    HV.registrar_apertura_a6("IDEAS_BARATAS_T1", CID_IBS, 20060101, n_ho_ibs, plan=plan_ibs, informativa=True)
    HV.registrar_apertura_a6("ATH_PLANTILLAS", CID_DONCH, 20080101, n_ho_donch, plan=plan_donch, informativa=True)

    print("[3/4] Evaluando IBS (YM, RTY, EMD) en HOLDOUT A5...", flush=True)
    res_ibs = [_evaluar_ibs_prepped(ibs_preps[sym]) for sym in IBS_SYMS]

    # Canasta mensual IBS de pesos iguales en R (meses HOLDOUT comunes / unión)
    meses_ibs_all = sorted({m for r in res_ibs for m in r["mes_serie"]})
    mat_ibs = np.column_stack([[r["mes_serie"].get(m, 0.0) for m in meses_ibs_all] for r in res_ibs])
    canasta_m = mat_ibs.mean(axis=1)
    sh_c, ic_c = _sharpe_ic90(canasta_m)
    p_c = _boot_p(canasta_m)

    print("[4/4] Evaluando DONCH-GC en HOLDOUT A5 + placebos (B=300)...", flush=True)
    px, ix, cod = AL2.escanear(B_gc, X_donch)
    b_d, r_d = AL2.r_de(B_gc, X_donch, px, "base")
    _, r_adv_d = AL2.r_de(B_gc, X_donch, px, "adverso")
    ent_t = pd.DatetimeIndex(B_gc["t"][X_donch.k0.to_numpy()])
    sal_t = pd.DatetimeIndex(B_gc["t"][ix])
    ops_gc = pd.DataFrame({
        "entrada": ent_t,
        "salida": sal_t,
        "mes": ent_t.strftime("%Y%m"),
        "lado": X_donch.lado.to_numpy(),
        "codigo": cod,
        "R_bruto": b_d,
        "R": r_d,
        "R_adverso": r_adv_d,
    })
    pm_gc = AL2.placebo_momento(B_gc, X_donch, "HOLDOUT")
    pdir_gc = AL2.placebo_direccion(B_gc, X_donch)
    ho_meses_gc = sorted({int(d.strftime("%Y%m")) for d in pd.DatetimeIndex(np.unique(B_gc["dia"][B_gc["blq"] == "HOLDOUT"]))})
    mes_gc_s = ops_gc.groupby(ops_gc["entrada"].dt.strftime("%Y%m").astype(int))["R"].sum().reindex(ho_meses_gc).fillna(0.0)
    m_gc_arr = mes_gc_s.to_numpy(dtype=float)
    sh_gc, ic_gc = _sharpe_ic90(m_gc_arr)
    p_gc_boot = _boot_p(m_gc_arr)
    sd_gc = float(m_gc_arr.std(ddof=1)) if len(m_gc_arr) > 1 else 0.0
    t_gc = float(m_gc_arr.mean() / (sd_gc / math.sqrt(len(m_gc_arr)))) if sd_gc > 1e-12 else 0.0
    m18_gc = ops_gc["entrada"] >= pd.Timestamp("2018-01-01")

    frec_gc = DG.frecuencia(ops_gc[["R", "mes"]].copy(), meses_totales=len(ho_meses_gc))
    epis_gc = DG.episodios(ops_gc[["R", "mes"]].copy(), valor="R", mes="mes")
    res_gc = {
        "celda": "DONCH-GC",
        "mercado": "GC",
        "n": int(len(ops_gc)),
        "meses": int(len(ho_meses_gc)),
        "ops_mes": float(len(ops_gc) / len(ho_meses_gc)),
        "R_bruto": float(ops_gc["R_bruto"].mean()),
        "R": float(ops_gc["R"].mean()),
        "R_adverso": float(ops_gc["R_adverso"].mean()),
        "R_mes": float(m_gc_arr.mean()),
        "t_mensual": t_gc,
        "p_boot_mes": p_gc_boot,
        "sharpe_mensual": sh_gc,
        "ic90_sharpe": ic_gc,
        "pct_meses_pos": float((m_gc_arr > 0.0).mean()),
        "R_2018_mas": float(ops_gc.loc[m18_gc, "R"].mean()) if m18_gc.any() else float("nan"),
        "n_2018_mas": int(m18_gc.sum()),
        "placebo_momento_media": float(pm_gc.mean()) if len(pm_gc) else float("nan"),
        "p_placebo_momento": float((pm_gc >= ops_gc["R"].mean()).mean()) if len(pm_gc) else float("nan"),
        "placebo_direccion_media": float(pdir_gc.mean()) if len(pdir_gc) else float("nan"),
        "p_placebo_direccion": float((pdir_gc >= ops_gc["R"].mean()).mean()) if len(pdir_gc) else float("nan"),
        "salidas": dict(zip(["stop", "objetivo", "forzada", "hora", "fin"], np.bincount(cod, minlength=5).tolist())),
        "frecuencia_linea": frec_gc["linea"],
        "episodios_linea": epis_gc["linea"],
    }

    # Guardar operaciones limpias en CSV.gz
    df_ibs_all = pd.concat([r.pop("ops") for r in res_ibs], ignore_index=True)
    for r in res_ibs:
        r.pop("mes_serie", None)
    df_ibs_all.to_csv(OUT_DIR / "OPS_HOLDOUT_A5_IBS_YM_RTY_EMD.csv.gz", index=False, compression="gzip")
    ops_gc.to_csv(OUT_DIR / "OPS_HOLDOUT_A5_DONCH_GC.csv.gz", index=False, compression="gzip")

    # Multiplicidad BH sobre 4 pruebas + lectura en dos preguntas
    todas = res_ibs + [res_gc]
    p_bh_list = [r["p_boot_mes"] for r in todas]
    pasa_bh, q_bh = _bh(p_bh_list, q=0.10)
    for r, pass_b, qv in zip(todas, pasa_bh, q_bh):
        r["q_bh"] = float(qv)
        r["pasa_bh_10"] = bool(pass_b)
        p1 = "GANA" if (r["ic90_sharpe"][0] > 0.30 and pass_b) else ("NO_GANA" if r["ic90_sharpe"][1] < 0.30 else "NO_CONCLUYENTE")
        pm_p = r.get("p_placebo_momento", float("nan"))
        pd_p = r.get("p_placebo_direccion", float("nan"))
        if np.isfinite(pm_p) and np.isfinite(pd_p):
            p2 = "ACIERTO" if (pm_p < 0.10 and pd_p < 0.10) else ("LADO" if pd_p < 0.10 else "EXPOSICION")
        elif np.isfinite(pm_p):
            p2 = "ACIERTO" if pm_p < 0.10 else "EXPOSICION"
        else:
            p2 = "EXPOSICION"
        r["pregunta_1"] = p1
        r["pregunta_2"] = p2
        r["decision"] = "ACEPTA" if p1 == "GANA" else ("DESCARTA" if p1 == "NO_GANA" else ("FORWARD" if p2 == "ACIERTO" else "FIN"))

    # Frecuencia agregada del lote (4 celdas) para el test obligatorio
    df_frec_all = pd.concat([df_ibs_all[["R", "mes"]], ops_gc[["R", "mes"]]], ignore_index=True)
    frec_lote = DG.frecuencia(df_frec_all, meses_totales=max(r["meses"] for r in todas))
    epis_lote = DG.episodios(df_frec_all, valor="R", mes="mes")

    out_json = {
        "fecha": "2026-12-12",
        "cid_ibs": CID_IBS,
        "cid_donch": CID_DONCH,
        "plan_ibs": plan_ibs,
        "plan_donch": plan_donch,
        "tiempo_s": round(time.perf_counter() - t0, 1),
        "celdas": todas,
        "canasta_ibs_3": {
            "meses": int(len(meses_ibs_all)),
            "R_mes": float(canasta_m.mean()),
            "sharpe_mensual": float(sh_c),
            "ic90_sharpe": [float(ic_c[0]), float(ic_c[1])],
            "p_boot_mes": float(p_c),
            "pct_meses_pos": float((canasta_m > 0.0).mean()),
        },
        "frecuencia_lote": frec_lote,
        "episodios_lote": epis_lote,
    }
    (OUT_DIR / "RESULTADOS.json").write_text(
        json.dumps(out_json, indent=1, ensure_ascii=False, default=float), encoding="utf-8"
    )

    lectura_txt = "; ".join(f"{r['celda']}: {r['pregunta_1']} / {r['pregunta_2']} -> {r['decision']}" for r in todas)
    md = [
        "# Resultado Lectura Única A6-2 `HOLDOUT A5` — `IBS (YM, RTY, EMD)` y `DONCH-GC`",
        "",
        f"Estado: RESULTADO HOLDOUT A5 (primera lectura informativa A6-2). Pre-registro: `PREREGISTRO.md`. Script: `tools/evaluar_holdout_a6_ibs_donch.py`. Tiempo: `{out_json['tiempo_s']}s`.",
        "Gobernanza: `TERMINAL >= 2026-10-01` 100% SELLADO; `ES`/`NQ` excluidos de IBS; aperturas registradas en `HOLDOUT_VENTANAS.jsonl` antes de calcular P&L.",
        "",
        "| Celda | `n` (`meses`) | `ops/mes` | Bruto `R` | Neto `R` | Adv `R` | `R/mes` | `Sharpe` (`IC90`) | `p_boot` (`q_BH`) | `2018+` | Placebos (`pm` / `pd`) | Lectura (`P1 / P2 -> dec`) |",
        "|---|---:|---:|---:|---:|---:|---:|---|---:|---:|---|---|",
    ]
    for r in todas:
        pm_s = f"{r['placebo_momento_media']:+.3f} (p={r['p_placebo_momento']:.2f})" if np.isfinite(r.get("p_placebo_momento", np.nan)) else "—"
        pd_s = f"/ p={r['p_placebo_direccion']:.2f}" if np.isfinite(r.get("p_placebo_direccion", np.nan)) else ""
        md.append(
            f"| **{r['celda']}** | {r['n']} ({r['meses']}) | {r['ops_mes']:.2f} | {r['R_bruto']:+.3f} | **{r['R']:+.3f}** | {r['R_adverso']:+.3f} | "
            f"{r['R_mes']:+.3f} | **{r['sharpe_mensual']:.2f}** (`[{r['ic90_sharpe'][0]:+.2f}, {r['ic90_sharpe'][1]:+.2f}]`) | "
            f"{r['p_boot_mes']:.3f} (`{r['q_bh']:.3f}`) | {r['R_2018_mas']:+.3f} (n={r['n_2018_mas']}) | {pm_s} {pd_s} | "
            f"{r['pregunta_1']} / {r['pregunta_2']} -> **{r['decision']}** |"
        )

    md.extend([
        "",
        f"- **Canasta mensual `IBS` (`YM + RTY + EMD`, {len(meses_ibs_all)} meses `HOLDOUT A5`):** `R/mes = {canasta_m.mean():+.3f}`, **`Sharpe = {sh_c:.2f}`** (`IC90 [{ic_c[0]:+.2f}, {ic_c[1]:+.2f}]`), `p_boot = {p_c:.3f}`, `{(canasta_m > 0).mean()*100:.0f}%` meses positivos.",
        "",
        f"Lectura en dos preguntas: {lectura_txt}",
        f"{frec_lote['linea']}",
        f"{epis_lote['linea']}",
    ])
    md_path = OUT_DIR / "RESULTADO.md"
    md_path.write_text("\n".join(md), encoding="utf-8")
    print(f"OK -> {md_path}")


if __name__ == "__main__":
    main()
