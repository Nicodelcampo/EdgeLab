"""Motor propio: banda de ranking, deriva real de pesos, costo por lado, atraso de ejecución y retornos 1H. Todo sobre paneles sólo-DESC."""
from pathlib import Path
import numpy as np, pandas as pd
from numba import njit
DIR = Path(__file__).parent; CA = DIR / "_cache"
def cargar():
    z = np.load(CA / "p4h.npz"); G = pd.DatetimeIndex(z["t"]); c = z["cols"]; d = {k: pd.DataFrame(z[k].astype("float64"), index=G, columns=c) for k in ("C", "QV", "CNT", "TQV", "F")}
    r = d["C"].pct_change(fill_method=None); val = r.notna() & (r.abs() <= 1.5)
    d.update(G=G, cols=c, desc=z["desc"], pit=z["pit"], byb=z["byb"], r=r.where(val).clip(-.95, 1.5)); return d
def elegibles(d, bybit=True, minp=42, qvmin=5e7):
    C, QV = d["C"], d["QV"]; r = d["r"]
    v360 = r.rolling(360, min_periods=max(minp, 42)).std() * np.sqrt(2190); v180 = r.rolling(180, min_periods=minp).std() * np.sqrt(2190)
    rk = QV.where(C.notna()).rolling(180, min_periods=minp).mean().where(C.notna()).rank(axis=1, ascending=False).to_numpy()
    cand = d["pit"] & (v360.to_numpy() >= .25) & C.notna().to_numpy(); E = np.zeros_like(cand); prev = np.zeros(cand.shape[1], bool)
    for i in range(len(E)):
        prev = E[i] = (cand[i] & (rk[i] <= 20)) | (prev & cand[i] & (rk[i] <= 25))
    if bybit: E = E & d["byb"] & ((QV.rolling(180, min_periods=minp).median() * 6).to_numpy() >= qvmin)
    return E, (1 / v180.clip(lower=.15)).to_numpy()
def z(x, E):
    x = np.where(E, np.asarray(x, float), np.nan); n = np.isfinite(x).sum(1, keepdims=True); ok = n >= 5
    with np.errstate(all="ignore"):
        import warnings; warnings.simplefilter("ignore")
        return np.where(ok, np.clip((x - np.nanmean(x, 1, keepdims=True)) / np.nanstd(x, 1, ddof=1, keepdims=True), -3, 3), np.nan)
