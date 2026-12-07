"""Motor Unificado Intradia sin_overnight Enfocado en Retiros de Props (MOTOR_PROP_RETIROS).

Une las mejores materias primas de EdgeLab en un evaluador unico M1 K40/K43 + selector causal decorrelacionado:
1. PROP_GAP_CONT_RTH  (MNQ_RTH_Gap_ATR_Template)
2. PROP_GAP_FADE_RTH  (MNQ_RTH_Gap_ATR_Template cierre de brecha)
3. PROP_ORB30_STOP    (ORB 09:30-10:00 ET con stop ampliado >= 0.50*ATR20_prev)
4. PROP_NR7_STOP_RTH  (AlgoCloud ENTRY_VOL NR7 Shift=1 + STOP ATR simetrico)
5. PROP_C2VZ_GLOBEX   (F-C2VZ-GLOBEX-SESION-CME 18:00->09:30 ET)

Todo con friccion canonica K34 (`edgelab/costos.py`), tope `friccion_rt / stop <= 0.08`, cierre sin overnight,
prioridad conservadora SL > TP intrabarra y evaluacion en `cartera_lucid._sim_cuenta`.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from numba import njit

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT, ROOT / "tools"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from edgelab import costos  # noqa: E402
from edgelab.holdout import a5_bloque  # noqa: E402
from edgelab.research.m1_intradia import leer_m1nt8  # noqa: E402

INSTRUMENTOS_PROP: tuple[str, ...] = ("NQ", "ES", "YM", "RTY", "GC", "CL")
FAMILIAS_PROP: tuple[str, ...] = (
    "PROP_GAP_CONT_RTH",
    "PROP_GAP_FADE_RTH",
    "PROP_ORB30_STOP",
    "PROP_NR7_STOP_RTH",
    "PROP_C2VZ_GLOBEX",
)
CBOE_PATH = ROOT / "data/m1nt8/cboe_volatility_daily.parquet"


@njit(cache=False)
def _ejecutar_salida_k40(
    o: np.ndarray,
    h: np.ndarray,
    l: np.ndarray,
    c: np.ndarray,
    min_ses: np.ndarray,
    b_entry: int,
    b1: int,
    lado: int,
    p_en: float,
    sl_pts: float,
    tp_px: float,
    has_tp: bool,
    exit_min: int,
    check_tp_on_entry: bool,
) -> tuple[float, float]:
    """Ejecuta salida conservadora K40 (SL tiene prioridad sobre TP en misma vela; gap sale a open).
    Devuelve `(r_bruto, min_intradia_r)`.
    """
    if sl_pts <= 1e-12 or b_entry >= b1:
        return 0.0, 0.0
    sl_px = p_en - lado * sl_pts
    worst_r = 0.0

    # Vela de entrada: revisa SL (solo revisa TP si check_tp_on_entry=True)
    if lado == 1:
        w0 = (l[b_entry] - p_en) / sl_pts
        if w0 < worst_r:
            worst_r = w0
        if l[b_entry] <= sl_px:
            return -1.0, min(worst_r, -1.0)
        if check_tp_on_entry and has_tp and h[b_entry] >= tp_px:
            return (tp_px - p_en) / sl_pts, worst_r
    else:
        w0 = (p_en - h[b_entry]) / sl_pts
        if w0 < worst_r:
            worst_r = w0
        if h[b_entry] >= sl_px:
            return -1.0, min(worst_r, -1.0)
        if check_tp_on_entry and has_tp and l[b_entry] <= tp_px:
            return (p_en - tp_px) / sl_pts, worst_r

    if min_ses[b_entry] >= exit_min:
        r_eod = lado * (c[b_entry] - p_en) / sl_pts
        return r_eod, min(worst_r, r_eod)

    for j in range(b_entry + 1, b1):
        if min_ses[j] >= exit_min:
            r_eod = lado * (o[j] - p_en) / sl_pts
            return r_eod, min(worst_r, r_eod)
        if lado == 1:
            # Gap past SL
            if o[j] <= sl_px:
                r_gap = (o[j] - p_en) / sl_pts
                return r_gap, min(worst_r, r_gap)
            wj = (l[j] - p_en) / sl_pts
            if wj < worst_r:
                worst_r = wj
            # SL wins if both inside same bar
            if l[j] <= sl_px:
                return -1.0, min(worst_r, -1.0)
            if has_tp and h[j] >= tp_px:
                return (tp_px - p_en) / sl_pts, worst_r
        else:
            if o[j] >= sl_px:
                r_gap = (p_en - o[j]) / sl_pts
                return r_gap, min(worst_r, r_gap)
            wj = (p_en - h[j]) / sl_pts
            if wj < worst_r:
                worst_r = wj
            if h[j] >= sl_px:
                return -1.0, min(worst_r, -1.0)
            if has_tp and l[j] <= tp_px:
                return (p_en - tp_px) / sl_pts, worst_r

    # Fin de sesion antes de exit_min (ej. cierre temprano festivo)
    r_last = lado * (c[b1 - 1] - p_en) / sl_pts
    return r_last, min(worst_r, r_last)


@njit(cache=False)
def _eval_5_reglas_inst(
    o: np.ndarray,
    h: np.ndarray,
    l: np.ndarray,
    c: np.ndarray,
    min_ses: np.ndarray,
    ses_start: np.ndarray,
    ses_end: np.ndarray,
    atr20_prev: np.ndarray,
    nr7_prev: np.ndarray,
    prev_rth_close: np.ndarray,
    vix9d_lt_vix_prev: np.ndarray,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Evalua las 5 reglas ortogonales sobre todas las sesiones CME de un instrumento.
    Devuelve `(tr_flag, r_bruto, sl_pts, min_intra_r)` de shape `(n_ses, 5)`.
    """
    n_ses = len(ses_start)
    tr_flag = np.zeros((n_ses, 5), dtype=np.int8)
    r_br = np.zeros((n_ses, 5), dtype=np.float64)
    sl_out = np.zeros((n_ses, 5), dtype=np.float64)
    min_r = np.zeros((n_ses, 5), dtype=np.float64)

    for s in range(n_ses):
        atr = atr20_prev[s]
        if not np.isfinite(atr) or atr <= 1e-9:
            continue
        b0 = ses_start[s]
        b1 = ses_end[s]
        if b1 - b0 < 10:
            continue

        # Localizar primera barra >= 09:30 (930), 09:31 (931), y rango 09:30-10:00 (930..959)
        b_930 = -1
        b_931 = -1
        h30 = -1e18
        l30 = 1e18
        n_r30 = 0
        for i in range(b0, b1):
            ms = min_ses[i]
            if b_930 == -1 and ms >= 930 and ms <= 940:
                b_930 = i
            if b_931 == -1 and ms >= 931 and ms <= 945:
                b_931 = i
            if 930 <= ms < 960:
                if h[i] > h30:
                    h30 = h[i]
                if l[i] < l30:
                    l30 = l[i]
                n_r30 += 1

        # 0 & 1: PROP_GAP_CONT_RTH y PROP_GAP_FADE_RTH
        pc = prev_rth_close[s]
        if b_930 != -1 and b_931 != -1 and np.isfinite(pc) and min_ses[b_931] < 1350:
            gap = o[b_930] - pc
            agap = abs(gap)
            sl_g = 0.75 * atr
            if agap > 0.35 * atr:
                lado_c = 1 if gap > 0.0 else -1
                p_en = o[b_931]
                tp_px = p_en + lado_c * (1.50 * atr)
                rb, mr = _ejecutar_salida_k40(o, h, l, c, min_ses, b_931, b1, lado_c, p_en, sl_g, tp_px, True, 1360, True)
                tr_flag[s, 0] = 1
                r_br[s, 0] = rb
                sl_out[s, 0] = sl_g
                min_r[s, 0] = mr
            if agap > 0.45 * atr:
                lado_f = -1 if gap > 0.0 else 1
                p_en = o[b_931]
                rb, mr = _ejecutar_salida_k40(o, h, l, c, min_ses, b_931, b1, lado_f, p_en, sl_g, pc, True, 1360, True)
                tr_flag[s, 1] = 1
                r_br[s, 1] = rb
                sl_out[s, 1] = sl_g
                min_r[s, 1] = mr

        # 2: PROP_ORB30_STOP (10:00-14:30 ET)
        if n_r30 >= 10 and h30 > l30:
            sl_o = max(h30 - l30, 0.50 * atr)
            for i in range(b0, b1):
                ms = min_ses[i]
                if ms < 960 or ms > 1230:
                    continue
                hit_u = h[i] >= h30
                hit_d = l[i] <= l30
                if hit_u and hit_d:
                    break  # barra ambigua
                if hit_u:
                    p_en = o[i] if o[i] >= h30 else h30
                    rb, mr = _ejecutar_salida_k40(o, h, l, c, min_ses, i, b1, 1, p_en, sl_o, p_en + 2.0 * sl_o, True, 1360, False)
                    tr_flag[s, 2] = 1; r_br[s, 2] = rb; sl_out[s, 2] = sl_o; min_r[s, 2] = mr
                    break
                if hit_d:
                    p_en = o[i] if o[i] <= l30 else l30
                    rb, mr = _ejecutar_salida_k40(o, h, l, c, min_ses, i, b1, -1, p_en, sl_o, p_en - 2.0 * sl_o, True, 1360, False)
                    tr_flag[s, 2] = 1; r_br[s, 2] = rb; sl_out[s, 2] = sl_o; min_r[s, 2] = mr
                    break

        # 3: PROP_NR7_STOP_RTH (09:35-14:30 ET)
        if nr7_prev[s] == 1 and b_930 != -1:
            up = o[b_930] + 0.30 * atr
            lo = o[b_930] - 0.30 * atr
            sl_n = 0.75 * atr
            for i in range(b0, b1):
                ms = min_ses[i]
                if ms < 935 or ms > 1230:
                    continue
                hit_u = h[i] >= up
                hit_d = l[i] <= lo
                if hit_u and hit_d:
                    break
                if hit_u:
                    p_en = o[i] if o[i] >= up else up
                    rb, mr = _ejecutar_salida_k40(o, h, l, c, min_ses, i, b1, 1, p_en, sl_n, p_en + 2.0 * sl_n, True, 1360, False)
                    tr_flag[s, 3] = 1; r_br[s, 3] = rb; sl_out[s, 3] = sl_n; min_r[s, 3] = mr
                    break
                if hit_d:
                    p_en = o[i] if o[i] <= lo else lo
                    rb, mr = _ejecutar_salida_k40(o, h, l, c, min_ses, i, b1, -1, p_en, sl_n, p_en - 2.0 * sl_n, True, 1360, False)
                    tr_flag[s, 3] = 1; r_br[s, 3] = rb; sl_out[s, 3] = sl_n; min_r[s, 3] = mr
                    break

        # 4: PROP_C2VZ_GLOBEX (18:00->09:30 ET)
        if vix9d_lt_vix_prev[s] == 1:
            b_glx = -1
            for i in range(b0, b1):
                if min_ses[i] <= 30:
                    b_glx = i
                    break
                if min_ses[i] > 30:
                    break
            if b_glx != -1 and b_930 != -1 and b_glx < b_930:
                sl_v = 0.50 * atr
                p_en = o[b_glx]
                rb, mr = _ejecutar_salida_k40(o, h, l, c, min_ses, b_glx, b1, 1, p_en, sl_v, 0.0, False, 930, False)
                tr_flag[s, 4] = 1; r_br[s, 4] = rb; sl_out[s, 4] = sl_v; min_r[s, 4] = mr

    return tr_flag, r_br, sl_out, min_r


