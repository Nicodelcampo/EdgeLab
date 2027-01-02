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
import inspect
import json
import os
from functools import lru_cache
from pathlib import Path
from typing import Any, Callable

import numpy as np
import pandas as pd

from edgelab.calendario_fomc import anuncios, sesiones_pre_fomc
from edgelab.research import catalogo_condiciones as CC
from edgelab.sdk import calendario_japon as CJ
from edgelab.sdk import cot as COT
from edgelab.sdk import opciones_qqq as OQ
from edgelab import noticias
from edgelab.live_swing import devuelve_cierre as DC
from edgelab.sdk.datos import cargar_sesiones_nt8, raiz_datos, media_previa, sesiones_y_velas_nt8

M0, COLUMNAS_MIN = -360, 1380          # 18:00 de la víspera; hasta 16:59
MICRO = {"ES": "MES", "NQ": "MNQ", "YM": "MYM", "RTY": "M2K", "GC": "MGC"}
IV = {"ES": "vix_close", "NQ": "vxn_close", "YM": "vxd_close", "RTY": "rvx_close", "GC": "gvz_close"}
INDICES = ("ES", "NQ", "YM", "RTY")
PASADO = ("DESC", "REP", "HOLDOUT", "EMBARGO")          # TERMINAL no se carga nunca
FUTUROS_16 = ("ES", "NQ", "YM", "RTY", "EMD", "GC", "SI", "HG", "CL", "NG", "ZN", "ZB", "6E", "6B", "6J", "NKD")


def minuto(hhmm: str) -> int:
    """Minuto de la sesión: 18:05 → -355, 09:30 → 570."""
    m = int(hhmm[:2]) * 60 + int(hhmm[3:]); return m - 1440 if m >= 1080 else m


@dataclass
class Mercado:
    sym: str; ses: np.ndarray; bloque: np.ndarray; contigua: np.ndarray; empalme: np.ndarray
    O: np.ndarray; H: np.ndarray; L: np.ndarray; C: np.ndarray; S: pd.DataFrame; V: np.ndarray | None = None
    pide: tuple[str, ...] | None = None          # bloques cuyos resultados se pueden devolver; las demás sesiones están sólo como pasado

    def col(self, m: int) -> int: return m - M0

    def pedidas(self) -> np.ndarray:
        """Sesiones que se pueden mostrar. Las otras están cargadas sólo para que los indicadores tengan su pasado."""
        return np.ones(len(self.ses), bool) if self.pide is None else np.isin(self.bloque, self.pide)

    def previo(self, x: np.ndarray) -> np.ndarray:
        """Valor de la sesión anterior; vacío si la anterior no es contigua."""
        y = np.full(len(x), np.nan); y[1:] = np.asarray(x, float)[:-1]; y[~self.contigua] = np.nan; return y

    def primera(self, X: np.ndarray, a: int, tolerancia: int) -> np.ndarray:
        """Primer valor presente en [a, a + tolerancia]."""
        W = X[:, self.col(a):self.col(a + tolerancia) + 1]; ok = np.isfinite(W); i = ok.argmax(1)
        return np.where(ok.any(1), W[np.arange(len(W)), i], np.nan)

    def ultimo(self, b: int, a: int = M0) -> np.ndarray:
        """Último cierre conocido antes del minuto `b`, mirando desde `a`."""
        W = self.C[:, self.col(a):self.col(b)]; ok = np.isfinite(W); u = W.shape[1] - 1 - ok[:, ::-1].argmax(1)
        return np.where(ok.any(1), W[np.arange(len(W)), u], np.nan)

    def rango(self, a: int, b: int) -> tuple[np.ndarray, np.ndarray]:
        """Máximo y mínimo de [a, b)."""
        s = slice(self.col(a), self.col(b)); H, L = self.H[:, s], self.L[:, s]; hay = np.isfinite(H).any(1)
        return np.where(hay, np.nanmax(np.where(np.isfinite(H), H, -np.inf), 1), np.nan), np.where(hay, np.nanmin(np.where(np.isfinite(L), L, np.inf), 1), np.nan)


def cargar(sym: str, bloques: tuple[str, ...] = ("DESC",)) -> Mercado:
    S, D = sesiones_y_velas_nt8(sym, bloques); m = D.m.to_numpy(); m = np.where(m >= 1080, m - 1440, m); f = D.f.to_numpy()
    ok = m - M0 < COLUMNAS_MIN; i, j = np.searchsorted(S.index.to_numpy(), f[ok]), (m - M0)[ok]; X = {}
    for k in ("o", "h", "l", "c", *(("v",) if "v" in D else ())): X[k] = np.full((len(S), COLUMNAS_MIN), np.nan); X[k][i, j] = D[k].to_numpy(float)[ok]
    return Mercado(sym, S.index.to_numpy(np.int64), S.blq.to_numpy(str), S.contigua.to_numpy(bool), S.empalme.to_numpy(bool), X["o"], X["h"], X["l"], X["c"], S, X.get("v"))


