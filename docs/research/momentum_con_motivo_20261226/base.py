"""Base común de las doce estrategias: matrices ajustadas por cambio de contrato, ejecución en M1 y estadística por día. Sólo DESC.

Uso: base.py CARPETA arma las matrices (float32) una sola vez. Todo indicador usa el pasado completo; sólo se opera en DESC."""
# K68: ajusta — `precio − corrimiento` quita los escalones de contrato; la sesión del empalme y la siguiente no se operan.
from __future__ import annotations
import sys, json
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
from numba import njit
from edgelab import costos
from edgelab.sdk import fichas as F, senales as Q
from edgelab.sdk.filtros import corrimiento

INDICES, METALES, ENERGIA, BONOS, DIVISAS = ("ES", "NQ", "YM", "RTY"), ("GC", "SI", "HG"), ("CL", "NG"), ("ZN", "ZB"), ("6E", "6B", "6J")
TODOS = (*INDICES, "EMD", *METALES, *ENERGIA, *BONOS, *DIVISAS, "NKD")
M0, m = Q.M0, Q.minuto


class Mkt:
    """Un mercado: O H L C V [sesión × minuto] ajustados, `u` rango medio previo, `ok` se puede operar (DESC, contigua, sin empalme)."""
    def __init__(s, sym: str, dir: Path):
        s.sym = sym; z = np.load(dir / f"{sym}_s.npz"); s.ses, s.u, s.ok, s.cont = z["ses"], z["u"], z["ok"], z["cont"]; s.fecha = pd.to_datetime(s.ses.astype(str))
        s.O, s.H, s.L, s.C, s.V, s.F = (np.load(dir / f"{sym}_{k}.npy", mmap_mode="r") for k in "OHLCVF")
    def p(s, a: int) -> np.ndarray:
        """Último precio conocido antes del minuto `a` de cada sesión (vacío si la sesión no tuvo velas antes)."""
        return np.asarray(s.F[:, a - M0 - 1], float) if a > M0 else np.full(len(s.ses), np.nan)
    def ayer(s, x: np.ndarray, k: int = 1) -> np.ndarray:
        """Valor de hace k sesiones; vacío si hay un hueco en el medio."""
        y = np.asarray(x, float)
        for _ in range(k): z = np.full(len(y), np.nan); z[1:] = y[:-1]; z[~s.cont] = np.nan; y = z
        return y
    def ventana(s, x: np.ndarray, n: int, f: str, minimo: int | None = None, corre: int = 1) -> np.ndarray:
        """Estadístico de las n sesiones previas (corre=1: sin la de hoy)."""
        g = pd.Series(np.asarray(x, float)).groupby(np.cumsum(~s.cont)); return g.transform(lambda y: getattr(y.rolling(n, min_periods=minimo or n), f)().shift(corre)).to_numpy()
    def rango(s, a: int, b: int) -> tuple[np.ndarray, np.ndarray]:
        with np.errstate(all="ignore"): w = slice(a - M0, b - M0); return np.fmax.reduce(s.H[:, w], 1).astype(float), np.fmin.reduce(s.L[:, w], 1).astype(float)


def _armar(x):
    sym, d = x; M = Q.cargar_con_pasado(sym); k = corrimiento(M)[:, None]; limpia = M.contigua & ~M.empalme & ~np.r_[False, M.empalme[:-1]]
    for n in "OHLC": np.save(d / f"{sym}_{n}.npy", (getattr(M, n) - k).astype(np.float32 if sym != "6J" else np.float64))
    np.save(d / f"{sym}_V.npy", np.nan_to_num(M.V).astype(np.float32))
    ff = pd.DataFrame(M.C - k).ffill(axis=1).to_numpy(); np.save(d / f"{sym}_F.npy", ff.astype(np.float32 if sym != "6J" else np.float64))
    np.savez(d / f"{sym}_s.npz", ses=M.ses, u=M.S.atr.to_numpy(float), ok=limpia & M.pedidas() & np.isfinite(M.S.atr.to_numpy(float)), cont=M.contigua); return sym, int((limpia & M.pedidas()).sum()), int(M.empalme.sum())


def costo(sym: str, a: np.ndarray, b: np.ndarray) -> tuple[np.ndarray, bool]:
    """Ida y vuelta en puntos, por hora donde está medido. Segundo valor: si el spread es estimado (se avisa en la tabla)."""
    k = Q.MICRO.get(sym, sym)
    try: return np.broadcast_to(np.asarray(F.costo_puntos(k, "base", a, b), float), np.shape(a)), False
    except ValueError: pass
    try: return np.full(np.shape(a), float(costos.friccion_rt_puntos(k, "base"))), False
    except costos.CostoNoMedido:
        with costos.estimados_permitidos("exploración 2026-12-26: sólo pista, se marca en la tabla"): return np.full(np.shape(a), float(costos.friccion_rt_puntos(k, "base"))), True


