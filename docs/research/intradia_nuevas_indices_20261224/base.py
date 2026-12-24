"""Panel de sesiones DESC por minuto (hora NY) y medición común. La vela rotula su INICIO: precio a las T = apertura de la vela T."""
from __future__ import annotations
import os, sys
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[3]
for p in (str(ROOT), str(ROOT / "tools")):
    if p not in sys.path: sys.path.insert(0, p)
from edgelab import costos  # noqa: E402
from edgelab.sdk.datos import sesiones_y_velas_nt8 as cargar  # noqa: E402
CACHE = Path(os.environ["INTA"]); SYMS = ("NQ", "ES", "YM", "RTY", "EMD")
# columna = minutos desde las 18:00 del día previo
def col(hhmm): h, m = map(int, hhmm.split(":")); return (h * 60 + m - 1080) % 1440

def panel(s):
    f = CACHE / f"{s}.npz"
    if not f.exists():
        S, D = cargar(s, ("DESC",)); fe = S.index.to_numpy(np.int64); i = np.searchsorted(fe, D.f.to_numpy()); j = (D.m.to_numpy() - 1080) % 1440
        O = np.full((len(fe), 1440), np.nan, np.float32); H, L, C, V = (O.copy() for _ in range(4))
        for A, k in ((O, "o"), (H, "h"), (L, "l"), (C, "c"), (V, "v")): A[i, j] = D[k].to_numpy(np.float32)
        np.savez(f, fe=fe, atr=S.atr.to_numpy(float), emp=S.empalme.to_numpy(bool), bid=pd.factorize(S.bid)[0], O=O, H=H, L=L, C=C, V=V)
    z = np.load(f); return {k: z[k] for k in z.files}

class P:
    def __init__(s, sym):
        s.sym = sym; s.__dict__.update(panel(sym)); s.cost = costos.friccion_rt_puntos(sym, "base")
        cc = pd.DataFrame(s.C).ffill(axis=1).to_numpy()                      # último cierre conocido
        s.Cf = cc; s.n = len(s.fe)
        s.contig = np.r_[False, (s.bid[1:] == s.bid[:-1])] & ~s.emp          # hoy y ayer comparables, sin empalme en el medio
        s.dt = pd.to_datetime(pd.Series(s.fe).astype(str)); s.dow = s.dt.dt.dayofweek.to_numpy(); s.mes = s.fe // 100
        s.entera = np.isfinite(s.O[:, col("15:45"):col("16:00")]).sum(1) >= 8   # día sin cierre anticipado
    def px(s, t):                                                            # precio operable a las t: apertura de t o de los 3 min siguientes
        c = col(t); a = s.O[:, c].copy()
        for k in (1, 2, 3): a = np.where(np.isfinite(a), a, s.O[:, c + k])
        return a.astype(float)
    def sig(s, t): return s.Cf[:, col(t) - 1].astype(float)                  # último precio conocido antes de t
    def prev(s, x, k=1):                                                     # valor de k sesiones atrás, sólo si es contiguo y sin empalme
        r = np.full(s.n, np.nan); r[k:] = np.asarray(x, float)[:-k]; ok = np.ones(s.n, bool)
        for q in range(k): ok &= np.r_[np.zeros(q, bool), s.contig[:s.n - q]]
        return np.where(ok, r, np.nan)

def ops(p, lado, t0, t1):
    a, b = p.px(t0), p.px(t1); lado = np.nan_to_num(np.asarray(lado, float)); ok = (lado != 0) & np.isfinite(a) & np.isfinite(b) & np.isfinite(p.atr) & (p.atr > 0) & p.entera & ~p.emp
    g = lado * (b - a)
    return pd.DataFrame(dict(sym=p.sym, f=p.fe, mes=p.mes, lado=lado, bruto=g / p.atr, neto=(g - p.cost) / p.atr, pb=(g - p.cost) / a * 1e4, pbb=g / a * 1e4))[ok]

def res(X, meses):
    """t sobre la suma/media por día; Sharpe sobre meses DESC (0 si no operó)."""
    if len(X) < 20: return dict(n=len(X))
    d = X.groupby("f").neto.mean(); m = X.groupby("mes").neto.sum().reindex(meses, fill_value=0.0); y = m.groupby(m.index // 100).sum(); Y = X.f // 10000
    c = lambda k: round(float(X.neto[k].mean()), 3) if k.any() else np.nan
    return dict(n=len(X), dias_mes=round(len(d) / len(meses), 1), bruto=round(X.bruto.mean(), 4), neto=round(X.neto.mean(), 4), pb=round(X.pb.mean(), 1), t=round(d.mean() / d.std() * len(d) ** .5, 2),
                Sh=round(m.mean() / m.std() * 12 ** .5, 2), Sh3=round(m.sort_values().iloc[:-3].mean() / m.sort_values().iloc[:-3].std() * 12 ** .5, 2), a08_17=c(Y < 2018), a18=c(Y >= 2018), a22=c(Y >= 2022), par=c(Y % 2 == 0), impar=c(Y % 2 == 1), anios=f"{(y > 0).sum()}/{(y != 0).sum()}")
