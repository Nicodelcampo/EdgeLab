#!/usr/bin/env python3
"""Runner pre-registrado de CRIPTO_BUILDER_4H_PRE2021 (EF3, Fase A).

Pre-registro: docs/research/cripto_builder_4h_pre2021_20261205/PREREGISTRO.md (1 prueba).
1. Mide efecto causal de aplicar_control_squeeze_4h en 2021-2026 DESC+REP (HOLDOUT sellado).
2. Evalua congelado H4_ENS_FAMILIA_NET (con y sin control squeeze) en Spot 4H 2018-05..2020-12 (32m).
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

from cripto_pit_v2 import (  # noqa: E402
    CORTE,
    _safe_close_returns,
    _stagger_weights,
    stats_serie,
)
from edgelab.cripto_builder_4h import (  # noqa: E402
    aplicar_control_squeeze_4h,
    calcular_bloques_4h,
    cargar_paneles_4h_pit,
    generar_pesos_4h,
    load_spot_4h_pre2021,
)
from edgelab.cripto_builder_flujo import _top5_share, _z_cs  # noqa: E402
from edgelab.cripto_simulador import simular_cartera_cripto  # noqa: E402
from edgelab.holdout import a5_bloque, exigir_sin_holdout_no_abierto  # noqa: E402
from registro_global import exigir_contada  # noqa: E402
from run_cripto_v2_pre2021_y_15m import _long_only_weights, _ls_weights  # noqa: E402

PRE = "docs/research/cripto_builder_4h_pre2021_20261205/PREREGISTRO.md"
OUT = ROOT / "docs/research/cripto_builder_4h_pre2021_20261205"
OUT.mkdir(parents=True, exist_ok=True)


def _correr_pre2021_4h(ens_w: dict[str, float]) -> dict:
    bars = load_spot_4h_pre2021()
    C = pd.DataFrame({s: df["close"] for s, df in bars.items()}).sort_index()
    O = pd.DataFrame({s: df["open"] for s, df in bars.items()}).reindex(C.index)
    H = pd.DataFrame({s: df["high"] for s, df in bars.items()}).reindex(C.index)
    L = pd.DataFrame({s: df["low"] for s, df in bars.items()}).reindex(C.index)
    QV = pd.DataFrame({s: df["qvol"] for s, df in bars.items()}).reindex(C.index)
    CNT = pd.DataFrame({s: df["count"] for s, df in bars.items()}).reindex(C.index)
    TQV = pd.DataFrame({s: df["taker_qvol"] for s, df in bars.items()}).reindex(C.index)

    C = C[C.index < "2021-01-01"]
    O, H, L = O.reindex(C.index), H.reindex(C.index), L.reindex(C.index)
    QV, CNT, TQV = QV.reindex(C.index), CNT.reindex(C.index), TQV.reindex(C.index)
    F_zero = pd.DataFrame(0.0, index=C.index, columns=C.columns)

    r_safe = _safe_close_returns(C, max_gap=18).where(lambda x: x.abs() <= 1.5, 0.0)
    bpd_ann = np.sqrt(365.0 * 6.0)
    vol360 = r_safe.rolling(360, min_periods=120).std() * bpd_ann
    vol180 = r_safe.rolling(180, min_periods=60).std() * bpd_ann
    inv_vol = (1.0 / vol180.clip(lower=0.15)).replace([np.inf, -np.inf], np.nan)
    live150 = C.notna().rolling(150, min_periods=150).sum() >= 150

    m_qvol = QV.resample("ME").sum().shift(1)
    top25_m = m_qvol.where(m_qvol > 0).rank(axis=1, ascending=False, method="first") <= 25
    per_idx = C.index.to_period("M")
    tmap = {p: top25_m.loc[ts] for ts, p in zip(top25_m.index, top25_m.index.to_period("M"))}
    pit_m = pd.DataFrame(False, index=C.index, columns=C.columns)
    for i, p in enumerate(per_idx):
        if p in tmap:
            pit_m.iloc[i] = tmap[p].reindex(C.columns, fill_value=False).to_numpy()

    E_pit = pit_m & live150 & (vol360 >= 0.25) & C.notna() & (TQV > 0) & (CNT > 0)
    valid_months = E_pit.sum(axis=1).groupby(per_idx).median()
    start_ts = valid_months[valid_months >= 8].index.min().start_time

    # Benchmark universo 1/vol (+1.0)
    w_u_raw = inv_vol.where(E_pit, 0.0)
    w_u_raw = w_u_raw.div(w_u_raw.sum(axis=1).replace(0.0, np.nan), axis=0).fillna(0.0)
    w_univ = _stagger_weights(w_u_raw, E_pit, 12)
    sim_u20 = simular_cartera_cripto(
        O, H, L, C, QV, F_zero, w_univ, perfil="binance_taker", dinamico=False, r_override=r_safe,
        overrides={"taker_bps": 10.0, "base_spread_bps": 0.0, "k_impact": 0.0},
    )
    s_u20_d = sim_u20["pnl_neto"].resample("D").sum()

    blk = calcular_bloques_4h(C, QV, CNT, TQV, E_pit)
    sc_cm4 = _z_cs((blk["eff42"] * blk["cnt_ratio_42"]).where(E_pit))
    sc_xsm = _z_cs((blk["xsm42"] * blk["cnt_ratio_42"]).where(E_pit))

    w_cm4_ls = _ls_weights(sc_cm4, E_pit, inv_vol, k_stag=12, k_side=4, min_n=8)
    w_xsm_ls = _ls_weights(sc_xsm, E_pit, inv_vol, k_stag=12, k_side=4, min_n=8)
    w_cm4_l = _long_only_weights(sc_cm4, E_pit, inv_vol, k_stag=12, k_side=4, min_n=8)
    w_xsm_l = _long_only_weights(sc_xsm, E_pit, inv_vol, k_stag=12, k_side=4, min_n=8)

    w1 = float(ens_w.get("H4_CM4_42b_S12", 0.4789))
    w2 = float(ens_w.get("H4_XSMOM_CNT_42b_S12", 0.5211))
    s_tot = w1 + w2
    w1, w2 = w1 / s_tot, w2 / s_tot

    w_ens_ls = w1 * w_cm4_ls + w2 * w_xsm_ls
    w_ens_sqz_ls = aplicar_control_squeeze_4h(w_ens_ls, r_safe, max_w_short=0.125, target_vol_ann=0.35)
    w_ens_l = w1 * w_cm4_l + w2 * w_xsm_l

    idx_32 = s_u20_d.index[s_u20_d.index >= start_ts]
    mask_mrg = idx_32 >= pd.Timestamp("2019-08-01")
    series_df = pd.DataFrame(index=idx_32)
    out = {
        "n_pares": len(bars),
        "n_bars_4h": len(C),
        "inicio": str(start_ts.date()),
        "pesos_congelados": {"H4_CM4_42b_S12": round(w1, 4), "H4_XSMOM_CNT_42b_S12": round(w2, 4)},
        "reglas": {},
    }

    for nombre, Wls, Wl in (
        ("H4_ENS_FAMILIA_NET", w_ens_ls, w_ens_l),
        ("H4_ENS_SQUEEZE_CTRL", w_ens_sqz_ls, w_ens_l),
        ("H4_CM4_42b_S12", w_cm4_ls, w_cm4_l),
        ("H4_XSMOM_CNT_42b_S12", w_xsm_ls, w_xsm_l),
    ):
        sim20 = simular_cartera_cripto(
            O, H, L, C, QV, F_zero, Wls, perfil="binance_taker", dinamico=False, r_override=r_safe,
            overrides={"taker_bps": 10.0, "base_spread_bps": 0.0, "k_impact": 0.0},
        )
        sim40 = simular_cartera_cripto(
            O, H, L, C, QV, F_zero, Wls, perfil="binance_taker", dinamico=False, r_override=r_safe,
            overrides={"taker_bps": 20.0, "base_spread_bps": 0.0, "k_impact": 0.0},
        )
        sim_l = simular_cartera_cripto(
            O, H, L, C, QV, F_zero, Wl, perfil="binance_taker", dinamico=False, r_override=r_safe,
            overrides={"taker_bps": 10.0, "base_spread_bps": 0.0, "k_impact": 0.0},
        )
        d20 = sim20["pnl_neto"].resample("D").sum().reindex(idx_32)
        d40 = sim40["pnl_neto"].resample("D").sum().reindex(idx_32)
        dl_ex = (sim_l["pnl_neto"].resample("D").sum() - s_u20_d).reindex(idx_32)

        series_df[f"{nombre}_LS_20"] = d20
        series_df[f"{nombre}_L_exceso_20"] = dl_ex
        out["reglas"][nombre] = {
            "turnover_x_mes": sim20["turnover_x_mes"],
            "max_squeeze_usd": sim20["max_squeeze_usd"],
            "mdd_intradia_usd": sim20["mdd_intradia_usd"],
            "LS_32m_20bps": stats_serie(d20),
            "LS_32m_40bps": stats_serie(d40),
            "L_only_exceso_32m_20bps": stats_serie(dl_ex),
            "LS_post_margen_17m_20bps": stats_serie(d20[mask_mrg]),
            "top5_days_share": round(_top5_share(d20), 3),
        }

    series_df.to_csv(OUT / "SERIES_PRE2021_4H.csv.gz")
    return out


def _correr_squeeze_2021_2026(ens_w: dict[str, float]) -> dict:
    paneles = cargar_paneles_4h_pit()
    C = paneles["C"]
    dias = C.index.normalize().unique().sort_values()
    idx_eval = dias[(dias >= "2021-01-01") & (dias < CORTE)]
    blq = pd.Series([a5_bloque(int(d.strftime("%Y%m%d"))) for d in idx_eval], index=idx_eval)
    mask_dr = blq.isin(["DESC", "REP"])
    exigir_sin_holdout_no_abierto(idx_eval[mask_dr].strftime("%Y%m%d").astype(int).tolist(), "CRIPTO_BUILDER_4H_PRE2021")

    pesos = generar_pesos_4h(C, paneles["QV"], paneles["CNT"], paneles["TQV"], paneles["E_hyst"], paneles["inv_vol"])
    W_ens = sum(float(wt) * pesos[c] for c, wt in ens_w.items())
    W_sqz = aplicar_control_squeeze_4h(W_ens, paneles["r_safe"], max_w_short=0.125, target_vol_ann=0.35)

    out = {}
    for nombre, W_obj in (("H4_ENS_SIN_CONTROL", W_ens), ("H4_ENS_SQUEEZE_CTRL", W_sqz)):
        out[nombre] = {}
        for pf in ("binance_taker", "binance_bnb_postonly", "lighter_postonly"):
            sim = simular_cartera_cripto(
                paneles["O"], paneles["H"], paneles["L"], C, paneles["QV"], paneles["F"],
                W_obj, perfil=pf, capital_usd=10_000.0, dinamico=True, r_override=paneles["r_safe"],
            )
            pnl_dr = sim["pnl_neto"].resample("D").sum().reindex(idx_eval).where(mask_dr, np.nan)
            out[nombre][pf] = {
                "DESC": stats_serie(pnl_dr[blq == "DESC"]),
                "REP": stats_serie(pnl_dr[blq == "REP"]),
                "DESC_REP": stats_serie(pnl_dr[mask_dr]),
                "turnover_x_mes": sim["turnover_x_mes"],
                "avg_cost_bps_rt": sim["avg_cost_bps_rt"],
                "max_squeeze_usd": sim["max_squeeze_usd"],
                "mdd_intradia_usd": sim["mdd_intradia_usd"],
            }
    return out


def main() -> int:
    exigir_contada(PRE)
    t0 = time.time()
    h4_json = json.loads((ROOT / "docs/research/cripto_builder_4h_20261205/RESULTADO.json").read_text(encoding="utf-8"))
    ens_w = h4_json["ens_pesos_desc"]

    pre2021_4h = _correr_pre2021_4h(ens_w)
    sqz_21_26 = _correr_squeeze_2021_2026(ens_w)

    h4_pre = pre2021_4h["reglas"]["H4_ENS_FAMILIA_NET"]
    pass_ls = h4_pre["LS_32m_20bps"]["p_una_cola"] <= 0.05
    pass_l = h4_pre["L_only_exceso_32m_20bps"]["sharpe"] > 0.0
    pass_mrg = h4_pre["LS_post_margen_17m_20bps"]["sharpe"] > 0.0
    veredicto = "CONFIRMA" if (pass_ls and pass_l and pass_mrg) else (
        "PARCIAL_SOLO_COMPRADORA" if (pass_ls and pass_l) else "NO_CONFIRMA"
    )

    res_out = {
        "veredicto": veredicto,
        "pre2021_4h": pre2021_4h,
        "squeeze_2021_2026": sqz_21_26,
    }
    (OUT / "RESULTADO.json").write_text(json.dumps(res_out, indent=2, ensure_ascii=False, default=float), encoding="utf-8")

    md = [
        "# CRIPTO_BUILDER_4H_PRE2021: Pre-Muestra `4H` (`2018–2020`) + Control *Short-Squeeze* (resultado, 2026-12-05)",
        "",
        f"Estado: RESULTADO — EF3 pre-registrada en [PREREGISTRO.md](PREREGISTRO.md) (`1` prueba congelada en `TRIAL_REGISTRY_GLOBAL.jsonl`, veredicto **`{veredicto}`**). **`HOLDOUT A5` (`18m`) y `>= 2026-10-01` intactos.**",
        "",
        f"- Spot `4H` `2018–2020`: `{pre2021_4h['n_pares']}` pares × `{pre2021_4h['n_bars_4h']}` barras (`{pre2021_4h['inicio']} → 2020-12-31`, corrida `{time.time() - t0:.1f}s`).",
        f"- Pesos congelados desde `DESC 2021–2026`: `{pre2021_4h['pesos_congelados']}`.",
        "",
        "## 1. Control Causal *Short-Squeeze* en `4H` `2021–2026 DESC+REP` (`$10k`)",
        "",
        "| Variante `4H` | Perfil | Rot/m | `DESC Sh` | `REP Sh` | `DR Sh / t` | `MaxSqueeze` | `MDD intra` |",
        "| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for vn in ("H4_ENS_SIN_CONTROL", "H4_ENS_SQUEEZE_CTRL"):
        for pf in ("binance_taker", "binance_bnb_postonly", "lighter_postonly"):
            d = sqz_21_26[vn][pf]
            md.append(
                f"| **`{vn}`** | `{pf}` | `{d['turnover_x_mes']}x` | `{d['DESC']['sharpe']}` | `{d['REP']['sharpe']}` | "
                f"**`{d['DESC_REP']['sharpe']} / {d['DESC_REP']['t_mes']}`** | `${d['max_squeeze_usd']}` | `${d['mdd_intradia_usd']}` |"
            )

    md.extend([
        "",
        "## 2. Validación Externa Spot `4H` `2018-05 → 2020-12` (`20 bps RT`, cero re-optimización)",
        "",
        "| Regla `4H` | Rot/m | `L/S 32m Sh / t (p)` | `40 bps Sh` | `L_only exceso 32m` | `Post-Margen 17m` | `MaxSqueeze` | `top5 D` |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ])
    for rn in ("H4_ENS_FAMILIA_NET", "H4_ENS_SQUEEZE_CTRL", "H4_CM4_42b_S12", "H4_XSMOM_CNT_42b_S12"):
        d = pre2021_4h["reglas"][rn]
        ls32 = d["LS_32m_20bps"]
        lex = d["L_only_exceso_32m_20bps"]
        mrg = d["LS_post_margen_17m_20bps"]
        md.append(
            f"| **`{rn}`** | `{d['turnover_x_mes']}x` | **`{ls32['sharpe']} / {ls32['t_mes']} ({ls32['p_una_cola']})`** | "
            f"`{d['LS_32m_40bps']['sharpe']}` | `{lex['sharpe']} / {lex['t_mes']}` | `{mrg['sharpe']} / {mrg['t_mes']}` | "
            f"`${d['max_squeeze_usd']}` | `{d['top5_days_share']}` |"
        )

    md.extend([
        "",
        "Diagnóstico de grilla: cero grilla (`1` regla congelada `4H` evaluada en Spot `2018–2020`).",
        "Episodios: auditoría completa `32m`, pata compradora `32m` y sub-tramo con margen `17m`; `HOLDOUT A5` (`18m`) intacto.",
        "",
        "**Aporte al referente:** decide con datos externos si `4H` merece entrar junto a `1D` al `HOLDOUT A5` y mide la reducción efectiva del riesgo de *short-squeeze*.",
    ])
    (OUT / "RESULTADO.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"Listo CRIPTO_BUILDER_4H_PRE2021 [{veredicto}] en {time.time() - t0:.1f}s")
    print("PRE2021 4H ENS:", json.dumps(h4_pre))
    print("SQZ 21-26:", json.dumps({k: v["binance_taker"] for k, v in sqz_21_26.items()}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
