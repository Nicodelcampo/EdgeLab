"""Señales diarias definidas una sola vez: cada una dice, por sesión, si está activa, de qué lado y desde qué minuto se conoce.

Una señal recibe un `Mercado` (matrices sesión × minuto, hora NY, la noche en minutos negativos) y devuelve `activa` y `valida` (booleanos por
sesión) y `lado` (±1; también en los días inactivos: es la misma operación sin la condición, el placebo). `desde` es el primer minuto de la
sesión en que ya se conoce y `hasta(salida)` filtra sesiones según la salida. Señal nueva = una función más y su línea en `SENALES`."""
# K68: excluye — lo que cruza sesiones usa sólo pares contiguos y la tabla de sesiones ya ajustada; el IBS vive dentro de una sesión.
# K61: todo lo de la víspera pasa por `previo`, que exige sesión anterior contigua.
from __future__ import annotations

from dataclasses import dataclass
import datetime as dt
import gc
import os
from functools import lru_cache
from pathlib import Path
from typing import Any, Callable

import numpy as np
import pandas as pd

from edgelab.calendario_fomc import anuncios, sesiones_pre_fomc
from edgelab.research import catalogo_condiciones as CC
from edgelab.sdk import cot as COT
from edgelab.sdk import opciones_qqq as OQ
from edgelab import noticias
from edgelab.sdk.datos import cargar_sesiones_nt8, raiz_datos, sesiones_y_velas_nt8

M0, COLUMNAS_MIN = -360, 1380          # 18:00 de la víspera; hasta 16:59
MICRO = {"ES": "MES", "NQ": "MNQ", "YM": "MYM", "RTY": "M2K", "GC": "MGC"}
IV = {"ES": "vix_close", "NQ": "vxn_close", "YM": "vxd_close", "RTY": "rvx_close", "GC": "gvz_close"}
INDICES = ("ES", "NQ", "YM", "RTY")
FUTUROS_16 = ("ES", "NQ", "YM", "RTY", "EMD", "GC", "SI", "HG", "CL", "NG", "ZN", "ZB", "6E", "6B", "6J", "NKD")


def minuto(hhmm: str) -> int:
    """Minuto de la sesión: 18:05 → -355, 09:30 → 570."""
    m = int(hhmm[:2]) * 60 + int(hhmm[3:]); return m - 1440 if m >= 1080 else m


@dataclass
class Mercado:
    sym: str; ses: np.ndarray; bloque: np.ndarray; contigua: np.ndarray; empalme: np.ndarray
    O: np.ndarray; H: np.ndarray; L: np.ndarray; C: np.ndarray; S: pd.DataFrame; V: np.ndarray | None = None

    def col(self, m: int) -> int: return m - M0

    def previo(self, x: np.ndarray) -> np.ndarray:
        """Valor de la sesión anterior; vacío si la anterior no es contigua."""
        y = np.full(len(x), np.nan); y[1:] = np.asarray(x, float)[:-1]; y[~self.contigua] = np.nan; return y

    def primera(self, X: np.ndarray, a: int, tolerancia: int) -> np.ndarray:
        """Primer valor presente en [a, a + tolerancia]."""
        W = X[:, self.col(a):self.col(a + tolerancia) + 1]; ok = np.isfinite(W); i = ok.argmax(1)
        return np.where(ok.any(1), W[np.arange(len(W)), i], np.nan)

    def rango(self, a: int, b: int) -> tuple[np.ndarray, np.ndarray]:
        """Máximo y mínimo de [a, b)."""
        s = slice(self.col(a), self.col(b)); H, L = self.H[:, s], self.L[:, s]; hay = np.isfinite(H).any(1)
        return np.where(hay, np.nanmax(np.where(np.isfinite(H), H, -np.inf), 1), np.nan), np.where(hay, np.nanmin(np.where(np.isfinite(L), L, np.inf), 1), np.nan)


def cargar(sym: str, bloques: tuple[str, ...] = ("DESC",)) -> Mercado:
    S, D = sesiones_y_velas_nt8(sym, bloques); m = D.m.to_numpy(); m = np.where(m >= 1080, m - 1440, m); f = D.f.to_numpy()
    ok = m - M0 < COLUMNAS_MIN; i, j = np.searchsorted(S.index.to_numpy(), f[ok]), (m - M0)[ok]; X = {}
    for k in ("o", "h", "l", "c", *(("v",) if "v" in D else ())): X[k] = np.full((len(S), COLUMNAS_MIN), np.nan); X[k][i, j] = D[k].to_numpy(float)[ok]
    return Mercado(sym, S.index.to_numpy(np.int64), S.blq.to_numpy(str), S.contigua.to_numpy(bool), S.empalme.to_numpy(bool), X["o"], X["h"], X["l"], X["c"], S, X.get("v"))


def _cboe() -> pd.DataFrame:
    d = pd.read_parquet(raiz_datos() / "m1nt8" / "cboe_volatility_daily.parquet"); d.index = pd.to_datetime(d.index).tz_localize(None)
    return d[d.index < pd.Timestamp("2026-10-01")].sort_index()


def _de_la_vispera(M: Mercado, x: pd.Series, dias: int = 4) -> np.ndarray:
    """Último cierre diario estrictamente anterior a la sesión y de hace no más de `dias` días corridos."""
    x = x.dropna(); t = pd.to_datetime(M.ses.astype(str), format="%Y%m%d").to_numpy(); k = np.searchsorted(x.index.to_numpy(), t, side="left") - 1
    v = np.where(k >= 0, x.to_numpy(float)[np.maximum(k, 0)], np.nan); d = (t - x.index.to_numpy()[np.maximum(k, 0)]) / np.timedelta64(1, "D")
    return np.where(d <= dias, v, np.nan)


