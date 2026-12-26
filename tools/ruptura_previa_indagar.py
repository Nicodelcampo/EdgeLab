#!/usr/bin/env python3
"""Indagación profunda del mecanismo de RUPTURA_PREVIA (PR #240) y mejoras estructurales.

Estrictamente DESC (`a5_bloque == 'DESC'`, < 2026-10-01). No lee REP, HOLDOUT ni TERMINAL.
Reloj real M1 NT8: la etiqueta es el INICIO del minuto (docs/incidents/RELOJ_M1_NT8_INICIO_2026-12-25.md).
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

from edgelab import costos
from edgelab.metasimu import confianza_v3 as V3
from edgelab.research import diagnostico_grilla as DG
from edgelab.research import lectura_dos_preguntas as L2P
from edgelab.sdk import disparadores as DI
from edgelab.sdk import fichas as FI
from edgelab.sdk import senales as Q

OUT_DIR = ROOT / "docs/research/ruptura_previa_mejora_20261225"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def _fmt_pct(x: float) -> str:
    return f"{100 * x:.1f}%" if np.isfinite(x) else "—"


def _stats_ops(df: pd.DataFrame, total_months: int | None = None, col_r: str = "R") -> dict[str, Any]:
    if len(df) == 0:
        return dict(n=0, ops_mes=0.0, bruto=0.0, costo=0.0, neto=0.0, t=0.0, r_mes=0.0, t_mes=0.0,
                    pct_mes_pos=0.0, wr=0.0, avg_win=0.0, avg_loss=0.0, max_dd=0.0, sin10=0.0, sh_anual=0.0)
    r = df[col_r].to_numpy(float)
    b = df["bruto"].to_numpy(float)
    c = df["costo"].to_numpy(float)
    n = len(r)
    sd = r.std(ddof=1) if n > 1 else 0.0
    t_op = float(r.mean() / (sd / math.sqrt(n))) if sd > 0 else 0.0

    # Daily & monthly aggregates
    ses_s = df.groupby("fecha")[col_r].sum().sort_index()
    eq = ses_s.cumsum()
    dd = float((eq - eq.cummax()).min()) if len(eq) else 0.0

    df_m = df.assign(mes=df["fecha"].astype(str).str[:6])
    m_s = df_m.groupby("mes")[col_r].sum()
    n_m = max(int(total_months or 0), len(m_s))
    arr_m = np.concatenate([m_s.to_numpy(float), np.zeros(n_m - len(m_s))])
    sd_m = arr_m.std(ddof=1) if n_m > 1 else 0.0
    t_m = float(arr_m.mean() / (sd_m / math.sqrt(n_m))) if sd_m > 0 else 0.0
    sh_a = float(arr_m.mean() / sd_m * math.sqrt(12.0)) if sd_m > 0 else 0.0

    # Sin 10 mejores días
    top10_idx = ses_s.nlargest(min(10, len(ses_s))).index
    sin10_df = df[~df["fecha"].isin(top10_idx)]
    sin10 = float(sin10_df[col_r].mean()) if len(sin10_df) else 0.0

    wins = r[r > 0]
    losses = r[r <= 0]
    return dict(
        n=int(n),
        ops_mes=round(n / n_m, 2) if n_m else 0.0,
        bruto=round(float(b.mean()), 4),
        costo=round(float(c.mean()), 4),
        neto=round(float(r.mean()), 4),
        t=round(t_op, 2),
        r_mes=round(float(arr_m.mean()), 3),
        t_mes=round(t_m, 2),
        pct_mes_pos=round(float((arr_m > 0).mean()), 3),
        wr=round(float((r > 0).mean()), 3),
        avg_win=round(float(wins.mean()), 3) if len(wins) else 0.0,
        avg_loss=round(float(losses.mean()), 3) if len(losses) else 0.0,
        max_dd=round(dd, 2),
        sin10=round(sin10, 4),
        sh_anual=round(sh_a, 3),
        meses=int(n_m),
    )


def _split_months(M: Q.Mercado, desde: int, hasta: int) -> int:
    s = M.ses[(M.ses >= desde) & (M.ses <= hasta)]
    return int(len(np.unique(s // 100)))


def _eval_ficha(M: Q.Mercado, ficha: dict[str, Any], desde: int = 20060101, hasta: int = 20260930,
                detalle: bool = True, solo_evento: bool = True) -> pd.DataFrame:
    df = FI.operar(M, ficha, detalle=detalle)
    df = df[(df["fecha"] >= desde) & (df["fecha"] <= hasta)].copy()
    if solo_evento:
        df = df[df["clase"] == "EVENTO"].copy()
    return df.reset_index(drop=True)


def _contexto_componentes(M: Q.Mercado, noche_thr: float = 0.1, memoria: int = 250) -> dict[str, np.ndarray]:
    """Descompone CONTEXTO_RUPTURA en sus 3 piezas causales exactas."""
    pct = lambda x: pd.Series(x).rolling(memoria, min_periods=60).rank(pct=True).to_numpy()
    n = len(M.ses)
    t = Q.COLUMNAS_MIN // 15
    C = pd.DataFrame(M.C).ffill(axis=1).to_numpy()[:, 14::15]
    e = pd.DataFrame(C.T).ewm(span=20, adjust=False).mean().to_numpy().T
    w = slice(62, 88)
    H = np.where(np.isfinite(M.H), M.H, -np.inf).reshape(n, t, 15).max(2)
    L = np.where(np.isfinite(M.L), M.L, np.inf).reshape(n, t, 15).min(2)
    ayer_pct = pct(M.previo(((H[:, w] >= e[:, w]) & (L[:, w] <= e[:, w])).sum(1)))
    cboe = Q._cboe()
    vix_pct = pct(Q._de_la_vispera(M, cboe["vix_close"].dropna().pct_change()))
    vix9d_ratio = Q._de_la_vispera(M, (cboe["vix9d_close"] / cboe["vix_close"]).dropna())
    u = Q.ancho_sesion(M)
    r_noche = (M.ultimo(570) - M.primera(M.O, Q.M0, 60)) / u
    # Extra causal pre-09:30 features
    rh_pre, rl_pre = M.rango(540, 555)
    pre_comp = (rh_pre - rl_pre) / u
    rh_on, rl_on = M.rango(Q.M0, 570)
    on_comp = (rh_on - rl_on) / u
    # Rango 08:30-09:30 (macro)
    rh_mac, rl_mac = M.rango(510, 570)
    mac_comp = (rh_mac - rl_mac) / u
    # IBS previo
    ibs_prev = M.previo(Q._ibs(M, "apertura_1555"))
    # Opciones SPY/QQQ (si existen fechas)
    opt = Q._opciones_diarias()
    skew_pct = Q._de_la_vispera(M, opt["skew25"].dropna().rolling(252, min_periods=126).rank(pct=True))
    pcr_pct = Q._de_la_vispera(M, opt["pcr_30"].dropna().rolling(252, min_periods=126).rank(pct=True))
    return dict(
        ayer_ok=(ayer_pct > 0.5),
        vix_ok=(vix_pct < 0.6),
        noche_L=(r_noche > noche_thr),
        noche_S=(r_noche < -noche_thr),
        ayer_pct=ayer_pct,
        vix_pct=vix_pct,
        vix9d_ratio=vix9d_ratio,
        r_noche=r_noche,
        pre_comp=pre_comp,
        on_comp=on_comp,
        mac_comp=mac_comp,
        ibs_prev=ibs_prev,
        skew_pct=skew_pct,
        pcr_pct=pcr_pct,
        valid=np.isfinite(ayer_pct) & np.isfinite(vix_pct) & np.isfinite(r_noche),
    )


def _simular_custom(
    M: Q.Mercado,
    mask_L: np.ndarray,
    mask_S: np.ndarray,
    valid_ctx: np.ndarray,
    *,
    ventana_ini: str = "09:30",
    ventana_fin: str = "15:55",
    antes: int = 30,
    rangos: int = 15,
    vela: int = 15,
    hasta: int = 330,
    salida_vwap: int = 2,
    vwap_rth: bool = False,
    veces: int = 1,
    disparos: int = 2,
    stop_atr: float = 0.15,
    stop_piso_fric_r: float | None = None,
    unidad_nombre: str = "sesion20",
    objetivo_r: float = 0.0,
    espera: int = 0,
    contrato: str = "micro",
    costo_modo: str = "fijo",
    be_trigger_r: float = 0.0,
    trail_atr_mult: float = 0.0,
    solo_frescas: bool = False,
    solo_preopen: bool = False,
) -> pd.DataFrame:
    """Simulador causal rápido alineado bit-a-bit a edgelab.sdk.fichas._dos_lados con extensiones limpias."""
    a, b = Q.minuto(ventana_ini), Q.minuto(ventana_fin)
    tol = 15
    n = len(M.ses)
    fila = np.arange(n)
    limpia = M.contigua & ~M.empalme & ~np.r_[False, M.empalme[:-1]]
    i0, i1 = M.col(a), M.col(b)
    abre = np.isfinite(M.O[:, i0:min(i0 + tol, i1) + 1])
    W_fin = np.isfinite(M.O[:, i1:i1 + tol + 1])
    fin = i1 + W_fin.argmax(1)
    hay = abre.any(1) & W_fin.any(1)
    px = M.O[fila, np.minimum(fin, M.O.shape[1] - 1)]
    if unidad_nombre == "iv":
        u = Q.movimiento_implicito(M)
    elif unidad_nombre == "tr20":
        u = M.S.atr.to_numpy(float)
    else:
        u = Q.ancho_sesion(M)
    val = limpia & hay & np.isfinite(u) & (u > 0) & valid_ctx

    inst = M.sym if contrato == "mini" else Q.MICRO.get(M.sym, M.sym)
    w = int(fin.max()) + 1
    O, H, L, C = (X[:, :w] for X in (M.O, M.H, M.L, M.C))
    V = M.V[:, :w] if M.V is not None else np.full(O.shape, np.nan)

    # Disparo con ruptura_rango
    D, X = DI.ruptura_rango(
        DI.Sesion(O, H, L, C, V, i0, u),
        rangos=rangos, vela=vela, hasta=hasta, salida_vwap=salida_vwap, antes=antes, veces=veces,
    )
    if vwap_rth and salida_vwap > 0:
        # Re-anclar VWAP estrictamente en ventana_ini (i0), sin acumular volumen pre-apertura
        k_bars = (w - i0) // vela
        bs = slice(i0, i0 + k_bars * vela)
        q_fn = lambda A: A[:, bs].reshape(n, k_bars, vela)
        lle = DI._llenar(C)
        cb = lle[:, i0 + vela - 1:i0 + k_bars * vela:vela]
        hb = np.fmax(np.where(np.isfinite(q_fn(H)), q_fn(H), -np.inf).max(2), cb)
        lb = np.fmin(np.where(np.isfinite(q_fn(L)), q_fn(L), np.inf).min(2), cb)
        vb = np.nansum(q_fn(V), 2)
        col_b = i0 + vela * (np.arange(k_bars) + 1) - 1
        with np.errstate(invalid="ignore"):
            y = np.sign(cb - np.cumsum((hb + lb + cb) / 3.0 * vb, 1) / np.maximum(np.cumsum(vb, 1), 1.0))
        z = y.copy()
        for off in range(1, salida_vwap):
            z[:, off:] = np.where(y[:, :-off] == z[:, off:], z[:, off:], 0)
            z[:, :off] = 0
        X = np.zeros_like(D)
        X[:, col_b] = np.nan_to_num(z).astype(np.int8)

    if solo_frescas:
        D = D.copy()
        D[:, :i0 + 1] = 0
    if solo_preopen:
        D = D.copy()
        D[:, i0 + 1:] = 0

    Y = np.where(((D > 0) & mask_L[:, None]) | ((D < 0) & mask_S[:, None]), D, 0).astype(np.int8)

    # Cost-aware stop floor: garantizar costo base <= stop_piso_fric_r R
    u_eff = u.copy()
    if stop_piso_fric_r is not None and stop_atr > 0:
        c_base_pts = float(FI.costo_puntos(inst, "base"))
        min_riesgo_pts = c_base_pts / float(stop_piso_fric_r)
        min_u = min_riesgo_pts / float(stop_atr)
        u_eff = np.maximum(u_eff, min_u)

    hasta_col = i0 + hasta if hasta else w
    if be_trigger_r <= 0 and trail_atr_mult <= 0:
        x = DI.ejecutar_dos_lados(
            Y, X, np.ascontiguousarray(O), np.ascontiguousarray(H), np.ascontiguousarray(L),
            u_eff, i0, hasta_col, fin.astype(np.int64), px, val,
            float(stop_atr), float(objetivo_r), int(disparos), int(espera),
        )
        if len(x) == 0:
            return pd.DataFrame(columns=["fecha", "mercado", "lado", "m_ent", "m_sal", "p_ent", "p_sal", "riesgo_pts", "bruto", "costo", "R", "R_adv", "stop"])
        ii = x[:, 0].astype(int)
        rg = x[:, 6]
        me = x[:, 1].astype(int) + Q.M0
        ms = x[:, 2].astype(int) + Q.M0
        c1, c2 = (FI.costo_puntos(inst, k, *((me, ms) if costo_modo == "hora" else (None, None))) for k in ("base", "adverso"))
        bruto = x[:, 3] * (x[:, 5] - x[:, 4]) / rg
        return pd.DataFrame(dict(
            fecha=M.ses[ii], mercado=M.sym, lado=x[:, 3], m_ent=me, m_sal=ms,
            p_ent=x[:, 4], p_sal=x[:, 5], riesgo_pts=rg, bruto=bruto,
            costo=c1 / rg, R=bruto - c1 / rg, R_adv=bruto - c2 / rg, stop=x[:, 7],
        ))

    # Simulación con breakeven / trailing (causal, barra a barra)
    rows = []
    for i in range(n):
        if not val[i]:
            continue
        j, k = i0, 0
        fi = int(fin[i])
        while j < min(hasta_col, fi) and k < disparos:
            if Y[i, j] == 0:
                j += 1
                continue
            g = float(Y[i, j])
            e = j + 1 + espera
            while e < fi and not np.isfinite(O[i, e]):
                e += 1
            if e >= fi or e > j + espera + 15:
                j += 1
                continue
            pe = float(O[i, e])
            rg = float(stop_atr * u_eff[i])
            sp = pe - g * rg
            tp = pe + g * objetivo_r * rg if objetivo_r > 0 else 0.0
            sale, xm, toca, abierto, pide = float(px[i]), fi, 0.0, True, False
            peak = pe
            for m in range(e, fi):
                if m > e and X[i, m - 1] == -g:
                    pide = True
                if not np.isfinite(L[i, m]):
                    continue
                if pide:
                    sale = float(O[i, m])
                    xm = m
                    break
                adv_px = float(L[i, m]) if g > 0 else float(H[i, m])
                fav_px = float(H[i, m]) if g > 0 else float(L[i, m])
                if g * (adv_px - sp) <= 1e-9 * rg:
                    sale = float(O[i, m]) if (m > e and g * (float(O[i, m]) - sp) < 0) else sp
                    xm = m
                    toca = 1.0
                    abierto = False
                    break
                if objetivo_r > 0 and g * (fav_px - tp) > 1e-9 * rg:
                    sale = tp
                    xm = m
                    abierto = False
                    break
                # Actualizar trailing / breakeven al CIERRE de barra m (efectivo m+1)
                if g * (fav_px - peak) > 0:
                    peak = fav_px
                if be_trigger_r > 0 and g * (peak - pe) >= be_trigger_r * rg:
                    new_sp = pe
                    if g * (new_sp - sp) > 0:
                        sp = new_sp
                if trail_atr_mult > 0:
                    new_sp = peak - g * trail_atr_mult * float(u[i])
                    if g * (new_sp - sp) > 0:
                        sp = new_sp
            rows.append((i, e, xm, g, pe, sale, rg, toca))
            k += 1
            j = max(xm - 1 if abierto else xm, j + 1)
    if not rows:
        return pd.DataFrame(columns=["fecha", "mercado", "lado", "m_ent", "m_sal", "p_ent", "p_sal", "riesgo_pts", "bruto", "costo", "R", "R_adv", "stop"])
    arr = np.asarray(rows, float)
    ii = arr[:, 0].astype(int)
    rg = arr[:, 6]
    me = arr[:, 1].astype(int) + Q.M0
    ms = arr[:, 2].astype(int) + Q.M0
    c1, c2 = (FI.costo_puntos(inst, k, *((me, ms) if costo_modo == "hora" else (None, None))) for k in ("base", "adverso"))
    bruto = arr[:, 3] * (arr[:, 5] - arr[:, 4]) / rg
    return pd.DataFrame(dict(
        fecha=M.ses[ii], mercado=M.sym, lado=arr[:, 3], m_ent=me, m_sal=ms,
        p_ent=arr[:, 4], p_sal=arr[:, 5], riesgo_pts=rg, bruto=bruto,
        costo=c1 / rg, R=bruto - c1 / rg, R_adv=bruto - c2 / rg, stop=arr[:, 7],
    ))


def _placebo_fechas(M: Q.Mercado, mask_L: np.ndarray, mask_S: np.ndarray, valid_ctx: np.ndarray,
                    kw: dict[str, Any], real_neto: float, desde: int, hasta: int, n_shifts: int = 80) -> dict[str, Any]:
    """Placebo de desplazamiento circular de la señal de contexto (mantiene frecuencia y lados)."""
    rng = np.random.default_rng(20261225)
    n = len(M.ses)
    shifts = rng.integers(30, n - 30, size=n_shifts)
    vals = []
    for sh in shifts:
        df_p = _simular_custom(M, np.roll(mask_L, sh), np.roll(mask_S, sh), np.roll(valid_ctx, sh), **kw)
        df_p = df_p[(df_p["fecha"] >= desde) & (df_p["fecha"] <= hasta)]
        vals.append(float(df_p["R"].mean()) if len(df_p) else 0.0)
    arr = np.asarray(vals, float)
    p = float((1 + (arr >= real_neto).sum()) / (1 + len(arr)))
    return dict(placebo_medio=round(float(arr.mean()), 4), placebo_p95=round(float(np.percentile(arr, 95)), 4), p=round(p, 4))


def main() -> int:
    print("Cargando NQ, ES, YM, RTY (DESC only)...")
    ms = {s: Q.cargar(s, ("DESC",)) for s in ("NQ", "ES", "YM", "RTY")}
    nq = ms["NQ"]
    m_20_26 = _split_months(nq, 20200101, 20260930)
    m_11_19 = _split_months(nq, 20110101, 20191231)
    m_all = _split_months(nq, 20080101, 20260930)

    comp_nq = _contexto_componentes(nq)
    k2 = comp_nq["ayer_ok"].astype(int) + comp_nq["vix_ok"].astype(int)
    base_L = (k2 + comp_nq["noche_L"].astype(int)) >= 2
    base_S = (k2 + comp_nq["noche_S"].astype(int)) >= 2
    base_v = comp_nq["valid"]

    # -------------------- PARTE A: Anatomía forense del baseline --------------------
    print("Parte A: anatomia baseline RUPTURA_PREVIA...")
    ficha_base = dict(
        id="RUPTURA_PREVIA", senal="CONTEXTO_RUPTURA", mercados=["NQ"],
        ventana=["09:30", "15:55"], unidad="sesion20", stop_atr=0.15,
        entrada=dict(disparador="ruptura_rango", disparos=2, parametros=dict(rangos=15, vela=15, salida_vwap=2, antes=30)),
    )
    df_base_all = _eval_ficha(nq, ficha_base, 20080101, 20260930, detalle=True, solo_evento=True)
    df_base_20 = df_base_all[df_base_all["fecha"] >= 20200101].copy()
    df_base_11 = df_base_all[(df_base_all["fecha"] >= 20110101) & (df_base_all["fecha"] <= 20191231)].copy()
    df_nada_20 = _eval_ficha(nq, ficha_base, 20200101, 20260930, detalle=True, solo_evento=False)
    df_nada_20 = df_nada_20[df_nada_20["clase"] == "NADA"]

    # Sanity check vs _simular_custom
    df_sim_chk = _simular_custom(nq, base_L, base_S, base_v)
    df_sim_chk_20 = df_sim_chk[df_sim_chk["fecha"] >= 20200101]
    assert len(df_sim_chk_20) == len(df_base_20), f"Mismatch ops: {len(df_sim_chk_20)} vs {len(df_base_20)}"

    # Entry minute buckets (2020+)
    ent_buckets = {}
    for lbl, cond in [
        ("09:31 (pre-open ya roto)", df_base_20["m_ent"] == 571),
        ("09:32-09:46", (df_base_20["m_ent"] >= 572) & (df_base_20["m_ent"] <= 586)),
        ("09:47-11:00", (df_base_20["m_ent"] >= 587) & (df_base_20["m_ent"] <= 660)),
        ("11:01-15:00", df_base_20["m_ent"] >= 661),
    ]:
        ent_buckets[lbl] = _stats_ops(df_base_20[cond], m_20_26)

    # Side & trade# (2020+)
    side_20 = {
        "COMPRA": _stats_ops(df_base_20[df_base_20["lado"] > 0], m_20_26),
        "VENTA": _stats_ops(df_base_20[df_base_20["lado"] < 0], m_20_26),
    }
    # Disparo 1 vs 2
    df_base_20["ord"] = df_base_20.groupby("fecha").cumcount() + 1
    ord_20 = {f"disparo_{k}": _stats_ops(df_base_20[df_base_20["ord"] == k], m_20_26) for k in (1, 2)}

    # Año a año
    by_year = {}
    for yr, g in df_base_all.groupby(df_base_all["fecha"] // 10000):
        by_year[int(yr)] = dict(n=int(len(g)), bruto=round(float(g["bruto"].mean()), 3), costo=round(float(g["costo"].mean()), 3), neto=round(float(g["R"].mean()), 3))

    # Pares vs impares
    par_20 = _stats_ops(df_base_20[(df_base_20["fecha"] // 10000) % 2 == 0], m_20_26 // 2 + 1)
    imp_20 = _stats_ops(df_base_20[(df_base_20["fecha"] // 10000) % 2 == 1], m_20_26 // 2)

    # Estrés latencia y costo por hora
    est_costo = {}
    for lbl, kw in [
        ("micro_fijo_esp0", dict(contrato="micro", costo_modo="fijo", espera=0)),
        ("micro_hora_esp0", dict(contrato="micro", costo_modo="hora", espera=0)),
        ("micro_hora_esp1", dict(contrato="micro", costo_modo="hora", espera=1)),
        ("micro_hora_esp2", dict(contrato="micro", costo_modo="hora", espera=2)),
        ("micro_hora_esp5", dict(contrato="micro", costo_modo="hora", espera=5)),
        ("mini_hora_esp0", dict(contrato="mini", costo_modo="hora", espera=0)),
        ("mini_hora_esp1", dict(contrato="mini", costo_modo="hora", espera=1)),
    ]:
        d_s = _simular_custom(nq, base_L, base_S, base_v, **kw)
        est_costo[lbl] = {
            "2020+": _stats_ops(d_s[d_s["fecha"] >= 20200101], m_20_26),
            "2011-19": _stats_ops(d_s[(d_s["fecha"] >= 20110101) & (d_s["fecha"] <= 20191231)], m_11_19),
            "ALL": _stats_ops(d_s[d_s["fecha"] >= 20080101], m_all),
        }

    # Ablación de los 3 componentes de CONTEXTO_RUPTURA
    ablation = {}
    a_ok, v_ok, n_L, n_S, vv = comp_nq["ayer_ok"], comp_nq["vix_ok"], comp_nq["noche_L"], comp_nq["noche_S"], comp_nq["valid"]
    for lbl, mL, mS in [
        ("sin_filtro (0/3)", np.ones(len(nq.ses), bool), np.ones(len(nq.ses), bool)),
        ("minimo=1", (k2 + n_L.astype(int)) >= 1, (k2 + n_S.astype(int)) >= 1),
        ("minimo=2 (BASE)", base_L, base_S),
        ("minimo=3 (todos)", a_ok & v_ok & n_L, a_ok & v_ok & n_S),
        ("solo_ayer", a_ok, a_ok),
        ("solo_vix", v_ok, v_ok),
        ("solo_noche", n_L, n_S),
        ("ayer+vix", a_ok & v_ok, a_ok & v_ok),
        ("ayer+noche", a_ok & n_L, a_ok & n_S),
        ("vix+noche", v_ok & n_L, v_ok & n_S),
    ]:
        d_s = _simular_custom(nq, mL, mS, vv, costo_modo="hora")
        ablation[lbl] = {
            "2020+": _stats_ops(d_s[d_s["fecha"] >= 20200101], m_20_26),
            "2011-19": _stats_ops(d_s[(d_s["fecha"] >= 20110101) & (d_s["fecha"] <= 20191231)], m_11_19),
            "ALL": _stats_ops(d_s[d_s["fecha"] >= 20080101], m_all),
        }

    # -------------------- PARTE B: Mejoras estructurales dirigidas --------------------
    print("Parte B: evaluando mejoras estructurales dirigidas (NQ DESC)...")
    variantes: list[tuple[str, dict[str, Any], np.ndarray, np.ndarray]] = [
        # Referencia
        ("B0_BASE_micro_hora", dict(antes=30, rangos=15, vela=15, salida_vwap=2, stop_atr=0.15, costo_modo="hora"), base_L, base_S),
        # B1: Rango y Timing (evitar whip 09:31 / incluir macro 08:30)
        ("B1_solo_frescas_no0931", dict(antes=30, rangos=15, vela=15, salida_vwap=2, stop_atr=0.15, solo_frescas=True, costo_modo="hora"), base_L, base_S),
        ("B1_solo_preopen_0931", dict(antes=30, rangos=15, vela=15, salida_vwap=2, stop_atr=0.15, solo_preopen=True, costo_modo="hora"), base_L, base_S),
        ("B1_macro_0830_0900_v15", dict(antes=60, rangos=30, vela=15, salida_vwap=2, stop_atr=0.15, costo_modo="hora"), base_L, base_S),
        ("B1_macro_0830_0915_v15", dict(antes=60, rangos=45, vela=15, salida_vwap=2, stop_atr=0.15, costo_modo="hora"), base_L, base_S),
        ("B1_macro_0830_0930_v15", dict(antes=60, rangos=60, vela=15, salida_vwap=2, stop_atr=0.15, costo_modo="hora"), base_L, base_S),
        ("B1_pre0900_v5", dict(antes=30, rangos=15, vela=5, salida_vwap=2, stop_atr=0.15, costo_modo="hora"), base_L, base_S),
        ("B1_pre0900_0930_v15", dict(antes=30, rangos=30, vela=15, salida_vwap=2, stop_atr=0.15, costo_modo="hora"), base_L, base_S),
        ("B1_delay_0935_v5", dict(ventana_ini="09:35", antes=35, rangos=15, vela=5, salida_vwap=2, stop_atr=0.15, costo_modo="hora"), base_L, base_S),
        ("B1_delay_0945_v15", dict(ventana_ini="09:45", antes=45, rangos=15, vela=15, salida_vwap=2, stop_atr=0.15, costo_modo="hora"), base_L, base_S),
        ("B1_rth_orb15_v15", dict(antes=0, rangos=15, vela=15, salida_vwap=2, stop_atr=0.15, costo_modo="hora"), base_L, base_S),
        ("B1_rth_orb15_v5", dict(antes=0, rangos=15, vela=5, salida_vwap=2, stop_atr=0.15, costo_modo="hora"), base_L, base_S),
        # B2: Stop y unidad (arreglar costo pre-2020)
        ("B2_stop025", dict(antes=30, rangos=15, vela=15, salida_vwap=2, stop_atr=0.25, costo_modo="hora"), base_L, base_S),
        ("B2_stop030", dict(antes=30, rangos=15, vela=15, salida_vwap=2, stop_atr=0.30, costo_modo="hora"), base_L, base_S),
        ("B2_stop040", dict(antes=30, rangos=15, vela=15, salida_vwap=2, stop_atr=0.40, costo_modo="hora"), base_L, base_S),
        ("B2_stop015_piso008R", dict(antes=30, rangos=15, vela=15, salida_vwap=2, stop_atr=0.15, stop_piso_fric_r=0.08, costo_modo="hora"), base_L, base_S),
        ("B2_stop025_piso006R", dict(antes=30, rangos=15, vela=15, salida_vwap=2, stop_atr=0.25, stop_piso_fric_r=0.06, costo_modo="hora"), base_L, base_S),
        ("B2_unidad_iv_stop025", dict(antes=30, rangos=15, vela=15, salida_vwap=2, unidad_nombre="iv", stop_atr=0.25, costo_modo="hora"), base_L, base_S),
        ("B2_unidad_tr20_stop020", dict(antes=30, rangos=15, vela=15, salida_vwap=2, unidad_nombre="tr20", stop_atr=0.20, costo_modo="hora"), base_L, base_S),
        # B3: Mecánica de salida
        ("B3_vwap_rth_s2", dict(antes=30, rangos=15, vela=15, salida_vwap=2, vwap_rth=True, stop_atr=0.15, costo_modo="hora"), base_L, base_S),
        ("B3_vwap_rth_s2_stop025", dict(antes=30, rangos=15, vela=15, salida_vwap=2, vwap_rth=True, stop_atr=0.25, costo_modo="hora"), base_L, base_S),
        ("B3_sin_vwap_eod", dict(antes=30, rangos=15, vela=15, salida_vwap=0, stop_atr=0.15, costo_modo="hora"), base_L, base_S),
        ("B3_vwap_s1", dict(antes=30, rangos=15, vela=15, salida_vwap=1, stop_atr=0.15, costo_modo="hora"), base_L, base_S),
        ("B3_vwap_s3", dict(antes=30, rangos=15, vela=15, salida_vwap=3, stop_atr=0.15, costo_modo="hora"), base_L, base_S),
        ("B3_be15R", dict(antes=30, rangos=15, vela=15, salida_vwap=2, stop_atr=0.15, be_trigger_r=1.5, costo_modo="hora"), base_L, base_S),
        ("B3_be20R", dict(antes=30, rangos=15, vela=15, salida_vwap=2, stop_atr=0.15, be_trigger_r=2.0, costo_modo="hora"), base_L, base_S),
        ("B3_trail035U", dict(antes=30, rangos=15, vela=15, salida_vwap=2, stop_atr=0.15, trail_atr_mult=0.35, costo_modo="hora"), base_L, base_S),
        ("B3_tp5R", dict(antes=30, rangos=15, vela=15, salida_vwap=2, stop_atr=0.15, objetivo_r=5.0, costo_modo="hora"), base_L, base_S),
        ("B3_sal1545", dict(ventana_fin="15:45", antes=30, rangos=15, vela=15, salida_vwap=2, stop_atr=0.15, costo_modo="hora"), base_L, base_S),
        # B4: Upgrade de contexto causal pre-09:30
        ("B4_noche015", dict(antes=30, rangos=15, vela=15, salida_vwap=2, stop_atr=0.20, costo_modo="hora"),
         (k2 + (comp_nq["r_noche"] > 0.15).astype(int)) >= 2, (k2 + (comp_nq["r_noche"] < -0.15).astype(int)) >= 2),
        ("B4_pre_comp_tight", dict(antes=30, rangos=15, vela=15, salida_vwap=2, stop_atr=0.20, costo_modo="hora"),
         base_L & (comp_nq["pre_comp"] <= 0.12), base_S & (comp_nq["pre_comp"] <= 0.12)),
        ("B4_vix_contango", dict(antes=30, rangos=15, vela=15, salida_vwap=2, stop_atr=0.20, costo_modo="hora"),
         base_L & (np.isnan(comp_nq["vix9d_ratio"]) | (comp_nq["vix9d_ratio"] < 1.0)),
         base_S & (np.isnan(comp_nq["vix9d_ratio"]) | (comp_nq["vix9d_ratio"] < 1.0))),
        ("B4_3de3_stop020", dict(antes=30, rangos=15, vela=15, salida_vwap=2, stop_atr=0.20, costo_modo="hora"),
         a_ok & v_ok & n_L, a_ok & v_ok & n_S),
        ("B4_veces2_stop020", dict(antes=30, rangos=15, vela=15, salida_vwap=2, stop_atr=0.20, veces=2, costo_modo="hora"), base_L, base_S),
        ("B4_solo_compra", dict(antes=30, rangos=15, vela=15, salida_vwap=2, stop_atr=0.20, costo_modo="hora"),
         base_L, np.zeros_like(base_S)),
        ("B4_solo_venta", dict(antes=30, rangos=15, vela=15, salida_vwap=2, stop_atr=0.20, costo_modo="hora"),
         np.zeros_like(base_L), base_S),
        # B5: Combinaciones limpias prometedoras (a priori, sin optimizar umbral fino)
        ("B5_COMBO_rthvwap_stop025", dict(antes=30, rangos=15, vela=15, salida_vwap=2, vwap_rth=True, stop_atr=0.25, stop_piso_fric_r=0.06, costo_modo="hora"), base_L, base_S),
        ("B5_COMBO_macro45_stop025", dict(antes=60, rangos=45, vela=15, salida_vwap=2, vwap_rth=True, stop_atr=0.25, stop_piso_fric_r=0.06, costo_modo="hora"), base_L, base_S),
        ("B5_COMBO_rth_orb15_v5_s025", dict(antes=0, rangos=15, vela=5, salida_vwap=2, vwap_rth=True, stop_atr=0.25, stop_piso_fric_r=0.06, costo_modo="hora"), base_L, base_S),
        ("B5_COMBO_delay0935_s020", dict(ventana_ini="09:35", antes=35, rangos=15, vela=5, salida_vwap=2, vwap_rth=True, stop_atr=0.20, stop_piso_fric_r=0.06, costo_modo="hora"), base_L, base_S),
        ("B5_COMBO_be20_s020", dict(antes=30, rangos=15, vela=15, salida_vwap=2, vwap_rth=True, stop_atr=0.20, be_trigger_r=2.0, stop_piso_fric_r=0.06, costo_modo="hora"), base_L, base_S),
    ]

    res_var: dict[str, Any] = {}
    ops_diag_rows = []
    for nom, kw, mL, mS in variantes:
        d_all = _simular_custom(nq, mL, mS, base_v, **kw)
        kw_e1 = dict(kw, espera=1)
        d_e1 = _simular_custom(nq, mL, mS, base_v, **kw_e1)
        d_20 = d_all[d_all["fecha"] >= 20200101]
        d_11 = d_all[(d_all["fecha"] >= 20110101) & (d_all["fecha"] <= 20191231)]
        d_08 = d_all[d_all["fecha"] >= 20080101]
        res_var[nom] = {
            "2020+": _stats_ops(d_20, m_20_26),
            "2011-19": _stats_ops(d_11, m_11_19),
            "ALL": _stats_ops(d_08, m_all),
            "esp1_2020+": _stats_ops(d_e1[d_e1["fecha"] >= 20200101], m_20_26),
            "esp1_ALL": _stats_ops(d_e1[d_e1["fecha"] >= 20080101], m_all),
        }
        if len(d_08):
            tmp = d_08[["fecha", "R"]].copy()
            tmp["mes"] = tmp["fecha"].astype(str).str[:6]
            tmp["variante"] = nom
            ops_diag_rows.append(tmp[["variante", "mes", "R"]])

    df_diag = pd.concat(ops_diag_rows, ignore_index=True)
    dg_info = DG.diagnostico(df_diag)

    # -------------------- PARTE C: Multi-índice (NQ, ES, YM, RTY), ORB_NQ, V3, LECTURA-A1 --------------------
    print("Parte C: evaluacion multi-indice (NQ, ES, YM, RTY) y pruebas rigurosas...")
    top_specs = [
        ("B0_BASE", dict(antes=30, rangos=15, vela=15, salida_vwap=2, stop_atr=0.15, costo_modo="hora")),
        ("B2_stop025_piso006R", dict(antes=30, rangos=15, vela=15, salida_vwap=2, stop_atr=0.25, stop_piso_fric_r=0.06, costo_modo="hora")),
        ("B5_rthvwap_s025", dict(antes=30, rangos=15, vela=15, salida_vwap=2, vwap_rth=True, stop_atr=0.25, stop_piso_fric_r=0.06, costo_modo="hora")),
        ("B5_macro45_s025", dict(antes=60, rangos=45, vela=15, salida_vwap=2, vwap_rth=True, stop_atr=0.25, stop_piso_fric_r=0.06, costo_modo="hora")),
        ("B5_orb15_v5_s025", dict(antes=0, rangos=15, vela=5, salida_vwap=2, vwap_rth=True, stop_atr=0.25, stop_piso_fric_r=0.06, costo_modo="hora")),
        ("B5_delay0935_s020", dict(ventana_ini="09:35", antes=35, rangos=15, vela=5, salida_vwap=2, vwap_rth=True, stop_atr=0.20, stop_piso_fric_r=0.06, costo_modo="hora")),
    ]

    # ORB_NQ referencia para correlación
    ficha_orb = dict(
        id="ORB_NQ", senal="CONTEXTO_RUPTURA", mercados=["NQ"],
        ventana=["09:30", "15:55"], unidad="sesion20", stop_atr=0.4, contrato="mini",
        entrada=dict(disparador="ruptura_rango", disparos=2),
    )
    df_orb = _eval_ficha(nq, ficha_orb, 20080101, 20260930, detalle=True, solo_evento=True)
    orb_daily = df_orb.groupby("fecha")["R"].sum()

    multi_res: dict[str, Any] = {}
    pool_series: dict[str, pd.DataFrame] = {}
    for sn, skw in top_specs:
        multi_res[sn] = {}
        dfs_pool = []
        for sym in ("NQ", "ES", "YM", "RTY"):
            Mm = ms[sym]
            cm = _contexto_componentes(Mm)
            km = cm["ayer_ok"].astype(int) + cm["vix_ok"].astype(int)
            mL = (km + cm["noche_L"].astype(int)) >= 2
            mS = (km + cm["noche_S"].astype(int)) >= 2
            mv = cm["valid"]
            dm_micro = _simular_custom(Mm, mL, mS, mv, contrato="micro", **skw)
            dm_mini = _simular_custom(Mm, mL, mS, mv, contrato="mini", **skw)
            m_sym_all = _split_months(Mm, 20080101, 20260930)
            m_sym_20 = _split_months(Mm, 20200101, 20260930)
            multi_res[sn][sym] = {
                "micro_ALL": _stats_ops(dm_micro[dm_micro["fecha"] >= 20080101], m_sym_all),
                "micro_2020+": _stats_ops(dm_micro[dm_micro["fecha"] >= 20200101], m_sym_20),
                "mini_ALL": _stats_ops(dm_mini[dm_mini["fecha"] >= 20080101], m_sym_all),
                "mini_2020+": _stats_ops(dm_mini[dm_mini["fecha"] >= 20200101], m_sym_20),
            }
            dfs_pool.append(dm_micro[dm_micro["fecha"] >= 20080101])
        df_p = pd.concat(dfs_pool, ignore_index=True)
        pool_series[sn] = df_p
        # Correlación diaria vs ORB_NQ (en NQ)
        nq_d = df_p[df_p["mercado"] == "NQ"].groupby("fecha")["R"].sum()
        idx_u = nq_d.index.union(orb_daily.index)
        corr_orb = float(nq_d.reindex(idx_u, fill_value=0.0).corr(orb_daily.reindex(idx_u, fill_value=0.0)))
        multi_res[sn]["POOL_4IND"] = {
            "ALL": _stats_ops(df_p, m_all),
            "2020+": _stats_ops(df_p[df_p["fecha"] >= 20200101], m_20_26),
            "corr_orb_nq": round(corr_orb, 3),
        }

    # Placebos, Frecuencia v7, Episodios, Confianza V3 y LECTURA-A1 sobre las top en NQ (ALL y 2020+)
    rigor: dict[str, Any] = {}
    monthly_series_all = {}
    for sn, skw in top_specs:
        d_nq = pool_series[sn][pool_series[sn]["mercado"] == "NQ"].copy()
        d_nq["mes"] = d_nq["fecha"].astype(str).str[:6]
        d_nq_20 = d_nq[d_nq["fecha"] >= 20200101].copy()
        st_all = _stats_ops(d_nq, m_all)
        st_20 = _stats_ops(d_nq_20, m_20_26)
        pl_20 = _placebo_fechas(nq, base_L, base_S, base_v, skw, st_20["neto"], 20200101, 20260930, n_shifts=60)
        pl_all = _placebo_fechas(nq, base_L, base_S, base_v, skw, st_all["neto"], 20080101, 20260930, n_shifts=60)
        freq_all = DG.frecuencia(d_nq, m_all)
        ep_all = DG.episodios(d_nq)
        # V3 confidence (ajustada por len(variantes) = 41)
        ret2x_all = max(0.0, (st_all["neto"] - st_all["costo"]) / max(st_all["neto"], 1e-6)) if st_all["neto"] > 0 else 0.0
        v3_all = V3.evaluar_candidata(
            t_is=st_all["t_mes"], retencion_2x=ret2x_all, pct_anios_pos=st_all["pct_mes_pos"],
            timeframe="H1", archetype="TREND_BO", fric_r=st_all["costo"], m_pruebas=len(variantes), n_eff_actual=1.5,
        )
        # Serie mensual completa para LECTURA-A1 (TRIAJE)
        all_meses = sorted(np.unique(nq.ses[nq.ses >= 20080101] // 100).astype(str))
        m_ser = d_nq.groupby("mes")["R"].sum().reindex(all_meses, fill_value=0.0).to_numpy()
        monthly_series_all[sn] = m_ser
        rigor[sn] = dict(
            stats_all=st_all, stats_20=st_20, placebo_all=pl_all, placebo_20=pl_20,
            frecuencia=freq_all["linea"], episodios=ep_all["linea"], v3=v3_all,
        )

    l2p_fam = L2P.leer_familia(monthly_series_all, no_usados_para_elegir=False, q=0.10)
    for sn in rigor:
        rigor[sn]["lectura_a1_p1"] = l2p_fam[sn]

    # Armar JSON y Markdown
    payload = dict(
        familia="RUPTURA_PREVIA_MEJORA_DESC",
        ventana="DESC (< 2026-10-01); REP y HOLDOUT sellados",
        baseline_check=dict(ops_2020_fichas=len(df_base_20), ops_2020_sim=len(df_sim_chk_20), stats_2020=_stats_ops(df_base_20, m_20_26), stats_11_19=_stats_ops(df_base_11, m_11_19), stats_all=_stats_ops(df_base_all, m_all), nada_2020=_stats_ops(df_nada_20, m_20_26)),
        entry_buckets_2020=ent_buckets,
        side_2020=side_20,
        ord_2020=ord_20,
        pares_impares_2020=dict(pares=par_20, impares=imp_20),
        by_year=by_year,
        stress_costo_latencia=est_costo,
        ablation_contexto=ablation,
        variantes_nq=res_var,
        diagnostico_grilla=dg_info,
        multi_indice=multi_res,
        rigor_top=rigor,
    )
    (OUT_DIR / "RESULTADO.json").write_text(json.dumps(payload, indent=1, ensure_ascii=False, default=float), encoding="utf-8")

    # Markdown conciso, rico en tablas reales
    md = [
        "# Auditoría Profunda y Mejoras Estructurales — `RUPTURA_PREVIA` (PR #240)",
        "",
        "Estado: EXPLORACION — strictly `DESC` (`2006–2026-07`, `< 2026-10-01`). `REP` y `HOLDOUT` sin abrir. Reloj real M1 NT8 (etiqueta = inicio del minuto).",
        "",
        "## 1. Reproducción exacta y anatomía forense del baseline (`NQ`, micro `MNQ`)",
        f"- **Baseline `2020+` (`EVENTO`):** `{payload['baseline_check']['stats_2020']['n']}` ops (`{payload['baseline_check']['stats_2020']['ops_mes']}`/mes), bruto `{payload['baseline_check']['stats_2020']['bruto']:+.3f}`, costo `{payload['baseline_check']['stats_2020']['costo']:.3f}`, **neto `{payload['baseline_check']['stats_2020']['neto']:+.3f} R`**, `t = {payload['baseline_check']['stats_2020']['t']}`, `R/mes = {payload['baseline_check']['stats_2020']['r_mes']:+.2f}`, `t_mes = {payload['baseline_check']['stats_2020']['t_mes']}`, sin 10 mejores días `{payload['baseline_check']['stats_2020']['sin10']:+.3f} R`.",
        f"- **Baseline `2011–2019`:** `{payload['baseline_check']['stats_11_19']['n']}` ops, bruto `{payload['baseline_check']['stats_11_19']['bruto']:+.3f}`, costo `{payload['baseline_check']['stats_11_19']['costo']:.3f}`, neto `{payload['baseline_check']['stats_11_19']['neto']:+.3f} R`, `t = {payload['baseline_check']['stats_11_19']['t']}`.",
        f"- **Control `NADA` (`2020+`, sin contexto):** `{payload['baseline_check']['nada_2020']['n']}` ops, bruto `{payload['baseline_check']['nada_2020']['bruto']:+.3f}`, neto `{payload['baseline_check']['nada_2020']['neto']:+.3f} R`, `t = {payload['baseline_check']['nada_2020']['t']}`.",
        "",
        "### Por minuto de entrada (`2020+`)",
        "| Tramo de entrada NY | `N` | Bruto R | Costo R | Neto R | `t` | WR | Avg W / Avg L |",
        "| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :---: |",
    ]
    for lbl, s in ent_buckets.items():
        md.append(f"| {lbl} | {s['n']} | {s['bruto']:+.3f} | {s['costo']:.3f} | **{s['neto']:+.3f}** | {s['t']:.2f} | {_fmt_pct(s['wr'])} | {s['avg_win']:+.2f} / {s['avg_loss']:+.2f} |")

    md += [
        "",
        "### Por lado y número de disparo (`2020+`)",
        "| Corte | `N` | Bruto R | Costo R | Neto R | `t` | WR |",
        "| :--- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for lbl, s in {**side_20, **ord_20}.items():
        md.append(f"| {lbl} | {s['n']} | {s['bruto']:+.3f} | {s['costo']:.3f} | **{s['neto']:+.3f}** | {s['t']:.2f} | {_fmt_pct(s['wr'])} |")

    md += [
        "",
        "### Ablación de `CONTEXTO_RUPTURA` (`costo=hora`, micro)",
        "| Filtro contexto | `2020+` N | `2020+` Neto R (`t`) | `2011–19` Neto R (`t`) | `ALL` Neto R (`t`) | `ALL` R/mes (`t_mes`) |",
        "| :--- | ---: | :---: | :---: | :---: | :---: |",
    ]
    for lbl, d in ablation.items():
        s20, s11, sa = d["2020+"], d["2011-19"], d["ALL"]
        md.append(f"| {lbl} | {s20['n']} | {s20['neto']:+.3f} ({s20['t']:.2f}) | {s11['neto']:+.3f} ({s11['t']:.2f}) | {sa['neto']:+.3f} ({sa['t']:.2f}) | {sa['r_mes']:+.2f} ({sa['t_mes']:.2f}) |")

    md += [
        "",
        "### Estrés real de spread por hora y latencia (`NQ`)",
        "| Escenario | `2020+` Neto R (`t`) | `2020+` Costo R | `2011–19` Neto R (`t`) | `ALL` Neto R (`t`) |",
        "| :--- | :---: | ---: | :---: | :---: |",
    ]
    for lbl, d in est_costo.items():
        s20, s11, sa = d["2020+"], d["2011-19"], d["ALL"]
        md.append(f"| `{lbl}` | {s20['neto']:+.3f} ({s20['t']:.2f}) | {s20['costo']:.3f} | {s11['neto']:+.3f} ({s11['t']:.2f}) | {sa['neto']:+.3f} ({sa['t']:.2f}) |")

    md += [
        "",
        "## 2. Mapa de mejoras estructurales dirigidas (`NQ`, `costo=hora`, micro)",
        "| Variante | `2020+` ops/mes | `2020+` Neto R (`t`) | `esp+1m` `2020+` | `2011–19` Neto R (`t`) | `ALL` Costo R | `ALL` R/mes (`t_mes`) | `ALL` Neto R |",
        "| :--- | ---: | :---: | :---: | :---: | ---: | :---: | ---: |",
    ]
    for nom, d in res_var.items():
        s20, s11, sa, se1 = d["2020+"], d["2011-19"], d["ALL"], d["esp1_2020+"]
        md.append(
            f"| `{nom}` | {s20['ops_mes']:.1f} | {s20['neto']:+.3f} ({s20['t']:.2f}) | {se1['neto']:+.3f} ({se1['t']:.2f}) | "
            f"{s11['neto']:+.3f} ({s11['t']:.2f}) | {sa['costo']:.3f} | {sa['r_mes']:+.2f} ({sa['t_mes']:.2f}) | {sa['neto']:+.3f} |"
        )

    md += [
        "",
        "## 3. Evaluación multi-índice (`NQ, ES, YM, RTY`, micro y mini, `costo=hora`)",
        "| Variante | `NQ` ALL R/mes (`t_m`) | `ES` ALL R/mes (`t_m`) | `YM` ALL R/mes (`t_m`) | `RTY` ALL R/mes (`t_m`) | `POOL 4` ALL Neto (`t_m`) | `POOL 4` `2020+` R/mes | Corr `ORB_NQ` |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | ---: |",
    ]
    for sn, d in multi_res.items():
        md.append(
            f"| `{sn}` | {d['NQ']['micro_ALL']['r_mes']:+.2f} ({d['NQ']['micro_ALL']['t_mes']:.2f}) | "
            f"{d['ES']['micro_ALL']['r_mes']:+.2f} ({d['ES']['micro_ALL']['t_mes']:.2f}) | "
            f"{d['YM']['micro_ALL']['r_mes']:+.2f} ({d['YM']['micro_ALL']['t_mes']:.2f}) | "
            f"{d['RTY']['micro_ALL']['r_mes']:+.2f} ({d['RTY']['micro_ALL']['t_mes']:.2f}) | "
            f"{d['POOL_4IND']['ALL']['neto']:+.3f} ({d['POOL_4IND']['ALL']['t_mes']:.2f}) | "
            f"{d['POOL_4IND']['2020+']['r_mes']:+.2f} | {d['POOL_4IND']['corr_orb_nq']:+.2f} |"
        )

    md += [
        "",
        "## 4. Rigor EdgeLab sobre candidatas (`NQ`, `ALL 2008–2026 DESC`, Confianza V3 `M=41`)",
        "| Variante | `p` placebo (`ALL` / `2020+`) | `t_mes ALL` | `Sh ALL` | `Banda V3` (`peso`) | `LECTURA-A1` |",
        "| :--- | :---: | ---: | ---: | :---: | :---: |",
    ]
    for sn, rg in rigor.items():
        v3 = rg["v3"]
        l1 = rg["lectura_a1_p1"]
        md.append(
            f"| `{sn}` | {rg['placebo_all']['p']:.3f} / {rg['placebo_20']['p']:.3f} | {rg['stats_all']['t_mes']:.2f} | "
            f"{l1.get('sharpe', 0.0):+.2f} | `{v3['banda']}` ({v3['peso_sugerido']:.2f}) | `{l1.get('estado', '?')}` |"
        )

    md += [
        "",
        f"## 5. Líneas obligatorias de gobernanza (K55/K56, v7, LECTURA-A1)",
        f"- {dg_info['linea']}",
        f"- **Baseline `B0_BASE`:** {rigor['B0_BASE']['frecuencia']}",
        f"- **Baseline `B0_BASE`:** {rigor['B0_BASE']['episodios']}",
        f"- **Mejor `ALL` (`B5_rthvwap_s025`):** {rigor['B5_rthvwap_s025']['frecuencia']}",
        f"- **Mejor `ALL` (`B5_rthvwap_s025`):** {rigor['B5_rthvwap_s025']['episodios']}",
        "- **Lectura en dos preguntas:** Pregunta 1 = `TRIAJE` (datos DESC ya usados para explorar/mejorar; no promueve ni gasta REP). Pregunta 2 = contraste contra placebo de desplazamiento circular de contexto (`p` arriba por variante).",
    ]
    (OUT_DIR / "EXPLORACION.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("Listo:", (OUT_DIR / "EXPLORACION.md").relative_to(ROOT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
