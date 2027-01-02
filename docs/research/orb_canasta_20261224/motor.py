"""Motor del ORB con contexto para cualquier mercado y reloj. Copia la regla congelada de orb_contexto_nq_rep_20261223/regla.py con la apertura, el fin, el costo
y la zona como datos; `verifica.py` comprueba que en NQ da lo mismo. Sólo se calculan resultados de días DESC; las sesiones anteriores entran como dato pasado del contexto."""
import os, sys, tempfile
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1"); sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np, pandas as pd
RAIZ = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(RAIZ))
from edgelab.costos import friccion_rt_puntos
from edgelab.holdout import a5_bloque
D8 = RAIZ / "data/m1nt8"; VIXP = D8 / "cboe_volatility_daily.parquet"; NY = "America/New_York"
TMP = Path(os.environ.get("ORB_TMP") or tempfile.gettempdir()) / "orb_canasta"; TMP.mkdir(parents=True, exist_ok=True)
rango_pct = lambda x: pd.Series(x).rolling(250, min_periods=60).rank(pct=True).to_numpy()


def sesiones(sym, zona=NY, desde="2006-01-01"):
    if sym == "DAX":
        m = pd.read_csv(RAIZ / "data/m1dk/DEUIDXEUR-M1-.csv", dtype={"Date": str}); t = pd.DatetimeIndex(pd.to_datetime(m.Date + " " + m.Time, format="%Y%m%d %H:%M:%S")); m = m[["Open", "High", "Low", "Close", "Volume"]]; m.index = t
        m = m[m.index < "2026-09-30 21:00"]; t = m.index
    else:
        m = pd.read_parquet(D8 / f"{sym}_M1_nonadj_utc.parquet", columns=["open", "high", "low", "close", "volume"], filters=[("datetime", ">=", pd.Timestamp(desde)), ("datetime", "<", pd.Timestamp("2026-09-30 21:00"))]); t = m.index - pd.Timedelta(minutes=1)
    q = t.tz_localize("UTC").tz_convert(zona).tz_localize(None) + pd.Timedelta(hours=6)
    dia, mi = q.normalize(), (q.hour * 60 + q.minute).to_numpy(); ok = mi < 1380; u, i = np.unique(dia[ok].to_numpy(), return_inverse=True); q = np.bincount(i) >= 400; n = np.cumsum(q) - 1; z = q[i]
    A = np.full((int(q.sum()), 1380, 5), np.nan, dtype=np.float64); A[n[i[z]], mi[ok][z]] = m.to_numpy(float)[ok][z]; return A, pd.DatetimeIndex(u[q])


