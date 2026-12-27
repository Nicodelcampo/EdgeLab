"""Arma la tabla de rupturas y falsas rupturas con lo que se sabía al entrar. Uso: eventos.py <matrices> <salida.parquet>."""
# K68: ajusta — matrices con el salto de contrato quitado; no se opera la sesión del empalme ni la siguiente.
import sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
from numba import njit
AQ = Path(__file__).resolve().parent; sys.path[:0] = [str(AQ.parent / "metales_noche_picos_20261226")]
import noche as N
B, M0 = N.B, N.M0
FIJOS = {"Asia 18-02": (-360, 120), "02-03": (120, 180), "Londres 03-08": (180, 480), "previa 08-09:30": (480, 570), "09:30-09:45": (570, 585), "09:30-10:30": (570, 630), "mediodía 12-13:30": (720, 810)}


@njit(cache=True)
def perfil(C, V, u, i, mitad):
    """Percentil de la densidad de volumen (5 sesiones previas, casillas de 0,05 ATR suavizadas) en el precio `mitad`."""
    paso = .05 * u[i]; lo = np.inf; hi = -np.inf
    for s in range(i - 5, i):
        for j in range(C.shape[1]):
            if np.isfinite(C[s, j]): lo = min(lo, C[s, j]); hi = max(hi, C[s, j])
    n = int((hi - lo) / paso) + 1; k = int((mitad - lo) / paso)
    if not np.isfinite(lo) or n < 8 or n > 5000 or mitad < lo or k >= n: return np.nan
    h = np.zeros(n)
    for s in range(i - 5, i):
        for j in range(C.shape[1]):
            if np.isfinite(C[s, j]): h[int((C[s, j] - lo) / paso)] += V[s, j]
    g = np.array([h[max(0, a - 1):a + 2].mean() for a in range(n)]); return (g < g[k]).mean()