def evaluar_celdas_prop_m1(
    df_m1: pd.DataFrame,
    inst: str,
    cboe_df: pd.DataFrame | None = None,
) -> dict[str, dict]:
    """Evalua las 5 reglas ortogonales sobre `df_m1` (indice NY naive < 2026-10-01) con friccion K34."""
    if df_m1.empty:
        return {}
    ny = df_m1.index
    ses_dt = (ny + pd.Timedelta(hours=6)).normalize()
    ses_int = ses_dt.strftime("%Y%m%d").to_numpy(dtype=np.int64)
    min_ses = (((ny.hour - 18) % 24) * 60 + ny.minute).to_numpy(dtype=np.int64)

    o = df_m1["o"].to_numpy(dtype=np.float64)
    h = df_m1["h"].to_numpy(dtype=np.float64)
    l = df_m1["l"].to_numpy(dtype=np.float64)
    c = df_m1["c"].to_numpy(dtype=np.float64)

    # Rangos por sesion contigua
    changes = np.flatnonzero(np.diff(ses_int) != 0) + 1
    ses_start = np.r_[0, changes].astype(np.int64)
    ses_end = np.r_[changes, len(ses_int)].astype(np.int64)
    ses_ids = ses_int[ses_start]
    ses_dates = pd.to_datetime(ses_ids.astype(str), format="%Y%m%d")
    n_ses = len(ses_ids)

    ses_rng = np.empty(n_ses, dtype=np.float64)
    rth_cl = np.full(n_ses, np.nan, dtype=np.float64)
    for s in range(n_ses):
        b0, b1 = ses_start[s], ses_end[s]
        ses_rng[s] = float(np.max(h[b0:b1]) - np.min(l[b0:b1]))
        # ultima barra RTH <= 1320 (16:00 ET)
        idx_rth = np.flatnonzero((min_ses[b0:b1] >= 930) & (min_ses[b0:b1] <= 1320))
        if len(idx_rth):
            rth_cl[s] = c[b0 + int(idx_rth[-1])]

    # Causales estrictos desde <= s-1
    s_rng_pd = pd.Series(ses_rng)
    atr20_prev = s_rng_pd.rolling(20, min_periods=20).mean().shift(1).to_numpy(dtype=np.float64)
    min7_prev = s_rng_pd.rolling(7, min_periods=7).min().shift(1).to_numpy(dtype=np.float64)
    prev_rng = s_rng_pd.shift(1).to_numpy(dtype=np.float64)
    nr7_prev = (np.isfinite(min7_prev) & (prev_rng <= min7_prev + 1e-12)).astype(np.int8)
    prev_rth_close = pd.Series(rth_cl).ffill().shift(1).to_numpy(dtype=np.float64)

    if cboe_df is not None and not cboe_df.empty:
        cb = cboe_df.copy()
        cb.index = pd.to_datetime(cb.index).tz_localize(None).normalize()
        reg = (cb["vix9d_prev_close"] < cb["vix_prev_close"]).reindex(ses_dates, fill_value=False).to_numpy(dtype=np.int8)
    else:
        reg = np.zeros(n_ses, dtype=np.int8)

    tr_flag, r_br, sl_out, min_r = _eval_5_reglas_inst(
        o, h, l, c, min_ses, ses_start, ses_end, atr20_prev, nr7_prev, prev_rth_close, reg
    )

    with costos.estimados_permitidos("MOTOR_PROP_RETIROS: spread estimado CL K33"):
        fric_pts = float(costos.friccion_rt_puntos(inst, "base"))

    out: dict[str, dict] = {}
    for fi, fam in enumerate(FAMILIAS_PROP):
        cid = f"{fam}__{inst}"
        msk = tr_flag[:, fi] == 1
        sl_tr = sl_out[msk, fi]
        rb_tr = r_br[msk, fi]
        mr_tr = min_r[msk, fi]
        rn_tr = rb_tr - (fric_pts / np.clip(sl_tr, 1e-9, None))
        mn_tr = mr_tr - (fric_pts / np.clip(sl_tr, 1e-9, None))

        s_r_net = pd.Series(0.0, index=ses_dates)
        s_r_br = pd.Series(0.0, index=ses_dates)
        s_min_r = pd.Series(0.0, index=ses_dates)
        tr_dates = ses_dates[msk]
        if len(tr_dates):
            s_r_net.loc[tr_dates] = rn_tr
            s_r_br.loc[tr_dates] = rb_tr
            s_min_r.loc[tr_dates] = mn_tr

        fric_r_med = float(np.median(fric_pts / np.clip(sl_tr, 1e-9, None))) if len(sl_tr) else 99.0
        out[cid] = {
            "celda": cid,
            "familia": fam,
            "inst": inst,
            "n_ops": int(msk.sum()),
            "fric_pts": round(fric_pts, 6),
            "fric_r_med": round(fric_r_med, 4),
            "s_r_net": s_r_net,
            "s_r_br": s_r_br,
            "s_min_r": s_min_r,
            "tr_dates": tr_dates,
            "tr_r_net": rn_tr,
            "tr_sl_pts": sl_tr,
        }
    return out


