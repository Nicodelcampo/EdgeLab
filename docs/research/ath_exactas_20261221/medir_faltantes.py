#!/usr/bin/env python3
"""Medicion en SOLO A5 DESC de las 3 plantillas oficiales de AlgoTradingHub que faltaban:
1. ATH Turnaround Tuesday DE40 (DEUIDXEUR M1 Dukascopy, SMA40 D1, lunes 02:05-15:55 NY -> martes 15:55 NY)
2. ATH Internal Bar Strength JP225 (JPNIDXJPY M1 Dukascopy + NKD CME, M5 15:25 JST, 77 barras M5, IBS<0.30 -> >0.50)
3. ATH Internal Bar Strength Index Basket (US100<0.10, US30<0.20, US500<0.20, JP225<0.30 -> >0.50) en:
   - Futuros CME (NQ, YM, ES, NKD, 2006-2026-09, sin swap)
   - Dukascopy CFD (2016-2026-09, spread real bid/ask, sin swap y con swap overnight 6.65%/ano)

REGLAS ANTI-FUGA ESTRICTAS:
- Filtra estrictamente por DIA usando `holdout.a5_bloque(dia) == "DESC"` (elimina REP, EMBARGO, HOLDOUT y TERMINAL >= 2026-10-01).
- Los indicadores diarios (SMA40, ATR20) se calculan SOLO dentro de tramos contiguos de dias DESC (nunca rellenan con REP/HOLDOUT).
- Cualquier posicion abierta al borde de un tramo DESC se censura antes de cruzar a un dia no-DESC.
"""
# K68: excluye empalmes en CME M1 via edgelab.sdk.senales.cargar (y Dukascopy CFD no tiene roll)
from __future__ import annotations

import gc
import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from edgelab import costos, holdout  # noqa: E402
from edgelab.sdk import senales as Q  # noqa: E402
from edgelab.sdk.stats import bootstrap_p_mensual, sharpe_ic90_bloques  # noqa: E402

DIR = Path(__file__).resolve().parent
DUK_DEV = Path(r"E:\dukascopy_parquet_dev")
SEED = 20261221


def _tramos_desc(fechas: np.ndarray) -> np.ndarray:
    """Asigna ID de tramo contiguo DESC; un salto > 5 dias corridos (o cambio de bloque A5) inicia nuevo tramo."""
    ts = pd.Series(pd.to_datetime(fechas.astype(str), format="%Y%m%d"))
    dif = ts.diff().dt.days.fillna(999).to_numpy()
    return np.cumsum(dif > 5)


def _metricas_ops(ops: pd.DataFrame, col_r: str = "R", all_months: pd.Index | None = None) -> dict[str, Any]:
    if len(ops) == 0:
        return dict(ops=0)
    me = ops["fecha_ent"].to_numpy() // 100
    m_idx = all_months if all_months is not None else pd.Index(sorted(np.unique(me)))
    m = ops.groupby(me)[col_r].sum().reindex(m_idx).fillna(0.0)
    sh, ic = sharpe_ic90_bloques(m.to_numpy(float), seed=SEED) if len(m) >= 6 else (0.0, (0.0, 0.0))
    p = bootstrap_p_mensual(m.to_numpy(float), seed=SEED) if len(m) >= 6 else 1.0
    r_arr = ops[col_r].to_numpy(float)
    sd = float(r_arr.std(ddof=1)) if len(r_arr) > 1 else 0.0
    t_op = float(r_arr.mean() / (sd / math.sqrt(len(r_arr)))) if (len(r_arr) > 2 and sd > 0) else 0.0
    ops22 = ops[ops["fecha_ent"] >= 20220101]
    return dict(
        ops=int(len(ops)),
        meses=int(len(m)),
        ops_mes=round(float(len(ops) / max(len(m), 1)), 2),
        bruto=round(float(ops["bruto"].mean()), 4),
        neto=round(float(r_arr.mean()), 4),
        t_op=round(t_op, 2),
        R_mes=round(float(m.mean()), 4),
        sharpe=round(float(sh), 2),
        ic90=[round(float(v), 2) for v in ic],
        p_mes=round(float(p), 4),
        win_rate=round(float((r_arr > 0).mean()), 3),
        dias_medios=round(float(ops["dias_cal"].mean()), 2) if "dias_cal" in ops else None,
        neto_2022=round(float(ops22[col_r].mean()), 4) if len(ops22) else None,
        ops_2022=int(len(ops22)),
    )


