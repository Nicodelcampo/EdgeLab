"""Qué estaba pasando en todos los mercados en el minuto exacto en que una estrategia entra. Sirve para cualquier regla con operaciones guardadas: una fila por operación, con precios sólo hasta el minuto anterior.

`de_operaciones` ordena la lista; `contexto` da los factores con signo ya puestos a favor (+) o en contra (−) de la operación, y los estados sin signo. Los mercados son objetos con ses, u, F, V, p y ayer (los de momentum_con_motivo_20261226/base.py)."""
# K68: ajusta — usa las matrices sin escalones de contrato.
from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from edgelab.sdk import barrido as R
from edgelab.sdk import china as C
from edgelab.sdk import senales as Q

VENTANAS = (5, 15, 30, 60, 120, 240)


def de_operaciones(T: pd.DataFrame) -> pd.DataFrame:
    """De la lista de docs/estrategias (sesion, lado, entra_ny, R_bruto) a sesión, minuto de Nueva York contado desde esa sesión, lado ±1 y resultado, en orden de tiempo."""
    s = pd.to_datetime(T.sesion.astype(int).astype(str)); m = ((pd.to_datetime(T.entra_ny) - s) // pd.Timedelta("1min")).astype(int); x = pd.DataFrame(dict(mercado=T.mercado, ses=T.sesion.astype(int), minuto=m, lado=T.lado.map({"COMPRA": 1., "VENTA": -1.}), r=T.R_bruto))
    if x.isna().any().any() or not x.minuto.between(Q.M0, 1019).all(): raise ValueError("hay operaciones sin lado, sin resultado o con la entrada fuera de su sesión")
    return x.sort_values(["ses", "minuto", "mercado"], kind="stable").reset_index(drop=True)


def _mira(F: np.ndarray, i: np.ndarray, m: np.ndarray) -> np.ndarray:
    """Último precio antes del minuto m de la fila i; vacío si la sesión no está o no empezó."""
    j = m - Q.M0 - 1; ok = (i >= 0) & (j >= 0) & (j < F.shape[1]); return np.where(ok, F[np.maximum(i, 0), np.clip(j, 0, F.shape[1] - 1)], np.nan).astype(float)


def contexto(X: dict[str, Any], T: pd.DataFrame, n: int = 120) -> tuple[pd.DataFrame, pd.DataFrame]:
    """(con signo a favor de la operación, estados). `T` sale de `de_operaciones`; `n`, operaciones previas con que se mide qué es mucho o poco."""
    ses, m, g = T.ses.to_numpy(int), T.minuto.to_numpy(int), T.lado.to_numpy(float); s: dict[str, Any] = {}; e: dict[str, Any] = {}
    for k, M in X.items():
        F, y = np.asarray(M.F), np.asarray(M.p(960), float); i = np.searchsorted(M.ses, ses); i = np.where((i < len(M.ses)) & (M.ses[np.minimum(i, len(M.ses) - 1)] == ses), i, -1); toma = lambda x, i=i: np.where(i >= 0, np.asarray(x, float)[np.maximum(i, 0)], np.nan)
        a, u, ay = _mira(F, i, m), toma(M.u), toma(M.ayer(y)); prev = M.ayer((y - M.ayer(y)) / M.u)
        for w in VENTANAS: s[f"{k} {w}m"] = (a - _mira(F, i, m - w)) / u
        s[f"{k} desde las 18"] = (a - toma(M.p(Q.minuto("18:06")))) / u; s[f"{k} desde las 16 de ayer"] = (a - ay) / u; s[f"{k} día previo"] = toma(prev); s[f"{k} tarde previa"] = toma(M.ayer((y - M.p(720)) / M.u))
        for w in (5, 20): s[f"{k} {w}d"] = toma(pd.Series(prev).fillna(0).rolling(w).sum())
        e[f"{k} se movió 60m"] = np.abs(s[f"{k} 60m"]); e[f"{k} se movió desde ayer"] = np.abs(s[f"{k} desde las 16 de ayer"]); e[f"{k} rango medio contra 60 días"] = toma(M.u / pd.Series(M.u).rolling(60, min_periods=30).mean().shift(1).to_numpy())
    propio = T.mercado.to_numpy(); s |= {f"el propio, {w}": np.select([propio == k for k in X], [s[f"{k} {w}"] for k in X], np.nan) for w in ("5m", "30m", "120m", "desde las 18", "desde las 16 de ayer", "día previo", "20d")}
    from edgelab.sdk.datos import cargar_vix_dtb3_causal
    v = cargar_vix_dtb3_causal().set_index("fecha").vc; r = C.leer("real").real10; e["VIX"] = C.vispera(np.log(v), ses); e["VIX contra 20 días"] = C.vispera(np.log(v / v.rolling(20).mean()), ses); s["VIX 1d"] = C.vispera(np.log(v).diff(), ses); s["tasa real 5d"] = C.vispera(r.diff(5), ses); e["hora"] = m * 1.
    f = pd.to_datetime(pd.Series(ses).astype(str)); S = pd.DataFrame({k: R.causal(x, n, True) * g for k, x in s.items()}); E = pd.DataFrame({k: R.causal(x, n) for k, x in e.items()}); E["es compra"] = g
    for d in range(5): E[f"día {d}"] = (f.dt.dayofweek == d).to_numpy() * 1.
    return S, E
