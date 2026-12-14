#!/usr/bin/env python3
"""§1.4 — Evaluación pre-registrada de `TOM_DURACION_4` y `PRE_FOMC_NO_EQUITY_6` (`DESC + REP` de A5).

Gobernanza:
  - K51: exige conteo previo en `TRIAL_REGISTRY_GLOBAL.jsonl` / `trial_shard.json` vía `exigir_contada`.
  - Sólo `DESC` y `REP` de `edgelab.holdout.a5_bloque`; nunca `HOLDOUT`, `EMBARGO` ni `TERMINAL >= 2026-10-01`.
  - K68 (`roll_nt8`) excluye ventanas con empalme en `ZN, ZB, 6E, 6B, GC, SI, HG, CL`.
  - K66 resta exceso de caja (`risk_free_dtb3_prev`) en `IEF` y `TLT`.
  - Pre-registro: `docs/research/ejecucion_y_tasas_20261214/PREREGISTRO.md`.
"""
from __future__ import annotations

import datetime as dt
import json
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

import registro_global as RG  # noqa: E402
from edgelab import costos, holdout  # noqa: E402
from edgelab.research import diagnostico_grilla as DG  # noqa: E402
from edgelab.sdk.cartera import correlacion_cola_izquierda  # noqa: E402
from edgelab.sdk.datos import (  # noqa: E402
    cargar_calendario_eventos,
    cargar_sesiones_nt8,
    cargar_vix_dtb3_causal,
    vix_dtb3_previo_para_fechas,
)
from edgelab.sdk.stats import bh_fdr, bloques_contiguos, bootstrap_p_mensual, neff_correlacion, sharpe_ic90_bloques  # noqa: E402

DATOS_NT8 = ROOT / "data" / "m1nt8"
PRIMAS_DIR = ROOT / "data" / "fabrica_primas_prop"
SER_CRIPTO = ROOT / "docs" / "research" / "cripto_combo_holdout_a5_20261205" / "SERIES_HOLDOUT_A5.csv.gz"
OUT_DIR = ROOT / "docs" / "research" / "ejecucion_y_tasas_20261214"
PREREG = OUT_DIR / "PREREGISTRO.md"
SCRATCH_RES = Path(r"C:\Users\Usuario\.gemini\antigravity\brain\6d51dfbd-ecbb-4249-894c-b2e8b3258c4b\scratch\analisis_resumen_20261214.json")
SCRATCH_DIV = Path(r"C:\Users\Usuario\.gemini\antigravity\brain\6d51dfbd-ecbb-4249-894c-b2e8b3258c4b\scratch\diversificacion_series.json")

SEED = 20261214
RNG = np.random.default_rng(SEED)


def _cargar_etf_dev(sym: str, vdf: pd.DataFrame) -> pd.DataFrame:
    df = pd.read_parquet(PRIMAS_DIR / f"{sym}.parquet").sort_values("fecha").reset_index(drop=True)
    fe = df["fecha"].to_numpy(np.int64)
    bad = [int(f) for f in fe if holdout.es_holdout_trade_date(int(f))]
    if bad:
        raise ValueError(f"{sym}: contiene TERMINAL {bad[:3]}")
    bmap = {int(f): holdout.a5_bloque(int(f)) for f in np.unique(fe)}
    df["blq"] = [bmap[int(f)] for f in fe]
    df = df[df["blq"].isin(["DESC", "REP"])].reset_index(drop=True)
    h, l, c = df["h"].to_numpy(float), df["l"].to_numpy(float), df["c"].to_numpy(float)
    cp = np.r_[np.nan, c[:-1]]
    tr = np.where(np.isfinite(cp), np.maximum(h, cp) - np.minimum(l, cp), h - l)
    df["atr"] = pd.Series(tr).rolling(20, min_periods=15).mean().shift(1).to_numpy(float)
    _, _, _, rf = vix_dtb3_previo_para_fechas(df["fecha"].to_numpy(np.int64), vdf)
    df["rf"] = rf
    return df


