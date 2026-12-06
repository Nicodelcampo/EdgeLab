#!/usr/bin/env python3
"""Runner pre-registrado de CRIPTO_BUILDER_V2_PRE2021 (EF3) + Calibracion intradia 15m.

Pre-registro: docs/research/cripto_builder_v2_pre2021_20261205/PREREGISTRO.md (1 prueba EF3).
- Calibra fills Post-Only en klines/15m reales (DESC+REP 2024-2025) y re-evalua 2021-2026 en simulador K28.
- Evalua congelado V2_ENS_FAMILIA_NET en muestra externa virgen Binance Spot 2018-05..2020-12 (32m).
- HOLDOUT A5 (18m) y >=2026-10-01 siguen estrictamente SELLADOS (`NaN`).
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT, ROOT / "tools"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from cripto_ofi_pre_2017_2020_20261128 import load_spot_ofi_universe  # noqa: E402
from cripto_pit_v2 import (  # noqa: E402
    CORTE,
    _normalize_active_neutral,
    _pnl,
    _safe_close_returns,
    _stagger_weights,
    stats_serie,
)
from edgelab.cripto_builder_flujo import _top5_share, _z_cs  # noqa: E402
from edgelab.cripto_builder_v2 import (  # noqa: E402
    calcular_bloques_v2,
    cargar_paneles_ohlc_flujo,
    generar_pesos_v2,
)
from edgelab.cripto_ejecucion_intradia import (  # noqa: E402
    auditar_fills_postonly_15m,
    cargar_klines_15m_calib,
)
from edgelab.cripto_simulador import simular_cartera_cripto  # noqa: E402
from edgelab.holdout import a5_bloque, exigir_sin_holdout_no_abierto  # noqa: E402
from registro_global import exigir_contada  # noqa: E402

PRE = "docs/research/cripto_builder_v2_pre2021_20261205/PREREGISTRO.md"
OUT = ROOT / "docs/research/cripto_builder_v2_pre2021_20261205"
OUT.mkdir(parents=True, exist_ok=True)


def _long_only_weights(score: pd.DataFrame, E: pd.DataFrame, inv_vol: pd.DataFrame, k_stag: int, k_side: int = 4, min_n: int = 8) -> pd.DataFrame:
    sc = score.where(E)
    rk = sc.rank(axis=1, ascending=False, method="first")
    na = sc.notna().sum(axis=1).to_numpy()[:, None]
    pl = ((rk <= k_side) & (na >= min_n)).astype(float)
    wl = (pl * inv_vol).where(E, 0.0)
    wl = wl.div(wl.sum(axis=1).replace(0.0, np.nan), axis=0).fillna(0.0).clip(upper=0.40)
    wl = wl.div(wl.sum(axis=1).replace(0.0, np.nan), axis=0).fillna(0.0)
    return _stagger_weights(wl, E, k_stag)


def _ls_weights(score: pd.DataFrame, E: pd.DataFrame, inv_vol: pd.DataFrame, k_stag: int, k_side: int = 4, min_n: int = 8) -> pd.DataFrame:
    sc = score.where(E)
    rk_hi = sc.rank(axis=1, ascending=False, method="first")
    rk_lo = sc.rank(axis=1, ascending=True, method="first")
    na = sc.notna().sum(axis=1).to_numpy()[:, None]
    pos = pd.DataFrame(0.0, index=sc.index, columns=sc.columns)
    valid = na >= int(min_n)
    pos[(rk_hi <= k_side) & valid] = 1.0
    pos[(rk_lo <= k_side) & valid] = -1.0
    return _stagger_weights(_normalize_active_neutral(pos, inv_vol, max_w=0.20), E, k_stag)


def _correr_pre2021(w_ens_desc: dict[str, float]) -> dict:
    bars = load_spot_ofi_universe()
    C = pd.DataFrame({s: df["close"] for s, df in bars.items()}).sort_index()
    QV = pd.DataFrame({s: df["qvol"] for s, df in bars.items()}).reindex(C.index)
    CNT = pd.DataFrame({s: df["count"] for s, df in bars.items()}).reindex(C.index)
    TQV = pd.DataFrame({s: df["taker_qvol"] for s, df in bars.items()}).reindex(C.index)

    C = C[C.index < "2021-01-01"]
    QV, CNT, TQV = QV.reindex(C.index), CNT.reindex(C.index), TQV.reindex(C.index)
    F_zero = pd.DataFrame(0.0, index=C.index, columns=C.columns)

    r_safe = _safe_close_returns(C).where(lambda x: x.abs() <= 2.5, 0.0)
    vol60 = r_safe.rolling(60, min_periods=20).std() * np.sqrt(365.0)
    vol30 = r_safe.rolling(30, min_periods=15).std() * np.sqrt(365.0)
    inv_vol = (1.0 / vol30.clip(lower=0.15)).replace([np.inf, -np.inf], np.nan)
    live25 = C.notna().rolling(25, min_periods=25).sum() >= 25

    m_qvol = QV.resample("ME").sum().shift(1)
    top25_m = m_qvol.where(m_qvol > 0).rank(axis=1, ascending=False, method="first") <= 25
    per_idx = C.index.to_period("M")
    tmap = {p: top25_m.loc[ts] for ts, p in zip(top25_m.index, top25_m.index.to_period("M"))}
    pit_m = pd.DataFrame(False, index=C.index, columns=C.columns)
    for i, p in enumerate(per_idx):
        if p in tmap:
            pit_m.iloc[i] = tmap[p].reindex(C.columns, fill_value=False).to_numpy()

    E_pit = pit_m & live25 & (vol60 >= 0.25) & C.notna() & (TQV > 0) & (CNT > 0)
    valid_months = E_pit.sum(axis=1).groupby(per_idx).median()
    start_ts = valid_months[valid_months >= 8].index.min().start_time

    # Universo benchmark 1/vol (pata compradora pura)
    w_u_raw = inv_vol.where(E_pit, 0.0)
    w_u_raw = w_u_raw.div(w_u_raw.sum(axis=1).replace(0.0, np.nan), axis=0).fillna(0.0)
    w_univ = _stagger_weights(w_u_raw, E_pit, 5)
    s_univ20, _, _, _ = _pnl(C, w_univ, F_zero, 20.0 / 10_000.0, r_override=r_safe)
    s_univ40, _, _, _ = _pnl(C, w_univ, F_zero, 40.0 / 10_000.0, r_override=r_safe)

    blk = calcular_bloques_v2(C, QV, CNT, TQV, E_pit)
    sc_f2 = _z_cs((blk["eff14"] * blk["cnt_ratio14"]).where(E_pit))
    sc_f3 = _z_cs((blk["xsmom14"] * blk["cnt_ratio14"]).where(E_pit))

    w_f2_ls = _ls_weights(sc_f2, E_pit, inv_vol, k_stag=5)
    w_f3_ls = _ls_weights(sc_f3, E_pit, inv_vol, k_stag=10)
    w_f2_l = _long_only_weights(sc_f2, E_pit, inv_vol, k_stag=5)
    w_f3_l = _long_only_weights(sc_f3, E_pit, inv_vol, k_stag=10)

    wt2 = float(w_ens_desc.get("F2_CM4_EFF_CNT14_S5", 0.5))
    wt3 = float(w_ens_desc.get("F3_XSMOM_CNT14_S10", 0.5))
    norm = wt2 + wt3
    wt2, wt3 = wt2 / norm, wt3 / norm

    w_ens_ls = wt2 * w_f2_ls + wt3 * w_f3_ls
    w_ens_l = wt2 * w_f2_l + wt3 * w_f3_l

    idx_32 = C.index[C.index >= start_ts]
    mask_mrg = idx_32 >= pd.Timestamp("2019-08-01")
    series_df = pd.DataFrame(index=idx_32)
    out = {
        "n_pares": len(bars),
        "inicio": str(start_ts.date()),
        "pesos_congelados": {"F2_CM4_EFF_CNT14_S5": round(wt2, 4), "F3_XSMOM_CNT14_S10": round(wt3, 4)},
        "reglas": {},
    }

    for nombre, Wls, Wl in (
        ("V2_ENS_FAMILIA_NET", w_ens_ls, w_ens_l),
        ("F2_CM4_EFF_CNT14_S5", w_f2_ls, w_f2_l),
        ("F3_XSMOM_CNT14_S10", w_f3_ls, w_f3_l),
    ):
        s_ls20, _, turn_ls, dh_ls = _pnl(C, Wls, F_zero, 20.0 / 10_000.0, r_override=r_safe)
        s_ls40, _, _, _ = _pnl(C, Wls, F_zero, 40.0 / 10_000.0, r_override=r_safe)
        s_l20, _, _, _ = _pnl(C, Wl, F_zero, 20.0 / 10_000.0, r_override=r_safe)
        ex_l20 = (s_l20 - s_univ20).reindex(idx_32)
        s_ls20_sub = s_ls20.reindex(idx_32)
        s_ls40_sub = s_ls40.reindex(idx_32)
        series_df[f"{nombre}_LS_20"] = s_ls20_sub
        series_df[f"{nombre}_L_exceso_20"] = ex_l20

        out["reglas"][nombre] = {
            "turnover_x_mes": turn_ls,
            "delist_hits": dh_ls,
            "LS_32m_20bps": stats_serie(s_ls20_sub),
            "LS_32m_40bps": stats_serie(s_ls40_sub),
            "L_only_exceso_32m_20bps": stats_serie(ex_l20),
            "LS_post_margen_17m_20bps": stats_serie(s_ls20_sub[mask_mrg]),
            "top5_days_share": round(_top5_share(s_ls20_sub), 3),
        }

    series_df.to_csv(OUT / "SERIES_PRE2021.csv.gz")
    return out


def _correr_calibracion_15m_y_reeval(v2_json: dict) -> dict:
    bars_15m = cargar_klines_15m_calib()
    aud = auditar_fills_postonly_15m(bars_15m)
    m60 = aud["60m"]

    paneles = cargar_paneles_ohlc_flujo()
    C = paneles["C"]
    idx_eval = C.index[(C.index >= "2021-01-01") & (C.index < CORTE)]
    blq = pd.Series([a5_bloque(int(d.strftime("%Y%m%d"))) for d in idx_eval], index=idx_eval)
    mask_dr = blq.isin(["DESC", "REP"])
    exigir_sin_holdout_no_abierto(idx_eval[mask_dr].strftime("%Y%m%d").astype(int).tolist(), "CRIPTO_BUILDER_V2_PRE2021")

    pesos = generar_pesos_v2(C, paneles["QV"], paneles["CNT"], paneles["TQV"], paneles["E_hyst"], paneles["inv_vol"])
    ens_w = v2_json["ens_pesos_desc"]
    W_ens = sum(float(wt) * pesos[c] for c, wt in ens_w.items())

    W_wf = pd.DataFrame(0.0, index=C.index, columns=C.columns)
    p_full = C.index.to_period("M")
    wf_act = pd.Series(False, index=idx_eval)
    for item in v2_json["wf_seleccion_mensual"]:
        p = pd.Period(item["mes"], freq="M")
        w = item["elegidos"]
        m_eval = (idx_eval.to_period("M") == p) & mask_dr
        wf_act.loc[m_eval] = True
        if w:
            m_f = C.index.isin(idx_eval[m_eval]) & (p_full == p)
            W_wf.loc[m_f] = sum(float(wt) * pesos[c].loc[m_f] for c, wt in w.items())

    ov_emp = {
        "p_fill_cap": float(m60["maker_fill_rate"]),
        "adverse_bps": float(m60["adverse_bps_conservador"]),
        "chase_bps_fijo": float(m60["chase_bps_conservador"]),
    }

    reeval = {}
    for nombre, W_obj, amask in (
        ("V2_ENS_FAMILIA_NET", W_ens, None),
        ("V2_WF_FAMILIA_NET", W_wf, wf_act),
        ("F2_CM4_EFF_CNT14_S5", pesos["F2_CM4_EFF_CNT14_S5"], None),
    ):
        use_mask = mask_dr if amask is None else (mask_dr & amask)
        reeval[nombre] = {}
        for pf in ("binance_taker", "binance_bnb_po_60m", "hyperliquid_po_60m", "lighter_po_60m"):
            sim = simular_cartera_cripto(
                paneles["O"], paneles["H"], paneles["L"], C, paneles["QV"], paneles["F"],
                W_obj, perfil=pf, capital_usd=10_000.0, dinamico=True,
                r_override=paneles["r_safe"], overrides=ov_emp if pf != "binance_taker" else None,
            )
            pnl_dr = sim["pnl_neto"].reindex(idx_eval).where(use_mask, np.nan)
            reeval[nombre][pf] = {
                "DESC": stats_serie(pnl_dr[blq == "DESC"]),
                "REP": stats_serie(pnl_dr[blq == "REP"]),
                "DESC_REP": stats_serie(pnl_dr[use_mask]),
                "maker_fill_rate": sim["maker_fill_rate"],
                "avg_cost_bps_rt": sim["avg_cost_bps_rt"],
            }

    return {"auditoria_15m": aud, "overrides_60m_aplicados": ov_emp, "reeval_2021_2026_po_60m": reeval}


def main() -> int:
    exigir_contada(PRE)
    t0 = time.time()
    v2_json = json.loads((ROOT / "docs/research/cripto_builder_v2_20261205/RESULTADO.json").read_text(encoding="utf-8"))

    pre2021 = _correr_pre2021(v2_json["ens_pesos_desc"])
    calib = _correr_calibracion_15m_y_reeval(v2_json)

    ens_pre = pre2021["reglas"]["V2_ENS_FAMILIA_NET"]
    pass_ls = ens_pre["LS_32m_20bps"]["p_una_cola"] <= 0.05
    pass_l = ens_pre["L_only_exceso_32m_20bps"]["sharpe"] > 0.0
    pass_mrg = ens_pre["LS_post_margen_17m_20bps"]["sharpe"] > 0.0
    veredicto = "CONFIRMA" if (pass_ls and pass_l and pass_mrg) else (
        "PARCIAL_SOLO_COMPRADORA" if (pass_ls and pass_l) else "NO_CONFIRMA"
    )

    out_json = {
        "veredicto": veredicto,
        "pre2021": pre2021,
        "calibracion_15m_y_reeval": calib,
    }
    (OUT / "RESULTADO.json").write_text(json.dumps(out_json, indent=2, ensure_ascii=False, default=float), encoding="utf-8")

    aud = calib["auditoria_15m"]
    md = [
        "# CRIPTO_BUILDER_V2_PRE2021: Validación Pre-Muestra Spot (`2018–2020`) + Calibración `15m` (resultado, 2026-12-05)",
        "",
        f"Estado: RESULTADO — EF3 pre-registrada en [PREREGISTRO.md](PREREGISTRO.md) (`1` prueba congelada en `TRIAL_REGISTRY_GLOBAL.jsonl`, veredicto **`{veredicto}`**). **`HOLDOUT A5` (`18m`) y `>= 2026-10-01` intactos.**",
        "",
        f"- Muestra Spot pre-2021: `{pre2021['n_pares']}` pares (`{pre2021['inicio']} → 2020-12-31`, `32m` vírgenes; margen desde `2019-08`, `17m`), corrida en `{time.time() - t0:.1f}s`.",
        f"- Pesos congelados desde `DESC 2021–2026`: `{pre2021['pesos_congelados']}`.",
        "",
        "## 1. Validación Externa Binance Spot `2018-05 → 2020-12` (`20 bps RT`, cero re-optimización)",
        "",
        "| Regla | Rot/m | `L/S 32m Sh / t (p)` | `40 bps Sh` | `L_only exceso 32m Sh / t` | `Post-Margen 17m Sh / t` | `top5 D` |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for rname in ("V2_ENS_FAMILIA_NET", "F2_CM4_EFF_CNT14_S5", "F3_XSMOM_CNT14_S10"):
        d = pre2021["reglas"][rname]
        ls32 = d["LS_32m_20bps"]
        l_ex = d["L_only_exceso_32m_20bps"]
        mrg = d["LS_post_margen_17m_20bps"]
        md.append(
            f"| **`{rname}`** | `{d['turnover_x_mes']}x` | **`{ls32['sharpe']} / {ls32['t_mes']} ({ls32['p_una_cola']})`** | "
            f"`{d['LS_32m_40bps']['sharpe']}` | `{l_ex['sharpe']} / {l_ex['t_mes']}` | `{mrg['sharpe']} / {mrg['t_mes']}` | `{d['top5_days_share']}` |"
        )

    md.extend([
        "",
        f"## 2. Calibración Empírica Intradía `15m` (`{aud['_meta']['n_simbolos']}` perpetuos, `{aud['_meta']['n_dias_simbolo']}` días-símbolo `DESC+REP` 2024–2025)",
        "",
        "| Ventana ejecución | `% Fill Maker (atraviesa)` | `Sel. Adversa 1h raw / cons (bps)` | `Chase Fallback raw / cons (bps)` | `Binance BNB RT (bps)` | `Hyperliquid RT (bps)` | `Lighter RT (bps)` |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: |",
    ])
    for vn in ("15m", "30m", "60m", "4h"):
        dv = aud[vn]
        md.append(
            f"| **`{vn}`** | `{round(dv['maker_fill_rate'] * 100, 1)}%` | `{dv['adverse_bps_1h_raw']} / {dv['adverse_bps_conservador']}` | "
            f"`{dv['chase_bps_raw']} / {dv['chase_bps_conservador']}` | `{dv['rt_binance_bnb_bps']}` | `{dv['rt_hyperliquid_bps']}` | `{dv['rt_lighter_bps']}` |"
        )

    md.extend([
        "",
        "## 3. Re-evaluación `2021–2026 DESC+REP` con Simulador K28 Calibrado `60m`",
        "",
        "| Estrategia (`$10k`) | `binance_taker` (Sh / bps) | `binance_bnb_po_60m` (Sh / %fill / bps) | `hyperliquid_po_60m` (Sh / %fill / bps) | `lighter_po_60m` (Sh / %fill / bps) |",
        "| :--- | :---: | :---: | :---: | :---: |",
    ])
    re21 = calib["reeval_2021_2026_po_60m"]
    for nombre in ("V2_ENS_FAMILIA_NET", "V2_WF_FAMILIA_NET", "F2_CM4_EFF_CNT14_S5"):
        row = re21[nombre]
        bt = row["binance_taker"]
        b_po = row["binance_bnb_po_60m"]
        h_po = row["hyperliquid_po_60m"]
        l_po = row["lighter_po_60m"]
        md.append(
            f"| **`{nombre}`** | `{bt['DESC_REP']['sharpe']}` / `{bt['avg_cost_bps_rt']}` | "
            f"`{b_po['DESC_REP']['sharpe']}` / `{round(b_po['maker_fill_rate']*100,1)}%` / `{b_po['avg_cost_bps_rt']}` | "
            f"`{h_po['DESC_REP']['sharpe']}` / `{round(h_po['maker_fill_rate']*100,1)}%` / `{h_po['avg_cost_bps_rt']}` | "
            f"`{l_po['DESC_REP']['sharpe']}` / `{round(l_po['maker_fill_rate']*100,1)}%` / `{l_po['avg_cost_bps_rt']}` |"
        )

    md.extend([
        "",
        "Diagnóstico de grilla: cero grilla (`1` regla congelada `V2_ENS_FAMILIA_NET` evaluada fuera de época en Spot `2018–2020`).",
        "Episodios: auditoría completa `32m`, exceso de pata larga `32m` y sub-período operable con margen `17m` (`2019-08+`); `HOLDOUT A5` (`18m`) intacto.",
        "",
        "**Aporte al referente:** somete a `V2_ENS_FAMILIA_NET` a su prueba externa más dura antes de abrir `HOLDOUT A5` y reemplaza supuestos diarios de ejecución `Post-Only` por mediciones reales de barras `15m`.",
    ])
    (OUT / "RESULTADO.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"Listo CRIPTO_BUILDER_V2_PRE2021 [{veredicto}] en {time.time() - t0:.1f}s")
    print("PRE2021 ENS:", json.dumps(ens_pre))
    print("CALIB 60m:", json.dumps(aud["60m"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