def cargar_con_pasado(sym: str, bloques: tuple[str, ...] = ("DESC",)) -> Mercado:
    """El mercado con todas las sesiones anteriores al sellado como pasado, pero `operar` devuelve sólo las de `bloques`. Los bloques son meses salteados: con sólo DESC
    un promedio de 20 sesiones no existe al empezar cada racha y se perdía el 30 % de las operaciones (docs/incidents/HISTORIAL_CORTADO_SOLO_DESC_2026-12-26.md)."""
    M = cargar(sym, PASADO); M.pide = tuple(bloques); return M


def cierre16_previo(S: pd.DataFrame) -> np.ndarray:
    """Cierre de las 16:00 de la sesión anterior, en la escala de precios de hoy: el mismo contrato y los mismos puntos que las velas `O/H/L/C`.
    `S.c16` viene corrido por todos los cambios de contrato posteriores (NQ de 2012 figura en 6.200 en vez de 2.700): sirve para restar dos cierres,
    nunca para dividir ni para compararlo con una vela (docs/incidents/CIERRE_CORRIDO_COMO_PRECIO_2026-12-28.md)."""
    c, corre = S.c16.to_numpy(float), S.c.to_numpy(float) - S.c_crudo.to_numpy(float); ayer = np.r_[np.nan, corre[:-1]]          # el corrimiento sólo cambia el día del empalme; los demás sale de la víspera, sin tocar el cierre de hoy
    return np.r_[np.nan, c[:-1]] - np.where(S.empalme.to_numpy(bool), corre, ayer)


def retorno16(S: pd.DataFrame) -> np.ndarray:
    """Retorno de 16:00 a 16:00 sobre el precio real, sin el salto del cambio de contrato."""
    c = S.c16.to_numpy(float); return np.r_[np.nan, np.diff(c)] / cierre16_previo(S)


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
    c = _cboe(); a, b = c[IV.get(M.sym, "vix_close")], c["vix9d_close"]; ok = a.notna() & b.notna(); x = _de_la_vispera(M, 0.5 * (_z6(a[ok]) + _z6(b[ok]))); return _r(x < umbral, np.isfinite(x))


def estres_vix(M: Mercado, veces: float = 1.15):
    v = _cboe()["vix_close"].dropna(); x = _de_la_vispera(M, v / v.rolling(20).mean()); return _r(x > veces, np.isfinite(x))


def miedo(M: Mercado, desde: float = 22.0, hasta: float = 1e9):
    """El VIX del último cierre conocido antes de abrir la sesión está por encima de `desde` y no pasa de `hasta`. Pensada para usarse como `filtro` de otra señal."""
    x = _de_la_vispera(M, _cboe()["vix_close"]); return _r((x > desde) & (x <= hasta), np.isfinite(x))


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


def habil_del_mes(M: Mercado, desde_el_final: int = 3):
    """Sólo el hábil número `desde_el_final` contando desde el último del mes (1 = último)."""
    _, b = _posicion_en_el_mes(M); return _r(b == desde_el_final, np.ones(len(b), bool))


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
    iv = _de_la_vispera(M, _cboe()[indice_iv or IV[M.sym]]) / 100; r = np.log1p(retorno16(M.S)); r[M.empalme | ~M.contigua] = np.nan
    rv = media_previa(r ** 2, M.contigua, 20, 15) * 252; x = {"prima": iv ** 2 - rv, "implicita": iv, "realizada": rv}[medida]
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
    for X in (A, B): r = retorno16(X); r[X.empalme.to_numpy(bool)] = 0.0; R.append(np.where(np.isfinite(r), r, 0.0))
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
    r = M.primera(M.O, minuto(hora), 5) / cierre16_previo(M.S) - 1; r[M.empalme | ~M.contigua] = np.nan; q = _rango_previo(np.abs(r))
    val = np.isfinite(r) & np.isfinite(q) & (r != 0); return dict(activa=(q >= percentil) & val, valida=val, lado=np.where(r > 0, 1.0, -1.0) * lado)


def caida_fuerte(M: Mercado, percentil: float = 0.8, ventana: int = 250, propia: bool = False):
    """Compra la sesión siguiente a una caída de 16:00 a 16:00 que, por tamaño, supera `percentil` de los movimientos (subas y bajas) de las `ventana` sesiones
    previas. La caída es la del ES para todos los índices, o la `propia`."""
    if propia: x = pd.Series(retorno16(M.S), index=M.ses); x[M.empalme | ~M.contigua] = np.nan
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