@njit(cache=True)
def recorrer(O, H, L, C, V, v5, t5, w60, u, ok, cad, a0, b0, caja, plazo):
    """Una fila por evento. caja>0: minutos de la caja que se arrastra; si no, rango fijo [a0, b0) en columnas."""
    S = []; nb = O.shape[1] // 5
    for i in range(len(u)):
        if not ok[i] or not cad[i]: continue
        ini = (b0 // 5) if caja == 0 else caja // 5; fin = min(nb - 1, (b0 + plazo) // 5) if caja == 0 else 270; hechos = 0; q = ini
        while q < fin and hechos < (1 if caja == 0 else 4):
            a, b = (a0, b0) if caja == 0 else (5 * q - caja, 5 * q); hi = -np.inf; lo = np.inf; vis = 0
            for j in range(a, b):
                if np.isfinite(C[i, j]): hi = max(hi, H[i, j]); lo = min(lo, L[i, j]); vis += 1
            if vis < (b - a) * .4 or hi <= lo: q += 1; continue
            if caja > 0 and not (hi - lo < .6 * w60[i, q] and hi - lo > .03 * u[i]): q += 1; continue
            an = (hi - lo) / u[i]; lado = 0; bar = -1; ot = 0; mi = 0; tope = fin if caja == 0 else min(fin, q + caja // 5)
            for z in range(q, tope):
                c = np.nan; h1 = -np.inf; l1 = np.inf
                for j in range(5 * z, 5 * z + 5):
                    if np.isfinite(C[i, j]): c = C[i, j]; h1 = max(h1, H[i, j]); l1 = min(l1, L[i, j])
                if c > hi or c < lo:
                    lado = 1 if c > hi else -1; bar = z; arr, aba = h1 > hi, l1 < lo
                    if lado > 0 and aba or lado < 0 and arr: ot = 1
                    break
                if h1 > hi: mi |= 1
                if l1 < lo: mi |= 2
            if lado == 0: q = tope if caja > 0 else fin; continue
            if (mi & 2 and lado > 0) or (mi & 1 and lado < 0): ot = 1
            mismo = 1 if (mi & 1 and lado > 0) or (mi & 2 and lado < 0) else 0
            vr = v5[i, a // 5:b // 5].sum(); tr = t5[i, a // 5:b // 5].sum(); vb = v5[i, bar]; tb = t5[i, bar]
            # dónde quedó el volumen de la vela que rompe, y absorción dentro del rango
            h1 = -np.inf; l1 = np.inf; s1 = 0.; s2 = 0.
            for j in range(5 * bar, 5 * bar + 5):
                if np.isfinite(C[i, j]): h1 = max(h1, H[i, j]); l1 = min(l1, L[i, j]); s1 += V[i, j]; s2 += V[i, j] * (H[i, j] + L[i, j]) / 2
            vel = (s2 / s1 - l1) / (h1 - l1) if s1 > 0 and h1 > l1 else np.nan
            mv = 0.; mr = 0.; n1 = 0
            for j in range(a, b):
                if np.isfinite(C[i, j]): mv += V[i, j]; mr += H[i, j] - L[i, j]; n1 += 1
            mv /= n1; mr /= n1; ab_ar = 0; ab_ab = 0
            for j in range(a, b):
                if np.isfinite(C[i, j]) and V[i, j] >= 2 * mv and H[i, j] - L[i, j] <= mr:
                    p = ((H[i, j] + L[i, j]) / 2 - lo) / (hi - lo)
                    if p >= 2 / 3: ab_ar += 1
                    elif p <= 1 / 3: ab_ab += 1
            # falsa: vuelve a cerrar adentro en 30 minutos
            fb = -1; ex = h1 if lado > 0 else l1
            for z in range(bar + 1, min(bar + 7, nb - 1)):
                c = np.nan
                for j in range(5 * z, 5 * z + 5):
                    if np.isfinite(C[i, j]): c = C[i, j]; ex = max(ex, H[i, j]) if lado > 0 else min(ex, L[i, j])
                if lo < c < hi: fb = z; break
            S.append((i, 0, 5 * bar + 4, lado, (lo if lado > 0 else hi), an, vr / max(tr, 1.), vb / max(tb, 1.), vel if lado > 0 else 1 - vel, ab_ab if lado > 0 else ab_ar, ab_ar if lado > 0 else ab_ab, ot, mismo, (hi + lo) / 2))
            if fb > 0: S.append((i, 1, 5 * fb + 4, -lado, ex, an, vr / max(tr, 1.), vb / max(tb, 1.), 1 - vel if lado > 0 else vel, ab_ab if lado < 0 else ab_ar, ab_ar if lado < 0 else ab_ab, ot, mismo, (hi + lo) / 2))
            hechos += 1; q = bar + caja // 5 if caja > 0 else fin
    return S


COL = ["fila", "falsa", "j", "lado", "nivel_stop", "ancho", "vol_rango", "vol_vela", "vela_a_favor", "abs_detras", "abs_delante", "barrio_otro", "segundo_intento", "mitad"]


def mercado(x):
    sym, d, corta = x; M = B.Mkt(sym, Path(d)); P = N.Panel(sym, M.O, M.H, M.L, M.C, M.V, M.u, M.ses, M.ok & np.isfinite(M.u), M.cont, None); n, w = P.O.shape
    if corta: P.ok = P.ok & (P.ses % 10000 // 100 == 3)
    V = np.where(np.isfinite(P.C), P.V, 0.); v5 = V.reshape(n, -1, 5).sum(2); t5 = pd.DataFrame(v5).rolling(20, min_periods=10).mean().shift(1).to_numpy(); f = lambda X, g, r: pd.DataFrame(X.reshape(n, -1, 5)[:, :, :].astype(float).reshape(n * (w // 5), 5)).agg(g, axis=1).to_numpy().reshape(n, -1)
    with np.errstate(all="ignore"): h5 = np.fmax.reduce(P.H.reshape(n, -1, 5), 2); l5 = np.fmin.reduce(P.L.reshape(n, -1, 5), 2)
    tp = np.nan_to_num((P.H + P.L + P.C) / 3); cv, cp, cq = V.cumsum(1), (V * tp).cumsum(1), (V * tp * tp).cumsum(1)
    with np.errstate(all="ignore"): vw = cp / cv; sd = np.sqrt(np.maximum(cq / cv - vw * vw, 0))
    T = []
    for nom, (a, b), caja in [(k, v, 0) for k, v in FIJOS.items()] + [("caja 60", (0, 0), 60), ("caja 120", (0, 0), 120)]:
        w60 = np.zeros((n, w // 5))
        if caja:
            r = np.full((n, w // 5), np.nan); k = caja // 5; hh = pd.DataFrame(h5.T).rolling(k, min_periods=k // 2).max().to_numpy().T; ll = pd.DataFrame(l5.T).rolling(k, min_periods=k // 2).min().to_numpy().T; r[:, 1:] = (hh - ll)[:, :-1]; w60 = np.nan_to_num(pd.DataFrame(r).rolling(20, min_periods=10).mean().shift(1).to_numpy())
        S = recorrer(P.O, P.H, P.L, P.C, V, v5, np.nan_to_num(t5), w60, P.u, P.ok, P.cad, a - M0, b - M0, caja, 180)
        if S: T.append(pd.DataFrame(S, columns=COL).assign(rango=nom))
    T = pd.concat(T, ignore_index=True); i, j, g = (T[c].to_numpy(np.int64) for c in ("fila", "j", "lado")); u = P.u[i]; c = P.F[i, j]; st = np.clip(g * (c - T.nivel_stop.to_numpy()) / u, .1, .6); mi = j + M0
    largo = np.where((mi >= 480) & (mi < 900), 955 - M0, np.minimum(j + 300, 1375)); largo = np.where((mi >= 900), np.minimum(j + 60, 1375), largo); nada = np.full(len(T), np.nan)
    for nm, fin in (("2h", np.minimum(j + 121, 1375)), ("largo", largo)):
        for ta in (0, 1):
            R = np.full((len(T), 4), np.nan)
            for z in np.unique(fin): q = fin == z; R[q] = N.salir(P.O, P.H, P.L, P.C, P.u, i[q], j[q] + 1 + ta, g[q], int(z), st[q], nada[q], 0., 0)
            if ta: T[f"b_{nm}_1"] = R[:, 0]; continue
            T[f"b_{nm}"] = R[:, 0]; ok = np.isfinite(R[:, 0]); k = np.full(len(T), np.nan); z, est = B.costo(sym, R[ok, 1] + M0, R[ok, 2] + M0); k[ok] = z / u[ok]; T[f"c_{nm}"] = k; T["ent"] = R[:, 1]; T["pe"] = R[:, 3]; T["est"] = est
    T = T[np.isfinite(T.pe)].reset_index(drop=True); i, j, g = (T[c].to_numpy(np.int64) for c in ("fila", "j", "lado")); u = P.u[i]
    with np.errstate(all="ignore"): z = (P.F[i, j] - vw[i, j]) / sd[i, j]
    T["vwap_z"] = z * g; T["hvn"] = [perfil(P.C, V, P.u, a, b) for a, b in zip(i, T.mitad)]
    q = N.picos(P.h15, P.l15, P.u, P.cad, i, T.ent.to_numpy(), T.pe.to_numpy(), g, 4, .5); T["picos_stop"] = q[:, 0]; T["picos_delante"] = q[:, 5]; T["velas_stop"] = q[:, 3]
    T["sym"] = sym; T["fecha"] = P.ses[i]; T["min"] = T.ent + M0; T["stop"] = np.clip(g * (P.F[i, j] - T.nivel_stop) / u, .1, .6); return T.drop(columns=["nivel_stop", "mitad", "fila"])


if __name__ == "__main__":
    import time; t0 = time.time(); corta = len(sys.argv) > 3
    with Pool(3) as p: T = pd.concat(p.imap_unordered(mercado, [(s, sys.argv[1], corta) for s in ("ES", "NQ", "YM", "RTY", "EMD", "GC", "SI", "HG", "CL", "NG", "ZN", "ZB", "6E", "6B", "6J")]), ignore_index=True)
    T.to_parquet(sys.argv[2]); print(len(T), "eventos", round(time.time() - t0), "s"); print(T.groupby(["rango", "falsa"]).agg(n=("lado", "size"), bruto2h=("b_2h", "mean"), costo=("c_2h", "mean"), brutolargo=("b_largo", "mean")).round(3))
