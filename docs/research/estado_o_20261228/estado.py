"""K68: excluye — la sesión del empalme y la siguiente; las medias van sobre precios sin escalones. El estado O (tendencia alcista calma) y la comparación con y sin estado, con azar por corrimiento circular. Lo usan `noche_y_mercados.py` y `reglas.py`."""
from __future__ import annotations

import numpy as np
import pandas as pd

from edgelab import costos
from edgelab.sdk import en_cuenta as E, senales as S
from edgelab.sdk.filtros import corrimiento

CORTE = 20180101


def mercado(s, desde=20100601):
    """Mercado, estado propio de cada sesión (1 suba calma, −1 baja calma, 0 nada, vacío si no se sabe), sesiones que sirven, rango medio y costo por operación en rangos."""
    M = S.cargar_con_pasado(s, ("DESC",)); a = S.ancho_sesion(M); e = M.empalme.copy(); e[1:] |= M.empalme[:-1]; ci = M.ultimo(960); c = pd.Series(ci - corrimiento(M)); m = c.rolling(20).mean(); h, l = M.rango(S.M0, 1019); T = pd.Series(h - l); q = (T <= 1.5 * T.shift(1).rolling(20).mean()).shift(1, fill_value=False)
    v = np.where((c > m) & (m > m.shift(6)) & q, 1.0, np.where((c < m) & (m < m.shift(6)) & q, -1.0, 0.0)); v[~(np.isfinite(ci) & np.isfinite(m.shift(6)))] = np.nan; v = M.previo(v); v[pd.to_datetime(M.ses.astype(str)).dayofweek == 0] = 0.0
    hoy = ci[np.isfinite(ci) & M.pedidas()][-1]; k = E.contrato(s); fr = costos.friccion_rt_usd(k, "base") / (costos.tick_value_usd(k) / costos.tick_size(k)); return M, v, M.pedidas() & ~e & np.isfinite(a) & np.isfinite(v) & (M.ses >= desde), a, fr * M.previo(ci) / hoy / a


def con_y_sin(Y, w):
    """t de Welch de la media con etiqueta menos sin ella, columna por columna. `w`: una etiqueta por fila (repartos × días)."""
    w = np.atleast_2d(w).astype(float); ok = np.isfinite(Y).astype(float); Z = np.nan_to_num(Y); r = []
    for u in (w, 1 - w): n = u @ ok; s = u @ Z; q = u @ Z ** 2; m = s / np.maximum(n, 1); r += [n, m, (q / np.maximum(n, 1) - m ** 2) / np.maximum(n - 1, 1)]
    t = (r[1] - r[4]) / np.sqrt(np.maximum(r[2] + r[5], 1e-12)); return np.where((r[0] >= 20) & (r[3] >= 20), t, np.nan), np.where(r[0] > 0, r[1], np.nan), np.where(r[3] > 0, r[4], np.nan), r[0]


def tabla(Y, w, dia, lados=2, n=1000):
    """Con y sin estado en las dos épocas, y p de cada columna y del máximo contra el estado corrido en el tiempo desde 2018."""
    Y = pd.DataFrame(Y); X = Y.to_numpy(float); k = dia >= CORTE; t, c, s, m = (z[0] for z in con_y_sin(X[k], w[k])); tb, cb, sb, _ = (z[0] for z in con_y_sin(X[~k], w[~k])); g = np.random.default_rng(5); L = int(k.sum()); W = np.stack([np.roll(w[k], j) for j in g.choice(np.arange(20, L - 20), min(n, L - 40), replace=False)]); A = con_y_sin(X[k], W)[0]; f = np.abs if lados == 2 else (lambda z: z); mx = np.nanmax(f(A), 1)
    D = pd.DataFrame(dict(que=Y.columns, n_con=m, con=c, sin=s, t=t, p=np.nanmean(f(A) >= f(t), 0), p_max=[(mx >= z).mean() for z in f(t)], con_antes=cb, sin_antes=sb, t_antes=tb)); D.loc[D.t.isna(), ["p", "p_max"]] = np.nan; D["pasa"] = (f(D.t) >= 3) & ((D.t * D.t_antes > 0) | D.t_antes.isna()) & (D.p_max < .05); print("azar, máximo p95:", np.quantile(mx, .95).round(2)); return D


def media_t(d, dia):
    """Neto por operación y t agrupado por día, desde 2018 y antes."""
    r = {}
    for e, k in (("", dia >= CORTE), ("_antes", dia < CORTE)):
        x = d[k & np.isfinite(d)]; g = pd.Series(x).groupby(dia[k & np.isfinite(d)]); s = g.sum() - 0; r |= {f"n{e}": len(x), f"neto{e}": x.mean() if len(x) else np.nan, f"t{e}": s.mean() / s.std() * len(s) ** .5 if len(s) > 5 else np.nan}
    return r