def movimiento_implicito(M: Mercado) -> np.ndarray:
    """Movimiento de un día (1 desvío, en puntos) según el índice de volatilidad del mercado al cierre de la víspera: a diferencia del ATR
    de 20 días, ya refleja un salto reciente de la volatilidad."""
    return M.previo(M.primera(M.O, 955, 5)) * _de_la_vispera(M, _cboe()[IV[M.sym]]) / 100 / 252 ** 0.5


def _z6(x: pd.Series) -> pd.Series: return (x - x.rolling(6).mean()) / x.rolling(6).std()


def _r(activa: np.ndarray, valida: np.ndarray, lado: int = 1) -> dict[str, np.ndarray]:
    return dict(activa=np.asarray(activa, bool) & valida, valida=np.asarray(valida, bool), lado=np.full(len(valida), float(lado)))


def _ibs(M: Mercado, cierre: str) -> np.ndarray:
    """(cierre − mínimo) / rango de 09:30–15:55. `apertura_1555`: cierra con la apertura de las 15:55; `ultima`: con el cierre de esa vela."""
    if cierre == "apertura_1555": (h, l), c = M.rango(570, 955), M.primera(M.O, 955, 5)
    else:
        (h, l), W = M.rango(570, 956), M.C[:, M.col(570):M.col(956)]; ok = np.isfinite(W); u = W.shape[1] - 1 - ok[:, ::-1].argmax(1)
        c = np.where(ok.any(1), W[np.arange(len(W)), u], np.nan)
    with np.errstate(invalid="ignore", divide="ignore"): return np.where(h > l, (c - l) / (h - l), np.nan)


def ibs(M: Mercado, tope: float = 0.10, cierre: str = "apertura_1555"):
    x = M.previo(_ibs(M, cierre)); return _r(x < tope, np.isfinite(x))


def ibs_hoy(M: Mercado, tope: float = 0.10):
    x = _ibs(M, "apertura_1555"); return _r(x < tope, np.isfinite(x))


def c2_vz(M: Mercado, umbral: float = -1.0):
    c = _cboe(); a, b = c[IV[M.sym]], c["vix9d_close"]; ok = a.notna() & b.notna(); x = _de_la_vispera(M, 0.5 * (_z6(a[ok]) + _z6(b[ok]))); return _r(x < umbral, np.isfinite(x))


def estres_vix(M: Mercado, veces: float = 1.15):
    v = _cboe()["vix_close"].dropna(); x = _de_la_vispera(M, v / v.rolling(20).mean()); return _r(x > veces, np.isfinite(x))


def descompresion_vix9d(M: Mercado, alto: float = 1.10, memoria: int = 10, sesiones: int = 3):
    """ID08: VIX9D/VIX vuelve a menos de 1 tras superar `alto` en los últimos `memoria` cierres; activa `sesiones` sesiones."""
    c = _cboe(); r = (c["vix9d_close"] / c["vix_close"]).dropna(); cruce = (r < 1) & (r.shift(1) >= 1) & (r.rolling(memoria).max() >= alto)
    x = _de_la_vispera(M, cruce.astype(float).rolling(sesiones).max()); return _r(x > 0, np.isfinite(x))


def pre_fomc(M: Mercado):
    dia = np.isin(M.ses, list(anuncios())); return _r(dia, np.ones(len(dia), bool))


def _posicion_en_el_mes(M: Mercado) -> tuple[np.ndarray, np.ndarray]:
    """Orden de la sesión entre los hábiles de su mes, desde el principio (1, 2, …) y desde el final (1 = último)."""
    ini, fin, memo = np.zeros(len(M.ses), int), np.zeros(len(M.ses), int), {}
    for i, f in enumerate(M.ses):
        y, m = int(f) // 10000, int(f) // 100 % 100; h = memo.setdefault((y, m), [d.year * 10000 + d.month * 100 + d.day for d in CC._habiles_del_mes(y, m)])
        k = int(np.searchsorted(h, f)); ini[i], fin[i] = k + 1, len(h) - k
    return ini, fin


def cambio_de_mes(M: Mercado, ultimos: int = 1, primeros: int = 3):
    a, b = _posicion_en_el_mes(M); return _r((b <= ultimos) | (a <= primeros), np.ones(len(a), bool))


def fin_de_mes(M: Mercado, ultimos: int = 2):
    _, b = _posicion_en_el_mes(M); return _r(b <= ultimos, np.ones(len(b), bool))


def cot(M: Mercado, clase: str = "especulador", umbral: float = 0.0):
    """Contra el cambio semanal de la posición neta de una clase de operador; el informe se usa de lunes a viernes de la semana siguiente."""
    z = _de_la_vispera(M, COT.cambio_z(M.sym, clase), 5); return dict(activa=np.abs(z) > umbral, valida=np.isfinite(z) & (z != 0), lado=np.where(z > 0, -1.0, 1.0))


def iv_nasdaq(M: Mercado, medida: str = "pendiente", percentil: float = 0.8):
    """Estado alto de la volatilidad implícita propia del Nasdaq. `pendiente_abs`: iv7 > iv30; `pendiente_cboe`: VIX9D > VIX, el control del S&P."""
    if medida == "pendiente_abs": x, u = OQ.serie()["pendiente"], 1.0
    elif medida == "pendiente_cboe": c = _cboe(); x, u = (c["vix9d_close"] / c["vix_close"]), 1.0
    else: x, u = OQ.percentil(medida), percentil
    x = _de_la_vispera(M, x); return _r(x > u, np.isfinite(x))