def medir_tt_dax(sma_n: int = 40) -> tuple[dict[str, Any], pd.DataFrame]:
    """ATH Turnaround Tuesday DE40 exacto en DEUIDXEUR_m1.parquet (solo DESC por dia)."""
    df = pd.read_parquet(
        DUK_DEV / "DEUIDXEUR" / "DEUIDXEUR_m1.parquet",
        columns=["time_utc_ns", "bid_open", "bid_high", "bid_low", "bid_close", "ask_close"],
    )
    et = pd.to_datetime(df["time_utc_ns"], unit="ns", utc=True).dt.tz_convert("America/New_York")
    # Dia calendario NY para filtro estricto A5 DESC
    dia_ny = (et.dt.year * 10000 + et.dt.month * 100 + et.dt.day).to_numpy(np.int64)
    # serverMinuteOfWeek: (dow_sun0 * 1440 + nyHour*60 + nyMin + 420) % 10080
    dow_sun0 = (et.dt.dayofweek.to_numpy() + 1) % 7
    ny_min = (et.dt.hour * 60 + et.dt.minute).to_numpy()
    srv_min_wk = (dow_sun0 * 1440 + ny_min + 420) % 10080
    # Dia servidor (corte 17:00 NY = 00:00 server): dia de barra D1
    et_srv = et + pd.Timedelta(hours=7)
    dia_srv = (et_srv.dt.year * 10000 + et_srv.dt.month * 100 + et_srv.dt.day).to_numpy(np.int64)

    # Filtro estricto por dia (cero velas REP/EMBARGO/HOLDOUT/TERMINAL)
    blq_map = {int(x): holdout.a5_bloque(int(x)) for x in np.unique(dia_ny)}
    ok = np.array([blq_map[int(x)] == "DESC" and int(x) < 20261001 for x in dia_ny], bool)
    df = df.loc[ok].copy()
    df["dia_srv"] = dia_srv[ok]
    df["srv_wk"] = srv_min_wk[ok]
    df["dia_ny"] = dia_ny[ok]
    df["et_ts"] = et[ok].to_numpy()

    # Barras D1 (server day) estrictamente dentro de tramos contiguos DESC
    d1 = df.groupby("dia_srv", sort=True).agg(
        h=("bid_high", "max"), l=("bid_low", "min"), c=("bid_close", "last")
    )
    d1["tramo"] = _tramos_desc(d1.index.to_numpy())
    # SMA(sma_n) causal (shift 1) y ATR20 causal (shift 1) SOLO dentro de cada tramo contiguo DESC
    d1["sma"] = d1.groupby("tramo")["c"].transform(lambda s: s.rolling(sma_n, min_periods=sma_n).mean().shift(1))
    d1["tr"] = np.maximum(d1["h"] - d1["l"], np.maximum((d1["h"] - d1["c"].shift(1)).abs(), (d1["l"] - d1["c"].shift(1)).abs()))
    d1.loc[d1["tramo"] != d1["tramo"].shift(1), "tr"] = d1["h"] - d1["l"]
    d1["atr20"] = d1.groupby("tramo")["tr"].transform(lambda s: s.rolling(20, min_periods=10).mean().shift(1))

    # Mapeo a M1
    df = df.join(d1[["sma", "atr20", "tramo"]], on="dia_srv")

    # Simular semanas dentro de cada tramo DESC:
    # Entrada: lunes srv_wk in [1985, 2815) y bid_close < sma -> compra a ask_close
    # Salida: martes srv_wk >= 4255 (en mismo tramo contiguo!) -> vende a bid_close
    # Nota: tambien contamos lunes totales en DESC vs lunes con SMA valido
    df["iso_yr"] = pd.to_datetime(df["dia_srv"].astype(str), format="%Y%m%d").dt.isocalendar().year.to_numpy()
    df["iso_wk"] = pd.to_datetime(df["dia_srv"].astype(str), format="%Y%m%d").dt.isocalendar().week.to_numpy()
    df["wk_key"] = df["iso_yr"] * 100 + df["iso_wk"]

    ops = []
    lunes_totales = 0
    lunes_con_sma = 0
    lunes_bajo_sma = 0
    for (tramo, wk), g in df.groupby(["tramo", "wk_key"], sort=True):
        lun = g[(g["srv_wk"] >= 1985) & (g["srv_wk"] < 2815)]
        mar = g[g["srv_wk"] >= 4255]
        if len(lun) == 0 or len(mar) == 0:
            continue
        lunes_totales += 1
        lun_ok = lun[lun["sma"].notna() & lun["atr20"].notna() & (lun["atr20"] > 0)]
        if len(lun_ok) == 0:
            continue
        lunes_con_sma += 1
        trig = lun_ok[lun_ok["bid_close"] < lun_ok["sma"]]
        if len(trig) == 0:
            continue
        lunes_bajo_sma += 1
        e = trig.iloc[0]
        s = mar.iloc[0]
        atr = float(e["atr20"])
        # Bruto mid-to-mid, neto ask->bid real, adverso + 1 pt slippage extra, y con swap CFD (1 noche)
        pe_mid = 0.5 * (float(e["bid_close"]) + float(e["ask_close"]))
        ps_mid = 0.5 * (float(s["bid_close"]) + float(s["ask_close"]))
        pe_ask = float(e["ask_close"])
        ps_bid = float(s["bid_close"])
        dias_cal = max((pd.Timestamp(s["et_ts"]) - pd.Timestamp(e["et_ts"])).total_seconds() / 86400.0, 1.0)
        swap_r = costos.swap_overnight_r(pe_ask, atr, dias_cal)
        bruto = (ps_mid - pe_mid) / atr
        r_neto = (ps_bid - pe_ask) / atr
        r_adv = (ps_bid - pe_ask - 2.0) / atr  # +2 pts slippage adicional
        r_swap = r_neto - swap_r
        ops.append(dict(
            fecha_ent=int(e["dia_ny"]), fecha_sal=int(s["dia_ny"]),
            bruto=bruto, R=r_neto, R_adv=r_adv, R_swap=r_swap,
            spread_pts=float(e["ask_close"] - e["bid_close"]), dias_cal=dias_cal,
        ))

    ops_df = pd.DataFrame(ops)
    all_m = pd.Index(sorted(np.unique(df["dia_ny"].to_numpy() // 100)))
    res = dict(
        sma_n=sma_n,
        lunes_desc_totales=lunes_totales,
        lunes_con_sma_valido=lunes_con_sma,
        lunes_bajo_sma=lunes_bajo_sma,
        neto_sin_swap=_metricas_ops(ops_df, "R", all_m),
        neto_adverso=_metricas_ops(ops_df, "R_adv", all_m),
        neto_con_swap_cfd=_metricas_ops(ops_df, "R_swap", all_m),
    )
    del df
    gc.collect()
    return res, ops_df


def medir_ibs_jp225_duk(atr_min: int = 20, umbral: float = 0.30) -> tuple[dict[str, Any], pd.DataFrame]:
    """ATH Internal Bar Strength JP225 exacto en JPNIDXJPY_m1.parquet (M5, 77 barras, 15:25 JST, solo DESC)."""
    df = pd.read_parquet(
        DUK_DEV / "JPNIDXJPY" / "JPNIDXJPY_m1.parquet",
        columns=["time_utc_ns", "bid_open", "bid_high", "bid_low", "bid_close", "ask_close"],
    )
    ts_utc = pd.to_datetime(df["time_utc_ns"], unit="ns", utc=True)
    ts_ny = ts_utc.dt.tz_convert("America/New_York")
    dia_ny = (ts_ny.dt.year * 10000 + ts_ny.dt.month * 100 + ts_ny.dt.day).to_numpy(np.int64)
    blq_map = {int(x): holdout.a5_bloque(int(x)) for x in np.unique(dia_ny)}
    ok = np.array([blq_map[int(x)] == "DESC" and int(x) < 20261001 for x in dia_ny], bool)
    df = df.loc[ok].copy()
    df["ts_utc"] = ts_utc[ok].to_numpy()
    df["dia_ny"] = dia_ny[ok]

    # Resample a M5 (label='left' = openTime, cerrado al terminar los 5 min)
    df = df.set_index("ts_utc")
    m5 = df.resample("5min", label="left", closed="left").agg(
        h=("bid_high", "max"), l=("bid_low", "min"), c=("bid_close", "last"),
        ask=("ask_close", "last"), dia_ny=("dia_ny", "last"),
    ).dropna(subset=["c", "ask"])

    # Tramo contiguo DESC en M5 (salto > 4 dias = corte de tramo)
    dt_gap = m5.index.to_series().diff().dt.total_seconds().fillna(9e9).to_numpy()
    m5["tramo"] = np.cumsum(dt_gap > 4 * 86400)

    # priceRange(highest/lowest, 77) sobre M5 dentro de cada tramo
    m5["hi77"] = m5.groupby("tramo")["h"].transform(lambda s: s.rolling(77, min_periods=50).max())
    m5["lo77"] = m5.groupby("tramo")["l"].transform(lambda s: s.rolling(77, min_periods=50).min())
    m5["ibs"] = np.where(m5["hi77"] > m5["lo77"], (m5["c"] - m5["lo77"]) / (m5["hi77"] - m5["lo77"]), np.nan)

    # Minuto JST del openTime de la barra M5: (ts_utc + 9h) % 86400 / 60 in [915, 925) -> 15:15 o 15:20 JST
    ts_jst = m5.index.tz_convert("Asia/Tokyo")
    jst_min = (ts_jst.hour * 60 + ts_jst.minute).to_numpy()
    dia_jst = (ts_jst.year * 10000 + ts_jst.month * 100 + ts_jst.day).to_numpy(np.int64)
    m5["dia_jst"] = dia_jst
    m5["jst_min"] = jst_min

    # ATR20 D1 (por dia JST dentro de cada tramo DESC)
    d1 = m5.groupby(["tramo", "dia_jst"], sort=True).agg(h=("h", "max"), l=("l", "min"), c=("c", "last")).reset_index()
    d1["tr"] = np.maximum(d1["h"] - d1["l"], np.maximum((d1["h"] - d1["c"].shift(1)).abs(), (d1["l"] - d1["c"].shift(1)).abs()))
    d1.loc[d1["tramo"] != d1["tramo"].shift(1), "tr"] = d1["h"] - d1["l"]
    d1["atr20"] = d1.groupby("tramo")["tr"].transform(lambda s: s.rolling(20, min_periods=atr_min).mean().shift(1))
    atr_map = d1.set_index(["tramo", "dia_jst"])["atr20"]

    # Una revision por sesion JST: ultima barra con jst_min in [915, 925) (barra 15:20 JST -> cierra 15:25 JST)
    checks = m5[(m5["jst_min"] >= 915) & (m5["jst_min"] < 925)].groupby(["tramo", "dia_jst"], sort=True).last().reset_index()
    checks["atr20"] = [atr_map.get((int(r.tramo), int(r.dia_jst)), np.nan) for r in checks.itertuples(index=False)]

    ops = []
    for tramo, g in checks.groupby("tramo", sort=True):
        abierto = None
        for r in g.itertuples(index=False):
            if not np.isfinite(r.ibs):
                continue
            if abierto is None:
                if r.ibs < umbral and np.isfinite(r.atr20) and r.atr20 > 0:
                    abierto = r
            else:
                if r.ibs > 0.50:
                    atr = float(abierto.atr20)
                    pe_ask = float(abierto.ask)
                    ps_bid = float(r.c)
                    pe_mid = 0.5 * (float(abierto.c) + pe_ask)
                    ps_mid = 0.5 * (ps_bid + float(r.ask))
                    d_ent = pd.Timestamp(str(int(abierto.dia_jst)))
                    d_sal = pd.Timestamp(str(int(r.dia_jst)))
                    dias_cal = max((d_sal - d_ent).days, 1)
                    swap_r = costos.swap_overnight_r(pe_ask, atr, dias_cal)
                    bruto = (ps_mid - pe_mid) / atr
                    r_neto = (ps_bid - pe_ask) / atr
                    r_adv = (ps_bid - pe_ask - 10.0) / atr  # +10 pts JPY extra
                    ops.append(dict(
                        fecha_ent=int(abierto.dia_ny), fecha_sal=int(r.dia_ny),
                        bruto=bruto, R=r_neto, R_adv=r_adv, R_swap=r_neto - swap_r,
                        dias_cal=dias_cal,
                    ))
                    abierto = None
        # Nota: posicion abierta al fin del tramo DESC queda censurada (nunca lee REP/HOLDOUT!)

    ops_df = pd.DataFrame(ops)
    all_m = pd.Index(sorted(np.unique(df["dia_ny"].to_numpy() // 100)))
    res = dict(
        umbral=umbral,
        atr_min=atr_min,
        sesiones_check=int(len(checks)),
        sesiones_con_atr=int(checks["atr20"].notna().sum()),
        neto_sin_swap=_metricas_ops(ops_df, "R", all_m),
        neto_adverso=_metricas_ops(ops_df, "R_adv", all_m),
        neto_con_swap_cfd=_metricas_ops(ops_df, "R_swap", all_m),
    )
    del df, m5
    gc.collect()
    return res, ops_df


def medir_ibs_basket_cme() -> dict[str, Any]:
    """ATH IBS Index Basket (4 indices: NQ<0.10, YM<0.20, ES<0.20, NKD<0.30 -> >0.50) en futuros CME (2006-2026-09, DESC)."""
    specs = [("NQ", 0.10, "us"), ("YM", 0.20, "us"), ("ES", 0.20, "us"), ("NKD", 0.30, "jp")]
    por_sym = {}
    todas = []
    all_months_set: set[int] = set()

    for sym, umb, region in specs:
        M = Q.cargar(sym, ("DESC",))
        all_months_set.update((M.ses // 100).tolist())
        inst = Q.MICRO.get(sym, sym)
        fric_b = costos.friccion_rt_puntos(inst, "base")
        fric_a = costos.friccion_rt_puntos(inst, "adverso")

        # Calcular IBS y precio de cierre en el minuto exacto de check
        if region == "us":
            # 09:30-15:50 NY range, cierre 15:55 NY
            h, l = M.rango(570, 955)
            c_chk = M.primera(M.O, 955, 5)
        else:
            # NKD: sesion Tokio (~19:00 a 01:25/02:25 NY -> usamos rango [-300, 150) y check en 01:25/02:25 NY segun DST)
            # Detectamos DST NY por mes/fecha: en verano NY (EDT) 15:25 JST = 02:25 NY (min 145); invierno (EST) = 01:25 NY (min 85)
            ts_ny = pd.to_datetime(M.ses.astype(str), format="%Y%m%d").tz_localize("America/New_York")
            es_dst = np.array([bool(t.dst()) for t in ts_ny], bool)
            c_chk = np.where(es_dst, M.primera(M.O, 145, 10), M.primera(M.O, 85, 10))
            h_est, l_est = M.rango(-300, 85)
            h_edt, l_edt = M.rango(-240, 145)
            h = np.where(es_dst, h_edt, h_est)
            l = np.where(es_dst, l_edt, l_est)

        with np.errstate(invalid="ignore", divide="ignore"):
            ibs = np.where(h > l, (c_chk - l) / (h - l), np.nan)
        tr = np.where(h > l, h - l, np.nan)
        tramo = _tramos_desc(M.ses)
        # ATR20 causal dentro de cada tramo contiguo DESC (excluyendo empalmes)
        tr_clean = np.where(M.empalme, np.nan, tr)
        atr20 = pd.Series(tr_clean).groupby(tramo).transform(lambda s: s.rolling(20, min_periods=10).mean().shift(1)).to_numpy(float)

        ops = []
        for tr_id in np.unique(tramo):
            ixs = np.flatnonzero(tramo == tr_id)
            abierto = None
            for i in ixs:
                # Si hay empalme mientras estamos abiertos, censurar trade para no contaminar precio
                if abierto is not None and M.empalme[i]:
                    abierto = None
                    continue
                if not (np.isfinite(ibs[i]) and np.isfinite(c_chk[i])):
                    continue
                if abierto is None:
                    if not M.empalme[i] and ibs[i] < umb and np.isfinite(atr20[i]) and atr20[i] > 0:
                        abierto = (i, float(c_chk[i]), float(atr20[i]), int(M.ses[i]))
                else:
                    if ibs[i] > 0.50:
                        i0, pe, atr, f0 = abierto
                        ps = float(c_chk[i])
                        d_cal = max((pd.Timestamp(str(int(M.ses[i]))) - pd.Timestamp(str(f0))).days, 1)
                        br = (ps - pe) / atr
                        ops.append(dict(
                            mercado=sym, fecha_ent=f0, fecha_sal=int(M.ses[i]),
                            bruto=br, R=br - fric_b / atr, R_adv=br - fric_a / atr, dias_cal=d_cal,
                        ))
                        abierto = None

        df_s = pd.DataFrame(ops)
        m_s = pd.Index(sorted(np.unique(M.ses // 100)))
        por_sym[sym] = dict(
            umbral=umb,
            neto=_metricas_ops(df_s, "R", m_s),
            adverso=_metricas_ops(df_s, "R_adv", m_s),
        )
        if len(df_s):
            todas.append(df_s)
        del M
        gc.collect()

    all_m = pd.Index(sorted(all_months_set))
    cat = pd.concat(todas, ignore_index=True) if todas else pd.DataFrame()
    # Canasta ATH: cada pata arriesga 1 R independiente (sumamos R por mes / 4 para escala 1 R cartera, y tambien sin dividir)
    cat_escala = cat.copy()
    if len(cat_escala):
        cat_escala["R_cartera"] = cat_escala["R"] / 4.0
        cat_escala["R_adv_cartera"] = cat_escala["R_adv"] / 4.0
    # Tambien version solo 3 indices US (sin NKD) para comparar si NKD aporta o resta
    cat_us3 = cat_escala[cat_escala["mercado"] != "NKD"].copy() if len(cat_escala) else pd.DataFrame()
    return dict(
        por_mercado=por_sym,
        canasta_4idx=_metricas_ops(cat_escala, "R_cartera", all_m),
        canasta_4idx_adv=_metricas_ops(cat_escala, "R_adv_cartera", all_m),
        canasta_3us_sin_nkd=_metricas_ops(cat_us3, "R_cartera", all_m),
    )


def main() -> int:
    print("=== 1. ATH Turnaround Tuesday DE40 (SMA40 exacto + SMA20 diagnostico) ===", flush=True)
    tt40, _ = medir_tt_dax(40)
    tt20, _ = medir_tt_dax(20)
    print("TT DE40 (SMA40):", json.dumps(tt40, indent=1, ensure_ascii=False))
    print("TT DE40 (SMA20 diag):", json.dumps(tt20, indent=1, ensure_ascii=False))

    print("\n=== 2. ATH IBS JP225 (JPNIDXJPY Dukascopy, umbral 0.30 exacto) ===", flush=True)
    jp20, _ = medir_ibs_jp225_duk(atr_min=20, umbral=0.30)
    jp10, _ = medir_ibs_jp225_duk(atr_min=10, umbral=0.30)
    print("IBS JP225 (ATR min 20):", json.dumps(jp20, indent=1, ensure_ascii=False))
    print("IBS JP225 (ATR min 10):", json.dumps(jp10, indent=1, ensure_ascii=False))

    print("\n=== 3. ATH IBS Index Basket (4 indices CME 2006-2026-09, DESC) ===", flush=True)
    bsk = medir_ibs_basket_cme()
    print("IBS Basket CME:", json.dumps(bsk, indent=1, ensure_ascii=False))

    out = dict(
        lote="ath_exactas_20261221",
        bloque="DESC",
        tt_de40_sma40=tt40,
        tt_de40_sma20_diag=tt20,
        ibs_jp225_duk_atr20=jp20,
        ibs_jp225_duk_atr10=jp10,
        ibs_basket_cme=bsk,
    )
    (DIR / "MEDIDAS.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
