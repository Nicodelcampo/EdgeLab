"""Reescribe los archivos por minuto temporales guardando sólo máximo y mínimo como ticks sobre la apertura (menos disco)."""
from R2_base import *

for s in F14:
    cierre_listo = (N3 / f"cierre_{s}.npz").exists(); z = np.load(OHLCV / f"{s}.npz")
    if "dH" in z: continue
    O, H, L = (z[k].astype("f8") for k in "OHL"); t = costos.tick_size(MICRO.get(s, s)); d = lambda X: np.nan_to_num(np.round((X - O) / t), nan=0).clip(-32000, 32000).astype("i2")
    np.savez_compressed(OHLCV / f"{s}.npz", dH=d(H), dL=d(L), tick=t); print(s, cierre_listo, (OHLCV / f"{s}.npz").stat().st_size // 10**6, flush=True)