def construir_panel_prop_m1(
    instrumentos: tuple[str, ...] = INSTRUMENTOS_PROP,
    fecha_ini: str = "2008-01-01",
    fecha_fin: str = "2026-09-29",
) -> dict:
    """Carga M1 real de todos los instrumentos y arma panel alineado de retornos R netos diarios."""
    cboe_df = pd.read_parquet(CBOE_PATH) if CBOE_PATH.exists() else None
    celdas: dict[str, dict] = {}
    for inst in instrumentos:
        pq = ROOT / "data/m1nt8" / f"{inst}_M1_nonadj_utc.parquet"
        df_m1 = leer_m1nt8(pq)
        df_m1 = df_m1.loc[(df_m1.index >= fecha_ini) & (df_m1.index < "2026-10-01")]
        celdas.update(evaluar_celdas_prop_m1(df_m1, inst, cboe_df))

    idx_all = pd.DatetimeIndex(sorted({d for c in celdas.values() for d in c["s_r_net"].index if d <= pd.Timestamp(fecha_fin)}))
    panel_net = pd.DataFrame({cid: c["s_r_net"].reindex(idx_all, fill_value=0.0) for cid, c in celdas.items()}, index=idx_all)
    panel_br = pd.DataFrame({cid: c["s_r_br"].reindex(idx_all, fill_value=0.0) for cid, c in celdas.items()}, index=idx_all)
    panel_min = pd.DataFrame({cid: c["s_min_r"].reindex(idx_all, fill_value=0.0) for cid, c in celdas.items()}, index=idx_all)
    blq = pd.Series([a5_bloque(int(d.strftime("%Y%m%d"))) for d in idx_all], index=idx_all)

    return {
        "idx": idx_all,
        "blq": blq,
        "panel_net": panel_net,
        "panel_br": panel_br,
        "panel_min": panel_min,
        "celdas": celdas,
    }


