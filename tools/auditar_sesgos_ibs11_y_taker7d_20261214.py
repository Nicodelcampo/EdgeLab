#!/usr/bin/env python3
"""Auditoría forense anti-sesgos: IBS_U20_SECTORES_11ETF (R vs % dólar, cierre vs open+1) y XS_TAKER_FLOW_7D_DB (prefijo, sin look-ahead D+1, delay 4H, estrés delist)."""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))
if str(REPO / "tools") not in sys.path:
    sys.path.insert(0, str(REPO / "tools"))

from edgelab.holdout import a5_bloque  # noqa: E402
from edgelab.sdk.datos import cargar_vix_dtb3_causal  # noqa: E402
from edgelab.sdk.stats import bloques_contiguos, bootstrap_p_mensual, sharpe_ic90_bloques  # noqa: E402
from tools.evaluar_cripto_mn_4h1d_20261214 import DATA_DIR, STABLECOINS, cargar_paneles_diarios  # noqa: E402
from tools.evaluar_cripto_mn_baja_rotacion_20261214 import construir_senales_y_universo, evaluar_bloque_factor  # noqa: E402
from tools.evaluar_ibs_global_sectores_20261214 import ETFS_11, _cargar_etf_bloque, _dias_entre  # noqa: E402

OUT_DIR = REPO / "docs" / "research" / "auditoria_sesgos_20261214"
HO_OPS_IBS11 = REPO / "docs" / "research" / "holdout_a6_ibs_sectores_11etf_20261214" / "OPS_HOLDOUT_IBS_SECTORES_11ETF.csv.gz"


