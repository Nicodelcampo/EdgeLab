"""Evaluación sin sesgos (DESC primero, REP congelado condicional) — `agt_profundizacion_20261214`.

Pre-registro: `docs/research/agt_profundizacion_20261214/PREREGISTRO.md` (`3` pruebas BH).
1) `IBS_SIZING_CONTINUO_VM_SHAPE`: modulación ex-ante continua #25/#49 sobre IBS_US (`ES, NQ, YM, RTY`).
2) `CRIPTO_4H_BREAKOUT_CH_DN`: `#36 Breakout Channels` en 15 majors `Cripto 4H` neutralizado contra BTC (`0/10/40 bps`).
3) `NO_EQUITY_LAT_SWING_5D`: `#26 LAT` balance ledge 5 sesiones en `GC, CL, 6E, 6B, HG, SI` Swing 5d (K33 explícito).

Estrictamente `DESC (< 2026-04-01)` primero; `REP` se lee UNA sola vez únicamente para pruebas que superen BH (`q=0.10`) y placebo en `DESC`.
`HOLDOUT` y `TERMINAL >= 2026-10-01` jamás tocados.
"""
# K68: ajusta — `ajustar_m1_k68` (indicadores_agt_lite) corrige el empalme con roll_nt8.
from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from edgelab import holdout  # noqa: E402
from edgelab.costos import estimados_permitidos, friccion_rt_puntos, tick_size  # noqa: E402
from edgelab.research import catalogo_condiciones as CC  # noqa: E402
from edgelab.research.diagnostico_grilla import episodios  # noqa: E402
from edgelab.research.indicadores_agt_lite import (  # noqa: E402
    ajustar_m1_k68,
    calcular_lat_mapa_compuesto,
    perfil_rth_diario,
)
from edgelab.research.m1_intradia import leer_m1nt8  # noqa: E402
from edgelab.sdk.cartera import estres_episodios_mensual  # noqa: E402
from edgelab.sdk.datos import cargar_sesiones_nt8  # noqa: E402
from edgelab.sdk.stats import bh_fdr, bootstrap_p_mensual, sharpe_ic90_bloques  # noqa: E402

OUT_DIR = ROOT / "docs" / "research" / "agt_profundizacion_20261214"
CRIPTO_15 = (
    "BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT", "XRPUSDT",
    "ADAUSDT", "DOGEUSDT", "AVAXUSDT", "LINKUSDT", "LTCUSDT",
    "BCHUSDT", "NEARUSDT", "UNIUSDT", "DOTUSDT", "SUIUSDT",
)
NO_EQ_6 = ("GC", "CL", "6E", "6B", "HG", "SI")


def _metricas_serie(s_m: pd.Series, reps_boot: int = 4000) -> dict[str, Any]:
    s_m = s_m.sort_index().astype(float)
    if len(s_m) < 3 or s_m.std(ddof=1) == 0.0:
        return {"n_meses": int(len(s_m)), "r_mes": 0.0, "sh": 0.0, "ic90": [0.0, 0.0], "p_boot": 1.0, "mdd": 0.0, "ret_mdd": 0.0}
    arr = s_m.to_numpy(float)
    sh, ic90 = sharpe_ic90_bloques(arr, reps=1500, bloque=3, seed=20261214)
    p_b = bootstrap_p_mensual(arr, reps=reps_boot, seed=20261214)
    st = estres_episodios_mensual(s_m)
    tot = float(arr.sum())
    mdd = float(st["mdd"])
    ret_mdd = tot / mdd if mdd > 1e-9 else (tot * 10.0 if tot > 0 else 0.0)
    return {
        "n_meses": int(len(s_m)),
        "r_mes": round(float(arr.mean()), 4),
        "r_tot": round(tot, 3),
        "sh": round(float(sh), 3),
        "ic90": [round(float(ic90[0]), 3), round(float(ic90[1]), 3)],
        "p_boot": round(float(p_b), 4),
        "mdd": round(mdd, 3),
        "ret_mdd": round(float(ret_mdd), 3),
    }


