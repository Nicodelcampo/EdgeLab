"""El precio contra su media de 20 sesiones, sin datos de opciones: antes de octubre de 2011 (no eligió nada) y por familia con el mismo peso. Uso: replica.py MATRICES OPCIONES"""
# K68: ajusta — precio ajustado por contrato; la distancia va en rangos medios, no en puntos.
import glob, sys
from pathlib import Path
import numpy as np, pandas as pd
import importancia as I
from importancia import E, B, MM, OP, IND
CORTE = 20111019; nulos = lambda n: [0, *np.unique(np.linspace(63, n - 63, 150).astype(int))]


def propio(sym, n=20):
    """Puesto del último año de (cierre − media de n sesiones) / rango medio; se conoce al cierre de la víspera."""
    M = B.Mkt(sym, MM); c = pd.Series(M.p(955)).ffill(); x = (c - c.rolling(n).mean()) / M.u; return pd.Series(E.puesto(x).shift(1).to_numpy(), index=M.ses)


D = {s: I.dia(s) for s in IND}; P = {n: {s: propio(s, n) for s in IND} for n in (10, 20, 30, 50)}
def corr(n, w, g=0):
    c = []
    for s in IND:
        x = P[n][s].reindex(D[s].index).to_numpy(); y = D[s].sigue.to_numpy(); q = w(D[s].index.to_numpy()) & np.isfinite(x)
        if q.sum() < 150: continue
        c.append(np.corrcoef(np.roll(x[q], g), y[q])[0, 1])
    return np.array(c)
for et, w in (("antes de oct-2011, sin usar", lambda f: f < CORTE), ("desde oct-2011", lambda f: f >= CORTE), ("desde 2020", lambda f: f >= 20200101)):
    for n in P:
        r = corr(n, w); m = min(w(D[s].index.to_numpy()).sum() for s in IND if w(D[s].index.to_numpy()).sum() >= 150); z = np.array([corr(n, w, g).mean() for g in nulos(m)[1:]]); print(f"{et:30s} media de {n}: correlación {r.mean():.3f} {np.round(r, 3)} p {(1 + (z <= r.mean()).sum()) / (len(z) + 1):.3f}")

z = np.load(sorted(glob.glob("data/sinapsis/memoria_*.npz"))[-1], allow_pickle=True); ok = E.limpias(z) & np.isin(z["mercado"], IND); Y = z["Y"][ok].astype(float); ses, me, ca = z["ses"], z["mercado"][ok], z["campana"][ok]; F = pd.read_csv(OP / "niveles_SPY.csv").set_index("fecha"); FT = I.tabla_fotos()["SPY todo"]; k = E.cruce(ses, FT.to_frame()); gam = np.where(k >= 0, FT.to_numpy()[np.maximum(k, 0)], np.nan); te = D["ES"].sigue.reindex(ses).to_numpy()
X = {s: P[20][s].reindex(ses).to_numpy() for s in IND}; tipo = np.array([np.corrcoef(y[q], te[q])[0, 1] if (q := np.isfinite(y) & np.isfinite(te)).sum() > 60 else np.nan for y in Y])
def fila(v, w, g=0):
    v = np.roll(v, g); a, b, m = w & (v < 1 / 3), w & (v > 2 / 3), w & np.isfinite(v); return a, b, m
def familias(modo, w, g=0):
    R = []
    for y, s, c, t in zip(Y, me, ca, tipo):
        if not t > .1: continue
        v = X[s] if modo == "precio" else gam; a, b, m = fila(v, w, g); f = np.isfinite(y)
        if (a & f).sum() < 20 or (b & f).sum() < 20: continue
        R.append((c, y[m & f].mean(), y[a & f].mean(), y[b & f].mean()))
    return pd.DataFrame(R, columns=["familia", "todas", "baja", "alta"]).groupby("familia").mean().assign(n=pd.DataFrame(R)[0].value_counts() if R else 0)
for et, w in (("antes de oct-2011", ses < CORTE), ("desde oct-2011", ses >= CORTE)):
    for modo in (("precio",) if w[-1] == False else ("precio", "gamma")):
        r = familias(modo, w)
        if not len(r): print(et, modo, "sin familias"); continue
        d = (r.baja - r.alta).mean(); az = np.array([(lambda q: (q.baja - q.alta).mean())(familias(modo, w, g)) for g in np.linspace(150, len(ses) - 150, 60).astype(int)]); print(f"\n{et}, {modo}: {len(r)} familias con el mismo peso; todas {r.todas.mean():.3f}, baja {r.baja.mean():.3f}, alta {r.alta.mean():.3f}; mejoran {(r.baja > r.alta).sum()}/{len(r)}; p {(1 + (az >= d).sum()) / 61:.3f}"); print(r.round(3).to_string())