def seleccionar_cartera_prop_causal(
    panel_is: pd.DataFrame,
    celdas_meta: dict[str, dict],
    max_fric_r: float = 0.08,
    min_ops: int = 60,
    min_t_is: float = 0.80,
    min_pct_anios: float = 0.50,
    max_corr_cart: float = 0.35,
    max_corr_pair: float = 0.55,
    max_por_inst: int = 2,
    max_por_fam: int = 3,
    k_max: int = 8,
) -> dict[str, float]:
    """Selector causal decorrelacionado optimizado para estabilidad mensual y bajo riesgo de prop."""
    if len(panel_is) < 120:
        return {}
    candidatos: list[tuple[float, str]] = []
    stds: dict[str, float] = {}
    for cid in sorted(panel_is.columns):
        meta = celdas_meta[cid]
        if meta["fric_r_med"] > max_fric_r:
            continue
        ser = panel_is[cid]
        n_tr = int((meta["tr_dates"] <= panel_is.index.max()).sum())
        if n_tr < min_ops:
            continue
        arr = ser.to_numpy(dtype=np.float64)
        sd = float(np.std(arr, ddof=1))
        if sd <= 1e-12:
            continue
        mu = float(np.mean(arr))
        t_stat = mu / (sd / math.sqrt(len(arr)))
        if t_stat < min_t_is:
            continue
        anios = ser.groupby(ser.index.year).sum()
        pct_an = float((anios > 0.0).mean()) if len(anios) else 0.0
        if pct_an < min_pct_anios:
            continue
        n_meses = max(1.0, len(arr) / 21.0)
        ops_mes = n_tr / n_meses
        sh = (mu / sd) * math.sqrt(252.0)
        peor_d = abs(float(np.min(arr)))
        score = sh * math.sqrt(min(ops_mes, 20.0)) / (1.0 + 0.5 * peor_d)
        candidatos.append((score, cid))
        stds[cid] = sd

    if not candidatos:
        return {}
    candidatos.sort(reverse=True)
    # Normalizados a igual desvío diario para medir correlación sin escala
    norm_df = pd.DataFrame({cid: panel_is[cid] / stds[cid] for _, cid in candidatos}, index=panel_is.index)

    elegidos: list[str] = []
    cnt_inst: dict[str, int] = {}
    cnt_fam: dict[str, int] = {}
    for _sc, cid in candidatos:
        if len(elegidos) >= k_max:
            break
        inst = celdas_meta[cid]["inst"]
        fam = celdas_meta[cid]["familia"]
        if cnt_inst.get(inst, 0) >= max_por_inst:
            continue
        if cnt_fam.get(fam, 0) >= max_por_fam:
            continue
        if elegidos:
            c_pair = max(abs(float(norm_df[cid].corr(norm_df[e]))) for e in elegidos)
            if not np.isfinite(c_pair) or c_pair > max_corr_pair:
                continue
            cart_cur = norm_df[elegidos].mean(axis=1)
            c_cart = abs(float(norm_df[cid].corr(cart_cur)))
            if not np.isfinite(c_cart) or c_cart > max_corr_cart:
                continue
        elegidos.append(cid)
        cnt_inst[inst] = cnt_inst.get(inst, 0) + 1
        cnt_fam[fam] = cnt_fam.get(fam, 0) + 1

    inv_w = {cid: 1.0 / stds[cid] for cid in elegidos}
    s_w = sum(inv_w.values())
    return {cid: round(w / s_w, 6) for cid, w in inv_w.items()} if s_w > 0 else {}


