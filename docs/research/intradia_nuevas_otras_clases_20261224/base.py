"""Medición común: ventana con entrada en la apertura siguiente a la señal, neto en ATR20 y puntos básicos, placebo por corrimiento de fechas."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from edgelab import costos, holdout
FUT = "CL NG GC SI HG ZN ZB 6E 6B".split()
k = lambda h: ((int(h[:2]) * 60 + int(h[3:]) - 1080) % 1440) // 5      # vela que ABRE a esa hora

class Panel:
    def __init__(z, W, s):
        d = np.load(f"{W}/{s}.npz"); z.s = s; z.f, z.atr, z.emp, z.cont, z.bid, z.ccrudo = (d[x] for x in ("f", "atr", "emp", "cont", "bid", "ccrudo"))
        assert all(holdout.a5_bloque(int(x)) == "DESC" for x in z.f)
        z.o, z.h, z.l, z.v = d["o"], d["h"], d["l"], d["v"]; z.crudo = d["c"]
        z.c = pd.DataFrame(z.crudo).ffill(axis=1).to_numpy(); z.fr = costos.friccion_rt_puntos(s)
        z.fd = pd.to_datetime(z.f.astype(str)); z.dow = z.fd.dayofweek.to_numpy()
    def px(z, h): return z.c[:, k(h) - 1]                              # último precio conocido a la hora h
    def mv(z, a, b):
        ini = z.o[:, 0] if a == "18:00" else z.px(a); return (z.px(b) - ini) / z.atr
    def vol(z, a, b): return np.nansum(z.v[:, k(a):k(b)], 1)
    def prev(z, x, n=1):                                                # valor de la sesión previa, sólo si es contigua
        y = np.r_[np.full(n, np.nan), np.asarray(x, float)[:-n]]; y[~z.cont] = np.nan; return y
    def zs(z, x, n=60):                                                 # desvíos móviles sólo con sesiones anteriores
        return x / pd.Series(x).rolling(n, min_periods=30).std().shift(1).to_numpy()
    def mide(z, sig, e, x):
        en = z.o[:, k(e)]; sa = z.crudo[:, k(x) - 1]; g = sig * (sa - en) / z.atr
        ok = np.isfinite(g) & (np.nan_to_num(sig) != 0) & ~z.emp & (z.atr > 0)
        return pd.DataFrame(dict(s=z.s, f=z.f[ok], lado=np.sign(sig[ok]), g=g[ok], R=g[ok] - z.fr / z.atr[ok], pb=(g[ok] * z.atr[ok] - z.fr) / en[ok] * 1e4))

def _t(d, c, meses):
    m = d.groupby(d.f // 100)[c].sum().reindex(meses, fill_value=0.0); return float(m.mean() / m.std() * np.sqrt(len(m))) if m.std() > 0 else 0.0, m

def resumen(d, meses):
    if len(d) < 30: return dict(n=len(d))
    t, m = _t(d, "R", meses); tb, _ = _t(d, "g", meses); y = d.f // 10000; a = d.groupby(y).R.sum(); med = lambda q: round(float(d.R[q].mean()), 3) if q.any() else None
    top = m.nlargest(3).index
    return dict(n=len(d), opm=round(len(d) / len(meses), 1), bruto=round(d.g.mean(), 4), neto=round(d.R.mean(), 4), pb=round(d.pb.mean(), 1), t_b=round(tb, 2), t=round(t, 2), sh=round(t / np.sqrt(len(m) / 12), 2),
                anios=f"{int((a > 0).sum())}/{len(a)}", sin3=med(~(d.f // 100).isin(top)), a17=med(y <= 2017), a18=med(y >= 2018), par=med(y % 2 == 0), imp=med(y % 2 == 1))

def meses_de(ps): return sorted({int(x) // 100 for p in ps for x in p.f[np.isfinite(p.atr)]})

def placebo(z, sig, e, x, rng, n=100):
    """Bruto medio de la misma señal corrida entre 7 y 300 sesiones (misma cantidad, mismas horas)."""
    return [z.mide(np.roll(np.nan_to_num(sig), int(rng.integers(7, 300)) * rng.choice([-1, 1])), e, x).g.to_numpy() for _ in range(n)]
