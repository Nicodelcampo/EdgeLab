"""Señales de estructura temporal de volatilidad. Todas usan el cierre CBOE (16:15 NY) de la víspera D-1, conocido a las 18:30 de D-1;
las de apertura (AP_*) usan la apertura CBOE (~09:31) de D y sólo entran a las 10:00. Filas CBOE fuera de DESC se BORRAN antes de calcular:
ventanas cortas exigen días corridos del mismo tramo DESC; percentiles, las 250 filas DESC anteriores."""
import numpy as np, pandas as pd
from edgelab import holdout
A = "E:/EdgeLab-rev1206/data/m1nt8/cboe_volatility_daily.parquet"; B = "E:/DatosNuevos_EdgeLab/cboe_vol_surface/vol_surface_daily_pre20261001.parquet"


def panel():
    a = pd.read_parquet(A, columns=[f"{i}_{k}" for i in ("vix", "vxn", "rvx", "vxd", "gvz", "vix9d", "vix1d") for k in ("open", "high", "low", "close")])
    b = pd.read_parquet(B, columns=["VIX3M", "VIX6M", "VVIX", "SKEW"])
    for d in (a, b): d.index = pd.to_datetime(d.index).tz_localize(None).normalize()
    a = a.join(b); a = a[a.index >= "2006-01-01"].sort_index(); a = a[a.vix_close.notna()]
    f = a.index.strftime("%Y%m%d").astype(int); desc = np.array([holdout.a5_bloque(int(x)) == "DESC" for x in f])
    a["tramo"] = np.r_[0, (np.diff(desc.astype(int)) != 0).cumsum()]; a = a[desc]; a["f"] = f[desc]; return a


def rango(x, n=250, mn=120):
    """Fracción de las n filas DESC anteriores (con dato) menores que hoy."""
    y = pd.Series(np.nan, index=x.index); z = x.dropna(); v = z.to_numpy(); o = np.full(len(v), np.nan)
    for i in range(mn, len(v)): o[i] = (v[max(0, i - n):i] < v[i]).mean()
    y[z.index] = o; return y