def _sharpe_y_retmdd(arr: np.ndarray) -> tuple[float, float]:
    if len(arr) < 3:
        return 0.0, 0.0
    sd = float(arr.std(ddof=1))
    sh = float(arr.mean() / sd * np.sqrt(12.0)) if sd > 1e-12 else 0.0
    eq = np.r_[0.0, np.cumsum(arr)]
    dd = np.maximum.accumulate(eq) - eq
    mdd = float(dd.max())
    rm = float(arr.sum() / mdd) if mdd > 1e-9 else 0.0
    return sh, rm


# ------------------------------------------------------------------
# TRIAL 1: IBS_US + sizing continuo ex-ante #25 / #49
# ------------------------------------------------------------------
def _correr_trial1_ibs_sizing(blq: str) -> dict[str, Any]:
    syms = ("ES", "NQ", "YM", "RTY")
    rows: list[dict[str, Any]] = []
    for sym in syms:
        s_df = cargar_sesiones_nt8(sym, bloques=(blq,))
        s_df = s_df[s_df["blq"] == blq].copy().reset_index(drop=True)
        raw = leer_m1nt8(ROOT / "data" / "m1nt8" / f"{sym}_M1_nonadj_utc.parquet")
        fe_raw = CC.fecha_operativa(pd.DatetimeIndex(raw.index))
        bset = set(s_df["fecha"].astype(int).tolist())
        assert all(holdout.a5_bloque(int(f)) == blq for f in bset)
        raw = raw[np.isin(fe_raw, list(bset))].sort_index()
        adj = ajustar_m1_k68(raw, sym)
        tk = tick_size(sym)
        prof_d = perfil_rth_diario(
            adj,
            tick_size=tk,
            row_ticks=16 if sym == "NQ" else 4,
            corte_min=955,
            col_precios=("o_adj", "h_adj", "l_adj", "c_adj"),
        )
        pmap = prof_d.set_index("fecha")[["shape", "vm_dir", "ibs_corte", "c_corte"]].to_dict("index")
        fe_arr = s_df["fecha"].astype(int).to_numpy()
        atr_s = s_df["atr"].to_numpy(float)
        fric_b = friccion_rt_puntos(sym)
        fric_a = friccion_rt_puntos(sym, "adverso")

        pos_open = False
        ent_px = np.nan
        ent_atr = np.nan
        ent_fe = 0
        ent_w = 1.0
        ent_shape = "?"
        ent_vm = 0
        bars_in = 0
        for i in range(1, len(s_df)):
            fe = int(fe_arr[i])
            meta = pmap.get(fe)
            if meta is None or not np.isfinite(meta["ibs_corte"]) or not np.isfinite(meta["c_corte"]):
                continue
            ibs_v = float(meta["ibs_corte"])
            px_v = float(meta["c_corte"])
            if pos_open:
                bars_in += 1
                if ibs_v > 0.50 or bars_in >= 10:
                    rb = (px_v - ent_px) / ent_atr
                    rn = rb - fric_b / ent_atr
                    ra = rb - fric_a / ent_atr
                    rows.append({
                        "sym": sym,
                        "fecha": ent_fe,
                        "mes": str(ent_fe // 100),
                        "r_neto": rn,
                        "r_adv": ra,
                        "w": ent_w,
                        "r_tilt": rn * ent_w,
                        "r_tilt_adv": ra * ent_w,
                        "shape": ent_shape,
                        "vm_dir": ent_vm,
                    })
                    pos_open = False
            elif ibs_v < 0.10 and np.isfinite(atr_s[i]) and atr_s[i] > 0.0 and meta["shape"] in ("I", "P", "b", "D", "?"):
                sh_lbl = str(meta["shape"])
                vm_d = int(meta["vm_dir"])
                if vm_d == -1 or sh_lbl in ("b", "I"):
                    w = 1.25
                elif vm_d == 1 or sh_lbl == "P":
                    w = 0.50
                else:
                    w = 1.00
                pos_open = True
                ent_px = px_v
                ent_atr = float(atr_s[i])
                ent_fe = fe
                ent_w = w
                ent_shape = sh_lbl
                ent_vm = vm_d
                bars_in = 0

    df = pd.DataFrame(rows)
    if df.empty:
        return {"n": 0, "p_null": 1.0}
    meses_all = sorted(df["mes"].unique().tolist())
    s_base = df.groupby("mes")["r_neto"].sum().reindex(meses_all).fillna(0.0)
    s_tilt = df.groupby("mes")["r_tilt"].sum().reindex(meses_all).fillna(0.0)
    m_base = _metricas_serie(s_base)
    m_tilt = _metricas_serie(s_tilt)
    delta_sh = float(m_tilt["sh"] - m_base["sh"])
    delta_rm = float(m_tilt["ret_mdd"] - m_base["ret_mdd"])

    # Nulo por permutación de bloques de 3 meses sobre los pesos `w`
    rng = np.random.default_rng(20261214)
    mes_arr = df["mes"].to_numpy(object)
    rn_arr = df["r_neto"].to_numpy(float)
    w_arr = df["w"].to_numpy(float)
    pos_mes = [np.flatnonzero(mes_arr == m) for m in meses_all]
    bloques = [pos_mes[i:i + 3] for i in range(0, len(pos_mes), 3)]
    w_por_blq = [np.concatenate([w_arr[ix] for ix in blk]) for blk in bloques]
    null_dsh = np.empty(1000, dtype=float)
    sh_base_raw, _ = _sharpe_y_retmdd(s_base.to_numpy(float))

    for b in range(1000):
        # Permutar bloques del mismo tamaño aproximado o re-muestrear bloques de w y ajustar al largo del bloque destino
        ord_b = rng.permutation(len(bloques))
        w_perm = np.empty_like(w_arr)
        for bi, blk in enumerate(bloques):
            src_w = w_por_blq[ord_b[bi]]
            ix_dst = np.concatenate(blk)
            if len(src_w) >= len(ix_dst):
                w_perm[ix_dst] = src_w[:len(ix_dst)]
            else:
                rep_w = np.resize(src_w, len(ix_dst))
                w_perm[ix_dst] = rep_w
        r_b = rn_arr * w_perm
        m_vals = np.array([r_b[ix].sum() for ix in pos_mes], dtype=float)
        sh_b, _ = _sharpe_y_retmdd(m_vals)
        null_dsh[b] = sh_b - sh_base_raw
    p_null = float((null_dsh >= delta_sh).mean())

    return {
        "n": int(len(df)),
        "w_medio": round(float(df["w"].mean()), 3),
        "base": m_base,
        "tilt": m_tilt,
        "delta_sh": round(delta_sh, 3),
        "delta_ret_mdd": round(delta_rm, 3),
        "p_null": round(p_null, 4),
    }


# ------------------------------------------------------------------
# TRIAL 2: #36 Breakout Channels en Cripto 4H neutralizado contra BTC
# ------------------------------------------------------------------
def _correr_trial2_cripto_4h(blq: str) -> dict[str, Any]:
    dfs: dict[str, pd.DataFrame] = {}
    for s in CRIPTO_15:
        p = ROOT / "data" / "crypto_binance_pit_4h" / f"{s}_4h.parquet"
        d = pd.read_parquet(p).sort_index()
        d = d[d.index < pd.Timestamp("2026-10-01")].copy()
        fe = (d.index.year * 10000 + d.index.month * 100 + d.index.day).to_numpy(np.int64)
        d["blq"] = [holdout.a5_bloque(int(f)) for f in fe]
        d["fecha"] = fe
        dfs[s] = d

    btc = dfs["BTCUSDT"]
    btc_c = btc["close"]
    trades: list[dict[str, Any]] = []

    for s in CRIPTO_15:
        if s == "BTCUSDT":
            continue
        d = dfs[s]
        h = d["high"].to_numpy(float)
        l = d["low"].to_numpy(float)
        c = d["close"].to_numpy(float)
        qvol = d["qvol"].to_numpy(float)
        tvol = d["taker_qvol"].to_numpy(float)
        idx = d.index
        blq_arr = d["blq"].to_numpy(object)

        cp = np.r_[c[0], c[:-1]]
        tr = np.maximum(h - l, np.maximum(np.abs(h - cp), np.abs(l - cp)))
        atr14 = pd.Series(tr).ewm(alpha=1.0 / 14.0, adjust=False).mean().to_numpy(float)
        vol_sma = pd.Series(qvol).rolling(20, min_periods=20).mean().shift(1).to_numpy(float)
        hh12 = pd.Series(h).rolling(12, min_periods=12).max().to_numpy(float)
        ll12 = pd.Series(l).rolling(12, min_periods=12).min().to_numpy(float)

        state = 0  # 0 none, 1 box active
        box_top = 0.0
        box_bot = 0.0
        box_atr = 0.0
        box_created = 0
        hold_until = -1

        for i in range(25, len(d) - 7):
            if blq_arr[i] != blq:
                state = 0
                continue
            if i <= hold_until:
                continue
            if state == 1:
                if i - box_created > 60:
                    state = 0
                else:
                    ratio_v = (qvol[i] / vol_sma[i]) if (np.isfinite(vol_sma[i]) and vol_sma[i] > 0.0) else 0.0
                    tk_share = (tvol[i] / qvol[i]) if qvol[i] > 0.0 else 0.5
                    brk_tol = 0.05 * box_atr
                    side = 0
                    if c[i] >= box_top + brk_tol and ratio_v >= 1.2 and tk_share > 0.50:
                        side = 1
                    elif c[i] <= box_bot - brk_tol and ratio_v >= 1.2 and tk_share < 0.50:
                        side = -1
                    if side != 0:
                        ts_ent = idx[i]
                        ts_ex = idx[i + 6]
                        if blq_arr[i + 6] == blq and ts_ent in btc_c.index and ts_ex in btc_c.index:
                            risk_pct = (1.5 * atr14[i]) / c[i]
                            if risk_pct > 1e-4:
                                # Recorrido con stop 1.5*ATR en 6 velas 4H
                                stop_px = c[i] * (1.0 - side * risk_pct)
                                coin_ex = c[i + 6]
                                for k in range(i + 1, i + 7):
                                    if (side > 0 and l[k] <= stop_px) or (side < 0 and h[k] >= stop_px):
                                        coin_ex = stop_px
                                        break
                                ret_coin = side * (coin_ex / c[i] - 1.0)
                                ret_btc = side * (float(btc_c.loc[ts_ex]) / float(btc_c.loc[ts_ent]) - 1.0)
                                # Dollar-neutral contra BTC (sin sesgo beta alcista cripto)
                                r_gross_dn = (ret_coin - ret_btc) / risk_pct
                                r_gross_raw = ret_coin / risk_pct
                                # Costo round-trip (2 patas si hedger BTC, o 1 pata raw): 10 bps / 40 bps
                                cost_10 = (0.0010 * 2.0) / risk_pct
                                cost_40 = (0.0040 * 2.0) / risk_pct
                                trades.append({
                                    "sym": s,
                                    "ts_idx": i,
                                    "fecha": int(d["fecha"].iloc[i]),
                                    "mes": str(int(d["fecha"].iloc[i]) // 100),
                                    "side": side,
                                    "r_dn_0": r_gross_dn,
                                    "r_dn_10": r_gross_dn - cost_10,
                                    "r_dn_40": r_gross_dn - cost_40,
                                    "r_raw_10": r_gross_raw - 0.0010 / risk_pct,
                                })
                                hold_until = i + 6
                        state = 0
            if state == 0:
                rng_b = hh12[i] - ll12[i]
                if np.isfinite(atr14[i]) and atr14[i] > 0.0 and 0.3 * atr14[i] <= rng_b <= 2.0 * atr14[i]:
                    state = 1
                    box_top = hh12[i]
                    box_bot = ll12[i]
                    box_atr = atr14[i]
                    box_created = i

    df = pd.DataFrame(trades)
    if df.empty:
        return {"n": 0, "p_boot": 1.0, "p_plac": 1.0}
    meses_all = sorted({m for d in dfs.values() for m in (d.loc[d["blq"] == blq, "fecha"] // 100).astype(str).unique()})
    s_10 = df.groupby("mes")["r_dn_10"].sum().reindex(meses_all).fillna(0.0)
    s_0 = df.groupby("mes")["r_dn_0"].sum().reindex(meses_all).fillna(0.0)
    s_40 = df.groupby("mes")["r_dn_40"].sum().reindex(meses_all).fillna(0.0)
    m_10 = _metricas_serie(s_10)
    m_0 = _metricas_serie(s_0)
    ep = episodios(df[["r_dn_10", "mes"]].rename(columns={"r_dn_10": "R"}), valor="R", mes="mes")

    # Placebo de momento B=400 (mismo símbolo/lado, barra aleatoria en blq)
    rng = np.random.default_rng(20261214)
    obs = float(df["r_dn_10"].mean())
    null_m = np.empty(400, dtype=float)
    valid_pos: dict[str, np.ndarray] = {}
    arr_cache: dict[str, dict[str, Any]] = {}
    for s in df["sym"].unique():
        d = dfs[s]
        blq_arr = d["blq"].to_numpy(object)
        ok_i = np.flatnonzero((blq_arr == blq) & (np.arange(len(d)) >= 25) & (np.arange(len(d)) < len(d) - 7))
        valid_pos[s] = ok_i
        c = d["close"].to_numpy(float)
        h = d["high"].to_numpy(float)
        l = d["low"].to_numpy(float)
        cp = np.r_[c[0], c[:-1]]
        tr = np.maximum(h - l, np.maximum(np.abs(h - cp), np.abs(l - cp)))
        atr14 = pd.Series(tr).ewm(alpha=1.0 / 14.0, adjust=False).mean().to_numpy(float)
        btc_aligned = btc_c.reindex(d.index).to_numpy(float)
        arr_cache[s] = {"c": c, "h": h, "l": l, "atr": atr14, "btc": btc_aligned}

    syms_t = df["sym"].to_numpy(object)
    sides_t = df["side"].to_numpy(int)
    for b in range(400):
        tot = 0.0
        cnt = 0
        for s in valid_pos:
            msk = syms_t == s
            ks = int(msk.sum())
            sd_s = sides_t[msk]
            picks = rng.choice(valid_pos[s], size=ks, replace=True)
            ac = arr_cache[s]
            for j, idx_p in enumerate(picks):
                c0 = ac["c"][idx_p]
                a0 = ac["atr"][idx_p]
                b0 = ac["btc"][idx_p]
                b6 = ac["btc"][idx_p + 6]
                if not (np.isfinite(a0) and a0 > 0 and np.isfinite(b0) and np.isfinite(b6)):
                    continue
                rk = (1.5 * a0) / c0
                if rk <= 1e-4:
                    continue
                s_j = int(sd_s[j])
                st_px = c0 * (1.0 - s_j * rk)
                c_ex = ac["c"][idx_p + 6]
                for k in range(idx_p + 1, idx_p + 7):
                    if (s_j > 0 and ac["l"][k] <= st_px) or (s_j < 0 and ac["h"][k] >= st_px):
                        c_ex = st_px
                        break
                rn = (s_j * (c_ex / c0 - 1.0) - s_j * (b6 / b0 - 1.0)) / rk - (0.0020 / rk)
                if np.isfinite(rn):
                    tot += rn
                    cnt += 1
        null_m[b] = tot / max(1, cnt)
    p_plac = float((null_m >= obs).mean())

    return {
        "n": int(len(df)),
        "ops_mes": round(float(len(df)) / max(1, len(meses_all)), 2),
        "r_dn_0": round(float(df["r_dn_0"].mean()), 4),
        "r_dn_10": round(float(df["r_dn_10"].mean()), 4),
        "r_dn_40": round(float(df["r_dn_40"].mean()), 4),
        "r_raw_10": round(float(df["r_raw_10"].mean()), 4),
        "m_0bps": m_0,
        "m_10bps": m_10,
        "m_40bps": _metricas_serie(s_40, reps_boot=1000),
        "pm_10": round(float(null_m.mean()), 4),
        "p_plac": round(p_plac, 4),
        "ep_linea": ep["linea"],
    }


# ------------------------------------------------------------------
# TRIAL 3: #26 LAT 5 sesiones ledge Swing 5d en futuros no-equity
# ------------------------------------------------------------------
def _correr_trial3_no_equity_swing5d(blq: str) -> dict[str, Any]:
    rows: list[dict[str, Any]] = []
    ses_cache: dict[str, pd.DataFrame] = {}

    with estimados_permitidos("PREREGISTRO agt_profundizacion_20261214"):
        for sym in NO_EQ_6:
            s_df = cargar_sesiones_nt8(sym, bloques=(blq,))
            s_df = s_df[s_df["blq"] == blq].copy().reset_index(drop=True)
            ses_cache[sym] = s_df

            raw = leer_m1nt8(ROOT / "data" / "m1nt8" / f"{sym}_M1_nonadj_utc.parquet")
            fe_raw = CC.fecha_operativa(pd.DatetimeIndex(raw.index))
            bset = set(s_df["fecha"].astype(int).tolist())
            assert all(holdout.a5_bloque(int(f)) == blq for f in bset)
            raw = raw[np.isin(fe_raw, list(bset))].sort_index()
            adj = ajustar_m1_k68(raw, sym)
            tk = tick_size(sym)
            # Bin adaptativo a rango diario típico (~0.0002 * precio / tick) para velocidad y resolución uniforme
            med_px = float(s_df["c"].median())
            rt = max(1, int(round((med_px * 0.00015) / tk)))
            lat_df = calcular_lat_mapa_compuesto(
                adj,
                tick_size=tk,
                row_ticks=rt,
                sesiones=5,
                smooth_rows=5,
                high_pct=50.0,
                low_pct=15.0,
                min_block_rows=6,
                min_leg_rows=2,
                tf_eval_min=15,
                col_precios=("o_adj", "h_adj", "l_adj", "c_adj"),
            )
            if lat_df.empty:
                continue
            # Señal al cierre diario (última barra M15 RTH de cada sesión)
            lat_day = lat_df.groupby("fecha").agg(
                ledge_up=("sig_ledge_up", "last"),
                ledge_dn=("sig_ledge_dn", "last"),
                imb_up=("sig_enter_imb_up", "last"),
                imb_dn=("sig_enter_imb_dn", "last"),
            )
            sig_map = lat_day.to_dict("index")
            fe_arr = s_df["fecha"].astype(int).to_numpy()
            c16 = s_df["c16"].to_numpy(float)
            h_s = s_df["h"].to_numpy(float)
            l_s = s_df["l"].to_numpy(float)
            c_s = s_df["c"].to_numpy(float)
            atr_s = s_df["atr"].to_numpy(float)
            fric_b = friccion_rt_puntos(sym)
            fric_a = friccion_rt_puntos(sym, "adverso")

            i = 5
            while i < len(s_df) - 6:
                fe = int(fe_arr[i])
                sg = sig_map.get(fe)
                if sg is None or not (np.isfinite(c16[i]) and np.isfinite(atr_s[i]) and atr_s[i] > 0.0):
                    i += 1
                    continue
                up = bool(sg["ledge_up"] or sg["imb_up"])
                dn = bool(sg["ledge_dn"] or sg["imb_dn"])
                side = 1 if (up and not dn) else (-1 if (dn and not up) else 0)
                if side == 0:
                    i += 1
                    continue
                epx = float(c16[i])
                risk = 1.5 * float(atr_s[i])
                spx = epx - side * risk
                ex_px = float(c16[i + 5]) if np.isfinite(c16[i + 5]) else float(c_s[i + 5])
                for k in range(i + 1, i + 6):
                    if (side > 0 and l_s[k] <= spx) or (side < 0 and h_s[k] >= spx):
                        ex_px = spx
                        break
                rb = side * (ex_px - epx) / risk
                rows.append({
                    "sym": sym,
                    "fecha": fe,
                    "mes": str(fe // 100),
                    "side": side,
                    "r_bruto": rb,
                    "r_neto": rb - fric_b / risk,
                    "r_adv": rb - fric_a / risk,
                })
                i += 5

        df = pd.DataFrame(rows)
        if df.empty:
            return {"n": 0, "p_boot": 1.0, "p_plac": 1.0}
        meses_all = sorted({str(int(f) // 100) for sc in ses_cache.values() for f in sc["fecha"].tolist()})
        s_m = df.groupby("mes")["r_neto"].sum().reindex(meses_all).fillna(0.0)
        m_res = _metricas_serie(s_m)
        ep = episodios(df[["r_neto", "mes"]].rename(columns={"r_neto": "R"}), valor="R", mes="mes")
        por_act = df.groupby("sym")[["r_neto", "r_adv"]].agg(["count", "mean"]).round(4).to_dict()

        # Placebo de momento B=400
        rng = np.random.default_rng(20261214)
        obs = float(df["r_neto"].mean())
        null_m = np.empty(400, dtype=float)
        syms_t = df["sym"].to_numpy(object)
        sides_t = df["side"].to_numpy(int)
        for b in range(400):
            tot, cnt = 0.0, 0
            for sym in NO_EQ_6:
                msk = syms_t == sym
                if not msk.any():
                    continue
                ks = int(msk.sum())
                sd_s = sides_t[msk]
                sc = ses_cache[sym]
                c16 = sc["c16"].to_numpy(float)
                h_s = sc["h"].to_numpy(float)
                l_s = sc["l"].to_numpy(float)
                c_s = sc["c"].to_numpy(float)
                atr_s = sc["atr"].to_numpy(float)
                fric_b = friccion_rt_puntos(sym)
                ok_i = np.flatnonzero(np.isfinite(c16[:-6]) & np.isfinite(atr_s[:-6]) & (atr_s[:-6] > 0.0))
                if not len(ok_i):
                    continue
                picks = rng.choice(ok_i, size=ks, replace=True)
                for j, i in enumerate(picks):
                    s_j = int(sd_s[j])
                    epx = float(c16[i])
                    rk = 1.5 * float(atr_s[i])
                    spx = epx - s_j * rk
                    ex_px = float(c16[i + 5]) if np.isfinite(c16[i + 5]) else float(c_s[i + 5])
                    for k in range(i + 1, i + 6):
                        if (s_j > 0 and l_s[k] <= spx) or (s_j < 0 and h_s[k] >= spx):
                            ex_px = spx
                            break
                    rn = s_j * (ex_px - epx) / rk - fric_b / rk
                    if np.isfinite(rn):
                        tot += rn
                        cnt += 1
            null_m[b] = tot / max(1, cnt)
        p_plac = float((null_m >= obs).mean())

    return {
        "n": int(len(df)),
        "ops_mes": round(float(len(df)) / max(1, len(meses_all)), 2),
        "r_neto": round(float(df["r_neto"].mean()), 4),
        "r_adv": round(float(df["r_adv"].mean()), 4),
        "m": m_res,
        "pm": round(float(null_m.mean()), 4),
        "p_plac": round(p_plac, 4),
        "ep_linea": ep["linea"],
        "por_activo": {str(k): {str(s2): v2 for s2, v2 in v.items()} for k, v in por_act.items()},
    }


def main() -> int:
    t0 = time.time()
    t1_desc = _correr_trial1_ibs_sizing("DESC")
    t2_desc = _correr_trial2_cripto_4h("DESC")
    t3_desc = _correr_trial3_no_equity_swing5d("DESC")

    ps_desc = [
        t1_desc.get("p_null", 1.0),
        t2_desc.get("m_10bps", {}).get("p_boot", 1.0),
        t3_desc.get("m", {}).get("p_boot", 1.0),
    ]
    pasa_bh, q_bh = bh_fdr(ps_desc, q=0.10)

    pass_t1 = bool(pasa_bh[0] and t1_desc.get("delta_sh", 0.0) > 0.0)
    pass_t2 = bool(pasa_bh[1] and t2_desc.get("r_dn_10", 0.0) > 0.0 and t2_desc.get("p_plac", 1.0) < 0.05)
    pass_t3 = bool(pasa_bh[2] and t3_desc.get("r_neto", 0.0) > 0.0 and t3_desc.get("r_adv", 0.0) > 0.0 and t3_desc.get("p_plac", 1.0) < 0.05)

    rep_res: dict[str, Any] = {}
    if pass_t1:
        rep_res["trial1_rep"] = _correr_trial1_ibs_sizing("REP")
    if pass_t2:
        rep_res["trial2_rep"] = _correr_trial2_cripto_4h("REP")
    if pass_t3:
        rep_res["trial3_rep"] = _correr_trial3_no_equity_swing5d("REP")

    out = {
        "runtime_s": round(time.time() - t0, 2),
        "desc": {
            "trial_1_ibs_sizing": {**t1_desc, "q_bh": round(q_bh[0], 4), "pasa_bh": bool(pasa_bh[0]), "va_a_rep": pass_t1},
            "trial_2_cripto_4h": {**t2_desc, "q_bh": round(q_bh[1], 4), "pasa_bh": bool(pasa_bh[1]), "va_a_rep": pass_t2},
            "trial_3_no_eq_lat5d": {**t3_desc, "q_bh": round(q_bh[2], 4), "pasa_bh": bool(pasa_bh[2]), "va_a_rep": pass_t3},
        },
        "rep_condicional": rep_res,
    }
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "RESUMEN.json").write_text(json.dumps(out, indent=2, ensure_ascii=False, default=str), encoding="utf-8")

    md = [
        "# Resultado: `agt_profundizacion_20261214` (`AGT_PROFUNDIZACION_20261214`, 3 pruebas BH)",
        "",
        "Estado: MEDIDO EN DESC (`REP` leído únicamente en pruebas aprobadas por BH + placebo en `DESC`; `HOLDOUT` y `TERMINAL >= 2026-10-01` intactos sin abrir).",
        "Pre-registro: `docs/research/agt_profundizacion_20261214/PREREGISTRO.md` (commit aislado previo).",
        "",
        f"Frecuencia: Trial 1 IBS sizing `{t1_desc.get('n',0)}` ops; Trial 2 Cripto 4H `{t2_desc.get('n',0)}` ops (`{t2_desc.get('ops_mes',0)} ops/m`); Trial 3 No-Equity LAT 5d `{t3_desc.get('n',0)}` ops (`{t3_desc.get('ops_mes',0)} ops/m`).",
        "",
        "## Lectura en dos preguntas (Pregunta 1: neto / BH q=0,10 | Pregunta 2: nulo / placebo)",
        "",
        "Lectura en dos preguntas:",
        f"- **Trial 1 (`IBS_SIZING_CONTINUO_VM_SHAPE` — tilt 0.5x/1.0x/1.25x):** Base `Sh={t1_desc['base']['sh']}` (`Ret/MDD={t1_desc['base']['ret_mdd']}`) -> Tilt `Sh={t1_desc['tilt']['sh']}` (`Ret/MDD={t1_desc['tilt']['ret_mdd']}`), `ΔSh={t1_desc['delta_sh']:+.3f}`, `ΔRet/MDD={t1_desc['delta_ret_mdd']:+.3f}`, `p_null={t1_desc['p_null']}`, `q_BH={q_bh[0]:.4f}`, `va_a_rep={pass_t1}`.",
        f"- **Trial 2 (`CRIPTO_4H_BREAKOUT_CH_DN` — 15 majors BTC-neutral):** `n={t2_desc.get('n',0)}` (`{t2_desc.get('ops_mes',0)} ops/m`), `r_0bps={t2_desc.get('r_dn_0',0):+.4f} R` (`Sh={t2_desc.get('m_0bps',{}).get('sh',0)}`), `r_10bps={t2_desc.get('r_dn_10',0):+.4f} R` (`Sh={t2_desc.get('m_10bps',{}).get('sh',0)}`, `p_boot={t2_desc.get('m_10bps',{}).get('p_boot',1)}`), `r_40bps={t2_desc.get('r_dn_40',0):+.4f} R` | Placebo `pm={t2_desc.get('pm_10',0):+.4f}` (`p_plac={t2_desc.get('p_plac',1)}`), `q_BH={q_bh[1]:.4f}`, `va_a_rep={pass_t2}`.",
        f"- **Trial 3 (`NO_EQUITY_LAT_SWING_5D` — GC/CL/6E/6B/HG/SI 5d):** `n={t3_desc.get('n',0)}` (`{t3_desc.get('ops_mes',0)} ops/m`), neto `{t3_desc.get('r_neto',0):+.4f} R`, adverso `{t3_desc.get('r_adv',0):+.4f} R`, `Sh={t3_desc.get('m',{}).get('sh',0)}`, `p_boot={t3_desc.get('m',{}).get('p_boot',1)}` | Placebo `pm={t3_desc.get('pm',0):+.4f}` (`p_plac={t3_desc.get('p_plac',1)}`), `q_BH={q_bh[2]:.4f}`, `va_a_rep={pass_t3}`.",
        "",
        "## Réplica condicional en `REP` (reglas congeladas aprobadas en `DESC`)",
        "",
        (json.dumps(rep_res, indent=2, ensure_ascii=False) if rep_res else "- Ninguna prueba superó `BH q <= 0,10` + placebo en `DESC`; `REP` conservado intacto sin lectura."),
        "",
        "## Episodios (mensual neto)",
        "",
        f"- Trial 2 Cripto 4H: {t2_desc.get('ep_linea', 'sin datos')}",
        f"- Trial 3 No-Equity LAT 5d: {t3_desc.get('ep_linea', 'sin datos')}",
        "",
    ]
    (OUT_DIR / "RESULTADO.md").write_text("\n".join(md), encoding="utf-8")
    print(json.dumps(out, indent=2, ensure_ascii=False, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
