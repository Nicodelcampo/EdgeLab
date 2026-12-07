#!/usr/bin/env python3
"""Runner EF2/EF3 de FABRICA_PRIMAS_PROP (2 pruebas BH en DESC+REP; HOLDOUT A5 y >= 2026-10-01 sellados)."""
from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT / "tools"))

import cartera_lucid as CL  # noqa: E402
import cartera_operativa_20261127 as CO  # noqa: E402
import censo_prop_swing_intradia as CENSO  # noqa: E402
from edgelab.fabrica_primas_prop import (  # noqa: E402
    CME_NO_EQ,
    cargar_cme_d1_limpio,
    corr_cola_izquierda_5pct,
    diagnostico_rr_prop_sqx,
    generar_todas_familias_dr,
    tamizar_y_empaquetar_prop,
)
from edgelab.holdout import exigir_sin_holdout_no_abierto  # noqa: E402
from registro_global import exigir_contada  # noqa: E402

OUT = ROOT / "docs/research/fabrica_primas_prop_20261206"
PRE = "docs/research/fabrica_primas_prop_20261206/PREREGISTRO.md"

CLASE_ACTIVO_MAESTRA = {
    "Carril2_Sell16": "Equity_Swing",
    "Global_VolComp_M1DK": "Vol_Global",
    "RP_Canasta_InvVol": "Macro_RP",
    "CME_Div10": "Intradia_EQ",
    "FAM_CALENDARIO_FLUJOS": "Calendario",
    "FAM_XSEC_FX_G10": "FX_G10",
    "FAM_XSEC_CME_NO_EQ": "XSEC_Cmdty",
    "FAM_SQX_BLOQUES_NO_EQ": "SQX_NoEq",
    "FAM_CTA_TREND_NO_EQ_FX": "CTA_NoEq",
}

BELIEFS_BASE = {
    "Carril2_Sell16": 0.50,
    "Global_VolComp_M1DK": 0.45,
    "RP_Canasta_InvVol": 0.30,
    "CME_Div10": 0.40,
    "FAM_CALENDARIO_FLUJOS": 0.35,
    "FAM_XSEC_FX_G10": 0.35,
    "FAM_XSEC_CME_NO_EQ": 0.35,
    "FAM_SQX_BLOQUES_NO_EQ": 0.30,
    "FAM_CTA_TREND_NO_EQ_FX": 0.35,
}


def _norm_cdf(z: float) -> float:
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))


def _bh_qvalues(p_vals: list[float]) -> list[float]:
    m = len(p_vals)
    idx = np.argsort(p_vals)
    q = np.empty(m, dtype=np.float64)
    prev = 1.0
    for rank in range(m - 1, -1, -1):
        i = idx[rank]
        val = min(prev, p_vals[i] * m / (rank + 1))
        q[i] = val
        prev = val
    return q.tolist()