def gap_domingo(M: Mercado, umbral: float = 0.15, solo: int = 0):
    """Idea 15: reapertura dominical CME (sesión de lunes). Contra el gap >= `umbral` * ATR20 previo. `solo`: 1 sólo compras, −1 sólo ventas."""
    es_lunes = pd.to_datetime(M.ses.astype(str), format="%Y%m%d").dayofweek.to_numpy() == 0
    gap = M.primera(M.O, -360, 15) - cierre16_previo(M.S); gap[M.empalme | ~M.contigua] = np.nan
    h, l = M.rango(570, 956); u = media_previa(np.where(h > l, h - l, np.nan), M.contigua)
    val = es_lunes & np.isfinite(gap) & np.isfinite(u) & (u > 0) & (gap != 0)
    y = np.where(gap > 0, -1.0, 1.0); return dict(activa=val & (np.abs(gap) >= umbral * u) & ((y == solo) | (solo == 0)), valida=val, lado=y)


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
        r16 = retorno16(M.S); r16[M.empalme | ~M.contigua] = np.nan; ret_prev = M.previo(r16)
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
    h, l = M.rango(570, 956); u = media_previa(np.where(h > l, h - l, np.nan), M.contigua)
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


def ibs_al(M: Mercado, b: int, rango: str = "dia") -> np.ndarray:
    """IBS conocido al minuto `b`: último cierre anterior contra el rango desde las 09:30 (`dia`) o desde las 18:00 (`sesion`). Vacío si el mercado ya había cerrado."""
    a = {"dia": 570, "sesion": M0}[rango]; h, l = M.rango(a, b); c, vivo = M.ultimo(b, a), np.isfinite(M.C[:, M.col(b) - 15:M.col(b)]).any(1)
    with np.errstate(invalid="ignore", divide="ignore"): return np.where(vivo & (h > l), (c - l) / (h - l), np.nan)


def ibs_cierre(M: Mercado, tope: float = 0.10, hora: str = "16:55", rango: str = "sesion"):
    """La compra de IBS_US2 el mismo día: con lo que se sabe a las `hora`."""
    x = ibs_al(M, minuto(hora), rango); return _r(x < tope, np.isfinite(x))


def _por_tramo(M: Mercado) -> np.ndarray:
    """Número de tramo: cambia en cada hueco y en cada empalme de contrato."""
    return np.cumsum(~(M.contigua & ~M.empalme))


def _motivos(M: Mercado) -> tuple[np.ndarray, np.ndarray]:
    """Motivos de caída (0 a 10) y de miedo (0 a 4) al cierre de cada sesión: los de `live_swing.devuelve_cierre`, los mismos que usa la boleta."""
    h, l = M.rango(M0, 960); S = pd.DataFrame(dict(h=h, l=l, c=M.ultimo(956), atr=M.S.atr.to_numpy(float)), index=pd.to_datetime(M.ses.astype(str)))
    caida = pd.concat([DC.motivos_caida(x) for _, x in S.groupby(_por_tramo(M))]).to_numpy(float)
    c, v = _cboe(), _curva_vix(); vix = c[["vix_high", "vix_low", "vix_close"]].set_axis(["h", "l", "c"], axis=1).dropna()
    m = DC.motivos_miedo(vix, v.VIX3M, v.VVIX.reindex(vix.index)); return caida, m.reindex(S.index).to_numpy(float)


def _curva_vix() -> pd.DataFrame:
    """VIX3M y VVIX diarios de CBOE."""
    try: d = _vol_surface()[["VIX3M", "VVIX"]]
    except FileNotFoundError:
        d = pd.read_csv(Path(__file__).resolve().parents[2] / "docs/research/cripto_panico_y_canastas_20261224/VOL.csv", index_col=0, parse_dates=True)
    return d[d.index < pd.Timestamp("2026-10-01")].sort_index()


def _movimiento_del_cierre(M: Mercado) -> np.ndarray:
    """Precio medio de 15:45 a 15:55 menos el de 15:25 a 15:35, en ATR; vacío en días de cierre anticipado (igual que `devuelve_cierre.dias_de_velas`)."""
    q = lambda r: np.mean([M.ultimo(b) for b in r], 0); entera = np.isfinite(M.O[:, M.col(945):M.col(960)]).sum(1) >= 8
    return np.where(entera, (q(DC.CIERRE_FIN) - q(DC.CIERRE_INI)) / M.S.atr.to_numpy(float), np.nan)


def panico(M: Mercado, caidas: int = 3, miedos: int = 2):
    """Al cierre de ayer coinciden `caidas` motivos de caída o más y `miedos` motivos de miedo o más."""
    c, m = (M.previo(x) for x in _motivos(M)); return _r((c >= caidas) & (m >= miedos), np.isfinite(c) & np.isfinite(m))