def rasgos(d, E, L=42, minp=42):
    C, QV, N, T, r = d["C"], d["QV"].clip(lower=1e-6), d["CNT"].clip(lower=1), d["TQV"], d["r"]; mp = max(L // 2, 6)
    v90 = r.rolling(90, min_periods=min(45, minp)).std().clip(lower=.002); act = np.log1p(N.rolling(L, min_periods=mp).mean() / N.rolling(180, min_periods=minp).mean())
    ofi = ((2 * T - d["QV"]) / QV).clip(-1, 1); ef = (C - C.shift(L)) / C.diff().abs().rolling(L, min_periods=mp).sum().clip(lower=1e-9)
    Fl = d["F"].copy(); Fl = Fl.shift(6)                      # funding del día anterior (la grilla es completa: 6 barras = 1 día)
    return dict(CM4=z(ef * act, E), XSM=z(C.pct_change(L, fill_method=None).clip(-.95, 3) / v90 * act, E), MOM=z(C.pct_change(L, fill_method=None).clip(-.95, 3) / v90, E),
                OFI=z(ofi.rolling(L, min_periods=mp).mean() / ofi.rolling(L, min_periods=mp).std().clip(lower=1e-4), E), FNEG=np.nan_to_num(z(-Fl, E)))
def triple(R): return .35 * R["CM4"] + .35 * R["XSM"] + .30 * R["OFI"]
@njit(cache=False)
def pesos(S, E, IV, K, H, step, fase, cap, igual, solo_cambio):
    """Entra top-K, sostiene hasta rango H. cap: tope por corto (0 = sin tope => 0,5/0,5 exacto). solo_cambio: sólo recalcula pesos si cambian las monedas."""
    T, N = S.shape; W = np.zeros((T, N)); reb = np.zeros(T, np.bool_); L0 = np.zeros(N, np.bool_); S0 = np.zeros(N, np.bool_)
    for t in range(T):
        if t % step != fase:
            if t > 0: W[t] = W[t - 1]
            continue
        ix = np.array([j for j in range(N) if E[t, j] and np.isfinite(S[t, j]) and np.isfinite(IV[t, j])], dtype=np.int64); n = len(ix); reb[t] = True
        if n < max(10, 2 * K): L0[:] = False; S0[:] = False; continue
        o = ix[np.argsort(S[t][ix])]; L1 = np.zeros(N, np.bool_); S1 = np.zeros(N, np.bool_); a = 0
        for q in range(n - 1, max(n - 1 - H, -1), -1):
            if L0[o[q]] and a < K: L1[o[q]] = True; a += 1
        for q in range(n - 1, -1, -1):
            if a >= K: break
            if not L1[o[q]]: L1[o[q]] = True; a += 1
        b = 0
        for q in range(min(H, n)):
            if S0[o[q]] and not L1[o[q]] and b < K: S1[o[q]] = True; b += 1
        for q in range(n):
            if b >= K: break
            if not S1[o[q]] and not L1[o[q]]: S1[o[q]] = True; b += 1
        if solo_cambio and t > 0 and (L1 == L0).all() and (S1 == S0).all(): W[t] = W[t - 1]; reb[t] = False; continue
        iv = np.ones(N) if igual else IV[t]; lw = 0.; sw = 0.
        for j in range(N):
            if L1[j]: lw += iv[j]
            if S1[j]: sw += iv[j]
        for j in range(N):
            if L1[j]: W[t, j] = .5 * iv[j] / lw
            if S1[j]: W[t, j] = -.5 * iv[j] / sw if cap <= 0 else max(-.5 * iv[j] / sw, -cap)
        L0 = L1; S0 = S1
    return W, reb
@njit(cache=False)
def libro(W, reb, r, f, deriva):
    """Devuelve bruto (precio), funding, rotación por barra (|cambio de posición|), neto de exposición. Decide al cierre t, gana desde t+1."""
    T, N = W.shape; g = np.zeros(T); fu = np.zeros(T); rot = np.zeros(T); net = np.zeros(T); p = np.zeros(N)
    for t in range(T):
        for j in range(N):
            if p[j] != 0:
                x = r[t, j] if np.isfinite(r[t, j]) else 0.
                g[t] += p[j] * x; fu[t] -= p[j] * (f[t, j] if np.isfinite(f[t, j]) else 0.)
                if deriva: p[j] *= 1 + x
        if reb[t] or not deriva:
            for j in range(N): rot[t] += abs(W[t, j] - p[j]); p[j] = W[t, j]
        for j in range(N): net[t] += p[j]
    return g, fu, rot, net
def diario(G, x, dias): return pd.Series(x, index=G).groupby(G.normalize()).sum().reindex(dias)
def sh(x, k=365): x = np.asarray(x, float); return float(np.sqrt(k) * x.mean() / x.std(ddof=1)) if x.std() > 0 else 0.
def resumen(s):
    m = s.groupby(s.index.to_period("M")).sum(); y = s.groupby(s.index.year); t = m.mean() / m.std(ddof=1) * np.sqrt(len(m)); b = m.sort_values(ascending=False).index[:3]
    return dict(sh=round(sh(s), 2), t_m=round(float(t), 2), sh24mas=round(sh(s[s.index.year >= 2024]), 2), sin3=round(sh(s[~s.index.to_period("M").isin(b)]), 2), meses_pos=round(float((m > 0).mean()), 2),
                anual_pct=round(float(s.mean() * 36500), 1), vol_pct=round(float(s.std() * np.sqrt(365) * 100), 1), anios={int(k): round(float(v.sum() * 100), 1) for k, v in y})
