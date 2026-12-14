"""Tests unitarios y de causalidad estricta para `edgelab.research.indicadores_agt_lite`."""
from __future__ import annotations

import numpy as np
import pandas as pd

from edgelab.research.indicadores_agt_lite import (
    calcular_lat_mapa_compuesto,
    calcular_profile_shape_diario,
    calcular_tod_rvol,
    calcular_value_migration_diario,
    construir_perfil_volumen,
    detectar_failed_auction_va,
)


def _sintetico_rth(n_dias: int = 12, base: float = 5000.0, modo_perfil: str = "D") -> pd.DataFrame:
    rows = []
    start = pd.Timestamp("2025-01-06")
    fechas = pd.bdate_range(start, periods=n_dias) + pd.Timedelta(hours=9, minutes=30)
    for di, dt0 in enumerate(fechas):
        shift = di * 2.0
        mins = np.arange(0, 390)
        frac = mins / 389.0
        if modo_perfil == "P":
            # Cola temprana abajo (0..5.5), consolida con alto volumen en la mitad superior (5.5..10.0 -> vaW ~ 0.42 > 0.35)
            px = base + shift + np.where(frac < 0.20, frac * 27.5, 7.75 + 2.25 * np.sin(frac * 30.0))
            vol = np.where(frac < 0.20, 15.0, 150.0)
        elif modo_perfil == "b":
            # Consolida abajo (0..4.8, va_width > 0.35, pocPos <= 0.40) y rompe tarde hasta +10.0
            px = base + shift + np.where(frac < 0.80, 2.4 + 2.4 * np.sin(frac * 30.0), 4.8 + (frac - 0.80) * 26.0)
            vol = np.where(frac < 0.80, np.where(px < base + shift + 3.2, 160.0, 130.0), 15.0)
        else:
            # Distribución centrada tipo D
            px = base + shift + 5.0 * np.sin(frac * 6.0 * np.pi)
            vol = 100.0 * np.exp(-0.5 * ((px - (base + shift)) / 2.0) ** 2) + 10.0
        for m_i, p, vv in zip(mins, px, vol):
            ts = dt0 + pd.Timedelta(minutes=int(m_i))
            rows.append((ts, p - 0.1, p + 0.25, p - 0.25, p + 0.1, float(vv)))
    return pd.DataFrame(rows, columns=["ts", "o", "h", "l", "c", "v"]).set_index("ts")


def test_tod_rvol_causalidad_y_aislamiento_horario():
    df = _sintetico_rth(n_dias=8)
    # En el día 7, pico enorme a las 10:00 (09:45..10:00 -> slot 600) pero normal a las 11:00 (slot 660)
    dia7 = sorted({int(d.strftime("%Y%m%d")) for d in df.index})[6]
    df["fecha"] = [int(d.strftime("%Y%m%d")) for d in df.index]
    m_10 = (df["fecha"] == dia7) & (df.index.hour == 10) & (df.index.minute < 15)
    df.loc[m_10, "v"] = 5000.0
    df.loc[m_10, "o"] = df.loc[m_10, "c"] - 1.0  # vela alcista fuerte

    res = calcular_tod_rvol(df, tf_min=15, sesiones=10, min_muestras=5, high_x=2.0)
    sub_10 = res[(res["fecha"] == dia7) & (res["slot"] == 600)]
    sub_11 = res[(res["fecha"] == dia7) & (res["slot"] == 660)]
    assert len(sub_10) == 1 and bool(sub_10["sig_high"].iloc[0]) and int(sub_10["cls"].iloc[0]) == 1
    assert len(sub_11) == 1 and not bool(sub_11["sig_high"].iloc[0]) and sub_11["rvol"].iloc[0] < 1.5

    # Mutación futura (día 8) no debe alterar en absoluto el día 7
    df_fut = df.copy()
    dia8 = sorted(df["fecha"].unique())[7]
    df_fut.loc[df_fut["fecha"] == dia8, "v"] = 999999.0
    res_fut = calcular_tod_rvol(df_fut, tf_min=15, sesiones=10, min_muestras=5, high_x=2.0)
    assert np.allclose(
        res[res["fecha"] <= dia7]["rvol"].dropna().to_numpy(),
        res_fut[res_fut["fecha"] <= dia7]["rvol"].dropna().to_numpy(),
    )


