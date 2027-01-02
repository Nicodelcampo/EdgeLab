"""Golpes de 5 minutos por mercado, medidos contra lo normal de ese mercado a esa hora. Uso: golpes.py MATRICES GOLPES -> un npz por mercado."""
# K68: ajusta — matrices sin el salto de contrato; la sesión del empalme y la siguiente no se operan.
import sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
AQ = Path(__file__).resolve().parent; sys.path[:0] = [str(AQ.parent / "momentum_con_motivo_20261226")]
import base as B
M0, DESDE, HASTA, N = B.M0, -330, 870, 3          # 18:30 a 14:30; hasta tres golpes por sesión y lado


def previa(x, n, minimo, f):
    """Estadístico de las n filas anteriores, por columna, sin la de hoy."""
    return getattr(pd.DataFrame(x).rolling(n, min_periods=minimo), f)().shift(1).to_numpy()


def detectar(M):
    """z: movimiento de 5 minutos sobre lo normal a esa hora; mv en rangos; dom: minuto del día que más movió; vol: volumen de 30 minutos sobre lo normal; umbral por sesión."""
    F = np.asarray(M.F, "f4"); j0, j1 = DESDE - M0, HASTA - M0; mv = np.full(F.shape, np.nan, "f4"); mv[:, 5:] = F[:, 5:] - F[:, :-5]; mv /= M.u[:, None]
    a = previa(np.abs(mv), 60, 40, "mean"); k = 21; a = pd.DataFrame(a).T.rolling(k, center=True, min_periods=5).mean().T.to_numpy("f4"); z = mv / np.maximum(a, 1e-6); z[~np.isfinite(a)] = np.nan
    uno = np.zeros(F.shape, "f4"); uno[:, 1:] = np.nan_to_num(F[:, 1:] - F[:, :-1]); g = np.sign(np.nan_to_num(mv)); mejor = np.full(F.shape, -np.inf, "f4"); dom = np.zeros(F.shape, "i2")
    for r in range(5):
        c = np.zeros(F.shape, "f4"); c[:, r:] = uno[:, :uno.shape[1] - r] if r else uno; c = c * g; q = c > mejor; mejor[q] = c[q]; dom[q] = np.broadcast_to(np.arange(F.shape[1]) + M0 - r, F.shape)[q]
    V = np.cumsum(np.asarray(M.V, "f8"), 1); v30 = np.zeros(F.shape); v30[:, 30:] = V[:, 30:] - V[:, :-30]; vol = (v30 / np.maximum(previa(v30, 60, 40, "mean"), 1)).astype("f4")
    w = np.where(np.abs(mv) >= .15, np.abs(z), 0)[:, j0:j1]; tope = np.nanmax(np.where(np.isfinite(z[:, j0:j1]), np.abs(z[:, j0:j1]), 0), 1); um = pd.Series(tope).rolling(250, min_periods=120).quantile(.8).shift(1).to_numpy()
    h = np.zeros(F.shape, bool); h[:, j0:j1] = w > np.where(np.isfinite(um), um, np.inf)[:, None]; return mv, vol, dom, h


def hacer(x):
    s, d, out = x; M = B.Mkt(s, d); mv, vol, dom, h = detectar(M); np.savez(out / f"{s}.npz", mv=mv, vol=vol, dom=dom, h=h); q = h.any(1) & M.ok; return s, int(M.ok.sum()), int(q.sum())


if __name__ == "__main__":
    d, o = map(Path, sys.argv[1:3]); o.mkdir(parents=True, exist_ok=True)
    with Pool(3) as p:
        for r in p.imap_unordered(hacer, [(s, d, o) for s in B.TODOS]): print(*r, flush=True)
