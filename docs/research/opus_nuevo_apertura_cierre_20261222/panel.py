"""Panel chico 5 min por mercado, sólo DESC: apertura, máximo, mínimo y volumen por casilla (18:00 de la víspera a 16:59 NY). Uso: panel.py ES NQ ..."""
import gc, sys
from pathlib import Path
import numpy as np
import pandas as pd
from edgelab import costos, holdout
from edgelab.sdk.senales import MICRO, cargar

AQUI = Path(__file__).resolve().parent
for sym in sys.argv[1:]:
    if (AQUI / "panel" / f"{sym}.npz").exists(): continue
    M = cargar(sym, ("DESC",)); n, c = M.O.shape; k = c // 5
    assert all(holdout.a5_bloque(int(f)) == "DESC" for f in M.ses) and M.ses.max() < 20261001
    B = lambda X: X[:, :k * 5].reshape(n, k, 5)
    O5, H5, L5 = B(M.O), B(M.H), B(M.L); ok = np.isfinite(O5); i = ok.argmax(2)
    O = np.where(ok.any(2), np.take_along_axis(O5, i[:, :, None], 2)[:, :, 0], np.nan)
    H = np.where(np.isfinite(H5), H5, -np.inf).max(2); L = np.where(np.isfinite(L5), L5, np.inf).min(2)
    H[~np.isfinite(H)] = np.nan; L[~np.isfinite(L)] = np.nan
    V = np.nansum(B(M.V), 2) if M.V is not None else np.full(O.shape, np.nan)
    h, l = M.rango(570, 956); atr = pd.Series(np.where(h > l, h - l, np.nan)).rolling(20, min_periods=10).mean().shift(1).to_numpy()
    inst = MICRO.get(sym, sym); c1, c2 = (costos.friccion_rt_puntos(inst, e) for e in ("base", "adverso"))
    np.savez_compressed(AQUI / "panel" / f"{sym}.npz", ses=M.ses, contigua=M.contigua, empalme=M.empalme, O=O.astype("f4"), H=H.astype("f4"), L=L.astype("f4"), V=V.astype("f4"), atr=atr, c1=c1, c2=c2)
    print(sym, n, M.ses.min(), M.ses.max(), "costo pts", c1, c2, "costo/atr mediano", round(c1 / np.nanmedian(atr), 4), flush=True); del M; gc.collect()