def test_profile_shape_y_value_migration():
    df_p = _sintetico_rth(n_dias=13, modo_perfil="P")
    sh_p = calcular_profile_shape_diario(df_p, tick_size=0.25, bin_ticks=2)
    assert sh_p["shape"].iloc[-1] == "P"

    df_b = _sintetico_rth(n_dias=13, modo_perfil="b")
    sh_b = calcular_profile_shape_diario(df_b, tick_size=0.25, bin_ticks=2)
    assert sh_b["shape"].iloc[-1] == "b"

    # Salto alcista fuerte del Value Area -> código 1 (d_val > prior_vah)
    df_up = _sintetico_rth(n_dias=3, modo_perfil="D")
    fechas = sorted({int(d.strftime("%Y%m%d")) for d in df_up.index})
    df_up["fecha"] = [int(d.strftime("%Y%m%d")) for d in df_up.index]
    m_d3 = df_up["fecha"] == fechas[2]
    for k in ("o", "h", "l", "c"):
        df_up.loc[m_d3, k] = df_up.loc[m_d3, k] + 100.0
    vm = calcular_value_migration_diario(df_up, tick_size=0.25, row_ticks=4)
    assert int(vm["vm_code"].iloc[-1]) == 1 and int(vm["vm_dir"].iloc[-1]) == 1


def test_construir_perfil_y_lat_mapa_causalidad():
    # Bimodal sintético: balance en 100..103 y 110..113, vacío en 104..109
    rows = []
    fechas = pd.bdate_range("2025-02-03", periods=7) + pd.Timedelta(hours=9, minutes=30)
    for d_i, d0 in enumerate(fechas):
        for m_i in range(390):
            ts = d0 + pd.Timedelta(minutes=m_i)
            if d_i < 5:
                if m_i < 180:
                    px, v = 101.5 + (m_i % 6) * 0.25, 200.0
                elif m_i < 210:
                    px, v = 104.0 + (m_i - 180) * 0.20, 5.0
                else:
                    px, v = 111.5 + (m_i % 6) * 0.25, 200.0
            else:
                # Sesión 6 rompe ledge superior de 103 hacia imbalance 104..109
                px = 102.0 + m_i * 0.02
                v = 100.0
            rows.append((ts, px - 0.1, px + 0.1, px - 0.1, px, v))
    df = pd.DataFrame(rows, columns=["ts", "o", "h", "l", "c", "v"]).set_index("ts")

    prof = construir_perfil_volumen(df["h"].to_numpy()[:390], df["l"].to_numpy()[:390], df["c"].to_numpy()[:390], df["v"].to_numpy()[:390], tick_size=0.25, row_ticks=1)
    assert prof["valid"] and prof["vah"] > prof["val"]

    lat = calcular_lat_mapa_compuesto(df, tick_size=0.25, row_ticks=1, sesiones=5, smooth_rows=3, min_block_rows=4, min_leg_rows=2, tf_eval_min=15)
    assert not lat.empty
    assert int(lat["n_bal"].iloc[0]) >= 2 and int(lat["n_imb"].iloc[0]) >= 1
    assert bool(lat["sig_ledge_up"].any() or lat["sig_enter_imb_up"].any())


def test_failed_auction_va():
    df = _sintetico_rth(n_dias=3, modo_perfil="D")
    fechas = sorted({int(d.strftime("%Y%m%d")) for d in df.index})
    df["fecha"] = [int(d.strftime("%Y%m%d")) for d in df.index]
    # Día 3 sale brevemente por encima del VAH previo (~5004) entre las 10:00 y 10:30 y vuelve adentro a las 10:35
    d3 = df["fecha"] == fechas[2]
    m_out = d3 & (df.index.hour == 10) & (df.index.minute < 30)
    m_in = d3 & (df.index.hour == 10) & (df.index.minute >= 30) & (df.index.minute < 45)
    for k in ("o", "h", "l", "c"):
        df.loc[m_out, k] = 5025.0 + (0.5 if k == "h" else 0.0)
    df.loc[m_out, "v"] = 5.0
    for k in ("o", "h", "l", "c"):
        df.loc[m_in, k] = 5003.0 + (0.5 if k == "o" else -0.5 if k == "c" else 0.0)
    df.loc[m_in, "v"] = 200.0
    fa = detectar_failed_auction_va(df, tick_size=0.25, row_ticks=2, tf_eval_min=15, min_qual=1)
    assert len(fa) >= 1 and int(fa["dir"].iloc[0]) == -1 and bool(fa["dry_ok"].iloc[0])