def correr_wf_motor_prop(
    panel: dict,
    origenes: tuple[int, ...] = tuple(range(2016, 2027)),
    n_placebos: int = 50,
    seed: int = 20261206,
) -> dict:
    """Walk-forward anual causal (entrena DESC < Y, evalua DESC+REP de ano Y; HOLDOUT NaN)."""
    idx = panel["idx"]
    blq = panel["blq"]
    p_net = panel["panel_net"]
    p_min = panel["panel_min"]
    celdas = panel["celdas"]

    mask_dr = blq.isin(["DESC", "REP"])
    mask_desc = blq == "DESC"

    wf_net = pd.Series(np.nan, index=idx, dtype=np.float64)
    wf_min = pd.Series(np.nan, index=idx, dtype=np.float64)
    hist: list[dict] = []

    for yr in origenes:
        tr_mask = (idx.year < yr) & mask_desc & (idx.year >= 2010)
        ev_mask = (idx.year == yr) & mask_dr
        if not ev_mask.any():
            continue
        w = seleccionar_cartera_prop_causal(p_net.loc[tr_mask], celdas)
        hist.append({"anio": yr, "n_reglas": len(w), "pesos": w})
        if w:
            sub_net = sum(wt * p_net.loc[ev_mask, cid] for cid, wt in w.items())
            sub_min = sum(wt * p_min.loc[ev_mask, cid] for cid, wt in w.items())
        else:
            sub_net = pd.Series(0.0, index=idx[ev_mask])
            sub_min = pd.Series(0.0, index=idx[ev_mask])
        wf_net.loc[ev_mask] = sub_net
        wf_min.loc[ev_mask] = sub_min

    # Placebos del proceso WF (inversion diaria aleatoria de signo)
    oos_valid = wf_net.notna()
    s_oos = wf_net.loc[oos_valid]
    sh_obs = float(s_oos.mean() / s_oos.std(ddof=1) * math.sqrt(252.0)) if float(s_oos.std(ddof=1)) > 1e-12 else 0.0

    rng = np.random.default_rng(seed)
    placebo_sh: list[float] = []
    for _ in range(n_placebos):
        flips = pd.Series(rng.choice((-1.0, 1.0), size=len(idx)), index=idx)
        p_flip = p_net.mul(flips, axis=0)
        wf_p = pd.Series(np.nan, index=idx, dtype=np.float64)
        for yr in origenes:
            tr_mask = (idx.year < yr) & mask_desc & (idx.year >= 2010)
            ev_mask = (idx.year == yr) & mask_dr
            if not ev_mask.any():
                continue
            w_p = seleccionar_cartera_prop_causal(p_flip.loc[tr_mask], celdas)
            if w_p:
                wf_p.loc[ev_mask] = sum(wt * p_flip.loc[ev_mask, cid] for cid, wt in w_p.items())
            else:
                wf_p.loc[ev_mask] = 0.0
        sp = wf_p.dropna()
        shp = float(sp.mean() / sp.std(ddof=1) * math.sqrt(252.0)) if float(sp.std(ddof=1)) > 1e-12 else 0.0
        placebo_sh.append(shp)

    p_placebo = float((1.0 + sum(1 for x in placebo_sh if x >= sh_obs)) / (1.0 + len(placebo_sh)))
    return {
        "wf_net_r": wf_net,
        "wf_min_r": wf_min,
        "historial_anual": hist,
        "sharpe_oos": round(sh_obs, 3),
        "p_placebo_wf": round(p_placebo, 4),
        "placebo_med_sh": round(float(np.median(placebo_sh)), 3) if placebo_sh else 0.0,
    }
