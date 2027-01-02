"""Reglas lentas de «se apartó y vuelve» con precios de cierre: una acción contra su ADR, un par, una curva de bonos.
El error que evita: decidir y operar con el mismo cierre. Ese cierre puede estar en una punta y el rebote parece ganancia. Acá se decide con el cierre de un día y se opera `espera` ruedas después."""
from __future__ import annotations

import numpy as np

from edgelab.holdout import a5_bloque


def posiciones(Z: np.ndarray, entra: float, sale: float, tope: int, espera: int = 1, comprar: bool = True, vender: bool = True) -> np.ndarray:
    """Posición con la que se gana el rendimiento de cada fila (`R[t]`: del cierre t-1 al cierre t). Z negativo es barato. Compra con Z ≤ -entra, vende con Z ≥ entra, sale al volver dentro de `sale` o a las `tope` ruedas. Sin dato no abre y conserva lo abierto."""
    if espera < 1: raise ValueError("espera ≥ 1: con el mismo cierre se cobra el salto entre puntas")
    Z = np.asarray(Z, float); T, N = Z.shape; P = np.zeros((T, N)); p, n = np.zeros(N), np.zeros(N)
    for t in range(T):
        z = Z[t]; hay = np.isfinite(z); z = np.where(hay, z, 0.); n = np.where(p != 0, n + 1, 0)
        fuera = (p != 0) & ((hay & (p * z >= -sale)) | (n >= tope)); p = np.where(fuera, 0., p)
        libre = (p == 0) & ~fuera & hay; p = np.where(libre & comprar & (z <= -entra), 1., np.where(libre & vender & (z >= entra), -1., p)); P[t] = p
    H = np.zeros((T, N)); k = 1 + espera; H[k:] = P[:-k]; return H


def medir(H: np.ndarray, R: np.ndarray, costo: float, fechas: np.ndarray, rng: np.random.Generator | None = None, veces: int = 400, bloque: str = "DESC", filtro: np.ndarray | None = None) -> dict[str, float]:
    """Por operación, en %: bruto y neto de los días del bloque. `costo`: ida y vuelta. El t sale de sumar por mes. `p_azar`: las mismas posiciones corridas en el tiempo ganan igual o más por día puesto. `fechas`: aaaammdd."""
    R = np.nan_to_num(np.asarray(R, float)); f = np.asarray(fechas).astype(int); k = np.array([a5_bloque(int(x)) == bloque for x in f]); k = k if filtro is None else k & filtro
    C = np.abs(np.diff(H, axis=0, prepend=np.zeros((1, H.shape[1])))) * costo / 2; g, c = (H * R).sum(1), C.sum(1); ops = float(np.abs(np.diff(H, axis=0, prepend=np.zeros((1, H.shape[1]))))[k].sum() / 2)
    if ops < 1: return {"ops": 0.}
    mes = f // 100; M = np.unique(mes[k]); m = np.array([(g - c)[k & (mes == x)].sum() for x in M]); puesto = np.abs(H)[k].sum()
    s = {"ops": round(ops), "meses": len(M), "bruto": round(g[k].sum() / ops * 100, 3), "neto": round((g - c)[k].sum() / ops * 100, 3), "t": round(float(m.mean() / m.std(ddof=1) * len(m) ** .5), 2), "ruedas": round(puesto / ops, 1), "meses_a_favor": round(float((m > 0).mean()), 2)}
    if rng is not None:
        az = []
        for j in rng.integers(30, len(H) - 30, veces):
            h = np.roll(H, j, 0); q = np.abs(h)[k].sum(); az.append((h * R).sum(1)[k].sum() / q if q else 0.)
        s["p_azar"] = round(float((np.array(az) >= g[k].sum() / puesto).mean()), 3)
    return s