def devuelve(M: Mercado, umbral: float = 0.14):
    """Al revés del movimiento del cierre de ayer, si pasó de `umbral` ATR."""
    v = M.previo(_movimiento_del_cierre(M)); return dict(activa=np.abs(v) > umbral, valida=np.isfinite(v) & (v != 0), lado=np.where(v > 0, -1.0, 1.0))


def reversion_de_dia(M: Mercado, umbral: float = 0.14):
    """Sobreventa ayer (IBS < 0,10, o 2 motivos de caída y 1 de miedo) y además cayó más de `umbral` ATR en el cierre."""
    v, i = M.previo(_movimiento_del_cierre(M)), M.previo(ibs_al(M, 955)); c, m = (M.previo(x) for x in _motivos(M)); va = np.isfinite(v) & np.isfinite(i) & np.isfinite(c) & np.isfinite(m)
    return _r(((i < 0.10) | ((c >= 2) & (m >= 1))) & (v < -umbral), va)


def noche_arriba(M: Mercado, noche: float = 0.3, dia: float = 0.3):
    """La noche subió más de `noche` ATR y el día cayó más de `dia`; se conoce a las 15:55."""
    a, o, c, u = M.primera(M.O, -355, 5), M.primera(M.O, 570, 5), M.ultimo(955, 570), M.S.atr.to_numpy(float); n, d = (o - a) / u, (c - o) / u
    return _r((n > noche) & (d < -dia), np.isfinite(n) & np.isfinite(d))


def contexto_ruptura(M: Mercado, minimo: int = 2, noche: float = 0.1, memoria: int = 250, hora: int = 570):
    """Al menos `minimo` de tres contextos, conocidos a la `hora` (minuto de Nueva York; 570 = 09:30): ayer fue de ida y vuelta (tocó su media de 15 minutos más que la mediana), el VIX no saltó
    (cambio bajo el percentil 60) y la noche fue para el lado de la ruptura (más de `noche` ATR). El tercero depende del lado: devuelve `lados` (compra, venta)."""
    pct = lambda x: pd.Series(x).rolling(memoria, min_periods=60).rank(pct=True).to_numpy(); n = len(M.ses); t = COLUMNAS_MIN // 15
    C = pd.DataFrame(M.C).ffill(axis=1).to_numpy()[:, 14::15]; e = pd.DataFrame(C.T).ewm(span=20, adjust=False).mean().to_numpy().T; w = slice(62, 88)
    H, L = np.where(np.isfinite(M.H), M.H, -np.inf).reshape(n, t, 15).max(2), np.where(np.isfinite(M.L), M.L, np.inf).reshape(n, t, 15).min(2)
    ayer = pct(M.previo(((H[:, w] >= e[:, w]) & (L[:, w] <= e[:, w])).sum(1))); vix = pct(_de_la_vispera(M, _cboe()["vix_close"].dropna().pct_change()))
    r = (M.ultimo(hora) - M.primera(M.O, M0, 60)) / ancho_sesion(M); k = (ayer > .5).astype(int) + (vix < .6); va = np.isfinite(ayer) & np.isfinite(vix) & np.isfinite(r)
    z = np.c_[k + (r > noche), k + (r < -noche)] >= minimo; return dict(activa=z.any(1) & va, valida=va, lado=np.ones(n), lados=z)


def ancho_sesion(M: Mercado) -> np.ndarray:
    """Media del máximo menos el mínimo de las 20 sesiones completas previas."""
    h, l = M.rango(M0, 1019); return media_previa(np.where(h > l, h - l, np.nan), M.contigua, 20, 10)


def volatilidad_propia(M: Mercado, desde: float = 0.7, hasta: float = 1.01, memoria: int = 250):
    """El rango medio de 20 sesiones, contra el precio, está en su percentil `desde` o más de `memoria` sesiones. Pensada para usarse como `filtro` en cualquier mercado."""
    q = pd.Series(ancho_sesion(M) / M.previo(M.ultimo(955))).rolling(memoria, min_periods=100).rank(pct=True).to_numpy(); return _r((q > desde) & (q <= hasta), np.isfinite(q))