def senales(a):
    """dict nombre -> serie float (1 activa, 0 no, nan sin dato), indexada por día CBOE."""
    g = a.groupby("tramo"); sh = lambda x, k: x.groupby(a.tramo).shift(k)
    mx = lambda x, k: x.groupby(a.tramo).transform(lambda s: s.rolling(k).max()); mn = lambda x, k: x.groupby(a.tramo).transform(lambda s: s.rolling(k).min())
    b = lambda c, *req: c.astype(float).where(np.logical_and.reduce([r.notna() for r in req]))
    R = {"9D30": a.vix9d_close / a.vix_close, "30_3M": a.vix_close / a.VIX3M, "3M6M": a.VIX3M / a.VIX6M, "VVIX_VIX": a.VVIX / a.vix_close, "VXN_VIX": a.vxn_close / a.vix_close,
         "RVX_VIX": a.rvx_close / a.vix_close, "GVZ_VIX": a.gvz_close / a.vix_close, "VIX": a.vix_close, "VVIX": a.VVIX, "GVZ": a.gvz_close, "SKEW": a.SKEW}
    S = {}
    for k, x in R.items():
        q = rango(x); S[f"NIV_{k}_alto"] = b(q > .8, q); S[f"NIV_{k}_bajo"] = b(q < .2, q)          # 1 nivel
        for h in (1, 3):
            q = rango(np.log(x / sh(x, h))); S[f"VEL{h}_{k}_sube"] = b(q > .85, q); S[f"VEL{h}_{k}_baja"] = b(q < .15, q)   # 2 velocidad
    for k in ("9D30", "30_3M", "VIX", "VVIX"):                                                       # 3 descompresión desde el pico propio (ID08 más frecuente)
        x = R[k]; q = rango(x); p5 = mx(x, 6); qp = mx(q, 6); caida = np.log(x / p5); d = .05 if k in ("9D30", "30_3M") else .10
        S[f"DESC_{k}"] = b((qp > .8) & (caida < -d), qp, p5)
        S[f"DESC1_{k}"] = b((qp > .8) & (caida < -d) & (np.log(sh(x, 1) / sh(p5, 1)) >= -d), qp, sh(p5, 1))         # sólo el primer día
        S[f"PRES_{k}"] = b((q > .8) & (caida == 0), q, p5)                                          # sigue en el pico
    r = R["9D30"]
    for al in (1.0, 1.05, 1.10):
        S[f"CRUZA_ABAJO_{al}"] = b((r < 1) & (sh(r, 1) >= 1) & (mx(r, 10) >= al), sh(r, 1), mx(r, 10))
        c = S[f"CRUZA_ABAJO_{al}"]; S[f"CRUZA_ABAJO_{al}_x3"] = mx(c, 3)
    S["CRUZA_ARRIBA"] = b((r >= 1) & (sh(r, 1) < 1), sh(r, 1)); r2 = R["30_3M"]
    S["CRUZA3M_ABAJO"] = b((r2 < 1) & (sh(r2, 1) >= 1), sh(r2, 1)); S["CRUZA3M_ARRIBA"] = b((r2 >= 1) & (sh(r2, 1) < 1), sh(r2, 1)); S["INVERTIDA_9D"] = b(r >= 1, r); S["INVERTIDA_3M"] = b(r2 >= 1, r2)
    for k in ("vix", "vix9d", "vxn", "gvz"):                                                         # 4 forma del día del índice de volatilidad
        h, l, c = a[k + "_high"], a[k + "_low"], a[k + "_close"]; p = (c - l) / (h - l).where(h > l); am = rango((h - l) / c)
        S[f"FORMA_{k}_rechazo"] = b((p < .2) & (am > .6), p, am); S[f"FORMA_{k}_max"] = b((p > .8) & (am > .6), p, am)
    d = {k: np.log(R[k] / sh(R[k], 1)) for k in ("VIX", "VVIX", "9D30", "30_3M")}                    # 5 divergencias entre plazos
    S["DIV_VIXsube_VVIXbaja"] = b((d["VIX"] > 0) & (d["VVIX"] < 0), d["VIX"], d["VVIX"]); S["DIV_VIXbaja_VVIXsube"] = b((d["VIX"] < 0) & (d["VVIX"] > 0), d["VIX"], d["VVIX"])
    S["DIV_VIXsube_9Dbaja"] = b((d["VIX"] > 0) & (d["9D30"] < 0), d["VIX"], d["9D30"]); S["DIV_VIXbaja_9Dsube"] = b((d["VIX"] < 0) & (d["9D30"] > 0), d["VIX"], d["9D30"])
    S["TODO_BAJA"] = b(pd.concat([d[k] < 0 for k in d], axis=1).all(axis=1), *d.values()); S["TODO_SUBE"] = b(pd.concat([d[k] > 0 for k in d], axis=1).all(axis=1), *d.values())
    return S


def aperturas(a):
    """Señales con la apertura CBOE del MISMO día (entrar 10:00 o después)."""
    sh = lambda x, k: x.groupby(a.tramo).shift(k); b = lambda c, *r: c.astype(float).where(np.logical_and.reduce([x.notna() for x in r])); S = {}
    gv = np.log(a.vix_open / sh(a.vix_close, 1)); g9 = np.log(a.vix9d_open / sh(a.vix9d_close, 1)); ro = np.log(a.vix9d_open / a.vix_open); rc = sh(np.log(a.vix9d_close / a.vix_close), 1)
    for k, x in {"VIX": gv, "9D": g9, "9D30": ro - rc}.items(): q = rango(x); S[f"AP_{k}_sube"] = b(q > .85, q); S[f"AP_{k}_baja"] = b(q < .15, q)
    S["AP_INVIERTE"] = b((ro >= 0) & (rc < 0), ro, rc); S["AP_NORMALIZA"] = b((ro < 0) & (rc >= 0), ro, rc)
    return S


def a_sesion(a, x, fechas, mismo_dia=False):
    """Valor de la señal para cada sesión: víspera CBOE (salto <= 4 días, y sin fila CBOE omitida: la víspera tiene que ser DESC) o el mismo día."""
    d = a.f.to_numpy(); v = x.to_numpy(float); k = np.searchsorted(d, fechas, side="left")
    if mismo_dia: ok = (k < len(d)) & (d[np.minimum(k, len(d) - 1)] == fechas); return np.where(ok, v[np.minimum(k, len(d) - 1)], np.nan)
    k = k - 1; t = lambda z: pd.to_datetime(np.asarray(z).astype(str), format="%Y%m%d").to_numpy(); kk = np.maximum(k, 0)
    return np.where((k >= 0) & ((t(fechas) - t(d[kk])) / np.timedelta64(1, "D") <= 4), v[kk], np.nan)
