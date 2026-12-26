#!/usr/bin/env python3
"""Combina los DAILY_R.json de Ronda 2 (T/R/W/N y Z/V/S) para evaluar Stack V2 vs Stack Original.

Estrictamente DESC (`a5_bloque == 'DESC'`, < 2026-10-01). Sin acceso a REP/HOLDOUT/TERMINAL.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from edgelab.holdout import HOLDOUT_PRIMERA_SESION_INT, a5_bloque
from edgelab.research import diagnostico_grilla as DG

TRWN_PATH = ROOT / "docs/research/fundedsync_anticopy_r2_trwn_20261225/DAILY_R.json"
ZVS_PATH = ROOT / "docs/research/fundedsync_anticopy_r2_zvs_20261225/DAILY_R.json"
OUT_DIR = ROOT / "docs/research/fundedsync_anticopy_r2_stack_20261225"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def _load_modules() -> dict[str, dict[str, Any]]:
    trwn = json.loads(TRWN_PATH.read_text(encoding="utf-8"))["modules"]
    zvs = json.loads(ZVS_PATH.read_text(encoding="utf-8"))["modules"]
    mods: dict[str, dict[str, Any]] = {}
    mods.update(trwn)
    mods.update(zvs)
    # Fail-closed DESC custody assertion
    for name, m in mods.items():
        for key in ("daily_r_mnq", "daily_r_mnq_adv", "daily_r_nq"):
            for d_str in m.get(key, {}):
                di = int(d_str)
                assert di < HOLDOUT_PRIMERA_SESION_INT and a5_bloque(di) == "DESC", f"Non-DESC date {di} in {name}.{key}"
        for tr in m.get("trades_meta_60m", []):
            di = int(tr["d"])
            assert di < HOLDOUT_PRIMERA_SESION_INT and a5_bloque(di) == "DESC", f"Non-DESC trade {di} in {name}"
    return mods


def _sum_daily(mods: dict[str, dict[str, Any]], names: list[str], key: str, d_lo: str, d_hi: str) -> pd.Series:
    acc: dict[str, float] = {}
    for nm in names:
        for d, v in mods[nm][key].items():
            if d_lo <= d <= d_hi:
                acc[d] = acc.get(d, 0.0) + float(v)
    if not acc:
        return pd.Series(dtype=float)
    return pd.Series(acc).sort_index()


def _month_list(mods: dict[str, dict[str, Any]], d_lo: str, d_hi: str) -> list[str]:
    ms = set()
    for m in mods.values():
        for d in m["daily_r_mnq"]:
            if d_lo <= d <= d_hi:
                ms.add(d[:6])
    return sorted(ms)


def _stack_stats(ser: pd.Series, months: list[str]) -> dict[str, Any]:
    if len(ser) == 0:
        return dict(sum_r=0.0, r_mes=0.0, t_m=0.0, pct_m_pos=0.0, sh=0.0, dd=0.0, worst_day=0.0, days_lt_m2=0, n_days=0)
    sum_r = float(ser.sum())
    s_m = ser.groupby(ser.index.str[:6]).sum().reindex(months, fill_value=0.0).to_numpy(float)
    n_m = len(s_m)
    sd_m = float(s_m.std(ddof=1)) if n_m > 1 else 0.0
    t_m = float(s_m.mean() / (sd_m / math.sqrt(n_m))) if sd_m > 0 else 0.0
    sh = float(s_m.mean() / sd_m * math.sqrt(12.0)) if sd_m > 0 else 0.0
    eq = ser.cumsum()
    dd = float((eq - eq.cummax()).min())
    return dict(
        sum_r=round(sum_r, 2),
        r_mes=round(float(s_m.mean()), 3),
        t_m=round(t_m, 2),
        pct_m_pos=round(float((s_m > 0).mean()), 3),
        sh=round(sh, 2),
        dd=round(dd, 2),
        worst_day=round(float(ser.min()), 2),
        days_lt_m2=int((ser < -2.0).sum()),
        n_days=int((ser != 0.0).sum()),
    )


def _trade_sync_stack(
    mods: dict[str, dict[str, Any]],
    v2_names: list[str],
    orig_names: list[str],
    d_lo: str,
    d_hi: str,
) -> dict[str, Any]:
    """Calcula sincronización real cruzada entre TODO el stack V2 y TODO el stack original."""
    def _collect(names: list[str]):
        ents, exts, pxs, days = [], [], [], set()
        for nm in names:
            for tr in mods[nm].get("trades_meta_60m", []):
                d = str(tr["d"])
                if d_lo <= d <= d_hi:
                    ents.append(int(tr["ent_ns"]))
                    exts.append(int(tr["ext_ns"]))
                    pxs.append(float(tr["px"]))
                    days.add(d)
        return np.array(ents, dtype=np.int64), np.array(exts, dtype=np.int64), np.array(pxs, dtype=float), days

    ev, xv, pv, dv = _collect(v2_names)
    eo, xo, po, do = _collect(orig_names)
    n_v = len(ev)
    if n_v == 0 or len(eo) == 0:
        return dict(n_v2=n_v, n_orig=len(eo), e60=0.0, x60=0.0, px_ex=0.0, day_jac=0.0)

    tol_ns = 60_000_000_000
    # Cross-stack nearest match via sorted arrays
    eo_s = np.sort(eo)
    xo_s = np.sort(xo)

    def _frac_near(a: np.ndarray, b_s: np.ndarray, tol: int) -> float:
        idx = np.searchsorted(b_s, a)
        hit = np.zeros(len(a), dtype=bool)
        ok_r = idx < len(b_s)
        hit[ok_r] |= np.abs(b_s[idx[ok_r]] - a[ok_r]) <= tol
        ok_l = idx > 0
        hit[ok_l] |= np.abs(b_s[idx[ok_l] - 1] - a[ok_l]) <= tol
        return float(hit.mean())

    # Exact price within same day and ±0.25 pt
    orig_px_by_day: dict[str, list[float]] = {}
    for nm in orig_names:
        for tr in mods[nm].get("trades_meta_60m", []):
            d = str(tr["d"])
            if d_lo <= d <= d_hi:
                orig_px_by_day.setdefault(d, []).append(float(tr["px"]))
    px_hits = 0
    for nm in v2_names:
        for tr in mods[nm].get("trades_meta_60m", []):
            d = str(tr["d"])
            if d_lo <= d <= d_hi:
                arr = orig_px_by_day.get(d)
                if arr and any(abs(float(tr["px"]) - p) <= 0.25 + 1e-9 for p in arr):
                    px_hits += 1

    e60 = _frac_near(ev, eo_s, tol_ns)
    x60 = _frac_near(xv, xo_s, tol_ns)
    px_ex = px_hits / n_v
    day_jac = len(dv & do) / max(1, len(dv | do))
    return dict(
        n_v2=int(n_v), n_orig=int(len(eo)),
        e60=round(e60, 4), x60=round(x60, 4), px_ex=round(px_ex, 4), day_jac=round(day_jac, 4),
    )


def _eval_pair(
    mods: dict[str, dict[str, Any]],
    label: str,
    orig_names: list[str],
    v2_names: list[str],
    d_lo: str,
    d_hi: str,
    months: list[str],
) -> dict[str, Any]:
    s_o_mnq = _sum_daily(mods, orig_names, "daily_r_mnq", d_lo, d_hi)
    s_v_mnq = _sum_daily(mods, v2_names, "daily_r_mnq", d_lo, d_hi)
    s_o_adv = _sum_daily(mods, orig_names, "daily_r_mnq_adv", d_lo, d_hi)
    s_v_adv = _sum_daily(mods, v2_names, "daily_r_mnq_adv", d_lo, d_hi)
    s_o_nq = _sum_daily(mods, orig_names, "daily_r_nq", d_lo, d_hi)
    s_v_nq = _sum_daily(mods, v2_names, "daily_r_nq", d_lo, d_hi)

    idx_u = s_o_mnq.index.union(s_v_mnq.index)
    corr_d = float(s_o_mnq.reindex(idx_u, fill_value=0.0).corr(s_v_mnq.reindex(idx_u, fill_value=0.0)))

    st_o_mnq = _stack_stats(s_o_mnq, months)
    st_v_mnq = _stack_stats(s_v_mnq, months)
    st_o_adv = _stack_stats(s_o_adv, months)
    st_v_adv = _stack_stats(s_v_adv, months)
    st_o_nq = _stack_stats(s_o_nq, months)
    st_v_nq = _stack_stats(s_v_nq, months)

    ret_mnq = (st_v_mnq["sum_r"] / st_o_mnq["sum_r"]) if st_o_mnq["sum_r"] > 0 else float("nan")
    ret_nq = (st_v_nq["sum_r"] / st_o_nq["sum_r"]) if st_o_nq["sum_r"] > 0 else float("nan")

    sync = _trade_sync_stack(mods, v2_names, orig_names, d_lo, d_hi) if d_lo >= "20180101" else {}
    # Episodios / Frecuencia sobre suma mensual diaria del stack V2
    df_ep = pd.DataFrame({"R": s_v_mnq.values, "mes": s_v_mnq.index.str[:6]}) if len(s_v_mnq) else pd.DataFrame(columns=["R", "mes"])
    ep_v2 = DG.episodios(df_ep)["linea"] if len(df_ep) else "Episodios: sin datos"
    freq_v2 = DG.frecuencia(df_ep, len(months))["linea"] if len(df_ep) else "Frecuencia: sin datos"

    return dict(
        label=label, orig_names=orig_names, v2_names=v2_names,
        orig_mnq=st_o_mnq, v2_mnq=st_v_mnq,
        orig_adv=st_o_adv, v2_adv=st_v_adv,
        orig_nq=st_o_nq, v2_nq=st_v_nq,
        ret_mnq=round(ret_mnq, 4) if math.isfinite(ret_mnq) else None,
        ret_nq=round(ret_nq, 4) if math.isfinite(ret_nq) else None,
        corr_daily=round(corr_d, 3),
        sync_cross_stack=sync,
        frecuencia_v2=freq_v2,
        episodios_v2=ep_v2,
        meses=len(months),
    )


def _mod_corr_matrix(mods: dict[str, dict[str, Any]], names: list[str], d_lo: str, d_hi: str) -> pd.DataFrame:
    cols = {}
    for nm in names:
        cols[nm] = _sum_daily(mods, [nm], "daily_r_mnq", d_lo, d_hi)
    df = pd.DataFrame(cols).fillna(0.0)
    return df.corr().round(2)


def main() -> int:
    mods = _load_modules()
    pairs = [
        ("TRZ", ["T_ORIG", "R_ORIG", "Z_ORIG"], ["T_V2", "R_V2", "Z_V2"]),
        ("TRZV", ["T_ORIG", "R_ORIG", "Z_ORIG", "V_ORIG"], ["T_V2", "R_V2", "Z_V2", "V_V2"]),
        ("TRZ_V25", ["T_ORIG", "R_ORIG", "Z_ORIG", "V25_ORIG"], ["T_V2", "R_V2", "Z_V2", "V_V2"]),
        ("CORE_TRZVS", ["T_ORIG", "R_ORIG", "Z_ORIG", "V25_ORIG", "S_ORIG"], ["T_V2", "R_V2", "Z_V2", "V_V2", "S_V2"]),
        ("FULL_7", ["T_ORIG", "R_ORIG", "Z_ORIG", "V_ORIG", "W_ORIG", "S_ORIG", "N_ORIG"], ["T_V2", "R_V2", "Z_V2", "V_V2", "W_V2", "S_V2", "N_V2"]),
    ]
    windows = [
        ("46m_2020_2026", "20200101", "20260731"),
        ("60m_2018_2026", "20180101", "20260731"),
        ("116m_2010_2026", "20100101", "20260731"),
    ]

    results: dict[str, Any] = {}
    for w_name, d_lo, d_hi in windows:
        months = _month_list(mods, d_lo, d_hi)
        results[w_name] = {}
        for lbl, o_nm, v_nm in pairs:
            results[w_name][lbl] = _eval_pair(mods, lbl, o_nm, v_nm, d_lo, d_hi, months)

    # Correlación interna entre módulos V2 (46m DESC)
    v2_all = ["T_V2", "R_V2", "Z_V2", "V_V2", "W_V2", "S_V2", "N_V2"]
    cm_v2 = _mod_corr_matrix(mods, v2_all, "20200101", "20260731")
    # Correlación cruzada V2[i] vs ORIG[i] (46m y 60m)
    pair_corrs = {}
    for m_v, m_o in [("T_V2", "T_ORIG"), ("R_V2", "R_ORIG"), ("Z_V2", "Z_ORIG"), ("V_V2", "V_ORIG"), ("V_V2", "V25_ORIG"), ("W_V2", "W_ORIG"), ("S_V2", "S_ORIG"), ("N_V2", "N_ORIG")]:
        so46 = _sum_daily(mods, [m_o], "daily_r_mnq", "20200101", "20260731")
        sv46 = _sum_daily(mods, [m_v], "daily_r_mnq", "20200101", "20260731")
        u46 = so46.index.union(sv46.index)
        c46 = float(so46.reindex(u46, fill_value=0.0).corr(sv46.reindex(u46, fill_value=0.0)))
        so60 = _sum_daily(mods, [m_o], "daily_r_mnq", "20180101", "20260731")
        sv60 = _sum_daily(mods, [m_v], "daily_r_mnq", "20180101", "20260731")
        u60 = so60.index.union(sv60.index)
        c60 = float(so60.reindex(u60, fill_value=0.0).corr(sv60.reindex(u60, fill_value=0.0)))
        pair_corrs[f"{m_v}_vs_{m_o}"] = {"corr_46m": round(c46, 3), "corr_60m": round(c60, 3)}

    payload = {
        "familia": "FUNDEDSYNC_ANTICOPY_R2_STACK_20261225",
        "windows": results,
        "pair_corrs": pair_corrs,
        "corr_matrix_v2_46m": cm_v2.to_dict(),
    }
    (OUT_DIR / "RESULTADO.json").write_text(json.dumps(payload, indent=1, ensure_ascii=False), encoding="utf-8")

    # Escribir RESULTADO.md
    md = [
        "# Stack Combinado Anti-Copy Ronda 2 — `V2` vs `Original` (FundedSync, `DESC`)",
        "",
        "Estado: RESULTADO EXPLORATORIO (estrictamente `DESC` en partición `HOLDOUT-A5`, `< 2026-10-01`).",
        "Fuentes combinadas: [TRWN `RESULTADO.md`](../fundedsync_anticopy_r2_trwn_20261225/RESULTADO.md) y [ZVS `RESULTADO.md`](../fundedsync_anticopy_r2_zvs_20261225/RESULTADO.md). Sin código propietario ni edición de `EdgeLabTRZ.cs`. `A20` excluida del núcleo (`-0,15 R/op` en `2010–2026 DESC` y fallo en `NQ REP`).",
        "",
        "## 1. Comparativa de Stacks — `2020–2026 DESC` (`46` meses, `MNQ 1x` primario + `adv` / `NQ 1x`)",
        "| Stack | Orig Sum R (`Sh` / `DD`) | V2 Sum R (`Sh` / `DD`) | **Ret % `MNQ`** | `Ret % NQ` | V2 `t_m` | V2 `%m+` | V2 `adv` | Peor día `V2` (vs Orig) | Días `< -2R` | **Corr diaria** | `e±60s`* | `x±60s`* | `exactPx`* | `DayJac`* |",
        "| :--- | :---: | :---: | :---: | ---: | ---: | ---: | ---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for lbl, d in results["46m_2020_2026"].items():
        om, vm, va = d["orig_mnq"], d["v2_mnq"], d["v2_adv"]
        sy = d["sync_cross_stack"]
        rm = f"**{d['ret_mnq']*100:.1f}%**" if d["ret_mnq"] is not None else "n/a"
        rn = f"{d['ret_nq']*100:.1f}%" if d["ret_nq"] is not None else "n/a"
        md.append(
            f"| **`{lbl}`** | {om['sum_r']:+.1f} ({om['sh']:.2f} / {om['dd']:.1f}) | **{vm['sum_r']:+.1f}** ({vm['sh']:.2f} / {vm['dd']:.1f}) | "
            f"{rm} | {rn} | {vm['t_m']:.2f} | {vm['pct_m_pos']*100:.0f}% | {va['sum_r']:+.1f} | "
            f"{vm['worst_day']:.2f} ({om['worst_day']:.2f}) | {vm['days_lt_m2']} | **{d['corr_daily']:+.3f}** | "
            f"{sy['e60']*100:.1f}% | {sy['x60']*100:.1f}% | {sy['px_ex']*100:.1f}% | {sy['day_jac']:.3f} |"
        )

    md += [
        "",
        "\\*Sincronización **cruzada total**: porcentaje de operaciones de **cualquier** módulo `V2` que coincide a `±60s` (entrada/salida) o `±0.25 pt` mismo día contra **cualquier** operación del stack `Original` completo (cota superior más severa que el cruce módulo-a-módulo).",
        "",
        "## 2. Comparativa de Stacks — `2018–2026 DESC` (`60` meses, `MNQ 1x`)",
        "| Stack | Orig Sum R (`Sh` / `DD`) | V2 Sum R (`Sh` / `DD`) | **Ret % `MNQ`** | V2 `t_m` | V2 `adv` | **Corr diaria** | `e±60s`* | `x±60s`* | `exactPx`* | `DayJac`* |",
        "| :--- | :---: | :---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for lbl, d in results["60m_2018_2026"].items():
        om, vm, va = d["orig_mnq"], d["v2_mnq"], d["v2_adv"]
        sy = d["sync_cross_stack"]
        rm = f"**{d['ret_mnq']*100:.1f}%**" if d["ret_mnq"] is not None else "n/a"
        md.append(
            f"| **`{lbl}`** | {om['sum_r']:+.1f} ({om['sh']:.2f} / {om['dd']:.1f}) | **{vm['sum_r']:+.1f}** ({vm['sh']:.2f} / {vm['dd']:.1f}) | "
            f"{rm} | {vm['t_m']:.2f} | {va['sum_r']:+.1f} | **{d['corr_daily']:+.3f}** | "
            f"{sy['e60']*100:.1f}% | {sy['x60']*100:.1f}% | {sy['px_ex']*100:.1f}% | {sy['day_jac']:.3f} |"
        )

    md += [
        "",
        "## 3. Chequeo historia larga — `2010–2026 DESC` (`116` meses, `MNQ 1x`)",
        "| Stack | Orig Sum R (`Sh` / `DD`) | V2 Sum R (`Sh` / `DD`) | V2 `t_m` | V2 `adv` | **Corr diaria** |",
        "| :--- | :---: | :---: | ---: | ---: | ---: |",
    ]
    for lbl, d in results["116m_2010_2026"].items():
        om, vm, va = d["orig_mnq"], d["v2_mnq"], d["v2_adv"]
        md.append(
            f"| **`{lbl}`** | {om['sum_r']:+.1f} ({om['sh']:.2f} / {om['dd']:.1f}) | **{vm['sum_r']:+.1f}** ({vm['sh']:.2f} / {vm['dd']:.1f}) | "
            f"{vm['t_m']:.2f} | {va['sum_r']:+.1f} | **{d['corr_daily']:+.3f}** |"
        )

    md += [
        "",
        "## 4. Correlación diaria interna entre patas `V2` (`2020–2026 DESC`)",
        "| | " + " | ".join(f"`{c}`" for c in cm_v2.columns) + " |",
        "| :--- |" + " ---: |" * len(cm_v2.columns),
    ]
    for row in cm_v2.index:
        md.append(f"| **`{row}`** | " + " | ".join(f"{cm_v2.loc[row, c]:+.2f}" for c in cm_v2.columns) + " |")

    core = results["46m_2020_2026"]["CORE_TRZVS"]
    full = results["46m_2020_2026"]["FULL_7"]
    trz = results["46m_2020_2026"]["TRZ"]
    md += [
        "",
        "## 5. Líneas de gobernanza (K55 / K56 / v7)",
        "- Diagnóstico de grilla: no aplica — agregación directa de los 7 módulos congelados de Ronda 2 (TRWN + ZVS) sin búsqueda adicional ni optimización de pesos.",
        f"- **`TRZ` `V2` (46m `MNQ 1x`, por día):** {trz['frecuencia_v2']}",
        f"- **`TRZ` `V2` (46m `MNQ 1x`, por día):** {trz['episodios_v2']}",
        f"- **`CORE_TRZVS` `V2` (46m `MNQ 1x`, por día):** {core['frecuencia_v2']}",
        f"- **`CORE_TRZVS` `V2` (46m `MNQ 1x`, por día):** {core['episodios_v2']}",
        f"- **`FULL_7` `V2` (46m `MNQ 1x`, por día):** {full['frecuencia_v2']}",
        f"- **`FULL_7` `V2` (46m `MNQ 1x`, por día):** {full['episodios_v2']}",
        "",
        "## 6. Nota honesta",
        "- La retención `> 100%` en `DESC` refleja **dos efectos reales**: (a) rediseño estructural alrededor de los mecanismos ganadores (`W_V2` elimina el churn de `W_ORIG`; `T_V2` combina pre-open + `ORB20 7m` sin KNN comercial; `V_V2` usa `CONTEXTO_RUPTURA` bidireccional), y (b) riesgo de selección por haber iterado sobre los mismos años `DESC` (`2018–2026`). **Por eso debe tratarse como candidata para *paper* / demo NT8 y validación limpia futura, nunca como pronóstico garantizado.**",
    ]
    (OUT_DIR / "RESULTADO.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("OK:", (OUT_DIR / "RESULTADO.md").relative_to(ROOT))
    for w in ("46m_2020_2026", "60m_2018_2026", "116m_2010_2026"):
        print(f"--- {w} ---")
        for lbl, d in results[w].items():
            sy = d["sync_cross_stack"]
            s_str = f"e={sy['e60']*100:.1f}% x={sy['x60']*100:.1f}% px={sy['px_ex']*100:.1f}% J={sy['day_jac']:.2f}" if sy else ""
            rm = f"{d['ret_mnq']*100:.1f}%" if d["ret_mnq"] is not None else "n/a"
            print(f"  {lbl:10s} Orig={d['orig_mnq']['sum_r']:+7.1f} (Sh {d['orig_mnq']['sh']:+.2f}, DD {d['orig_mnq']['dd']:+6.1f}) | V2={d['v2_mnq']['sum_r']:+7.1f} (Sh {d['v2_mnq']['sh']:+.2f}, DD {d['v2_mnq']['dd']:+6.1f}) | Ret={rm:>7s} | corr={d['corr_daily']:+.3f} | {s_str}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
