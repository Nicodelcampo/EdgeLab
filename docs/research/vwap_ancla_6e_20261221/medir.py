"""Réplica de la reversión al VWAP anclado en 6E (@hengyanquant) y sus vecinos. Sólo DESC. Uso: python medir.py [mercado]  (PYTHONPATH = raíz).

Todo se mide en ticks actuales. 1 minuto, entrada en la apertura siguiente a la señal, una posición a la vez, stop antes que objetivo,
el objetivo exige atravesarlo, plano 16:35 NY. Horas CT = NY - 1. El autor eligió con 2020-2026: lo anterior no participó de su elección."""
import sys
from itertools import product
from pathlib import Path

import numpy as np
import pandas as pd
from numba import njit

from edgelab import costos
from edgelab.sdk.senales import cargar

D = Path(__file__).parent; AUTOR = 2.64
DIST = {"7-15": (7, 15), "15-19": (15, 19), "19-23": (19, 23), "23-27": (23, 27), "27-35": (27, 35), "35-40": (35, 40), "40+": (40, 1e9), "todas": (0, 1e9)}
GATILLOS = ("toque", "vuelta", "giro_rsi", "vuelta_rsi", "fuera_rsi", "estirado_rsi")


@njit(cache=True)
def rsi(C, n):
    """Wilder por sesión, salteando minutos sin velas."""
    R = np.full(C.shape, np.nan)
    for i in range(C.shape[0]):
        p = np.nan; g = b = 0.0; k = 0
        for j in range(C.shape[1]):
            c = C[i, j]
            if np.isnan(c): continue
            if not np.isnan(p):
                x = c - p; k += 1
                if k <= n: g += max(x, 0) / n; b += max(-x, 0) / n
                else: g += (max(x, 0) - g) / n; b += (max(-x, 0) - b) / n
                if k >= n: R[i, j] = 100 * g / (g + b) if g + b > 0 else 50.0
            p = c
    return R


@njit(cache=True)
def correr(O, H, L, C, W, B, R, gat, a, z, fin, lo, hi, tp, stop, espera=60, corte=75.0):
    """Orientado a la compra: la banda lejana está abajo. Devuelve (sesión, minuto de entrada, distancia, bruto, objetivo inicial, salida por stop)."""
    out = []
    for i in range(O.shape[0]):
        libre = a; ult = -10 ** 6; ca = la = wa = ba = np.nan; ra = np.nan
        for j in range(a - 90, z):
            c = C[i, j]
            if np.isnan(c) or np.isnan(W[i, j]): continue
            w, b, r = W[i, j], B[i, j], R[i, j]; s = False; toca = L[i, j] <= w - b and not la <= wa - ba; vuelve = ca < wa - ba and c >= w - b
            if c < w - b: ult = j
            if gat == 0: s = toca
            elif gat == 1: s = vuelve
            elif gat == 2: s = r >= corte and not ra >= corte and j - ult <= espera and c < w + b
            elif gat == 3: s = vuelve and r >= corte
            elif gat == 4: s = c < w - b and r >= corte
            else: s = toca and r <= 100 - corte
            ca, la, wa, ba, ra = c, L[i, j], w, b, r
            if not s or j < libre or j < a or not lo <= b < hi: continue
            e = j + 1
            while e < z + 15 and np.isnan(O[i, e]): e += 1
            if np.isnan(O[i, e]): continue
            pe = O[i, e]; sp = pe - stop * b if stop > 0 else -1e18; nivel = w + tp * b; ini = nivel - pe
            if ini <= 0: continue
            x, sale, porstop = -1, np.nan, 0.0
            for m in range(e, fin + 15):
                if np.isnan(O[i, m]): continue
                if m >= fin: x, sale = m, O[i, m]; break
                if L[i, m] <= sp: x, sale, porstop = m, (min(sp, O[i, m]) if m > e else sp), 1.0; break
                if H[i, m] > nivel: x, sale = m, max(nivel, O[i, m]) if m > e else nivel; break
                if not np.isnan(W[i, m]): nivel = W[i, m] + tp * B[i, m]
            if x < 0: continue
            out.append((float(i), float(e), b, sale - pe, ini, porstop)); libre = x + 1
    return np.array(out) if out else np.empty((0, 6))