def _auditar_ibs11(vdf: pd.DataFrame) -> dict[str, Any]:
    """Verifica paridad R vs % dólar, ausencia de solapamientos en HOLDOUT y ejecución c[d]->c[e] vs o[d+1]->o[e+1]."""
    df_ho = pd.read_csv(HO_OPS_IBS11)
    bloques_ho = {a5_bloque(int(f)) for f in df_ho["entrada"].unique()}
    # Verificar no solapamiento por activo
    solapes = 0
    for _, grp in df_ho.groupby("act"):
        fe_s = sorted(int(f) for f in grp["entrada"].tolist())
        if len(fe_s) != len(set(fe_s)):
            solapes += len(fe_s) - len(set(fe_s))

    por_bloque: dict[str, dict[str, Any]] = {}
    for blq in ("DESC", "REP", "HOLDOUT"):
        ser_pct_c: dict[str, pd.Series] = {}
        ser_pct_o1: dict[str, pd.Series] = {}
        ops_pct_c, ops_pct_o1 = [], []

        for sym in ETFS_11:
            s = _cargar_etf_bloque(sym, vdf, (blq,))
            fe = s["fecha"].to_numpy(np.int64)
            blq_arr = s["blq"].to_numpy(str)
            bid = bloques_contiguos(fe, blq_arr)
            o, h, l, c, rf = s["o"].to_numpy(float), s["h"].to_numpy(float), s["l"].to_numpy(float), s["c"].to_numpy(float), s["rf"].to_numpy(float)
            atr = s["atr"].to_numpy(float)
            ibs = np.where((h - l) > 0, (c - l) / (h - l), np.nan)
            ms = sorted({int(fe[i] // 100) for i in range(len(fe)) if np.isfinite(atr[i]) and atr[i] > 0})

            rows_c, rows_o = [], []
            d = 0
            while d < len(fe) - 1:
                if np.isfinite(ibs[d]) and ibs[d] <= 0.20 and np.isfinite(atr[d]) and atr[d] > 0:
                    e = next((j for j in range(d + 1, min(d + 5, len(fe) - 1) + 1) if np.isfinite(ibs[j]) and ibs[j] > 0.50), min(d + 5, len(fe) - 1))
                    if e > d and bid[e] == bid[d] and c[d] > 0 and c[e] > 0:
                        k_cal = max(_dias_entre(int(fe[d]), int(fe[e])), 1)
                        rf_pct = float(rf[d] * k_cal / 365.0)
                        pct_neto = (c[e] / c[d] - 1.0) - rf_pct - 0.0002
                        rows_c.append((int(fe[d] // 100), pct_neto))
                        ops_pct_c.append(pct_neto)
                        if blq in ("DESC", "REP") and e + 1 < len(fe) and bid[e + 1] == bid[d] and o[d + 1] > 0 and o[e + 1] > 0:
                            k_o = max(_dias_entre(int(fe[d + 1]), int(fe[e + 1])), 1)
                            pct_o1 = (o[e + 1] / o[d + 1] - 1.0) - float(rf[d] * k_o / 365.0) - 0.0002
                            rows_o.append((int(fe[d + 1] // 100), pct_o1))
                            ops_pct_o1.append(pct_o1)
                        d = e + 1
                        continue
                d += 1

            dfc = pd.DataFrame(rows_c, columns=["mes", "pct"])
            ser_pct_c[sym] = dfc.groupby("mes")["pct"].sum().reindex(ms).fillna(0.0) if len(dfc) else pd.Series(0.0, index=ms)
            if blq in ("DESC", "REP"):
                dfo = pd.DataFrame(rows_o, columns=["mes", "pct"])
                ser_pct_o1[sym] = dfo.groupby("mes")["pct"].sum().reindex(ms).fillna(0.0) if len(dfo) else pd.Series(0.0, index=ms)

        m_c = pd.concat(ser_pct_c.values(), axis=1).fillna(0.0).mean(axis=1).to_numpy(float)
        sh_c, ic_c = sharpe_ic90_bloques(m_c, seed=20261214)
        res_b: dict[str, Any] = {
            "n_ops": len(ops_pct_c),
            "pct_neto_op": round(float(np.mean(ops_pct_c) * 100.0), 4),
            "sharpe_dolar_cierre": round(float(sh_c), 3),
            "ic90_dolar": [round(float(x), 3) for x in ic_c],
            "p_boot_dolar": round(float(bootstrap_p_mensual(m_c, seed=20261214)), 4),
        }
        if blq in ("DESC", "REP") and ops_pct_o1:
            m_o1 = pd.concat(ser_pct_o1.values(), axis=1).fillna(0.0).mean(axis=1).to_numpy(float)
            sh_o1, _ = sharpe_ic90_bloques(m_o1, seed=20261214)
            res_b["pct_neto_next_open"] = round(float(np.mean(ops_pct_o1) * 100.0), 4)
            res_b["sharpe_next_open"] = round(float(sh_o1), 3)
        por_bloque[blq] = res_b

    return {
        "holdout_bloques_unicos": sorted(bloques_ho),
        "holdout_solapes_mismo_dia": solapes,
        "por_bloque": por_bloque,
    }


def _cargar_paneles_delay_4h() -> dict[str, pd.DataFrame]:
    """Panel diario con ejecución diferida 4H (open 04:00 UTC en vez de 00:00 UTC) para auditoría de ejecución."""
    archivos = sorted(DATA_DIR.glob("*_4h.parquet"))
    corte = pd.Timestamp("2026-10-01")
    cols_op4, cols_cl, cols_qv, cols_tq = {}, {}, {}, {}
    for p in archivos:
        sym = p.stem.replace("_4h", "")
        if sym in STABLECOINS or not sym.endswith("USDT"):
            continue
        df = pd.read_parquet(p, columns=["open", "close", "qvol", "taker_qvol"])
        if df.index.tz is not None:
            df.index = df.index.tz_convert("UTC").tz_localize(None)
        df = df.loc[df.index < corte].sort_index()
        if len(df) < 180:
            continue
        df_04 = df[df.index.hour == 4]
        op4 = df_04["open"].copy()
        op4.index = op4.index.floor("D")
        dias = df.index.floor("D")
        g = df.groupby(dias)
        cnt = g["close"].count()
        valid = cnt[cnt == 6].index.intersection(op4.index)
        if len(valid) < 35:
            continue
        agg = g.agg(close=("close", "last"), qvol=("qvol", "sum"), taker_qvol=("taker_qvol", "sum")).loc[valid]
        cols_op4[sym] = op4.loc[valid]
        cols_cl[sym] = agg["close"]
        cols_qv[sym] = agg["qvol"]
        cols_tq[sym] = agg["taker_qvol"]

    idx = pd.date_range("2020-10-01", "2026-09-30", freq="D")
    return {
        "open": pd.DataFrame(cols_op4).reindex(idx).astype(np.float64),
        "close": pd.DataFrame(cols_cl).reindex(idx).astype(np.float64),
        "qvol": pd.DataFrame(cols_qv).reindex(idx).astype(np.float64),
        "taker_qvol": pd.DataFrame(cols_tq).reindex(idx).astype(np.float64),
    }


def _auditar_cripto_taker() -> dict[str, Any]:
    """Audita causalidad por prefijo, eliminación de look-ahead D+1, shock delisting -50% y delay +4h (sólo DESC+REP)."""
    pan = cargar_paneles_diarios()
    datos_full = construir_senales_y_universo(pan)
    # 1) Test estricto de invariancia por prefijo: truncar hasta 2024-06-01
    corte_pref = pd.Timestamp("2024-06-01")
    pan_pref = {k: v.loc[v.index < corte_pref].copy() for k, v in pan.items()}
    datos_pref = construir_senales_y_universo(pan_pref)

    r_full_w = evaluar_bloque_factor(datos_full, "XS_TAKER_FLOW_7D_DB", "DESC", b_plac=20, retornar_pesos=True)
    r_pref_w = evaluar_bloque_factor(datos_pref, "XS_TAKER_FLOW_7D_DB", "DESC", b_plac=20, retornar_pesos=True)
    n_pref = len(r_pref_w["dias"])
    # Excluir únicamente la última fila si su ret_fwd usó fallback del último día en el corte truncado (pesos no dependen de ret_fwd)
    pesos_iguales = bool(np.array_equal(r_full_w["pesos"][:n_pref], r_pref_w["pesos"]))

    # 2) DESC y REP estrictamente causales (sin np.isfinite(ret_fwd) en máscara)
    desc_causal = evaluar_bloque_factor(datos_full, "XS_TAKER_FLOW_7D_DB", "DESC")
    rep_causal = evaluar_bloque_factor(datos_full, "XS_TAKER_FLOW_7D_DB", "REP")

    # 3) Shock conservador: cualquier fila elegible sin op[D+1] recibe -50%
    datos_delist = construir_senales_y_universo(pan, fallback_delist=-0.50)
    desc_delist = evaluar_bloque_factor(datos_delist, "XS_TAKER_FLOW_7D_DB", "DESC", b_plac=100)
    rep_delist = evaluar_bloque_factor(datos_delist, "XS_TAKER_FLOW_7D_DB", "REP", b_plac=100)

    # 4) Delay de ejecución +4H (open 04:00 UTC)
    pan_4h = _cargar_paneles_delay_4h()
    datos_4h = construir_senales_y_universo(pan_4h)
    desc_4h = evaluar_bloque_factor(datos_4h, "XS_TAKER_FLOW_7D_DB", "DESC", b_plac=100)
    rep_4h = evaluar_bloque_factor(datos_4h, "XS_TAKER_FLOW_7D_DB", "REP", b_plac=100)

    gate_holdout_ok = bool(
        pesos_iguales
        and desc_causal["sharpe_10bps"] > 0.70
        and rep_causal["sharpe_10bps"] > 0.70
        and desc_causal["p_plac_10bps"] < 0.05
        and rep_causal["p_plac_10bps"] < 0.05
    )

    return {
        "prefijo_invariante_bit_a_bit": pesos_iguales,
        "dias_prefijo_verificados": n_pref,
        "desc_causal": desc_causal,
        "rep_causal": rep_causal,
        "desc_delist_50pct": {"sh_10bps": desc_delist["sharpe_10bps"], "sh_0bps": desc_delist["sharpe_0bps"]},
        "rep_delist_50pct": {"sh_10bps": rep_delist["sharpe_10bps"], "sh_0bps": rep_delist["sharpe_0bps"]},
        "desc_delay_4h": {"sh_10bps": desc_4h["sharpe_10bps"], "sh_0bps": desc_4h["sharpe_0bps"], "p_plac": desc_4h["p_plac_10bps"]},
        "rep_delay_4h": {"sh_10bps": rep_4h["sharpe_10bps"], "sh_0bps": rep_4h["p_boot_0bps"], "sh_0bps_val": rep_4h["sharpe_0bps"], "p_plac": rep_4h["p_plac_10bps"]},
        "gate_holdout_ok": gate_holdout_ok,
    }


def main() -> None:
    vdf = cargar_vix_dtb3_causal()
    aud_ibs = _auditar_ibs11(vdf)
    aud_cr = _auditar_cripto_taker()

    out = {"ibs_sectores_11etf": aud_ibs, "cripto_taker_flow_7d_db": aud_cr}
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "AUDITORIA.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")

    b = aud_ibs["por_bloque"]
    md = (
        "# Auditoría Forense Anti-Sesgos (`2026-12-14`)\n\n"
        "## 1. `IBS_U20_SECTORES_11ETF` (integridad `HOLDOUT A5`, `% dólar vs R`, ejecución `open+1`)\n\n"
        f"- **Integridad de partición y solapamientos (`HOLDOUT A5`):** bloques únicos = `{aud_ibs['holdout_bloques_unicos']}`, solapes mismo día/ETF = `{aud_ibs['holdout_solapes_mismo_dia']}`.\n"
        f"- **Igual peso en dólar (`%` con K66 + `2 bps`):**\n"
        f"  - `DESC`: `{b['DESC']['pct_neto_op']:+.4f}%/op`, Sharpe `{b['DESC']['sharpe_dolar_cierre']:+.3f}` (`next_open`: `{b['DESC'].get('pct_neto_next_open', 0):+.4f}%/op`, Sh `{b['DESC'].get('sharpe_next_open', 0):+.3f}`).\n"
        f"  - `REP`: `{b['REP']['pct_neto_op']:+.4f}%/op`, Sharpe `{b['REP']['sharpe_dolar_cierre']:+.3f}` (`next_open`: `{b['REP'].get('pct_neto_next_open', 0):+.4f}%/op`, Sh `{b['REP'].get('sharpe_next_open', 0):+.3f}`).\n"
        f"  - `HOLDOUT A5`: `{b['HOLDOUT']['pct_neto_op']:+.4f}%/op`, Sharpe `{b['HOLDOUT']['sharpe_dolar_cierre']:+.3f}`, `p_boot = {b['HOLDOUT']['p_boot_dolar']:.4f}`.\n\n"
        "## 2. `XS_TAKER_FLOW_7D_DB` (eliminación de look-ahead `0.427%`, prefijo, delisting `-50%` y delay `+4H`)\n\n"
        f"- **Causalidad por prefijo bit a bit (`< 2024-06-01`):** `prefijo_invariante = {aud_cr['prefijo_invariante_bit_a_bit']}` sobre `{aud_cr['dias_prefijo_verificados']}` días.\n"
        f"- **`DESC` estrictamente causal (`40m`):** Sh `0 bps = {aud_cr['desc_causal']['sharpe_0bps']:+.3f}`, `10 bps = {aud_cr['desc_causal']['sharpe_10bps']:+.3f}`, `40 bps = {aud_cr['desc_causal']['sharpe_40bps']:+.3f}`, `p_plac = {aud_cr['desc_causal']['p_plac_10bps']:.4f}`.\n"
        f"- **`REP` estrictamente causal (`12m`):** Sh `0 bps = {aud_cr['rep_causal']['sharpe_0bps']:+.3f}`, `10 bps = {aud_cr['rep_causal']['sharpe_10bps']:+.3f}`, `40 bps = {aud_cr['rep_causal']['sharpe_40bps']:+.3f}`, `p_plac = {aud_cr['rep_causal']['p_plac_10bps']:.4f}`.\n"
        f"- **Shock delisting `-50%` si falta `open[D+1]`:** `DESC Sh 10 bps = {aud_cr['desc_delist_50pct']['sh_10bps']:+.3f}`, `REP Sh 10 bps = {aud_cr['rep_delist_50pct']['sh_10bps']:+.3f}`.\n"
        f"- **Ejecución diferida `+4H` (`open 04:00 UTC`):** `DESC Sh 10 bps = {aud_cr['desc_delay_4h']['sh_10bps']:+.3f}` (`0 bps = {aud_cr['desc_delay_4h']['sh_0bps']:+.3f}`), `REP Sh 0 bps = {aud_cr['rep_delay_4h']['sh_0bps_val']:+.3f}`, `REP Sh 10 bps = {aud_cr['rep_delay_4h']['sh_10bps']:+.3f}`.\n"
        f"- **Puerta para `HOLDOUT A5`:** `gate_holdout_ok = {aud_cr['gate_holdout_ok']}`.\n"
    )
    (OUT_DIR / "AUDITORIA_SESGOS.md").write_text(md, encoding="utf-8")
    print(json.dumps({"ok": True, "prefijo": aud_cr["prefijo_invariante_bit_a_bit"], "desc_sh10": aud_cr["desc_causal"]["sharpe_10bps"], "rep_sh10": aud_cr["rep_causal"]["sharpe_10bps"], "gate_holdout_ok": aud_cr["gate_holdout_ok"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