@njit(cache=True)
def _ejecutar(O, H, L, C, fila, ent, sal, lado, dist, tol):
    n = len(fila); R = np.full((n, 4), np.nan)                 # entrada, salida, columna de entrada y de salida
    for k in range(n):
        i, g = fila[k], lado[k]; e = -1
        for j in range(ent[k], min(ent[k] + tol + 1, sal[k])):
            if O[i, j] == O[i, j]: e = j; break
        if e < 0: continue
        pe = O[i, e]; st = pe - g * dist[k]; px = np.nan; jx = -1; ult = np.nan; ju = -1
        for j in range(e, min(sal[k] + tol + 1, O.shape[1])):
            if O[i, j] != O[i, j]: continue
            if j >= sal[k]: px = O[i, j]; jx = j; break
            if j > e and g * (O[i, j] - st) <= 0: px = O[i, j]; jx = j; break          # hueco: se paga la apertura
            if (g > 0 and L[i, j] <= st) or (g < 0 and H[i, j] >= st): px = st; jx = j; break
            ult = C[i, j]; ju = j
        if jx < 0 and ju >= 0 and sal[k] - ju <= 30: px = ult; jx = ju                 # cierre anticipado o minuto sin velas
        if jx >= 0: R[k, 0] = pe; R[k, 1] = px; R[k, 2] = e; R[k, 3] = jx
    return R


def operar(M: Mkt, fila, ent, sal, lado, stop: float = 0.5, clase=None, tol: int = 5) -> pd.DataFrame:
    """Operaciones: `ent` y `sal` en minutos de la sesión, `stop` en ATR. Ganancia y costo en ATR. clase 1 = con motivo, 0 = control."""
    fila = np.asarray(fila, np.int64); n = len(fila); ent, sal = (np.broadcast_to(np.asarray(x, np.int64), n).copy() for x in (ent, sal)); lado = np.broadcast_to(np.asarray(lado, float), n).copy(); clase = np.broadcast_to(1 if clase is None else np.asarray(clase), n)
    q = M.ok[fila] & (lado != 0) & np.isfinite(lado); fila, ent, sal, lado, clase = fila[q], ent[q], sal[q], lado[q], clase[q]; u = M.u[fila]
    R = _ejecutar(M.O, M.H, M.L, M.C, fila, ent - M0, sal - M0, lado, stop * u, tol); v = np.isfinite(R[:, 0]); a, b = R[:, 2] + M0, R[:, 3] + M0
    c, est = costo(M.sym, np.where(v, a, 600), np.where(v, b, 600))
    return pd.DataFrame(dict(sym=M.sym, fecha=M.ses[fila], clase=clase, lado=lado, ent=a, sal=b, pe=R[:, 0], px=R[:, 1], u=u, bruto=lado * (R[:, 1] - R[:, 0]) / u, costo=c / u, est=est))[v]


def t_dia(x: pd.Series, fecha: pd.Series) -> float:
    """t con el error agrupado por día: los mercados de un mismo día cuentan como una observación."""
    if len(x) < 20: return np.nan
    e = (x - x.mean()).groupby(fecha).sum(); return float(x.mean() / np.sqrt((e ** 2).sum()) * len(x))


def medir(T: pd.DataFrame) -> dict:
    """Una celda: con motivo contra control, mitades y período reciente. En ATR por operación."""
    T = T.assign(neto=T.bruto - T.costo, y=T.fecha // 10000); E, N = T[T.clase == 1], T[T.clase == 0]
    if len(E) < 20: return dict(n=len(E))
    meses = 153 if len(E) == 0 else max(1, len(np.unique(T.fecha // 100))); d = E.bruto.mean() - N.bruto.mean() if len(N) > 20 else np.nan
    se = lambda x: abs(x.bruto.mean() / t_dia(x.bruto, x.fecha)); h = lambda q: E.neto[q].mean()
    return dict(n=len(E), dias=E.fecha.nunique(), mes=E.fecha.nunique() / meses, bruto=E.bruto.mean(), t_b=t_dia(E.bruto, E.fecha), costo=E.costo.mean(), neto=E.neto.mean(), t_n=t_dia(E.neto, E.fecha),
                ctrl=N.bruto.mean() if len(N) > 20 else np.nan, t_dif=d / np.hypot(se(E), se(N)) if len(N) > 20 else np.nan, impar=h(E.y % 2 == 1), par=h(E.y % 2 == 0), pre18=h(E.y < 2018), de18=h(E.y >= 2018), de20=h(E.y >= 2020),
                gana=(E.neto > 0).mean(), merc=f"{(E.groupby('sym').neto.mean() > 0).sum()}/{E.sym.nunique()}")


def tabla(filas: list[dict]) -> str:
    return pd.DataFrame(filas).to_string(index=False, float_format=lambda x: f"{x:.3f}" if abs(x) < 1 else f"{x:.2f}")


if __name__ == "__main__":
    d = Path(sys.argv[1]); d.mkdir(parents=True, exist_ok=True)
    with Pool(3) as p:
        for r in p.imap_unordered(_armar, [(s, d) for s in TODOS]): print(*r, flush=True)
