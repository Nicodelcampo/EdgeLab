#!/usr/bin/env python3
"""Ejecuta MOTOR_SWING_MULTIACTIVO_PROP (2 pruebas BH en DESC+REP, HOLDOUT A5 y TERMINAL sellados)."""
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

import cartera_operativa_20261127 as CO  # noqa: E402
import censo_prop_swing_intradia as CENSO  # noqa: E402
from edgelab.holdout import a5_bloque, exigir_sin_holdout_no_abierto  # noqa: E402
from edgelab.motor_swing_prop import (  # noqa: E402
    INSTRUMENTOS_SWING,
    construir_panel_swing_d1,
    correr_wf_motor_swing,
)
from registro_global import exigir_contada  # noqa: E402

OUT = ROOT / "docs/research/motor_swing_prop_20261206"
PRE = "docs/research/motor_swing_prop_20261206/PREREGISTRO.md"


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


def _metricas_diarias(s: pd.Series) -> dict:
    arr = s.dropna().to_numpy(dtype=np.float64)
    n = len(arr)
    if n < 30:
        return {"dias": n, "sharpe": 0.0, "t": 0.0, "p_1c": 1.0, "pct_meses_pos": 0.0, "max_racha_meses_no_pos": 0, "mdd_u": 0.0}
    mu = float(arr.mean())
    sd = max(float(arr.std(ddof=1)), 1e-12)
    t_st = mu / (sd / math.sqrt(n))
    sh = (mu / sd) * math.sqrt(252.0)
    p1 = max(1e-12, 1.0 - _norm_cdf(t_st))

    c = np.cumsum(arr)
    pk = np.maximum.accumulate(np.r_[0.0, c])[1:]
    mdd = float(np.min(c - pk))

    mens = s.dropna().groupby(s.dropna().index.to_period("M")).sum()
    pct_m = float((mens > 0).mean() * 100.0) if len(mens) else 0.0
    racha = 0
    max_racha = 0
    for val in mens:
        if val <= 0:
            racha += 1
            max_racha = max(max_racha, racha)
        else:
            racha = 0

    return {
        "dias": int(n),
        "sharpe": round(sh, 3),
        "t": round(t_st, 2),
        "p_1c": round(float(p1), 6),
        "pct_meses_pos": round(pct_m, 1),
        "max_racha_meses_no_pos": int(max_racha),
        "mdd_u": round(mdd, 3),
    }


def _eval_ftmo(y_norm: np.ndarray, low_norm: np.ndarray, sh_real: float) -> dict[str, dict]:
    """Evalua en FTMO Swing 100K (1.0x, 0.5x, 0.0x) a igual volatilidad diaria."""
    out = {}
    for sd_usd in (750.0, 1000.0, 1250.0):
        d_sd = {}
        for esc, mult in (("dev_10x", 1.0), ("contraida_05x", 0.5), ("cero_00x", 0.0)):
            yc, lwc = CO.recentrar_serie(y_norm, sh_tgt=sh_real * mult, ann=252.0, r_low=low_norm)
            yu = np.ascontiguousarray(yc * sd_usd, dtype=np.float64)
            lwu = np.ascontiguousarray(lwc * sd_usd, dtype=np.float64)
            p1, p2, p_cob, ev, ev_m, p_win, q_dll, q_ml, dias = CO._mc_ftmo_100k(yu, lwu, 10000, 7)
            d_sd[esc] = {
                "p_p1": round(float(p1), 3),
                "p_p2": round(float(p2), 3),
                "p_cobro": round(float(p_cob), 3),
                "ev": round(float(ev), 0),
                "ev_mes": round(float(ev_m), 1),
                "p_ganar": round(float(p_win), 3),
                "q_dll": round(float(q_dll), 3),
                "q_ml": round(float(q_ml), 3),
                "dias": round(float(dias), 0),
            }
        out[f"sd_{int(sd_usd)}"] = d_sd
    return out