def _evaluar_tom_duracion(vdf: pd.DataFrame) -> dict[str, Any]:
    """Canasta equiponderada mensual de ZN, ZB, IEF, TLT (T-3 apertura a T+1 cierre)."""
    all_ops: list[dict[str, Any]] = []
    pool_mensual: list[list[float]] = []
    series_por_act: dict[str, dict[str, pd.Series]] = {}

    with costos.estimados_permitidos(PREREG):
        frics_fut = {s: (costos.friccion_rt_puntos(s, "base"), costos.friccion_rt_puntos(s, "adverso")) for s in ("ZN", "ZB")}

    for sym in ("ZN", "ZB"):
        s = cargar_sesiones_nt8(sym, bloques=("DESC", "REP"))
        fe = s["fecha"].to_numpy(np.int64)
        blq = s["blq"].to_numpy(str)
        bid = bloques_contiguos(fe, blq)
        emp = s["empalme"].to_numpy(bool)
        o, c16, atr = s["o"].to_numpy(float), s["c16"].to_numpy(float), s["atr"].to_numpy(float)
        fb, fa = frics_fut[sym]
        por_mes: dict[int, list[int]] = {}
        for i, f in enumerate(fe):
            por_mes.setdefault(int(f // 100), []).append(i)
        yms = sorted(por_mes.keys())
        ops, pool = [], []
        for idx_m in range(len(yms) - 1):
            ii = por_mes[yms[idx_m]]
            nxt = por_mes[yms[idx_m + 1]]
            if len(ii) < 15 or not nxt:
                continue
            d, e = ii[-3], nxt[0]
            if bid[e] == bid[d] and blq[e] == blq[d] and not emp[d : e + 1].any() and np.isfinite(atr[d]) and atr[d] > 0 and np.isfinite(o[d]) and np.isfinite(c16[e]):
                rb = (c16[e] - o[d]) / atr[d]
                ops.append({"act": sym, "blq": blq[d], "entrada": int(fe[d]), "mes": int(fe[d] // 100), "R_bruto": rb, "R": rb - fb / atr[d], "R_adv": rb - fa / atr[d]})
        for d in range(len(fe) - 4):
            e = d + 3
            if bid[e] == bid[d] and blq[e] == blq[d] and not emp[d : e + 1].any() and np.isfinite(atr[d]) and atr[d] > 0 and np.isfinite(o[d]) and np.isfinite(c16[e]):
                pool.append(((c16[e] - o[d]) - fb) / atr[d])
        pool_mensual.append(pool)
        all_ops.extend(ops)
        df_a = pd.DataFrame(ops)
        ms_d = sorted({int(fe[i] // 100) for i in range(len(fe)) if blq[i] == "DESC" and np.isfinite(atr[i])})
        ms_r = sorted({int(fe[i] // 100) for i in range(len(fe)) if blq[i] == "REP" and np.isfinite(atr[i])})
        series_por_act[sym] = {
            "DESC": df_a[df_a["blq"] == "DESC"].groupby("mes")["R"].sum().reindex(ms_d).fillna(0.0),
            "REP": df_a[df_a["blq"] == "REP"].groupby("mes")["R"].sum().reindex(ms_r).fillna(0.0),
            "DR": df_a.groupby("mes")["R"].sum().reindex(sorted(set(ms_d) | set(ms_r))).fillna(0.0),
        }

    for sym in ("IEF", "TLT"):
        s = _cargar_etf_dev(sym, vdf)
        fe = s["fecha"].to_numpy(np.int64)
        blq = s["blq"].to_numpy(str)
        bid = bloques_contiguos(fe, blq)
        o, c, atr, rf = s["o"].to_numpy(float), s["c"].to_numpy(float), s["atr"].to_numpy(float), s["rf"].to_numpy(float)
        por_mes = {}
        for i, f in enumerate(fe):
            por_mes.setdefault(int(f // 100), []).append(i)
        yms = sorted(por_mes.keys())
        ops, pool = [], []
        for idx_m in range(len(yms) - 1):
            ii = por_mes[yms[idx_m]]
            nxt = por_mes[yms[idx_m + 1]]
            if len(ii) < 15 or not nxt:
                continue
            d, e = ii[-3], nxt[0]
            if bid[e] == bid[d] and blq[e] == blq[d] and np.isfinite(atr[d]) and atr[d] > 0:
                dias = max(e - d + 1, 1)
                costo_rf = o[d] * rf[d] * (dias / 252.0)  # K66 exceso de caja
                fb = o[d] * 5e-4 + costo_rf
                fa = o[d] * 10e-4 + costo_rf
                rb = (c[e] - o[d]) / atr[d]
                ops.append({"act": sym, "blq": blq[d], "entrada": int(fe[d]), "mes": int(fe[d] // 100), "R_bruto": rb, "R": rb - fb / atr[d], "R_adv": rb - fa / atr[d]})
        for d in range(len(fe) - 4):
            e = d + 3
            if bid[e] == bid[d] and blq[e] == blq[d] and np.isfinite(atr[d]) and atr[d] > 0:
                fb = o[d] * 5e-4 + o[d] * rf[d] * (4.0 / 252.0)
                pool.append(((c[e] - o[d]) - fb) / atr[d])
        pool_mensual.append(pool)
        all_ops.extend(ops)
        df_a = pd.DataFrame(ops)
        ms_d = sorted({int(fe[i] // 100) for i in range(len(fe)) if blq[i] == "DESC" and np.isfinite(atr[i])})
        ms_r = sorted({int(fe[i] // 100) for i in range(len(fe)) if blq[i] == "REP" and np.isfinite(atr[i])})
        series_por_act[sym] = {
            "DESC": df_a[df_a["blq"] == "DESC"].groupby("mes")["R"].sum().reindex(ms_d).fillna(0.0),
            "REP": df_a[df_a["blq"] == "REP"].groupby("mes")["R"].sum().reindex(ms_r).fillna(0.0),
            "DR": df_a.groupby("mes")["R"].sum().reindex(sorted(set(ms_d) | set(ms_r))).fillna(0.0),
        }

    return _resumir_canasta("TOM_DURACION_4", all_ops, series_por_act, [x for sub in pool_mensual for x in sub])


def _evaluar_prefomc_no_equity(cal_fomc: pd.DataFrame) -> dict[str, Any]:
    """Canasta equiponderada de 6E, 6B, GC, SI, HG, CL en ventana 24h pre-FOMC (`o` -> `c1355` del día FOMC)."""
    fomc_set = set(int(f) for f, flag in zip(cal_fomc["fecha"], cal_fomc["is_fomc_statement_day"]) if bool(flag))
    syms = ("6E", "6B", "GC", "SI", "HG", "CL")
    with costos.estimados_permitidos(PREREG):
        frics = {s: (costos.friccion_rt_puntos(s, "base"), costos.friccion_rt_puntos(s, "adverso")) for s in syms}

    all_ops: list[dict[str, Any]] = []
    pool_all: list[float] = []
    series_por_act: dict[str, dict[str, pd.Series]] = {}

    for sym in syms:
        s = cargar_sesiones_nt8(sym, bloques=("DESC", "REP"))
        fe = s["fecha"].to_numpy(np.int64)
        blq = s["blq"].to_numpy(str)
        emp = s["empalme"].to_numpy(bool)
        o, c1355, atr = s["o"].to_numpy(float), s["c1355"].to_numpy(float), s["atr"].to_numpy(float)
        fb, fa = frics[sym]
        ops = []
        for d in range(len(fe)):
            f = int(fe[d])
            p_exit = c1355[d]
            if emp[d] or not (np.isfinite(atr[d]) and atr[d] > 0 and np.isfinite(o[d]) and np.isfinite(p_exit)):
                continue
            rn = (p_exit - o[d] - fb) / atr[d]
            if f in fomc_set:
                rb = (p_exit - o[d]) / atr[d]
                ops.append({"act": sym, "blq": blq[d], "entrada": f, "mes": f // 100, "R_bruto": rb, "R": rn, "R_adv": rb - fa / atr[d]})
            else:
                pool_all.append(rn)
        all_ops.extend(ops)
        df_a = pd.DataFrame(ops)
        ms_d = sorted({int(fe[i] // 100) for i in range(len(fe)) if blq[i] == "DESC" and np.isfinite(atr[i])})
        ms_r = sorted({int(fe[i] // 100) for i in range(len(fe)) if blq[i] == "REP" and np.isfinite(atr[i])})
        series_por_act[sym] = {
            "DESC": df_a[df_a["blq"] == "DESC"].groupby("mes")["R"].sum().reindex(ms_d).fillna(0.0),
            "REP": df_a[df_a["blq"] == "REP"].groupby("mes")["R"].sum().reindex(ms_r).fillna(0.0),
            "DR": df_a.groupby("mes")["R"].sum().reindex(sorted(set(ms_d) | set(ms_r))).fillna(0.0),
        }

    return _resumir_canasta("PRE_FOMC_NO_EQUITY_6", all_ops, series_por_act, pool_all)


def _resumir_canasta(nombre: str, all_ops: list[dict[str, Any]], series_por_act: dict[str, dict[str, pd.Series]], pool_r: list[float]) -> dict[str, Any]:
    df_ops = pd.DataFrame(all_ops)
    res: dict[str, Any] = {"nombre": nombre, "por_activo": {}}
    for k in ("DESC", "REP", "DR"):
        sub = df_ops if k == "DR" else df_ops[df_ops["blq"] == k]
        s_can = pd.concat([series_por_act[a][k] for a in series_por_act], axis=1).fillna(0.0).mean(axis=1).sort_index()
        arr = s_can.to_numpy(float)
        sh, ic = sharpe_ic90_bloques(arr)
        p_b = bootstrap_p_mensual(arr, reps=5000, seed=SEED)
        res[k] = {
            "n_ops": int(len(sub)),
            "meses": int(len(arr)),
            "ops_mes": round(float(len(sub) / max(len(arr), 1)), 2),
            "R_bruto": float(sub["R_bruto"].mean()) if len(sub) else 0.0,
            "R": float(sub["R"].mean()) if len(sub) else 0.0,
            "R_adv": float(sub["R_adv"].mean()) if len(sub) else 0.0,
            "R_mes": float(arr.mean()) if len(arr) else 0.0,
            "sharpe": sh,
            "ic90": ic,
            "p_boot": p_b,
            "pct_pos": round(float((arr > 0).mean()) * 100.0, 1) if len(arr) else 0.0,
            "serie": s_can,
        }
    # Episodios sobre DR
    df_ep = df_ops[["R"]].copy()
    df_ep["mes"] = df_ops["mes"].astype(str)
    res["episodios"] = DG.episodios(df_ep, valor="R", mes="mes")["linea"]

    # Placebo de momento B=400
    n_dr = res["DR"]["n_ops"]
    pm_med, p_pm = float("nan"), float("nan")
    if len(pool_r) >= n_dr >= 10:
        arr_p = np.asarray(pool_r, dtype=float)
        obs = res["DR"]["R"]
        sims = np.array([RNG.choice(arr_p, size=n_dr, replace=False).mean() for _ in range(400)])
        pm_med, p_pm = float(sims.mean()), float((sims >= obs).mean())
    res["placebo_med"] = pm_med
    res["p_placebo"] = p_pm

    for a, grp in df_ops.groupby("act"):
        s_dr = series_por_act[a]["DR"]
        sh_a, _ = sharpe_ic90_bloques(s_dr.to_numpy(float))
        res["por_activo"][a] = {"n": int(len(grp)), "R_neto": float(grp["R"].mean()), "R_adv": float(grp["R_adv"].mean()), "sh": round(sh_a, 2)}
    return res


def main() -> None:
    t0 = time.perf_counter()
    RG.exigir_contada(PREREG)

    vdf = cargar_vix_dtb3_causal()
    cal_fomc = cargar_calendario_eventos()

    r_tom = _evaluar_tom_duracion(vdf)
    r_fomc = _evaluar_prefomc_no_equity(cal_fomc)
    pruebas = [r_tom, r_fomc]

    pasa_bh, q_bh = bh_fdr([p["DR"]["p_boot"] for p in pruebas], q=0.10)
    for pr, pb, qb in zip(pruebas, pasa_bh, q_bh):
        pr["pasa_bh"], pr["q_bh"] = bool(pb), float(qb)

    # Contribución marginal sobre Núcleo 3P (DESC+REP común 51m y macro 63m+)
    div = json.loads(SCRATCH_DIV.read_text(encoding="utf-8"))
    s_ibs = pd.Series({int(k): float(v) for k, v in div["base_4p"]["IBS_US"].items()}).sort_index()
    s_tmp = pd.Series({int(k): float(v) for k, v in div["base_4p"]["TEMP_INTL4"].items()}).sort_index()
    s_cr = pd.Series({int(k): float(v) for k, v in div["base_4p"]["CRIPTO"].items()}).sort_index()
    m51 = sorted(s_ibs.index)
    z3 = pd.DataFrame({
        "IBS_US": s_ibs.reindex(m51) / float(s_ibs.std(ddof=1)),
        "TEMP_INTL4": s_tmp.reindex(m51) / float(s_tmp.std(ddof=1)),
        "CRIPTO": s_cr.reindex(m51) / float(s_cr.std(ddof=1)),
    })
    sh_3p, _ = sharpe_ic90_bloques(z3.mean(axis=1).to_numpy(float))
    neff_3p = neff_correlacion(z3.corr().to_numpy())

    marginal = {}
    for pr in pruebas:
        s_cand = pr["DR"]["serie"].reindex(m51).fillna(0.0)
        sd_c = max(float(s_cand.std(ddof=1)), 1e-6)
        z_c = s_cand / sd_c
        z4 = z3.copy()
        z4[pr["nombre"]] = z_c
        sh4, _ = sharpe_ic90_bloques(z4.mean(axis=1).to_numpy(float))
        neff4 = neff_correlacion(z4.corr().to_numpy())
        corr_ibs = float(z_c.corr(z3["IBS_US"]))
        corr_cola = correlacion_cola_izquierda(s_cand, s_ibs, 0.20)
        marginal[pr["nombre"]] = {
            "d_sharpe": round(sh4 - sh_3p, 3),
            "sh_con": round(sh4, 2),
            "d_neff": round(neff4 - neff_3p, 2),
            "corr_ibs": round(corr_ibs, 2),
            "corr_cola_ibs": round(corr_cola, 2),
        }

    # Guardar para visualización
    prev = json.loads(SCRATCH_RES.read_text(encoding="utf-8")) if SCRATCH_RES.exists() else {}
    prev["defensivo_1_4"] = {
        "base_3p_51m": {"sharpe": round(sh_3p, 2), "neff": round(neff_3p, 2)},
        "pruebas": {
            p["nombre"]: {
                "desc_sh": round(p["DESC"]["sharpe"], 2),
                "rep_sh": round(p["REP"]["sharpe"], 2),
                "dr_sh": round(p["DR"]["sharpe"], 2),
                "r_neto": round(p["DR"]["R"], 3),
                "r_adv": round(p["DR"]["R_adv"], 3),
                "p_boot": round(p["DR"]["p_boot"], 4),
                "q_bh": round(p["q_bh"], 3),
                "p_placebo": round(p["p_placebo"], 2),
                "marginal": marginal[p["nombre"]],
                "serie_51m": {int(m): float(v) for m, v in p["DR"]["serie"].reindex(m51).fillna(0.0).items()},
            }
            for p in pruebas
        },
    }
    SCRATCH_RES.write_text(json.dumps(prev, indent=2), encoding="utf-8")

    elapsed = time.perf_counter() - t0
    L = [
        "# §1.4 — Frente Defensivo / No-Equity (`TOM_DURACION_4` y `PRE_FOMC_NO_EQUITY_6`, `DESC + REP`)",
        "",
        f"Estado: RESULTADO EF2/EF3 (`DESC` y `REP` únicamente; `HOLDOUT` y `TERMINAL >= 2026-10-01` 100% sellados). Pre-registro: `PREREGISTRO.md`. Tiempo: `{elapsed:.1f}s`.",
        "",
        f"Base Núcleo 3P en `51m DESC+REP` comunes: `Sharpe = {sh_3p:.2f}`, `N_eff = {neff_3p:.2f}`.",
        "",
        "## 1. Resultados por Canasta (`2` pruebas BH `q = 0,10`)",
        "| Canasta | `ops` DR (`ops/m`) | `DESC R` (`Sh`) | `REP R` (`Sh`) | **DR Neto `R`** | Adv `R` | **`DR Sh` (`IC90`)** | `p_boot` (`q_BH`) | Placebo | **Δ Sh / Δ N_eff / Cola 20% IBS** |",
        "|---|---:|---|---|---:|---:|---|---:|---|---|",
    ]
    for p in pruebas:
        d, rp, dr = p["DESC"], p["REP"], p["DR"]
        mg = marginal[p["nombre"]]
        mark = " **BH**" if p["pasa_bh"] else ""
        L.append(
            f"| **{p['nombre']}**{mark} | {dr['n_ops']} ({dr['ops_mes']:.1f}) | {d['R']:+.3f} ({d['sharpe']:.2f}) | {rp['R']:+.3f} ({rp['sharpe']:.2f}) | "
            f"**{dr['R']:+.3f}** | {dr['R_adv']:+.3f} | **{dr['sharpe']:.2f}** (`[{dr['ic90'][0]:+.2f}, {dr['ic90'][1]:+.2f}]`) | "
            f"{dr['p_boot']:.4f} (`{p['q_bh']:.3f}`) | pm={p['placebo_med']:+.3f} (p={p['p_placebo']:.2f}) | "
            f"**{mg['d_sharpe']:+.3f}** / {mg['d_neff']:+.2f} / `{mg['corr_cola_ibs']:+.2f}` |"
        )

    L += ["", "## 2. Desglose por Activo (`DESC + REP`)", "| Canasta | Activo | `n` | Neto `R/op` | Adv `R/op` | `Sharpe` |", "|---|---|---:|---:|---:|---:|"]
    for p in pruebas:
        for a, st in p["por_activo"].items():
            L.append(f"| {p['nombre']} | **{a}** | {st['n']} | {st['R_neto']:+.3f} | {st['R_adv']:+.3f} | {st['sh']:.2f} |")

    v_tom = "GANA_BH" if r_tom["pasa_bh"] and r_tom["REP"]["R"] > 0 else "PISTA_VIVA_NO_CONCLUYENTE"
    v_fomc = "GANA_BH" if r_fomc["pasa_bh"] and r_fomc["REP"]["R"] > 0 else "PISTA_VIVA_NO_CONCLUYENTE"
    L += [
        "",
        f"Lectura en dos preguntas: `TOM_DURACION_4`: neto {r_tom['DR']['R']:+.3f} R (p={r_tom['DR']['p_boot']:.4f}, q={r_tom['q_bh']:.3f}), placebo p={r_tom['p_placebo']:.2f} -> {v_tom}; "
        f"`PRE_FOMC_NO_EQUITY_6`: neto {r_fomc['DR']['R']:+.3f} R (p={r_fomc['DR']['p_boot']:.4f}, q={r_fomc['q_bh']:.3f}), placebo p={r_fomc['p_placebo']:.2f} -> {v_fomc}.",
        f"Frecuencia: {r_tom['DR']['n_ops'] + r_fomc['DR']['n_ops']} ops combinadas ({r_tom['DR']['ops_mes']:.1f} + {r_fomc['DR']['ops_mes']:.1f} ops/mes) en {r_tom['DR']['meses']} meses DESC+REP.",
        f"Episodios: {r_tom['episodios']} (TOM_DURACION_4); {r_fomc['episodios']} (PRE_FOMC_NO_EQUITY_6).",
    ]
    (OUT_DIR / "RESULTADO.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"OK -> {OUT_DIR / 'RESULTADO.md'} ({elapsed:.1f}s)")


if __name__ == "__main__":
    main()