def prima_iv(M: Mercado, desde: float = 0.8, hasta: float = 1.0, medida: str = "prima", ventana: int = 252, indice_iv: str | None = None):
    """Prima de volatilidad del propio índice (VIX, VXN, VXD, RVX o GVZ al cuadrado menos la varianza realizada de 20 cierres), por percentil de `ventana` sesiones.
    `medida`: `prima`, o sus dos partes como control: `implicita` y `realizada`; `indice_iv` permite forzar una columna de CBOE (p. ej. `vxn_close` en ES)."""
    iv = _de_la_vispera(M, _cboe()[indice_iv or IV[M.sym]]) / 100; c = M.S.c16.to_numpy(float); r = np.log(c / M.previo(c)); r[M.empalme] = np.nan
    rv = M.previo((pd.Series(r) ** 2).rolling(20, min_periods=15).mean().to_numpy() * 252); x = {"prima": iv ** 2 - rv, "implicita": iv, "realizada": rv}[medida]
    q = pd.Series(np.where(np.isfinite(iv) & np.isfinite(rv), x, np.nan)).dropna(); q = q.rolling(ventana, min_periods=ventana // 2).rank(pct=True).reindex(range(len(x))).to_numpy(); return _r((q > desde) & (q <= hasta), np.isfinite(q))


def _rango_previo(x: np.ndarray, ventana: int = 250) -> np.ndarray:
    """Percentil de cada valor contra los `ventana` valores válidos anteriores (sin contarse)."""
    y, v = np.full(len(x), np.nan), np.flatnonzero(np.isfinite(x)); z = x[v]
    for i in range(ventana // 2, len(v)): y[v[i]] = (z[max(0, i - ventana):i] < z[i]).mean()
    return y


@lru_cache(maxsize=4)
def _desvio_60_40(bloques: tuple[str, ...]) -> pd.DataFrame:
    """Cartera 60 % ES / 40 % ZN a los precios de las 16:00: `s` es el desvío medio del peso de ES sobre 26 bandas de rebalanceo (0 a 2,5 %), tomado
    antes de rebalancear (Harvey, Mazzoleni y Melone, NBER 33554); `r1` y `r5`, ventaja de ES sobre ZN en 1 y 5 sesiones, son el control de reversión simple;
    `acciones` y `bonos`, sus dos partes en 1 sesión."""
    A, B = (cargar_sesiones_nt8(k, bloques).set_index("fecha") for k in ("ES", "ZN")); f = A.index.intersection(B.index); A, B = A.loc[f], B.loc[f]
    sigue = (A.contigua & B.contigua).to_numpy(bool); R = []
    for X in (A, B): c = X.c16.to_numpy(float); r = np.r_[np.nan, c[1:] / c[:-1] - 1]; r[X.empalme.to_numpy(bool)] = 0.0; R.append(np.where(np.isfinite(r), r, 0.0))
    banda = np.arange(26) / 1000; w = np.full(26, 0.6); s = np.full(len(f), np.nan); d = R[0] - R[1]; r5 = np.full(len(f), np.nan); desde = 0
    for i in range(len(f)):
        if not sigue[i]: w[:] = 0.6; desde = i; continue
        w = w * (1 + R[0][i]) / (w * (1 + R[0][i]) + (1 - w) * (1 + R[1][i])); s[i] = (w - 0.6).mean(); w = np.where(np.abs(w - 0.6) > banda, 0.6, w)
        if i - desde >= 5: r5[i] = d[i - 4:i + 1].sum()
    return pd.DataFrame(dict(s=s, r1=np.where(sigue, d, np.nan), r5=r5, acciones=np.where(sigue, R[0], np.nan), bonos=np.where(sigue, -R[1], np.nan)), index=f)


def rebalanceo_60_40(M: Mercado, medida: str = "s", percentil: float = 0.67, solo: int = 0):
    """Contra el desvío: si las acciones quedaron pesadas, vende índices y compra bonos. `solo`: +1 sólo las compras, −1 sólo las ventas."""
    x = _desvio_60_40(tuple(sorted(set(M.bloque))))[medida]; z = M.previo(x.reindex(M.ses).to_numpy()); q = M.previo(pd.Series(_rango_previo(x.abs().to_numpy()), index=x.index).reindex(M.ses).to_numpy())
    lado = np.where(z > 0, -1.0, 1.0) * (1 if M.sym in INDICES else -1); val = np.isfinite(z) & np.isfinite(q) & (z != 0) & ((solo == 0) | (lado == solo)); return dict(activa=(q >= percentil) & val, valida=val, lado=lado)


def sorpresa_de_miedo(M: Mercado, desde: float = 0.8, hasta: float = 1.01, medida: str = "residuo", ventana: int = 250):
    """Cuánto subió la volatilidad implícita por encima de lo que explica el retorno del día (16:14 a 16:14, a la hora del cierre del índice), por percentil.
    `medida` = `caida`: el control, la caída del día por sí sola."""
    iv = np.log(_cboe()[IV[M.sym]].dropna()); t = pd.to_datetime(M.ses.astype(str), format="%Y%m%d"); v = iv.reindex(t).to_numpy(); c = M.primera(M.O, 974, 5)
    r, dv = np.log(c / M.previo(c)), v - M.previo(v); r[M.empalme] = np.nan; ok = np.flatnonzero(np.isfinite(r) & np.isfinite(dv)); X = np.c_[np.ones(len(r)), r, np.minimum(r, 0)]; e = np.full(len(r), np.nan)
    for j in range(ventana // 2, len(ok)): k = ok[max(0, j - ventana):j]; i = ok[j]; e[i] = dv[i] - X[i] @ np.linalg.lstsq(X[k], dv[k], rcond=None)[0]
    q = M.previo(_rango_previo(e if medida == "residuo" else np.where(np.isfinite(e), -r, np.nan), ventana)); return _r((q >= desde) & (q < hasta), np.isfinite(q))


def tercer_viernes(M: Mercado, lado: int = 1):
    """Vencimiento mensual con liquidación a la apertura. El placebo son los otros viernes."""
    t = pd.to_datetime(M.ses.astype(str), format="%Y%m%d"); v = (t.dayofweek == 4); return _r(v & (t.day >= 15) & (t.day <= 21), np.asarray(v), lado)


def predato(M: Mercado, eventos: "list[str]" = ("NFP_EMPLOYMENT_SITUATION", "ISM_MANUFACTURING_PMI"), vix_sube: int = 1, sesiones: int = 5):
    """Noche previa a un dato macro con el VIX más alto que hace `sesiones` cierres (`vix_sube` 1; −1 más bajo; 0 cualquiera). El placebo son las noches sin dato
    con la misma condición. Quedan afuera las vísperas de FOMC."""
    c = noticias.cargar(); c = c[c.evento.isin(eventos)].ts_utc.dt.tz_convert("America/New_York"); dia = np.isin(M.ses, (c.dt.year * 10000 + c.dt.month * 100 + c.dt.day).to_numpy())
    v = _cboe()["vix_close"].dropna(); d = _de_la_vispera(M, v - v.shift(sesiones)); val = np.isfinite(d) & ~np.isin(M.ses, list(anuncios())) & ((vix_sube == 0) | (np.sign(d) == vix_sube)); return _r(dia, val)


def dia_extremo(M: Mercado, percentil: float = 0.8, lado: int = 1, hora: str = "15:30"):
    """A favor (`lado` 1) o en contra (−1) del movimiento desde el cierre de la víspera, medido a `hora`, si es grande contra las 250 sesiones previas."""
    r = M.primera(M.O, minuto(hora), 5) / M.previo(M.S.c16.to_numpy(float)) - 1; r[M.empalme] = np.nan; q = _rango_previo(np.abs(r))
    val = np.isfinite(r) & np.isfinite(q) & (r != 0); return dict(activa=(q >= percentil) & val, valida=val, lado=np.where(r > 0, 1.0, -1.0) * lado)


def caida_fuerte(M: Mercado, percentil: float = 0.8, ventana: int = 250, propia: bool = False):
    """Compra la sesión siguiente a una caída de 16:00 a 16:00 que, por tamaño, supera `percentil` de los movimientos (subas y bajas) de las `ventana` sesiones
    previas. La caída es la del ES para todos los índices, o la `propia`."""
    if propia: c = M.S.c16.to_numpy(float); x = pd.Series(c / M.previo(c) - 1, index=M.ses); x[M.empalme] = np.nan
    else: x = _desvio_60_40(tuple(sorted(set(M.bloque))))["acciones"]
    z = M.previo(x.reindex(M.ses).to_numpy()); q = M.previo(pd.Series(_rango_previo(x.abs().to_numpy(), ventana), index=x.index).reindex(M.ses).to_numpy()); return _r((z < 0) & (q >= percentil), np.isfinite(z) & np.isfinite(q))


def combinada(M: Mercado, de: "list[str | dict]", minimo: int = 1, sin: "list[str | dict] | None" = None):
    """Activa si al menos `minimo` de las señales `de` lo están y ninguna de `sin`; cada una es su nombre o {"senal", "parametros"}. Sólo compra: una señal
    de lado vendedor no cuenta. Una señal sin dato ese día cuenta como inactiva."""
    def una(k: "str | dict") -> dict[str, np.ndarray]:
        k = {"senal": k} if isinstance(k, str) else k; s = SENALES[k["senal"]]
        if s.hasta or s.desde > M0: raise ValueError("combinada: sólo señales conocidas al abrir la sesión y sin tope de salida")
        q = s.funcion(M, **{**(s.parametros or {}), **k.get("parametros", {})}); return dict(q, activa=q["activa"] & (q["lado"] > 0))
    A, B = [una(k) for k in de], [una(k) for k in sin or []]; n, no = (sum((q["activa"].astype(int) for q in X), np.zeros(len(M.ses), int)) for X in (A, B))
    return _r((n >= minimo) & (no == 0), np.logical_or.reduce([q["valida"] for q in A]))


@lru_cache(maxsize=4)
def _japon_nocturno(bloques: tuple[str, ...]) -> pd.DataFrame:
    """Idea 14: z1 = ret 6J 18:00-09:30 NY; z2 = ret (NKD - ES) 19:00-02:00 NY; compuesto = z2 - z1 (causal, desvio previo 120 sesiones)."""
    def _ret(sym: str, a: int, b: int, ta: int, tb: int) -> pd.Series:
        X = cargar(sym, bloques); r = np.log(X.primera(X.O, b, tb) / X.primera(X.O, a, ta)); r[X.empalme | ~X.contigua] = np.nan
        s = pd.Series(r, index=X.ses); del X; gc.collect(); return s
    r6j = _ret("6J", -360, 570, 15, 5); rnkd = _ret("NKD", -300, 120, 15, 10); res = _ret("ES", -300, 120, 15, 10)
    idx = r6j.index.intersection(rnkd.index).intersection(res.index); r6j = r6j.reindex(idx); dne = rnkd.reindex(idx) - res.reindex(idx)
    z1 = r6j / r6j.rolling(120, min_periods=60).std().shift(1); z2 = dne / dne.rolling(120, min_periods=60).std().shift(1)
    return pd.DataFrame(dict(z1=z1, z2=z2, compuesto=z2 - z1), index=idx)


def japon_compuesto(M: Mercado, modo: str = "compuesto", percentil: float = 0.6667, ventana: int = 120, solo: int = 0):
    """Idea 14: S = z2 - z1 (o `z1`/`z2` solos). Si |S| >= `percentil` de las `ventana` sesiones previas, opera `signo(S)`. `solo`: +1 largos, -1 cortos."""
    s = _japon_nocturno(tuple(sorted(set(M.bloque))))[modo].reindex(M.ses).to_numpy(float); q = _rango_previo(np.abs(s), ventana)
    lado = np.where(s > 0, 1.0, -1.0); val = np.isfinite(s) & np.isfinite(q) & (s != 0) & ((solo == 0) | (lado == solo))
    return dict(activa=(q >= percentil) & val, valida=val, lado=lado)


def ruptura_24h_ny(M: Mercado, hora: str = "10:00", lado: int = 1, modo: str = "ruptura"):
    """Idea 12: en 10:00 (vela H1 09:00-09:59) o 11:00 (10:00-10:59, sólo si no rompió a las 10:00), cierre más allá del extremo de las 24h previas.
    `modo` = `control_positivo`: misma hora y retorno 24h del mismo signo sin exigir ruptura."""
    def _cierre_h(a: int, b: int) -> np.ndarray:
        W = M.C[:, M.col(a):M.col(b)]; ok = np.isfinite(W); u = W.shape[1] - 1 - ok[:, ::-1].argmax(1)
        return np.where(ok.any(1), W[np.arange(len(W)), u], np.nan)
    def _ext_previo(h_ini: int, sgn: int) -> np.ndarray:
        X = M.H if sgn > 0 else M.L; fn = np.nanmax if sgn > 0 else np.nanmin; inf = -np.inf if sgn > 0 else np.inf
        curr = X[:, M.col(-360):M.col(h_ini)]; prev = np.full((len(M.ses), M.col(1020) - M.col(h_ini)), np.nan)
        prev[1:] = X[:-1, M.col(h_ini):M.col(1020)]; prev[~M.contigua] = np.nan
        B = np.concatenate([prev, curr], axis=1); hay = np.isfinite(B).any(1)
        return np.where(hay, fn(np.where(np.isfinite(B), B, inf), axis=1), np.nan)
    c10, e10 = _cierre_h(540, 600), _ext_previo(540, lado); rom10 = (lado * (c10 - e10) > 0) & np.isfinite(c10) & np.isfinite(e10)
    limpia = M.contigua & ~M.empalme
    if hora == "10:00":
        c, ex, prev_o = c10, e10, M.previo(M.primera(M.O, 540, 10)); ok_base = limpia & np.isfinite(c) & np.isfinite(ex)
        act = (rom10 if modo == "ruptura" else (np.isfinite(prev_o) & (lado * (c - prev_o) > 0))) & ok_base
        val = ok_base if modo == "ruptura" else (limpia & np.isfinite(c) & np.isfinite(prev_o))
    else:
        c11, e11 = _cierre_h(600, 660), _ext_previo(600, lado); rom11 = (lado * (c11 - e11) > 0) & np.isfinite(c11) & np.isfinite(e11)
        prev_o = M.previo(M.primera(M.O, 600, 10)); ok_base = limpia & np.isfinite(c11) & np.isfinite(e11)
        act = ((rom11 & ~rom10) if modo == "ruptura" else (np.isfinite(prev_o) & (lado * (c11 - prev_o) > 0))) & ok_base
        val = ok_base if modo == "ruptura" else (limpia & np.isfinite(c11) & np.isfinite(prev_o))
    return _r(act, val, lado)


def gap_domingo(M: Mercado, umbral: float = 0.15):
    """Idea 15: reapertura dominical CME (sesión de lunes). Contra el gap >= `umbral` * ATR20 previo."""
    es_lunes = pd.to_datetime(M.ses.astype(str), format="%Y%m%d").dayofweek.to_numpy() == 0
    gap = M.primera(M.O, -360, 15) - M.previo(M.S.c16.to_numpy(float)); gap[M.empalme | ~M.contigua] = np.nan
    h, l = M.rango(570, 956); u = pd.Series(np.where(h > l, h - l, np.nan)).rolling(20, min_periods=10).mean().shift(1).to_numpy()
    val = es_lunes & np.isfinite(gap) & np.isfinite(u) & (u > 0) & (gap != 0)
    return dict(activa=val & (np.abs(gap) >= umbral * u), valida=val, lado=np.where(gap > 0, -1.0, 1.0))


def siempre(M: Mercado, lado: int = 1, dias: "list[int] | None" = None):
    """Activa en todas las sesiones (o en los días de semana indicados, 0=lun..4=vie); útil para ventanas horarias puras como Oro Overnight."""
    n = len(M.ses); val = np.ones(n, bool)
    if dias is None: return _r(val, val, lado)
    dow = pd.to_datetime(M.ses.astype(str), format="%Y%m%d").dayofweek.to_numpy()
    return _r(np.isin(dow, list(dias)), val, lado)


def goldman_roll(M: Mercado, desde_dia: int = 5, hasta_dia: int = 9, lado: int = 1):
    """Ventana de roll de índices de materias primas (GSCI/BCOM): días hábiles `desde_dia` a `hasta_dia` del mes. Placebo: resto del mes."""
    ini, _ = _posicion_en_el_mes(M); return _r((ini >= desde_dia) & (ini <= hasta_dia), np.ones(len(ini), bool), lado)


def calendario_flujo(M: Mercado, tipo: str = "vix_expiry", lado: int = 1):
    """Eventos institucionales de calendario aún no medidos intradía: `vix_expiry`, `fomc_minutes`, `fed_testimony`, `russell_recon`, `rebal_trim`."""
    n = len(M.ses); t = pd.to_datetime(M.ses.astype(str), format="%Y%m%d")
    if tipo == "vix_expiry":
        cal = pd.read_parquet(raiz_datos() / "m1nt8" / "us_market_events_calendar_2006_2026.parquet")
        cal.index = pd.to_datetime(cal.index).tz_localize(None)
        cal = cal[cal.index < pd.Timestamp("2026-10-01")]
        fechas = set((cal.index[cal["is_vix_expiry"].astype(bool)].year * 10000 + cal.index[cal["is_vix_expiry"].astype(bool)].month * 100 + cal.index[cal["is_vix_expiry"].astype(bool)].day).to_numpy())
        return _r(np.isin(M.ses, list(fechas)), np.ones(n, bool), lado)
    if tipo in ("fomc_minutes", "fed_testimony"):
        ev = "FOMC_MINUTES" if tipo == "fomc_minutes" else "FED_CHAIR_TESTIMONY"
        c = noticias.cargar(); c = c[c.evento == ev].ts_utc.dt.tz_convert("America/New_York")
        fechas = (c.dt.year * 10000 + c.dt.month * 100 + c.dt.day).to_numpy()
        return _r(np.isin(M.ses, fechas), np.ones(n, bool), lado)
    if tipo == "russell_recon":
        _, fin = _posicion_en_el_mes(M)
        return _r((t.month.to_numpy() == 6) & (fin <= 10), np.ones(n, bool), lado)
    if tipo == "rebal_trim":
        m = t.month.to_numpy(); d = t.day.to_numpy()
        return _r(np.isin(m, [3, 6, 9, 12]) & (d >= 13) & (d <= 21), np.ones(n, bool), lado)
    raise ValueError(f"calendario_flujo: tipo desconocido {tipo!r}")


def temporada_nkd(M: Mercado, desplazamiento_dias: int = 0):
    """Idea 81: ventana congelada de TEMPORADA_INTL4 (lunes cae 10..45 días tras fin de trimestre) aplicada al futuro CME NKD (sin swap)."""
    act = np.zeros(len(M.ses), bool)
    for i, f in enumerate(M.ses):
        d0 = dt.date(int(f) // 10000, int(f) // 100 % 100, int(f) % 100) + dt.timedelta(days=desplazamiento_dias)
        lunes = d0 - dt.timedelta(days=d0.weekday())
        qm = (lunes.month - 1) // 3 * 3
        fin_q = dt.date(lunes.year - 1, 12, 31) if qm == 0 else dt.date(lunes.year, qm + 1, 1) - dt.timedelta(days=1)
        dias = (lunes - fin_q).days
        act[i] = (10 <= dias <= 45) and (d0.weekday() < 5)
    return _r(act, np.ones(len(M.ses), bool), 1)


def _vol_surface() -> pd.DataFrame:
    cands = [p for p in (os.environ.get("EDGELAB_VOL_SURFACE"), raiz_datos() / "cboe_vol_surface" / "vol_surface_daily_pre20261001.parquet",
                         Path("E:/DatosNuevos_EdgeLab/cboe_vol_surface/vol_surface_daily_pre20261001.parquet")) if p]
    for p in cands:
        pp = Path(p)
        if pp.exists():
            d = pd.read_parquet(pp); d.index = pd.to_datetime(d.index).tz_localize(None)
            return d[d.index < pd.Timestamp("2026-10-01")].sort_index()
    raise FileNotFoundError("No se encontró vol_surface_daily_pre20261001.parquet")


def _credito_hyg_lqd() -> pd.Series:
    fp = raiz_datos() / "fabrica_primas_prop"
    h = pd.read_parquet(fp / "HYG.parquet"); l = pd.read_parquet(fp / "LQD.parquet")
    sh = pd.Series(h["c"].to_numpy(float), index=pd.to_datetime(h["fecha"].astype(int).astype(str), format="%Y%m%d"))
    sl = pd.Series(l["c"].to_numpy(float), index=pd.to_datetime(l["fecha"].astype(int).astype(str), format="%Y%m%d"))
    r = (sh / sl).dropna(); return r[r.index < pd.Timestamp("2026-10-01")].sort_index()


def vol_surface(M: Mercado, modo: str = "id10_estres", lado: int = 1):
    """Superficie de volatilidad CBOE (VVIX, VIX3M, VIX6M, VIX1D) y crédito HYG/LQD (causal D-1)."""
    if modo == "id10_estres":
        vs = _vol_surface()
        vv = _de_la_vispera(M, vs["VVIX"]); sl = _de_la_vispera(M, vs["slope_3m_6m"])
        val = np.isfinite(vv) & np.isfinite(sl)
        return _r((vv > 115.0) & (sl < 0.0), val, lado)
    if modo == "vol_target_corto":
        vs = _vol_surface(); cr = _credito_hyg_lqd(); cr5 = np.log(cr / cr.shift(5))
        rv3 = _de_la_vispera(M, vs["ratio_vix_3m"]); dcr = _de_la_vispera(M, cr5)
        c = M.S.c16.to_numpy(float); ret_prev = M.previo(c / M.previo(c) - 1); ret_prev[M.empalme] = np.nan
        val = np.isfinite(rv3) & np.isfinite(dcr) & np.isfinite(ret_prev)
        return _r((rv3 > 1.0) & (dcr < 0.0) & (ret_prev < 0.0), val, lado)
    if modo == "credito_estres":
        cr = _credito_hyg_lqd(); cr5 = np.log(cr / cr.shift(5))
        x = _de_la_vispera(M, cr5); q = _rango_previo(x, 252)
        val = np.isfinite(x) & np.isfinite(q)
        return _r(q <= 0.20, val, lado)
    if modo == "vix1d_alto":
        c = _cboe(); r = (c["vix1d_close"] / c["vix9d_close"]).dropna()
        x = _de_la_vispera(M, r); val = np.isfinite(x)
        return _r(x > 1.05, val, lado)
    if modo == "vxn_vix_spread":
        c = _cboe(); r = (c["vxn_close"] / c["vix_close"]).dropna()
        x = _de_la_vispera(M, r); q = _rango_previo(x, 252); val = np.isfinite(x) & np.isfinite(q)
        return _r(q >= 0.80, val, lado)
    raise ValueError(f"vol_surface: modo desconocido {modo!r}")


def poscierre(M: Mercado, caida: float = 0.12, desde: str = "15:55", hasta: str = "16:45"):
    """Compra la noche siguiente a una caída de más de `caida` ATR20 entre `desde` y `hasta`, después del cierre del contado: quien absorbió la venta del cierre la devuelve de noche."""
    h, l = M.rango(570, 956); u = pd.Series(np.where(h > l, h - l, np.nan)).rolling(20, min_periods=10).mean().shift(1).to_numpy()
    x = M.previo(np.where(~M.empalme, (M.primera(M.O, minuto(hasta), 9) - M.primera(M.O, minuto(desde), 9)) / u, np.nan)); return _r(x < -caida, np.isfinite(x))


def desinfle_vol(M: Mercado, pico: float = 0.8, baja: float = 0.05, ventana: int = 250, memoria: int = 6):
    """Primer cierre en que se desinfla un pico de volatilidad en al menos una curva: VIX9D/VIX o VIX/VIX3M (baja mayor que `baja` desde el máximo de `memoria`
    cierres) o VIX o VVIX (el doble). Hubo pico si algún cierre de esos superó el percentil `pico` de los `ventana` valores previos (mínimo 120)."""
    c = _vol_surface(); v = c["VIX"]; hay = np.zeros(len(c), bool)
    for x, b in ((c["VIX9D"] / v, baja), (v / c["VIX3M"], baja), (v, 2 * baja), (c["VVIX"], 2 * baja)):
        x = x.dropna(); z = x.to_numpy(float); q = np.array([(z[max(0, i - ventana):i] < z[i]).mean() if i >= 120 else np.nan for i in range(len(z))])
        cae = np.log(x / x.rolling(memoria).max()) < -b; d = (pd.Series(q, index=x.index).rolling(memoria, min_periods=1).max() > pico) & cae & ~cae.shift(1, fill_value=False); hay |= d.reindex(c.index, fill_value=False).to_numpy()
    x = _de_la_vispera(M, pd.Series(np.where(v.notna(), hay.astype(float), np.nan), index=c.index)); return _r(x > 0, np.isfinite(x))


def choque_spy(M: Mercado, desvios: float = 2.0, lado: int = 1):
    """El día después de un movimiento de SPY de `desvios` o más (sobre los 60 retornos previos): compra si SPY subió y vende si cayó (`lado` 1)."""
    d = pd.read_parquet(raiz_datos() / "fabrica_primas_prop" / "SPY.parquet"); f = pd.to_datetime(d.fecha.astype(int).astype(str), format="%Y%m%d"); x = pd.Series(d.c.to_numpy(float), index=pd.DatetimeIndex(f)); x = x[x.index < pd.Timestamp("2026-10-01")]
    r = np.log(x).diff(); z = _de_la_vispera(M, r / r.rolling(60, min_periods=30).std().shift(1)); val = np.isfinite(z) & (z != 0); return dict(activa=(np.abs(z) >= desvios) & val, valida=val, lado=np.where(z > 0, 1.0, -1.0) * lado)


@lru_cache(maxsize=4)
def _rezago_del_mes(bloques: tuple[str, ...]) -> pd.Series:
    """Ventaja acumulada en el mes de ES sobre ZN (15:55 a 15:55), en desvíos de sus 250 sesiones previas y por raíz de los días transcurridos."""
    X = {}
    for s in ("ES", "ZN"): m = cargar(s, bloques); p = m.primera(m.O, 955, 5); r = p / m.previo(p) - 1; r[m.empalme] = np.nan; X[s] = pd.Series(r, index=m.ses); del m; gc.collect()
    d = pd.DataFrame(X).dropna(how="all"); mes = d.index // 100; k = (d.ES.groupby(mes).cumcount() + 1) ** 0.5; g = (d.ES.fillna(0) - d.ZN.fillna(0)).groupby(mes).cumsum(); return g / ((g / k).rolling(250, min_periods=60).std().shift(1) * k)


def rezago_fin_mes(M: Mercado, desvios: float = 1.0, ultimos: int = 7):
    """Compra índices en las `ultimos` sesiones del mes si, hasta la víspera, el ES quedó más de `desvios` por debajo del ZN en ese mes (rebalanceo de carteras)."""
    z = M.previo(_rezago_del_mes(tuple(sorted(set(M.bloque)))).reindex(M.ses).to_numpy()); a, b = _posicion_en_el_mes(M); mismo = M.ses // 100 == np.r_[0, M.ses[:-1]] // 100; return _r((z < -desvios) & (b <= ultimos) & (a > 2), np.isfinite(z) & mismo)


@dataclass
class Senal:
    funcion: Callable[..., dict[str, np.ndarray]]; mercados: tuple[str, ...]; desde: int; origen: str
    hasta: Callable[[int], "set[int]"] | None = None; parametros: dict[str, Any] | None = None


SENALES = {
    "IBS10": Senal(ibs, INDICES, M0, "IBS_US2 / IBS_NQ (cartera)"),
    "IBS10_HOY": Senal(ibs_hoy, INDICES, 956, "IBS_US2 el mismo día de la señal"),
    "C2_VZ": Senal(c2_vz, INDICES, M0, "C2VZ_GLOBEX (cartera)"),
    "PRE_FOMC": Senal(pre_fomc, INDICES, M0, "PRE_FOMC (cartera), sin K73", hasta=sesiones_pre_fomc),
    "TESOROS_FIN_MES": Senal(fin_de_mes, ("ZN", "ZB"), M0, "TESOROS_FIN_MES_LARGO (cartera)"),
    "CAMBIO_DE_MES": Senal(cambio_de_mes, INDICES, M0, "ToM de CARRIL2 / atlas F3"),
    "ESTRES_VIX": Senal(estres_vix, INDICES, M0, "atlas F6"),
    "DESCOMPRESION_VIX9D": Senal(descompresion_vix9d, INDICES, M0, "ID08 del catálogo de 62"),
    "COT": Senal(cot, tuple(m for v in COT.CODIGOS.values() for m in v), M0, "mapa de cruces B1; extiende F-COT-LIQUIDEZ-SEMANAL"),
    "IV_NASDAQ": Senal(iv_nasdaq, ("NQ", "ES", "YM", "RTY"), M0, "mapa de cruces A3"),
    "PRIMA_IV": Senal(prima_iv, (*INDICES, "GC"), M0, "C2_EVRP (CARRIL2) por percentil y dentro de la sesión; GC con GVZ (idea 33)"),
    "REBALANCEO_60_40": Senal(rebalanceo_60_40, (*INDICES, "ZN", "ZB"), M0, "idea 32: flujo de fondos 60/40 por bandas (NBER 33554)"),
    "SORPRESA_DE_MIEDO": Senal(sorpresa_de_miedo, INDICES, M0, "idea 34: residuo de la volatilidad implícita"),
    "DIA_EXTREMO": Senal(dia_extremo, INDICES, 931, "idea 10: flujo de ETF apalancados y gamma antes del cierre"),
    "CAIDA_FUERTE": Senal(caida_fuerte, INDICES, M0, "control de la idea 32: reversión de la caída del día anterior"),
    "TERCER_VIERNES": Senal(tercer_viernes, INDICES, M0, "idea 18: liquidación AM del vencimiento mensual"),
    "PREDATO": Senal(predato, INDICES, M0, "idea 35: prima de incertidumbre antes del dato"),
    "COMBINADA": Senal(combinada, INDICES, M0, "varias señales sobre la misma sesión"),
    "JAPON_COMPUESTO": Senal(japon_compuesto, INDICES, 575, "idea 14: compuesto nocturno 6J y (NKD-ES)"),
    "RUPTURA_24H_NY": Senal(ruptura_24h_ny, INDICES, 600, "idea 12: ruptura 24h en apertura NY"),
    "GAP_DOMINGO": Senal(gap_domingo, FUTUROS_16, -345, "idea 15: reversion de gap dominical en futuros CME"),
    "SIEMPRE": Senal(siempre, FUTUROS_16, M0, "ventana horaria pura (p. ej. Oro Overnight Asia/Londres)"),
    "GOLDMAN_ROLL": Senal(goldman_roll, ("CL", "NG", "GC", "SI", "HG"), M0, "ventana de roll GSCI/BCOM días hábiles 5-9"),
    "CALENDARIO_FLUJO": Senal(calendario_flujo, INDICES, M0, "eventos institucionales de calendario (VIX expiry, FOMC minutes, Fed testimony, Russell/trimestral)"),
    "TEMPORADA_NKD": Senal(temporada_nkd, ("NKD",), M0, "idea 81: TEMPORADA_INTL4 en futuro CME NKD sin swap"),
    "VOL_SURFACE": Senal(vol_surface, (*INDICES, "ZN", "ZB", "6J", "GC"), M0, "superficie de volatilidad CBOE (VVIX/VIX3M/VIX6M/VIX1D) y crédito HYG/LQD"),
    "POSCIERRE": Senal(poscierre, INDICES, M0, "opus_nuevo_apertura_cierre_20261222"),
    "DESINFLE_VOL": Senal(desinfle_vol, ("6J",), M0, "opus_carril2_vol_20261222"),
    "CHOQUE_SPY": Senal(choque_spy, ("6J",), M0, "opus_rotacion_motor_20261222"),
    "REZAGO_FIN_MES": Senal(rezago_fin_mes, INDICES, M0, "opus_tesoros_20261222; Harvey, Mazzoleni y Melone, NBER 33554"),
}
