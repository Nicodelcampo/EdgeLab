"""Estado de gamma de cada sesión (foto del día anterior) y contrastes con la serie corrida en el tiempo. Lo usan las tres pruebas."""
# K68: ajusta — matrices de momentum_con_motivo_20261226/base.py; los niveles se pasan al futuro por distancia porcentual, no por puntos.
import sys
from pathlib import Path
import numpy as np, pandas as pd
AQUI = Path(__file__).parent; sys.path.insert(0, str(AQUI.parent / "momentum_con_motivo_20261226"))
import base as B
from edgelab.holdout import a5_bloque
GIROS = 200


def puesto(x, n=252): return x.rolling(n, min_periods=120).rank(pct=True)


def fotos(op: Path, etf: str) -> pd.DataFrame:
    """Una fila por foto: dist = precio sobre gamma cero (%), neta y GEX público en su puesto del último año, VIX igual."""
    a = pd.read_csv(op / f"niveles_{etf}.csv").set_index("fecha"); d = pd.read_csv(op / "DIX.csv"); d.index = d.date.str.replace("-", "").astype(int); v = pd.read_parquet("data/m1nt8/cboe_volatility_daily.parquet"); f = pd.to_datetime(v[[c for c in v.columns if "date" in c.lower() or "fecha" in c.lower()][0]]) if any("date" in c.lower() or "fecha" in c.lower() for c in v.columns) else pd.to_datetime(v.index)
    vx = pd.Series(v.vix_close.to_numpy(float), index=pd.DatetimeIndex(f).strftime("%Y%m%d").astype(int)); vx = vx[~vx.index.duplicated()].sort_index()
    lado = np.sign(a.neta); a["dist"] = ((a.spot / a.flip - 1) * 100).fillna(lado * 12); a["neta_p"] = puesto(a.neta / a.bruta); a["gex_p"] = puesto(d.gex.astype(float).sort_index()).reindex(a.index); a["vix_p"] = puesto(vx).reindex(a.index); return a


def cruce(fechas, F: pd.DataFrame) -> np.ndarray:
    """Fila de la última foto ESTRICTAMENTE anterior a cada sesión; −1 si tiene más de 5 días."""
    k = np.searchsorted(F.index.to_numpy(), np.asarray(fechas), side="left") - 1; t = lambda x: pd.to_datetime(np.asarray(x).astype(str)).to_numpy(); viejo = (t(fechas) - t(F.index.to_numpy()[np.maximum(k, 0)])) > np.timedelta64(5, "D"); return np.where((k < 0) | viejo, -1, k)


def giros(n: int) -> np.ndarray: return np.r_[0, np.unique(np.linspace(126, n - 126, GIROS).astype(int))]


def brecha(y: np.ndarray, dia: np.ndarray, alto: np.ndarray, bajo: np.ndarray) -> float:
    return y[alto].mean() - y[bajo].mean() if len(np.unique(dia[alto])) >= 15 and len(np.unique(dia[bajo])) >= 15 else np.nan


def contraste(y, dia, x, corte=None):
    """x [giro × operación]: brecha entre estado alto y bajo; p de dos colas contra la misma serie corrida. corte None = tercios."""
    A, L = (x > 2 / 3, x < 1 / 3) if corte is None else (x > corte, x < corte); D = np.array([brecha(y, dia, a, b) for a, b in zip(A, L)]); g = D[1:][np.isfinite(D[1:])]
    if not np.isfinite(D[0]) or len(g) < 50: return dict(alto=np.nan, bajo=np.nan, n_alto=int(A[0].sum()), n_bajo=int(L[0].sum()), brecha=np.nan, p=np.nan, z=np.nan)
    c = np.median(g); return dict(alto=y[A[0]].mean(), bajo=y[L[0]].mean(), n_alto=int(A[0].sum()), n_bajo=int(L[0].sum()), brecha=D[0], p=(1 + (np.abs(g - c) >= abs(D[0] - c)).sum()) / (len(g) + 1), z=(D[0] - g.mean()) / g.std())


def sin_vix(y, v):
    q = np.isfinite(v); X = np.c_[np.ones(q.sum()), v[q], v[q] ** 2]; r = np.full(len(y), np.nan); r[q] = y[q] - X @ np.linalg.lstsq(X, y[q], rcond=None)[0]; return np.where(q, r, 0.)


def limpias(z) -> np.ndarray:
    """Saca de la memoria las filas agrupadas por motivo de salida (EOD_CLOSE, TRAIL_SL…): eligen operaciones sabiendo cómo terminaron."""
    return np.array([not any(k in str(r) for k in ("EOD_CLOSE", "TRAIL_SL", "Conditional1530ET")) and not str(r).split("|")[-1] in ("SL", "TP", "STOP_LOSS", "TAKE_PROFIT") for r in z["regla"]])