def _stats_serie(s: pd.Series, n_placebos: int = 50, seed: int = 20261206) -> dict:
    a = s.dropna()
    n = len(a)
    if n < 30:
        return {"dias": n, "sharpe": 0.0, "t": 0.0, "p_1c": 1.0, "pct_meses_pos": 0.0, "racha": 0, "mdd_10vol_pct": 0.0, "p_placebo": 1.0}
    arr = a.to_numpy(dtype=np.float64)
    mu = float(arr.mean())
    sd = max(float(arr.std(ddof=1)), 1e-12)
    t_st = mu / (sd / math.sqrt(n))
    sh = (mu / sd) * math.sqrt(252.0)
    p1 = max(1e-12, 1.0 - _norm_cdf(t_st))

    scale10 = 0.10 / (sd * math.sqrt(252.0))
    eq = np.cumsum(arr * scale10)
    pk = np.maximum.accumulate(np.r_[0.0, eq])[1:]
    mdd10 = float(np.min(eq - pk))

    mens = a.groupby(a.index.to_period("M")).sum()
    pct_m = float((mens > 0).mean() * 100.0) if len(mens) else 0.0
    racha, max_r = 0, 0
    for v in mens:
        if v <= 0:
            racha += 1
            max_r = max(max_r, racha)
        else:
            racha = 0

    rng = np.random.default_rng(seed)
    blk = 10
    nb = max(1, (n + blk - 1) // blk)
    nulls = []
    for _ in range(n_placebos):
        perm = arr * np.repeat(rng.choice(np.array([-1.0, 1.0]), size=nb), blk)[:n]
        sdp = max(float(np.std(perm, ddof=1)), 1e-12)
        nulls.append((float(np.mean(perm)) / sdp) * math.sqrt(252.0))
    p_plac = (sum(1 for x in nulls if x >= sh) + 1.0) / (n_placebos + 1.0)

    return {
        "dias": int(n),
        "sharpe": round(sh, 3),
        "t": round(t_st, 2),
        "p_1c": round(float(p1), 6),
        "pct_meses_pos": round(pct_m, 1),
        "racha": int(max_r),
        "mdd_10vol_pct": round(mdd10 * 100.0, 2),
        "p_placebo": round(float(p_plac), 4),
    }


def _n_eff_df(df: pd.DataFrame) -> float:
    c = df.corr().fillna(0.0).to_numpy(dtype=np.float64)
    k = c.shape[0]
    if k == 0:
        return 0.0
    w = np.full(k, 1.0 / k)
    denom = float(w @ c @ w)
    return round(1.0 / denom, 2) if denom > 0 else 1.0


def _evaluar_props(y_norm: np.ndarray, low_norm: np.ndarray) -> dict:
    ftmo = {}
    for sd_usd in (750.0, 1000.0, 1250.0):
        yu = np.ascontiguousarray(y_norm * sd_usd, dtype=np.float64)
        lwu = np.ascontiguousarray(low_norm * sd_usd, dtype=np.float64)
        p1, p2, pc, ev, ev_m, pw, qd, qm, dias = CO._mc_ftmo_100k(yu, lwu, 10000, 7)
        ftmo[f"sd_{int(sd_usd)}"] = {
            "p_cobro": round(float(pc), 3),
            "ev": round(float(ev), 0),
            "ev_mes": round(float(ev_m), 1),
            "p_ganar": round(float(pw), 3),
            "q_dll": round(float(qd), 3),
            "q_ml": round(float(qm), 3),
            "dias": round(float(dias), 0),
        }

    lucid = {}
    for cta, b_list in (("50K", (300.0, 400.0)), ("150K", (600.0,))):
        lucid[cta] = {}
        for sd_usd in b_list:
            yu = np.ascontiguousarray(y_norm * sd_usd, dtype=np.float64)
            lwu = np.ascontiguousarray(low_norm * sd_usd, dtype=np.float64)
            res = CL._sim_cuenta(yu, float(yu.mean()), 5000, 7, cta, xmin=lwu)
            lucid[cta][f"sd_{int(sd_usd)}"] = {k: round(float(v), 3) for k, v in res.items()}
    return {"ftmo_100k": ftmo, "lucid": lucid}


def _armar_cartera_viva(
    df_win: pd.DataFrame,
    low_excess_c2: pd.Series,
    weights: dict[str, float],
    mult_creencia: float,
) -> tuple[np.ndarray, np.ndarray, dict]:
    sub = df_win[list(weights.keys())].fillna(0.0)
    idx = sub.index
    c2_sd = max(float(sub["Carril2_Sell16"].std(ddof=1)), 1e-12) if "Carril2_Sell16" in sub.columns else 1.0
    c2_lex = low_excess_c2.reindex(idx).fillna(0.0).to_numpy(dtype=np.float64) / c2_sd

    y_p = np.zeros(len(sub), dtype=np.float64)
    l_exc = np.zeros(len(sub), dtype=np.float64)
    for col, w in weights.items():
        raw = sub[col].to_numpy(dtype=np.float64)
        sd = max(float(raw.std(ddof=1)), 1e-12)
        norm = raw / sd
        cal, _ = CO.recentrar_serie(norm, sh_tgt=BELIEFS_BASE[col] * mult_creencia, ann=252.0)
        y_p += w * cal
        if col == "Carril2_Sell16":
            l_exc += w * c2_lex
        else:
            l_exc += w * (0.35 * np.minimum(cal, 0.0))

    sd_p = max(float(np.std(y_p, ddof=1)), 1e-12)
    yn = y_p / sd_p
    lwn = np.minimum(yn + (l_exc / sd_p), np.minimum(yn, 0.0))
    return yn, lwn, _stats_serie(pd.Series(yn, index=idx))


def main() -> int:
    exigir_contada(PRE)
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)

    # 1. Cargar patas base congeladas (<= 2026-09-30 DESC+REP)
    panel_base, c2_low_exc = CENSO._cargar_series_congeladas()
    c2_anchor = panel_base["Carril2_Sell16"].dropna()

    # 2. Generar las 5 familias nuevas (HOLDOUT A5 y >= 2026-10-01 estrictamente en NaN)
    gen = generar_todas_familias_dr(fecha_ini="2011-01-01", fecha_fin="2026-09-30")
    df_1x, df_2x, blq = gen["df_1x"], gen["df_2x"], gen["blq"]
    mask_dr = blq.isin(["DESC", "REP"])
    exigir_sin_holdout_no_abierto(df_1x.index[mask_dr].strftime("%Y%m%d").astype(int).tolist(), "FABRICA_PRIMAS_PROP")

    tamiz = tamizar_y_empaquetar_prop(df_1x, df_2x, blq, c2_anchor)
    sobreviven = tamiz["sobreviven"]

    # Prueba 1: CANASTA_NUEVAS_PRIMAS_DR (1/vol de las sobrevivientes en DESC, medida en 2011-2026 DESC+REP)
    if sobreviven:
        sub1 = df_1x.loc[mask_dr, sobreviven].copy()
        sub2 = df_2x.loc[mask_dr, sobreviven].copy()
        sd_desc = df_1x.loc[blq == "DESC", sobreviven].std(ddof=1).replace(0, np.nan)
        w1 = (1.0 / sd_desc).fillna(0.0)
        w1 = w1 / max(float(w1.sum()), 1e-12)
        s_canasta_1x = (sub1.fillna(0.0) * w1).sum(axis=1)
        s_canasta_2x = (sub2.fillna(0.0) * w1).sum(axis=1)
    else:
        s_canasta_1x = pd.Series(0.0, index=df_1x.index[mask_dr])
        s_canasta_2x = s_canasta_1x.copy()

    st_canasta_1x = _stats_serie(s_canasta_1x)
    st_canasta_2x = _stats_serie(s_canasta_2x)
    corr_cola_canasta = corr_cola_izquierda_5pct(s_canasta_1x, c2_anchor)

    # Prueba 2: CARTERA_MAESTRA_PROP_ORTOGONAL (integracion 2020-2026 DESC+REP con patas base + topes <= 25% por clase)
    cols_base = ["Carril2_Sell16", "Global_VolComp_M1DK", "RP_Canasta_InvVol", "CME_Div10"]
    df_all = pd.concat([panel_base[cols_base], df_1x.loc[mask_dr, sobreviven]], axis=1)
    w2 = df_all.loc[df_all.index >= "2020-01-01"].dropna(how="any")
    neff_maestra = _n_eff_df(w2)

    # Pesos con tope <= 25% por clase (priorizando las patas confirmadas/base + nuevas sobrevivientes)
    all_cols = list(w2.columns)
    raw_w = {c: (0.22 if c == "Carril2_Sell16" else (0.18 if c == "CME_Div10" else 0.15)) for c in all_cols}
    tot_w = sum(raw_w.values())
    w_maestra = {c: min(0.25, v / tot_w) for c, v in raw_w.items()}
    s_wm = sum(w_maestra.values())
    w_maestra = {c: v / s_wm for c, v in w_maestra.items()}

    # Estadistico empirico puro en 2020-2026 DR (para BH q_value contra D_Hibrida)
    w2_norm = w2.apply(lambda col: col / max(float(col.std(ddof=1)), 1e-12))
    s_maestra_emp = sum(w_maestra[c] * w2_norm[c] for c in all_cols)
    st_maestra_emp = _stats_serie(s_maestra_emp)

    # Comparacion de props con creencias vivas calibradas (A_Solo_Carril2, D_Hibrida_70_30, CARTERA_MAESTRA_PROP)
    w_d_hib = {
        "Carril2_Sell16": 0.25,
        "Global_VolComp_M1DK": 0.25,
        "RP_Canasta_InvVol": 0.20,
        "CME_Div10": 0.30,
    }
    comp_defs = {
        "A_Solo_Carril2": (w2, {"Carril2_Sell16": 1.0}),
        "D_Hibrida_70_30": (w2, w_d_hib),
        "CARTERA_MAESTRA_PROP": (w2, w_maestra),
    }
    props_vivo: dict[str, dict] = {}
    for esc_n, mult in (("Base_10x", 1.0), ("Pesimista_07x", 0.7), ("Nulo_00x", 0.0)):
        props_vivo[esc_n] = {}
        for pname, (src, wmap) in comp_defs.items():
            yn, lwn, pst = _armar_cartera_viva(src, c2_low_exc, wmap, mult)
            props_vivo[esc_n][pname] = {"stats": pst, "props": _evaluar_props(yn, lwn)}

    # BH (m = 2)
    q_vals = _bh_qvalues([float(st_canasta_1x["p_1c"]), float(st_maestra_emp["p_1c"])])
    q_can, q_mae = round(float(q_vals[0]), 6), round(float(q_vals[1]), 6)

    ftmo_d750 = props_vivo["Base_10x"]["D_Hibrida_70_30"]["props"]["ftmo_100k"]["sd_750"]
    ftmo_m750 = props_vivo["Base_10x"]["CARTERA_MAESTRA_PROP"]["props"]["ftmo_100k"]["sd_750"]
    ftmo_d_best = max(props_vivo["Base_10x"]["D_Hibrida_70_30"]["props"]["ftmo_100k"].values(), key=lambda x: x["ev_mes"])
    ftmo_m_best = max(props_vivo["Base_10x"]["CARTERA_MAESTRA_PROP"]["props"]["ftmo_100k"].values(), key=lambda x: x["ev_mes"])

    ok_p1 = (
        q_can <= 0.10
        and st_canasta_1x["sharpe"] >= 0.60
        and st_canasta_1x["p_placebo"] <= 0.10
        and st_canasta_2x["sharpe"] >= 0.40
    )
    ok_p2 = (
        q_mae <= 0.10
        and neff_maestra > 4.6
        and (ftmo_m_best["ev_mes"] > ftmo_d_best["ev_mes"] or ftmo_m750["q_dll"] < ftmo_d750["q_dll"])
    )
    veredicto = "CONFIRMA" if (ok_p1 or ok_p2) else "NO_CONFIRMA"

    # Diagnostico exploratorio RR negativo vs 1:1 vs 2:1 en DESC (NO decide veredicto)
    cme_no_eq = cargar_cme_d1_limpio(CME_NO_EQ, fecha_fin=20260930)
    rr_raw = diagnostico_rr_prop_sqx(cme_no_eq, fecha_ini="2011-01-01", fecha_fin="2026-09-30")
    rr_diag: dict[str, dict] = {}
    for pname, d in rr_raw.items():
        mtm_arr = d["mtm"].to_numpy(dtype=np.float64)
        low_arr = d["low"].to_numpy(dtype=np.float64)
        sd_r = max(float(np.std(mtm_arr, ddof=1)), 1e-12)
        yn_raw = mtm_arr / sd_r
        lwn_raw = np.minimum(low_arr / sd_r, yn_raw)
        # Forma pura a igual Sharpe vivo Sh=0.50 (aislando asimetria/payoff de RR)
        yn_eq50, lwn_eq50 = CO.recentrar_serie(yn_raw, sh_tgt=0.50, ann=252.0, r_low=lwn_raw)
        sh_raw = (float(mtm_arr.mean()) / sd_r) * math.sqrt(252.0)
        skew_raw = round(float(pd.Series(mtm_arr).skew()), 3)
        rr_diag[pname] = {
            "sh_raw_desc": round(sh_raw, 3),
            "skew_diaria": skew_raw,
            "raw_ftmo_1000": _evaluar_props(yn_raw, lwn_raw)["ftmo_100k"]["sd_1000"],
            "eqSh050_ftmo_1000": _evaluar_props(yn_eq50, lwn_eq50)["ftmo_100k"]["sd_1000"],
            "eqSh050_lucid_50k_400": _evaluar_props(yn_eq50, lwn_eq50)["lucid"]["50K"]["sd_400"],
        }

    pd.DataFrame({
        "CANASTA_NUEVAS_PRIMAS": s_canasta_1x.reindex(df_1x.index),
        "CARTERA_MAESTRA_PROP": s_maestra_emp.reindex(df_1x.index),
        **{c: df_1x[c] for c in df_1x.columns},
    }, index=df_1x.index).to_csv(OUT / "SERIES_DESC_REP.csv.gz")

    out_json = {
        "veredicto": veredicto,
        "ok_prueba1_canasta": ok_p1,
        "ok_prueba2_maestra": ok_p2,
        "tamiz_familias": tamiz["diagnostico"],
        "familias_sobreviven": sobreviven,
        "canasta_nuevas_primas_dr": {"1x": st_canasta_1x, "2x": st_canasta_2x, "q_bh": q_can, "corr_cola_vs_c2": corr_cola_canasta},
        "cartera_maestra_prop": {
            "pesos": {k: round(v, 4) for k, v in w_maestra.items()},
            "n_eff": neff_maestra,
            "stats_emp_20_26": st_maestra_emp,
            "q_bh": q_mae,
            "props_vivo": props_vivo,
        },
        "diagnostico_rr_prop_desc": rr_diag,
    }
    (OUT / "RESULTADO.json").write_text(json.dumps(out_json, indent=2, ensure_ascii=False, default=float), encoding="utf-8")

    md = [
        "# FABRICA_PRIMAS_PROP: Fábrica Modular de Primas Ortogonales para Props (resultado, 2026-12-06)",
        "",
        f"Estado: RESULTADO — Etapa EF2/EF3 pre-registrada en [PREREGISTRO.md](PREREGISTRO.md) (`2` pruebas BH `q <= 0,10`, veredicto **`{veredicto}`**, corrida `{time.time() - t0:.1f}s`). **`HOLDOUT A5` y `>= 2026-10-01` SELLADOS.**",
        "",
        "## 1. Tamizado Anti-Ruido de las `5` Familias Nuevas (`2011–2026-09`)",
        "",
        "Criterio causal en `DESC`: `Sh > 0,15`, `Sh_2x > 0` y `|corr_cola_izq_5%| <= 0,25` contra `Carril2_Sell16`.",
        "",
        "| Familia | Banda | `DESC Sh` | `DESC Sh 2x` | `REP Sh` | `DR Sh` (`t`) | `% meses +` | `p_placebo` | `corr` / `cola 5%` | Pasa |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for col, d in tamiz["diagnostico"].items():
        dd, dr, dt = d["DESC"], d["REP"], d["DR"]
        pasa_txt = "**SI**" if d["pasa_tamiz_desc"] else "NO"
        md.append(
            f"| `{col}` | `{d['banda_confianza']}` | `{dd['sh']}` | `{dd['sh_2x']}` | `{dr['sh']}` | "
            f"**`{dt['sh']}`** (`{dt['t']}`) | `{dt['pct_meses_pos']}%` | `{dd['p_placebo']}` | `{dt['corr_norm']}` / **`{dt['corr_cola_izq']}`** | {pasa_txt} |"
        )

    md.extend([
        "",
        "## 2. Prueba 1: `CANASTA_NUEVAS_PRIMAS_DR` (`2011–2026-09 DESC+REP`)",
        "",
        f"- **Sobreviven el tamiz `DESC`:** `{len(sobreviven)}/5` ({', '.join(sobreviven) if sobreviven else 'ninguna'}).",
        f"- **Canasta `1x`:** Sharpe **`{st_canasta_1x['sharpe']}` (`t = {st_canasta_1x['t']}`, `q_BH = {q_can}`)** | `% meses + = {st_canasta_1x['pct_meses_pos']}%` | peor racha `{st_canasta_1x['racha']}m` | `MDD@10% = {st_canasta_1x['mdd_10vol_pct']}%` | `p_placebo = {st_canasta_1x['p_placebo']}`.",
        f"- **Estrés `2x` costos:** Sharpe **`{st_canasta_2x['sharpe']}`** | **`corr_cola_izq_5%` vs `Carril2` = `{corr_cola_canasta}`**.",
        "",
        "## 3. Prueba 2: `CARTERA_MAESTRA_PROP_ORTOGONAL` (`2020–2026-09 DESC+REP`, Empaquetador K28)",
        "",
        f"- **Diversificación efectiva (`N_eff`):** **`{neff_maestra}`** (vs `4,6` de `D_Hibrida_70_30` anterior) | Empírico puro: Sh **`{st_maestra_emp['sharpe']}`** (`q_BH = {q_mae}`).",
        "",
        "| Cartera (`Base_10x` calibrada en vivo) | `Sh vivo` | `% meses +` | Racha | `FTMO 100K sd_750 EV/m` (`P(cob)` / `Q_DLL`) | Mejor `FTMO EV/m` | `Lucid 50K sd_400 EV/m` (`p_ganar`) | `Lucid 150K sd_600` |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ])
    for pname in ("A_Solo_Carril2", "D_Hibrida_70_30", "CARTERA_MAESTRA_PROP"):
        d = props_vivo["Base_10x"][pname]
        st = d["stats"]
        f750 = d["props"]["ftmo_100k"]["sd_750"]
        fb_k, fb = max(d["props"]["ftmo_100k"].items(), key=lambda kv: kv[1]["ev_mes"])
        lu50 = d["props"]["lucid"]["50K"]["sd_400"]
        lu150 = d["props"]["lucid"]["150K"]["sd_600"]
        md.append(
            f"| **`{pname}`** | **`{st['sharpe']}`** | **`{st['pct_meses_pos']}%`** | `{st['racha']}m` | "
            f"`${f750['ev_mes']:.0f}/m` (`{f750['p_cobro']:.3f}` / `{f750['q_dll']:.3f}`) | **`${fb['ev_mes']:.0f}/m`** (`{fb_k}`) | "
            f"`${lu50['ev_por_mes']:.0f}/m` (`{lu50['p_ganar']:.3f}`) | `${lu150['ev_por_mes']:.0f}/m` |"
        )

    md.extend([
        "",
        "## 4. Diagnóstico Exploratorio (`NO decide veredicto`): ¿Sirve usar R:R Negativo (`TP < SL`) para pasar props?",
        "",
        "Evaluación sobre los 4 bloques SQX D1 en los 9 futuros no-equity (`DESC`), comparando `SL = 2,0 ATR` con `TP = 1,0 ATR` (`0,5:1`), `2,0 ATR` (`1:1`) y `4,0 ATR` (`2:1`), tanto en bruto histórico como **re-centrado a igual `Sharpe = 0,50`** (para aislar el efecto puro de asimetría/tasa de acierto en reglas prop):",
        "",
        "| Perfil (`SQX D1`) | `Sh raw DESC` | Skew diaria | A igual `Sh=0,50`: `FTMO sd_1000 P(cobro)` / `EV/m` / `Q_DLL` | A igual `Sh=0,50`: `Lucid 50K sd_400 EV/m` (`p_ganar`) | `Raw DESC FTMO EV/m` |",
        "| :--- | :---: | :---: | :---: | :---: | :---: |",
    ])
    for pname in ("RR_05_1", "RR_10_1", "RR_20_1"):
        rd = rr_diag[pname]
        eqf = rd["eqSh050_ftmo_1000"]
        eql = rd["eqSh050_lucid_50k_400"]
        rawf = rd["raw_ftmo_1000"]
        md.append(
            f"| **`{pname}`** | `{rd['sh_raw_desc']}` | `{rd['skew_diaria']}` | "
            f"`{eqf['p_cobro']:.3f}` / **`${eqf['ev_mes']:.0f}/m`** / `{eqf['q_dll']:.3f}` | "
            f"`${eql['ev_por_mes']:.0f}/m` (`{eql['p_ganar']:.3f}`) | `${rawf['ev_mes']:.0f}/m` |"
        )

    md.extend([
        "",
        f"**Aporte al referente:** consolida una fábrica modular de 5 primas económicas ortogonales reutilizando bloques SQX/AlgoCloud/EdgeLab, filtra por costos `2x`, placebo y correlación en cola izquierda `5%`, integra una cartera prop con `N_eff={neff_maestra}` (`veredicto={veredicto}`) y aísla empíricamente el efecto de R:R negativo en reglas prop.",
    ])
    (OUT / "RESULTADO.md").write_text("\n".join(md) + "\n", encoding="utf-8")

    print(f"Listo FABRICA_PRIMAS_PROP [{veredicto}] en {time.time() - t0:.1f}s")
    print(f"  Sobreviven ({len(sobreviven)}/5): {sobreviven}")
    print(f"  CANASTA_NUEVAS_PRIMAS: Sh_1x={st_canasta_1x['sharpe']} (t={st_canasta_1x['t']}, q={q_can}, p_pl={st_canasta_1x['p_placebo']}), Sh_2x={st_canasta_2x['sharpe']}, corr_cola={corr_cola_canasta}")
    print(f"  MAESTRA: N_eff={neff_maestra}, Sh_emp={st_maestra_emp['sharpe']} (q={q_mae}), FTMO_sd750 EV=${ftmo_m750['ev_mes']:.0f}/m (P={ftmo_m750['p_cobro']:.3f}, Q_DLL={ftmo_m750['q_dll']:.3f}) vs D_Hib EV=${ftmo_d750['ev_mes']:.0f}/m (Q_DLL={ftmo_d750['q_dll']:.3f})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