def bandas(M, ancla, tick):
    """VWAP desde `ancla` (columna) y su desvío ponderado por volumen, en ticks, con velas cerradas."""
    v = np.nan_to_num(M.V).copy(); v[:, :ancla] = 0; t = (M.H + M.L + M.C) / 3 / tick; base = np.nanmedian(t, 1)[:, None]; t = np.nan_to_num(t - base)
    a = np.cumsum(v, 1); a = np.where(a > 0, a, np.nan); w = np.cumsum(v * t, 1) / a; return w + base, np.sqrt(np.maximum(np.cumsum(v * t * t, 1) / a - w * w, 0))


def resumen(x, ses, costo):
    if len(x) < 20: return dict(n=len(x))
    f = ses[x[:, 0].astype(int)]; b = x[:, 3]; n = b - costo; m = pd.Series(n).groupby(f // 100).sum(); g = pd.Series(b).groupby(f // 100).sum(); pf = lambda v: v[v > 0].sum() / max(-v[v < 0].sum(), 1e-9)
    t = lambda s, k: float(s.sum() / max(np.sqrt((s ** 2).sum()), 1e-9))
    return dict(n=len(x), acierto=round(float((b > 0).mean()), 3), bruto=round(float(b.mean()), 2), t_bruto=round(t(g, 0), 2), neto_autor=round(float((b - AUTOR).mean()), 2), neto=round(float(n.mean()), 2), t_neto=round(t(m, 0), 2),
                pf_bruto=round(pf(b), 2), pf_autor=round(pf(b - AUTOR), 2), pf_neto=round(pf(n), 2), stops=round(float(x[:, 5].mean()), 3))


def preparar(sym):
    M = cargar(sym, ("DESC",)); assert set(M.bloque) == {"DESC"} and M.ses.max() < 20261001; tick = costos.tick_size(sym); return M, tick, costos.friccion_rt_ticks(sym)


def main(sym="6E"):
    M, tick, c = preparar(sym); P = [X / tick for X in (M.O, M.H, M.L, M.C)]; r7 = rsi(P[3], 7); viejo = M.ses < 20200101; filas = []
    print(sym, "sesiones", len(M.ses), "antes de 2020", int(viejo.sum()), "costo canónico", round(c, 2)); a, z, fin = M.col(420), M.col(840), M.col(995)
    for ancla in ("02:00", "03:00", "04:00"):
        W, S = bandas(M, M.col((int(ancla[:2]) + 1) * 60), tick)
        for k, lado in product((0.5, 0.75, 1.0, 1.5), (-1, 1)):
            O, C = lado * P[0], lado * P[3]; H, L = (P[1], P[2]) if lado > 0 else (-P[2], -P[1]); R = r7 if lado > 0 else 100 - r7
            for g, (nd, (lo, hi)), (nt, tp), stop in product(range(6), DIST.items(), (("vwap", 0.0), ("opuesta", 1.0)), (0.0, 1.0, 2.0)):
                x = correr(O, H, L, C, lado * W, k * S, R, g, a, z, fin, lo, hi, tp, stop); v = viejo[x[:, 0].astype(int)] if len(x) else np.zeros(0, bool); base = dict(lado=lado, ancla=ancla, k=k, gatillo=GATILLOS[g], dist=nd, objetivo=nt, stop=stop)
                for era, q in (("2006-2019", v), ("2020-2026", ~v)): filas.append({**base, "era": era, **resumen(x[q], M.ses, c)})
    T = pd.DataFrame(filas); T.to_csv(D / f"GRILLA_{sym}.csv.gz", index=False, compression=dict(method="gzip", mtime=0)); print("variantes", len(T) // 2)


if __name__ == "__main__":
    main(*sys.argv[1:])