def ayer_al_reves(M: Mercado, umbral: float = 0.75, memoria: int = 60):
    """Al revés de lo que hizo ayer de 09:31 a 15:55, si pasó de `umbral` desvíos de sus últimas `memoria` sesiones."""
    x = M.previo(M.ultimo(955) - M.primera(M.O, 571, 5)) / ancho_sesion(M); d = pd.Series(x).rolling(memoria, min_periods=memoria // 2).std().shift(1).to_numpy()
    return dict(activa=np.abs(x) > umbral * d, valida=np.isfinite(x) & np.isfinite(d) & (x != 0), lado=np.where(x > 0, -1.0, 1.0))


def opciones_diarias(M: Mercado, columna: str = "skew25", desde: float = 0.8, memoria: str = "sesiones"):
    """Medida diaria de opciones al cierre de la víspera en su percentil `desde` o más de un año: `skew25` y `pcr_30` (SPY), `qqq_prima` (QQQ).
    `memoria`: el percentil se arma con las sesiones del mercado (`sesiones`) o con la serie diaria completa (`serie`)."""
    x = _opciones_diarias()[columna].dropna()
    if memoria == "serie": q = _de_la_vispera(M, x.rolling(252, min_periods=126).rank(pct=True)); return _r(q > desde, np.isfinite(q))
    v = _de_la_vispera(M, x); q = _rango_previo(v, 252); return _r(q >= desde, np.isfinite(v) & np.isfinite(q))


def bce_sigue(M: Mercado, umbral: float = 0.25, desde: str = "07:40", hasta: str = "09:30"):
    """Día de conferencia del BCE: seguir lo que la divisa se movió de `desde` a `hasta` (Nueva York), si fue de `umbral` rangos medios o más."""
    x = (M.ultimo(minuto(hasta)) - M.ultimo(minuto(desde))) / M.S.atr.to_numpy(float); dias = json.loads((Path(__file__).parents[2] / "config" / "calendarios" / "bce.json").read_text(encoding="utf-8"))["conferencias"]
    return dict(activa=np.isin(M.ses, dias) & (np.abs(x) >= umbral), valida=np.isfinite(x) & (x != 0), lado=np.where(x > 0, 1.0, -1.0))


def puesto_indice(M: Mercado, fuente: str = "precio", media: int = 20, memoria: int = 252) -> np.ndarray:
    """De 0 (débil) a 1 (fuerte): puesto en su último año de lo que la víspera mostró. `precio`: cierre de las 15:55 contra su media de `media` sesiones, en rangos medios y
    sin los saltos de contrato. `gamma`: gamma neta de los dealers de SPY sobre la bruta (calls suman, puts restan)."""
    if fuente == "gamma": return _de_la_vispera(M, _opciones_diarias()["gamma_spy"].dropna().rolling(memoria, min_periods=memoria // 2).rank(pct=True))
    if fuente != "precio": raise ValueError(f"fuente desconocida: {fuente}")
    from edgelab.sdk.filtros import corrimiento
    c = pd.Series(M.ultimo(955) - corrimiento(M)).ffill(); x = (c - c.rolling(media).mean()) / M.S.atr.to_numpy(float); return M.previo(x.rolling(memoria, min_periods=memoria // 2).rank(pct=True).to_numpy())


def indice_debil(M: Mercado, desde: float = 0.0, hasta: float = 2 / 3, fuente: str = "precio", media: int = 20):
    """El índice no viene fuerte (`puesto_indice` hasta `hasta`). Pensada como `filtro` de estrategias que siguen el movimiento: con el índice fuerte el día va y vuelve.
    Con `hasta` 1/3 deja sólo los días débiles. No sirve para las que compran caídas.
    Ojo: en ORB_NQ y RUPTURA_PREVIA salió en contra en REP y HOLDOUT (docs/research/rupturas_indice_debil_rep_holdout_20261226)."""
    x = puesto_indice(M, fuente, media); return _r((x >= desde) & (x <= hasta), np.isfinite(x))


@lru_cache(maxsize=1)
def _opciones_diarias() -> pd.DataFrame:
    d = pd.read_csv(Path(__file__).resolve().parents[2] / "config" / "series" / "opciones_diarias.csv"); d.index = pd.to_datetime(d.pop("fecha").astype(str)); return d.sort_index()


def miedo_unico(M: Mercado, avisos: int = 1):
    """`avisos` o más de estos tres: PANICO, prima de QQQ alta, sesgo de SPY alto; y el último cierre antes de las 18:30 está bajo la mitad del rango de la sesión anterior."""
    z = [panico(M), opciones_diarias(M, "qqq_prima", memoria="serie"), opciones_diarias(M, "skew25")]; h, l = M.rango(M0, 1019); p = M.ultimo(-330); lugar = p - (M.previo(h) + M.previo(l)) / 2
    return _r((sum(x["activa"].astype(int) for x in z) >= avisos) & (lugar < 0), np.all([x["valida"] for x in z], axis=0) & np.isfinite(lugar))


def _vix_sobre_media(M: Mercado) -> np.ndarray:
    """VIX del cierre de cada sesión sobre su media de 10, incluido ese cierre."""
    v = _cboe()["vix_close"].dropna(); return (v / v.rolling(10, min_periods=6).mean()).reindex(pd.to_datetime(M.ses.astype(str))).to_numpy()


def ibs_bajo_con_miedo(M: Mercado, tope: float = 0.3, veces: float = 1.1):
    """IBS del contado bajo y VIX al menos `veces` su media de 10 al cierre del mismo día: el VIX cierra 16:15, se opera desde las 18:05."""
    r = _vix_sobre_media(M); x = ibs_al(M, 955); return _r((x < tope) & (r >= veces), np.isfinite(x) & np.isfinite(r))


def noche_arriba_con_miedo(M: Mercado, noche: float = 0.3, dia: float = 0.3, veces: float = 1.0):
    """NOCHE_ARRIBA sólo si el VIX cerró ese mismo día al menos en `veces` su media de 10: el VIX cierra 16:15, se opera desde las 18:05."""
    q, r = noche_arriba(M, noche, dia), _vix_sobre_media(M); return _r(q["activa"] & (r >= veces), q["valida"] & np.isfinite(r))


def sigue_reaccion_fed(M: Mercado, a: str = "13:55", b: str = "15:55"):
    """La noche siguiente a la decisión de la Fed, a favor del movimiento de `a` a `b` de ese día."""
    r = M.previo(M.primera(M.O, minuto(b), 5) - M.primera(M.O, minuto(a), 5)); g = M.previo(np.isin(M.ses, list(anuncios())).astype(float)) == 1; va = np.isfinite(r) & (r != 0)
    return dict(activa=g & va, valida=va, lado=np.where(r > 0, 1.0, -1.0))


def sigue_asia(M: Mercado, umbral: float = 0.3, desde: str = "19:00", cierre: str = "15:00", zona: str = "Asia/Shanghai"):
    """A favor de lo que se movió de las `desde` (NY) al `cierre` en `zona`, si pasó de `umbral` rangos de sesión."""
    m = minuto_en_zona(M, cierre, zona); W = np.array([M.O[i, k:k + 5] for i, k in enumerate(m - M0)]); ok = np.isfinite(W); p = np.where(ok.any(1), W[np.arange(len(W)), ok.argmax(1)], np.nan)
    x = (p - M.primera(M.O, minuto(desde), 5)) / ancho_sesion(M); return dict(activa=np.abs(x) > umbral, valida=np.isfinite(x) & (x != 0), lado=np.where(x > 0, 1.0, -1.0))


def minuto_en_zona(M: Mercado, hhmm: str, zona: str) -> np.ndarray:
    """Minuto de cada sesión en que son las `hhmm` del huso `zona`, dentro de las 23 horas que abren a las 18:00 de Nueva York (sigue los cambios de hora de los dos)."""
    t = pd.to_datetime(M.ses.astype(str)); out = np.full(len(t), -9999)
    for d in (0, 1):
        x = (t + pd.Timedelta(days=d) + pd.Timedelta(f"{hhmm}:00")).tz_localize(zona).tz_convert("America/New_York").tz_localize(None); m = ((x - t) / pd.Timedelta(minutes=1)).to_numpy().astype(int); out = np.where((m >= M0) & (m < M0 + COLUMNAS_MIN), m, out)
    if (out == -9999).any(): raise ValueError(f"{hhmm} de {zona} cae con el mercado cerrado")
    return out


def pago_japon(M: Mercado, dia: int = 25, bancos: bool = False):
    """Día de pago de los importadores japoneses: el `dia` del mes (o el hábil anterior) y el último hábil, en fecha de Tokio, que es la de la sesión.
    `bancos`: hábil según los feriados bancarios de Japón; sin eso, de lunes a viernes y el calendario de EE. UU."""
    if bancos: return _r(np.isin(M.ses, list(CJ.dias_de_pago(int(M.ses[0]) // 10000, int(M.ses[-1]) // 10000, dia))), np.ones(len(M.ses), bool))
    _, b = _posicion_en_el_mes(M); t = pd.to_datetime(M.ses.astype(str)); paga = np.zeros(len(t), bool)
    for y, m in sorted(set(zip(t.year, t.month))):
        d = pd.Timestamp(year=y, month=m, day=dia); paga |= np.asarray(t == d - pd.Timedelta(days=max(d.dayofweek - 4, 0)))
    return _r(paga | (b == 1), np.ones(len(t), bool))


def trasladada(M: Mercado, senal: str = "IBS10", parametros: "dict | None" = None, frecuencia: float = 0.1, escala: "list[str]" = ("tope",)):
    """Otra señal con sus umbrales `escala` multiplicados por un mismo factor, el que en las sesiones anteriores la hizo avisar más cerca de `frecuencia` de los días.
    Para llevar una regla a otro mercado sin arrastrar el tamaño del original (`edgelab.sdk.traslado`). Las primeras 120 sesiones usan el umbral original."""
    s = SENALES[senal]; p = {**{k: v.default for k, v in inspect.signature(s.funcion).parameters.items() if k in escala}, **(s.parametros or {}), **(parametros or {})}; K = np.array(sorted(2.0 ** (np.arange(-12, 13) / 4), key=lambda k: abs(np.log(k))))
    Q = [s.funcion(M, **{**p, **{e: p[e] * k for e in escala}}) for k in K]; V = np.array([q["valida"] for q in Q]); A = np.array([q["activa"] for q in Q]) & V
    antes = lambda X: np.cumsum(X, 1) - X; n = antes(V); d = np.abs(antes(A) / np.maximum(n, 1) - frecuencia); j = np.where(n[0] < 120, 0, d.argmin(0)); i = np.arange(len(M.ses)); return {k: np.array([np.asarray(q[k]) for q in Q])[j, i] for k in Q[0]}


@lru_cache(maxsize=8)          # unos 50 MB cada uno; con dos se recargaban todo el tiempo
def _otro_mercado(sym: str, bloques: tuple[str, ...]) -> Mercado:
    m = cargar(sym, bloques); vacio = np.empty((0, 0)); m.H = m.L = vacio; m.V = None; m.O, m.C = m.O.astype(np.float32), m.C.astype(np.float32); gc.collect(); return m


def corrido(m: Mercado, a: int, b: int) -> np.ndarray:
    """Cuánto se movió entre `a` y `b`, en tanto por uno: de la primera apertura en la media hora desde `a` al último cierre anterior a `b` (no más viejo que media hora)."""
    if not M0 <= a < b: raise ValueError("el tramo termina antes de empezar")
    x = m.primera(m.O, a, min(30, b - a - 1)).astype(float); return np.divide(m.ultimo(b, max(a, b - 30)).astype(float), x, out=np.full(len(x), np.nan), where=x > 0) - 1


@lru_cache(maxsize=128)
def _tramo_ajeno(sym: str, bloques: tuple[str, ...], a: int, b: int) -> pd.Series: m = _otro_mercado(sym, bloques); return pd.Series(corrido(m, a, b), index=m.ses)


def movio(M: Mercado, desde: str = "18:00", hasta: str = "08:00", de: str = "propio", percentil: float = 0.7, lado: int = 1, acompanan: "dict[str, int] | None" = None, ayer: bool = False, memoria: int = 250, solo: int = 0):
    """Un mercado (`de`; `propio` = el que se opera) se movió fuerte de `desde` a `hasta`, contra sus `memoria` sesiones previas: se opera a favor (`lado` 1) o en contra (−1) de ese movimiento.
    `acompanan`: otros mercados que en el mismo tramo tienen que ir para el mismo lado (1) o el opuesto (−1), p. ej. {"ZN": -1}; sin eso el día es NADA. `ayer`: el tramo es de la sesión anterior. `solo`: 1 sólo compras, −1 sólo ventas."""
    a, b = minuto(desde), minuto(hasta); blq = tuple(sorted(set(M.bloque)))
    def tramo(sym: str) -> np.ndarray:
        x = corrido(M, a, b) if sym in ("propio", M.sym) else _tramo_ajeno(sym, blq, a, b).reindex(M.ses).to_numpy(float); return M.previo(x) if ayer else x
    x = tramo(de); q = _rango_previo(np.abs(x), memoria); val = np.isfinite(x) & np.isfinite(q) & (x != 0); act = q >= percentil
    for sym, signo in (acompanan or {}).items(): y = tramo(sym); val &= np.isfinite(y); act = act & (np.sign(y) == signo * np.sign(x))
    y = np.where(x > 0, 1.0, -1.0) * lado; return dict(activa=act & val & ((y == solo) | (solo == 0)), valida=val, lado=y)


@dataclass
class Senal:
    funcion: Callable[..., dict[str, np.ndarray]]; mercados: tuple[str, ...]; desde: int; origen: str
    hasta: Callable[[int], "set[int]"] | None = None; parametros: dict[str, Any] | None = None
    conocida: Callable[[dict[str, Any]], int] | None = None          # si la hora en que se conoce depende de los parámetros
    hora_zona: tuple[str, str] | None = None                           # si se conoce a una hora de otro huso: cambia con el horario de verano y `desde` es la más tarde

    def minuto_conocida(self, parametros: dict[str, Any] | None = None) -> int:
        return self.desde if self.conocida is None else self.conocida({**(self.parametros or {}), **(parametros or {})})

    def minutos_conocida(self, M: Mercado, parametros: dict[str, Any] | None = None) -> np.ndarray:
        """Lo mismo, sesión por sesión."""
        return minuto_en_zona(M, *self.hora_zona) if self.hora_zona else np.full(len(M.ses), self.minuto_conocida(parametros))


SENALES = {
    "IBS10": Senal(ibs, INDICES, M0, "IBS_US2 / IBS_NQ (cartera)"),
    "IBS10_HOY": Senal(ibs_hoy, INDICES, 956, "IBS_US2 el mismo día de la señal"),
    "C2_VZ": Senal(c2_vz, INDICES, M0, "C2VZ_GLOBEX (cartera)"),
    "PRE_FOMC": Senal(pre_fomc, INDICES, M0, "PRE_FOMC (cartera), sin K73", hasta=sesiones_pre_fomc),
    "TESOROS_FIN_MES": Senal(fin_de_mes, ("ZN", "ZB"), M0, "TESOROS_FIN_MES_LARGO (cartera)"),
    "HABIL_DEL_MES": Senal(habil_del_mes, ("ZN", "ZB"), M0, "TESOROS_FIN_MES_LARGO: un día fijo contado desde el fin de mes"),
    "CAMBIO_DE_MES": Senal(cambio_de_mes, INDICES, M0, "ToM de CARRIL2 / atlas F3"),
    "ESTRES_VIX": Senal(estres_vix, INDICES, M0, "atlas F6"),
    "MIEDO": Senal(miedo, INDICES, M0, "miedo_y_meseta_20261225: nivel del VIX como interruptor"),
    "VOLATILIDAD_PROPIA": Senal(volatilidad_propia, FUTUROS_16, M0, "miedo_busqueda_20261226: volatilidad del propio mercado como interruptor"),
    "AYER_AL_REVES": Senal(ayer_al_reves, FUTUROS_16, M0, "miedo_busqueda_20261226: reversión del día anterior en energía"),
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
    "IBS_CIERRE": Senal(ibs_cierre, INDICES, 1015, "IBS_US2 (núcleo 3P), decidida con lo que se ve a la hora de operar", conocida=lambda p: minuto(p.get("hora", "16:55"))),
    "PANICO": Senal(panico, INDICES, M0, "libro_de_razones_20261223: caída con miedo"),
    "DEVUELVE": Senal(devuelve, INDICES, M0, "devuelve_vs_panico_20261224: devolución del cierre"),
    "REVERSION_DE_DIA": Senal(reversion_de_dia, INDICES, M0, "s2i_reversion_20261224"),
    "NOCHE_ARRIBA": Senal(noche_arriba, INDICES, 955, "swing_y_canastas_20261223: noche arriba y día abajo"),
    "CONTEXTO_RUPTURA": Senal(contexto_ruptura, INDICES, 570, "orb_contexto_nq_rep_20261223: dos de tres contextos", parametros=dict(hora=570), conocida=lambda p: int(p["hora"])),
    "OPCIONES": Senal(opciones_diarias, INDICES, M0, "spy_gex_local_20261221 e iv_nasdaq_sesion_20261221"),
    "INDICE_DEBIL": Senal(indice_debil, INDICES, M0, "gamma_filtro_20261226: filtro para estrategias que siguen el movimiento"),
    "MIEDO_UNICO": Senal(miedo_unico, INDICES, -330, "miedo_unico_20261226: PÁNICO u opciones con el precio bajo la mitad de ayer"),
    "NOCHE_ARRIBA_CON_MIEDO": Senal(noche_arriba_con_miedo, INDICES, 1019, "ibs_miedo_noche_arriba_20261226: noche arriba y día abajo con el VIX sobre su media"),
    "IBS_CON_MIEDO": Senal(ibs_bajo_con_miedo, INDICES, 1019, "swing_y_canastas_20261223: IBS que paga con día violento"),
    "SIGUE_FED": Senal(sigue_reaccion_fed, FUTUROS_16, M0, "opus_fed_macro_20261222: noche tras la Fed"),
    "SIGUE_ASIA": Senal(sigue_asia, ("GC",), 186, "opus_nuevo_flujos_20261222: oro sigue la madrugada", hora_zona=("15:05", "Asia/Shanghai")),
    "BCE_SIGUE": Senal(bce_sigue, ("6E", "6B"), 570, "obligados_nuevos_20261226: fondos lentos tras la conferencia del BCE", conocida=lambda p: minuto(p.get("hasta", "09:30"))),
    "PAGO_JAPON": Senal(pago_japon, ("6J",), M0, "futuros_flujos_hora_fija_20261225: yen tras el fix de Tokio"),
    "TRASLADADA": Senal(trasladada, FUTUROS_16, M0, "traslado estándar: umbral por frecuencia propia (F-UMBRAL-PERCENTIL-PROPIO)", parametros=dict(senal="IBS10", parametros=None, frecuencia=0.1, escala=("tope",)), conocida=lambda p: SENALES[p["senal"]].minuto_conocida(p["parametros"])),
    "MOVIO": Senal(movio, FUTUROS_16, M0, "tanda_acuerdos_20261230: lo que hizo un mercado, y quién lo acompaña, decide a otro", conocida=lambda p: M0 if p.get("ayer") else minuto(p.get("hasta", "08:00"))),
    "REZAGO_FIN_MES": Senal(rezago_fin_mes, INDICES, M0, "opus_tesoros_20261222; Harvey, Mazzoleni y Melone, NBER 33554"),
}
