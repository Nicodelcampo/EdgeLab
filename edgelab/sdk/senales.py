"""Señales diarias definidas una sola vez: cada una dice, por sesión, si está activa, de qué lado y desde qué minuto se conoce.

Una señal recibe un `Mercado` (matrices sesión × minuto, hora NY, la noche en minutos negativos) y devuelve `activa` y `valida` (booleanos por
sesión) y `lado` (±1; también en los días inactivos: es la misma operación sin la condición, el placebo). `desde` es el primer minuto de la
sesión en que ya se conoce y `hasta(salida)` filtra sesiones según la salida. Señal nueva = una función más y su línea en `SENALES`."""
# K68: excluye — lo que cruza sesiones usa sólo pares contiguos y la tabla de sesiones ya ajustada; el IBS vive dentro de una sesión.
# K61: todo lo de la víspera pasa por `previo`, que exige sesión anterior contigua.
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable

import numpy as np
import pandas as pd

from edgelab.calendario_fomc import anuncios, sesiones_pre_fomc
from edgelab.research import catalogo_condiciones as CC
from edgelab.sdk import cot as COT
from edgelab.sdk import opciones_qqq as OQ
from edgelab.sdk.datos import raiz_datos, sesiones_y_velas_nt8

M0, COLUMNAS_MIN = -360, 1380          # 18:00 de la víspera; hasta 16:59
MICRO = {"ES": "MES", "NQ": "MNQ", "YM": "MYM", "RTY": "M2K", "GC": "MGC"}
IV = {"ES": "vix_close", "NQ": "vxn_close", "YM": "vxd_close", "RTY": "rvx_close"}
INDICES = ("ES", "NQ", "YM", "RTY")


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


def prima_iv(M: Mercado, desde: float = 0.8, hasta: float = 1.0, medida: str = "prima", ventana: int = 252):
    """Prima de volatilidad del propio índice (VIX, VXN, VXD o RVX al cuadrado menos la varianza realizada de 20 cierres), por percentil de `ventana` sesiones.
    `medida`: `prima`, o sus dos partes como control: `implicita` y `realizada`."""
    iv = _de_la_vispera(M, _cboe()[IV[M.sym]]) / 100; c = M.S.c16.to_numpy(float); r = np.log(c / M.previo(c)); r[M.empalme] = np.nan
    rv = M.previo((pd.Series(r) ** 2).rolling(20, min_periods=15).mean().to_numpy() * 252); x = {"prima": iv ** 2 - rv, "implicita": iv, "realizada": rv}[medida]
    q = pd.Series(np.where(np.isfinite(iv) & np.isfinite(rv), x, np.nan)).dropna(); q = q.rolling(ventana, min_periods=ventana // 2).rank(pct=True).reindex(range(len(x))).to_numpy(); return _r((q > desde) & (q <= hasta), np.isfinite(q))


def combinada(M: Mercado, de: "list[str]", minimo: int = 1, sin: "list[str] | None" = None):
    """Activa si al menos `minimo` de las señales `de` lo están y ninguna de `sin`. Una señal sin dato ese día cuenta como inactiva."""
    Q = {k: SENALES[k].funcion(M, **(SENALES[k].parametros or {})) for k in [*de, *(sin or [])]}
    if any(SENALES[k].hasta or SENALES[k].desde > M0 for k in Q): raise ValueError("combinada: sólo señales conocidas al abrir la sesión y sin tope de salida")
    n = sum(Q[k]["activa"].astype(int) for k in de); no = sum((Q[k]["activa"].astype(int) for k in sin or []), np.zeros(len(M.ses), int))
    return _r((n >= minimo) & (no == 0), np.logical_or.reduce([Q[k]["valida"] for k in de]))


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
    "PRIMA_IV": Senal(prima_iv, INDICES, M0, "C2_EVRP (CARRIL2) por percentil y dentro de la sesión"),
    "COMBINADA": Senal(combinada, INDICES, M0, "varias señales sobre la misma sesión"),
}