def main() -> int:
    exigir_contada(PRE)
    t0 = time.time()

    panel = construir_panel_swing_d1(INSTRUMENTOS_SWING, fecha_ini="2008-01-01", fecha_fin="2026-09-29")
    idx = panel["idx"]
    blq = panel["blq"]
    mask_dr = blq.isin(["DESC", "REP"])
    exigir_sin_holdout_no_abierto(idx[mask_dr].strftime("%Y%m%d").astype(int).tolist(), "MOTOR_SWING_MULTIACTIVO_PROP")

    # 1. Censo de las 70 celdas (5 mecanismos x 14 activos) en 2008-2026 DESC+REP
    celdas_tabla: list[dict] = []
    n_pasan_fric = 0
    for cid, cmeta in sorted(panel["celdas"].items()):
        if cmeta["fric_r_med"] <= 0.05:
            n_pasan_fric += 1
        s_n = panel["panel_net"].loc[mask_dr, cid].dropna()
        s_b = panel["panel_br"].loc[mask_dr, cid].dropna()
        r_op_net = float(np.mean(cmeta["tr_r_net_dr"])) if len(cmeta["tr_r_net_dr"]) else 0.0
        st_n = _metricas_diarias(s_n)
        st_b = _metricas_diarias(s_b)
        celdas_tabla.append({
            "celda": cid,
            "mecanismo": cmeta["mecanismo"],
            "inst": cmeta["inst"],
            "clase": cmeta["clase"],
            "n_ops_dr": cmeta["n_ops_dr"],
            "fric_r_med": cmeta["fric_r_med"],
            "pasa_fric_005": cmeta["fric_r_med"] <= 0.05,
            "r_op_net": round(r_op_net, 4),
            "sh_net_dr": st_n["sharpe"],
            "sh_br_dr": st_b["sharpe"],
            "t_net_dr": st_n["t"],
        })
    celdas_tabla.sort(key=lambda x: x["sh_net_dr"], reverse=True)

    # 2. Prueba 1: MOTOR_SWING_CME_WF (OOS causal 2014-2026-09 DESC+REP)
    wf = correr_wf_motor_swing(panel, origenes=tuple(range(2014, 2027)), n_placebos=50, seed=20261206)
    s_wf_dr = wf["wf_net_r"].dropna()
    s_wf_low_dr = wf["wf_low_r"].reindex(s_wf_dr.index).fillna(s_wf_dr)
    st_wf_dr = _metricas_diarias(s_wf_dr)
    st_wf_desc = _metricas_diarias(wf["wf_net_r"][blq == "DESC"].dropna())
    st_wf_rep = _metricas_diarias(wf["wf_net_r"][blq == "REP"].dropna())

    sd_wf = max(float(s_wf_dr.std(ddof=1)), 1e-9)
    y_wf_norm = s_wf_dr.to_numpy(dtype=np.float64) / sd_wf
    low_wf_norm = np.minimum(s_wf_low_dr.to_numpy(dtype=np.float64) / sd_wf, y_wf_norm)
    ftmo_nuevo = _eval_ftmo(y_wf_norm, low_wf_norm, sh_real=st_wf_dr["sharpe"])

    # 3. Prueba 2: Cruce 50/50 igual volatilidad con Carril2_Sell16 (2014-2026-09 DESC+REP)
    s_c2_raw, s_c2_low_raw = CENSO._construir_carril2_mtm_local()
    s_c2_dr = CENSO._filtrar_desc_rep(s_c2_raw, "Carril2_Sell16")
    s_c2_low_dr = CENSO._filtrar_desc_rep(s_c2_low_raw, "Carril2_Low")

    idx_common = s_wf_dr.index.intersection(s_c2_dr.index)
    exigir_sin_holdout_no_abierto(idx_common.strftime("%Y%m%d").astype(int).tolist(), "MOTOR_SWING_CRUCE_C2")

    s_wf_al = s_wf_dr.reindex(idx_common).fillna(0.0)
    s_wf_low_al = s_wf_low_dr.reindex(idx_common).fillna(s_wf_al)
    s_c2_al = s_c2_dr.reindex(idx_common).fillna(0.0)
    s_c2_low_al = s_c2_low_dr.reindex(idx_common).fillna(s_c2_al)
    corr_diaria = round(float(s_wf_al.corr(s_c2_al)), 4)

    sd_w = max(float(s_wf_al.std(ddof=1)), 1e-9)
    sd_c = max(float(s_c2_al.std(ddof=1)), 1e-9)
    w_n = s_wf_al.to_numpy(dtype=np.float64) / sd_w
    wl_n = np.minimum(s_wf_low_al.to_numpy(dtype=np.float64) / sd_w, w_n)
    c_n = s_c2_al.to_numpy(dtype=np.float64) / sd_c
    cl_n = np.minimum(s_c2_low_al.to_numpy(dtype=np.float64) / sd_c, c_n)

    mix_raw = 0.5 * w_n + 0.5 * c_n
    sd_m = max(float(np.std(mix_raw, ddof=1)), 1e-9)
    mix_norm = mix_raw / sd_m
    mix_low_norm = np.minimum((0.5 * wl_n + 0.5 * cl_n) / sd_m, mix_norm)

    s_c2_solo = pd.Series(c_n, index=idx_common)
    s_combo = pd.Series(mix_norm, index=idx_common)
    st_c2 = _metricas_diarias(s_c2_solo)
    st_combo = _metricas_diarias(s_combo)

    ftmo_c2 = _eval_ftmo(c_n, cl_n, sh_real=st_c2["sharpe"])
    ftmo_combo = _eval_ftmo(mix_norm, mix_low_norm, sh_real=st_combo["sharpe"])

    # 4. Veredicto BH (m = 2)
    q_vals = _bh_qvalues([float(st_wf_dr["p_1c"]), float(st_combo["p_1c"])])
    q_nuevo, q_combo = round(float(q_vals[0]), 6), round(float(q_vals[1]), 6)

    best_ftmo_wf_05 = max(ftmo_nuevo.values(), key=lambda x: x["contraida_05x"]["ev_mes"])["contraida_05x"]
    best_ftmo_c2_05 = max(ftmo_c2.values(), key=lambda x: x["contraida_05x"]["ev_mes"])["contraida_05x"]
    best_ftmo_cb_05 = max(ftmo_combo.values(), key=lambda x: x["contraida_05x"]["ev_mes"])["contraida_05x"]

    ok_nuevo = (
        q_nuevo <= 0.10
        and st_wf_dr["sharpe"] >= 0.55
        and wf["p_placebo_wf"] <= 0.10
        and best_ftmo_wf_05["ev_mes"] > 0
    )
    ok_combo = (
        q_combo <= 0.10
        and abs(corr_diaria) < 0.30
        and st_combo["sharpe"] > st_c2["sharpe"]
        and st_combo["pct_meses_pos"] >= st_c2["pct_meses_pos"]
        and best_ftmo_cb_05["ev_mes"] > best_ftmo_c2_05["ev_mes"]
    )
    veredicto = "CONFIRMA" if (ok_nuevo or ok_combo) else "NO_CONFIRMA"

    pd.DataFrame({
        "MOTOR_SWING_CME_WF": wf["wf_net_r"].where(mask_dr, np.nan),
        "CARRIL2_MTM": s_c2_dr.reindex(idx).where(mask_dr, np.nan),
        "COMBO_50_50_EQVOL": s_combo.reindex(idx).where(mask_dr, np.nan),
    }, index=idx).to_csv(OUT / "SERIES_DESC_REP.csv.gz")

    out_json = {
        "veredicto": veredicto,
        "ok_nuevo": ok_nuevo,
        "ok_combo": ok_combo,
        "n_celdas_total": len(celdas_tabla),
        "n_pasan_fric_005": n_pasan_fric,
        "censo_celdas": celdas_tabla,
        "motor_swing_cme_wf": {
            "OOS_DR": st_wf_dr,
            "OOS_DESC": st_wf_desc,
            "OOS_REP": st_wf_rep,
            "q_bh": q_nuevo,
            "p_placebo_wf": wf["p_placebo_wf"],
            "placebo_med_sh": wf["placebo_med_sh"],
            "historial_anual": wf["historial_anual"],
            "ftmo_100k": ftmo_nuevo,
        },
        "cruce_carril2": {
            "corr_diaria": corr_diaria,
            "CARRIL2_SOLO": st_c2,
            "COMBO_50_50_EQVOL": st_combo,
            "q_bh": q_combo,
            "ftmo_carril2": ftmo_c2,
            "ftmo_combo": ftmo_combo,
        },
    }
    (OUT / "RESULTADO.json").write_text(json.dumps(out_json, indent=2, ensure_ascii=False, default=float), encoding="utf-8")

    md = [
        "# MOTOR_SWING_MULTIACTIVO_PROP: Motor Swing Multi-Activo CME D1 (resultado, 2026-12-06)",
        "",
        f"Estado: RESULTADO — EF2/EF3 pre-registrada en [PREREGISTRO.md](PREREGISTRO.md) (`2` pruebas BH `q <= 0,10`, veredicto **`{veredicto}`**, corrida `{time.time() - t0:.1f}s`). **`HOLDOUT A5` y `>= 2026-10-01` SELLADOS.**",
        "",
        f"- Celdas evaluadas (`5` mecanismos D1 × `14` futuros CME): **`{len(celdas_tabla)}`** → **`{n_pasan_fric}/{len(celdas_tabla)}`** cumplen `friccion/R <= 0,05`.",
        "",
        "## 1. Top 15 Celdas Swing D1 (`2008–2026 DESC+REP`, por Sharpe Neto)",
        "",
        "| Celda (`Mecanismo__Inst`) | Clase | `Ops` DR | `Fric/R` | `R/op Neto` | Sh Neto | Sh Bruto | `t` Neto |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for r in celdas_tabla[:15]:
        md.append(
            f"| **`{r['celda']}`** | `{r['clase']}` | `{r['n_ops_dr']}` | `{r['fric_r_med']}` | `{r['r_op_net']:+.4f}` | "
            f"**`{r['sh_net_dr']}`** | `{r['sh_br_dr']}` | `{r['t_net_dr']}` |"
        )

    md.extend([
        "",
        "## 2. Prueba 1: `MOTOR_SWING_CME_WF` (`2014–2026-09` OOS Causal `DESC+REP`)",
        "",
        f"- **Sharpe OOS (`DESC+REP`):** **`{st_wf_dr['sharpe']}` (`t = {st_wf_dr['t']}`, `q_BH = {q_nuevo}`)** | `DESC={st_wf_desc['sharpe']}` | `REP={st_wf_rep['sharpe']}`.",
        f"- **Estabilidad mensual:** **`{st_wf_dr['pct_meses_pos']}%` meses positivos**, peor racha `{st_wf_dr['max_racha_meses_no_pos']}` meses | **`p_placebo_wf = {wf['p_placebo_wf']}`** (`med_nulo = {wf['placebo_med_sh']}`).",
        "",
        "| `FTMO Swing 100K` (`sd_USD`) | `P(cobro) 0.5x` | `EV/m 0.5x` | `Q_DLL 0.5x` | `P(cobro) 1.0x` | `EV/m 1.0x` | `EV/m 0.0x` |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: |",
    ])
    for sd_k, d in ftmo_nuevo.items():
        c05, c10, c00 = d["contraida_05x"], d["dev_10x"], d["cero_00x"]
        md.append(
            f"| `{sd_k}` | `{c05['p_cobro']:.3f}` | **`${c05['ev_mes']:.0f}/m`** | `{c05['q_dll']:.3f}` | "
            f"`{c10['p_cobro']:.3f}` | `${c10['ev_mes']:.0f}/m` | `${c00['ev_mes']:.0f}/m` |"
        )

    md.extend([
        "",
        "## 3. Prueba 2: Aporte Marginal sobre `Carril2_Sell16` (`2014–2026-09 DESC+REP`, igual vol)",
        "",
        f"- **Correlación diaria `MOTOR_SWING_CME_WF` vs `Carril2_Sell16`:** **`{corr_diaria}`**.",
        f"- **`Carril2_Sell16` sola:** Sh **`{st_c2['sharpe']}`** (`t={st_c2['t']}`), `{st_c2['pct_meses_pos']}%` meses +, peor racha `{st_c2['max_racha_meses_no_pos']}m` | FTMO `0.5x` mejor `EV/mes = ${best_ftmo_c2_05['ev_mes']:.0f}` (`P(cobro)={best_ftmo_c2_05['p_cobro']:.3f}`).",
        f"- **`COMBO_50_50_EQVOL`:** Sh **`{st_combo['sharpe']}` (`t={st_combo['t']}`, `q_BH={q_combo}`)**, `{st_combo['pct_meses_pos']}%` meses +, peor racha `{st_combo['max_racha_meses_no_pos']}m` | FTMO `0.5x` mejor `EV/mes = ${best_ftmo_cb_05['ev_mes']:.0f}` (`P(cobro)={best_ftmo_cb_05['p_cobro']:.3f}`).",
        "",
        f"**Aporte al referente:** extiende el motor causal a `14` futuros CME en `5` clases de activo bajo marco `D1` con stop `2,0 * ATR20`, cuantificando tanto su rendimiento independiente como su aporte marginal ortogonal junto a `Carril2_Sell16` (`veredicto={veredicto}`).",
    ])
    (OUT / "RESULTADO.md").write_text("\n".join(md) + "\n", encoding="utf-8")

    print(f"Listo MOTOR_SWING_MULTIACTIVO_PROP [{veredicto}] en {time.time() - t0:.1f}s ({n_pasan_fric}/{len(celdas_tabla)} fric<=0.05)")
    print(f"  NUEVO_WF OOS DR: Sh={st_wf_dr['sharpe']} (t={st_wf_dr['t']}, q={q_nuevo}) | meses+={st_wf_dr['pct_meses_pos']}% | p_placebo={wf['p_placebo_wf']} | FTMO_05x=${best_ftmo_wf_05['ev_mes']:.0f}/m")
    print(f"  Cruce C2: corr={corr_diaria} | C2 Sh={st_c2['sharpe']} (EV/m=${best_ftmo_c2_05['ev_mes']:.0f}) -> COMBO Sh={st_combo['sharpe']} (q={q_combo}, EV/m=${best_ftmo_cb_05['ev_mes']:.0f})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