def contexto(A, dias, ap=930, fin=1315, calma="vix"):
    """ATR previo, ayer de ida y vuelta, calma y noche con signo. `calma`: columna de volatilidad CBOE, o 'propia' = rango de ayer sin salto."""
    H, L, C = np.nanmax(A[:, :, 1], 1), np.nanmin(A[:, :, 2], 1), pd.DataFrame(A[:, :, 3]).ffill(axis=1).to_numpy()
    atr = pd.Series(H - L).shift(1).rolling(20).mean().to_numpy(); ini = pd.DataFrame(A[:, :60, 0]).bfill(axis=1).to_numpy()[:, 0]
    if ap != 930 or calma == "propia": ini = pd.DataFrame(A[:, :ap, 0]).bfill(axis=1).to_numpy()[:, 0]
    c15 = pd.DataFrame(C[:, 14::15]); e = c15.T.ewm(span=20, adjust=False).mean().T.to_numpy(); B = A.reshape(len(A), 92, 15, 5); w = slice(ap // 15, (fin + 5) // 15)
    with np.errstate(invalid="ignore"): toca = (np.nanmax(B[:, w, :, 1], 2) >= e[:, w]) & (np.nanmin(B[:, w, :, 2], 2) <= e[:, w])
    ayer = rango_pct(pd.Series(toca.sum(1).astype(float)).shift(1)) > .5
    if calma == "propia": cal = rango_pct((pd.Series(H - L).shift(1) / pd.Series(atr).shift(1)).to_numpy()) < .6
    else:
        v = pd.read_parquet(VIXP, columns=[calma + "_close"]).iloc[:, 0]; v = v[(v.index < "2026-09-30") & v.notna()] if calma != "vix" else v[v.index < "2026-09-30"]
        j = np.searchsorted(v.index.to_numpy(), dias.to_numpy(), side="left") - 1; x = np.where(j > 0, v.pct_change().to_numpy()[np.maximum(j, 0)], np.nan); cal = rango_pct(x) < .6
    return atr, ayer, cal, (C[:, ap - 1] - ini) / atr


def salir(x, m, s, st, lado_vw, ap, fin):
    """Bruto en puntos y minuto en que queda libre. x: OHLC del día."""
    p = u = x[m, 0]; nivel = p - s * st
    for r in range(m, fin):
        o, hi, lo, ci = x[r, :4]
        if ci != ci: continue
        j = (r - ap) // 5 - 1
        if r > m and (r - ap) % 5 == 0 and lado_vw[j] == -s and lado_vw[j - 1] == -s: return s * (o - p), r
        if (lo <= nivel) if s > 0 else (hi >= nivel): return s * ((nivel if r == m or s * (o - nivel) > 0 else o) - p), r + 1
        u = ci
    return s * (u - p), fin


def dia5(x, ap, nb):
    """Cierres de 5 minutos, máximos, mínimos y lado del VWAP desde la apertura."""
    b = x[ap:ap + 5 * nb].reshape(nb, 5, 5); c = pd.Series(np.r_[pd.Series(x[:ap, 3]).ffill().iloc[-1], x[ap:ap + 5 * nb, 3]]).ffill().to_numpy()[5::5]
    h, l, vol = np.fmax(np.nanmax(b[:, :, 1], 1), c), np.fmin(np.nanmin(b[:, :, 2], 1), c), np.nansum(b[:, :, 4], 1); vw = np.cumsum((h + l + c) / 3 * vol) / np.maximum(np.cumsum(vol), 1); return c, h, l, np.sign(c - vw)


def senales(sym, ap=930, fin=1315, ns=(3, 12), zona=NY, calma="vix", desde=20080101, stop=.4, filtro=None, datos=None):
    """Una fila por ruptura (con y sin contexto), con el resultado ya calculado. La selección y el «una por vez» van después, en `elegir`."""
    import warnings; warnings.simplefilter("ignore", RuntimeWarning)
    A, dias = datos if datos is not None else sesiones(sym, zona); atr, ayer, cal, noche = contexto(A, dias, ap, fin, calma); fe = dias.strftime("%Y%m%d").astype(int).to_numpy(); nb = (fin + 5 - ap) // 5; out = []
    for d in np.flatnonzero((fe >= desde) & (fe <= 20260929) & np.isfinite(atr) & np.isfinite(A[:, fin - 15:fin, 3]).any(1)):
        if a5_bloque(int(fe[d])) != "DESC" or (filtro is not None and not filtro(dias[d])): continue
        x = A[d]; c, h, l, lv = dia5(x, ap, nb); st = stop * atr[d]
        for n in ns:
            f = np.flatnonzero((c[n:] > h[:n].max()) | (c[n:] < l[:n].min()))
            if not len(f) or f[0] + n >= nb - 12: continue
            k = f[0] + n; s = 1 if c[k] > h[:n].max() else -1; m = ap + 5 * (k + 1)
            if not np.isfinite(x[m, 3]): continue
            g, r = salir(x, m, s, st, lv, ap, fin); out.append((sym, int(fe[d]), n, m, r, s, st, x[m, 0], g / st, bool(ayer[d]), bool(cal[d]), float(noche[d])))
    return pd.DataFrame(out, columns=["sym", "fecha", "n", "m", "fin", "s", "st", "px", "bruto", "ayer", "calma", "noche"])


def nctx(o): return o.ayer.astype(int) + o.calma.astype(int) + (o.s * o.noche > .1).astype(int)


def elegir(o, mascara):
    """Filtra y deja una posición por vez por mercado y día (cada día tiene a lo sumo dos rupturas)."""
    o = o[np.asarray(mascara)].sort_values(["sym", "fecha", "m", "n"], kind="stable"); an = o.groupby(["sym", "fecha"]).fin.shift(1); return o[~(o.m < an)].copy()


def costo(sym, esc="base", micro=False):
    M = dict(NQ="MNQ", ES="MES", YM="MYM", RTY="M2K", CL="MCL", GC="MGC"); return friccion_rt_puntos(M[sym] if micro else sym, esc)


def meses_desc(desde, hasta=202609): return [y * 100 + m for y in range(desde // 100, hasta // 100 + 1) for m in range(1, 13) if desde <= y * 100 + m <= hasta and a5_bloque((y * 100 + m) * 100 + 15) == "DESC"]


def resumen(o, desde, col="R", hasta=202609):
    M = meses_desc(desde, hasta); s = o.groupby(o.fecha // 100)[col].sum().reindex(M, fill_value=0.); dd = o.groupby("fecha")[col].sum(); a = np.array(M) // 100; y = s.groupby(a).sum(); sh = lambda v: v.mean() / v.std() * 12 ** .5 if len(v) > 1 and v.std() > 0 else np.nan
    return dict(n=len(o), ops_mes=round(len(o) / len(M), 1), dias_mes=round(len(dd) / len(M), 1), bruto=round(o.bruto.mean(), 3), neto=round(o[col].mean(), 3), t_dia=round(dd.mean() / dd.std() * len(dd) ** .5, 2), sh=round(sh(s), 2), anios=f"{(y > 0).sum()}/{len(y)}", sin3=round(sh(s.sort_values().iloc[:-3]), 2), par=round(sh(s[a % 2 == 0]), 2), impar=round(sh(s[a % 2 == 1]), 2), R_mes=round(s.mean(), 2))
