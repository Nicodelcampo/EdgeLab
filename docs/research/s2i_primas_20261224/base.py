"""Panel de 5 minutos por sesión (sólo DESC, hora NY, 18:00 víspera a 17:00) y medición común. Temporales en $S2I_TMP. R = 1 ATR de 20 sesiones previas."""
from __future__ import annotations
import os, sys
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[3]
for p in (str(ROOT), str(ROOT / "tools")):
    if p not in sys.path: sys.path.insert(0, p)
from edgelab import costos, holdout  # noqa: E402
TMP = Path(os.environ["S2I_TMP"]); NB = 276
FUT = ("ZN", "ZB", "GC", "SI", "HG", "CL", "NG", "6E", "6B", "ES", "NQ", "YM", "RTY"); CFD = ("DEUIDXEUR", "FRAIDXEUR", "JPNIDXJPY", "AUSIDXAUD")
def col(t): h, m = map(int, t.split(":")); return ((h * 60 + m - 1080) % 1440) // 5
def desc(f): return np.array([holdout.a5_bloque(int(x)) == "DESC" for x in f])

def _agrupa(ses, m, o, h, l, c, sp=None):
    fe, i = np.unique(ses, return_inverse=True); k = i * NB + m // 5; u, a, n = np.unique(k, return_index=True, return_counts=True)
    G = {q: np.full(len(fe) * NB, np.nan, np.float32) for q in ("O", "H", "L", "C", "SP")}
    G["O"][u] = o[a]; G["C"][u] = c[a + n - 1]; G["H"][u] = np.maximum.reduceat(h, a); G["L"][u] = np.minimum.reduceat(l, a)
    if sp is not None: G["SP"][u] = np.add.reduceat(sp, a) / n
    return fe, {q: v.reshape(len(fe), NB) for q, v in G.items()}

def construir(s):
    if s in FUT:
        from edgelab.sdk.datos import sesiones_y_velas_nt8
        S, D = sesiones_y_velas_nt8(s, ("DESC",)); m = (D.m.to_numpy() - 1080) % 1440; k = m < 1380; D = D[k]
        fe, G = _agrupa(D.f.to_numpy(np.int64), m[k], *(D[q].to_numpy(float) for q in "ohlc")); S = S.reindex(fe)
        atr, emp, bid = S.atr.to_numpy(float), S.empalme.to_numpy(bool), pd.factorize(S.bid)[0]
    else:
        import pyarrow.parquet as pq
        if s == "DEUIDXEUR":      # no está el parquet con horquilla: CSV de m1dk (UTC, verificado contra ES y CAC minuto a minuto), sólo precio de compra
            d = pd.read_csv(ROOT / f"data/m1dk/{s}-M1-.csv"); d.columns = [c.lower() for c in d.columns]; T = pd.to_datetime(d.date.astype(str) + " " + d.time, format="%Y%m%d %H:%M:%S")
            d = pd.DataFrame({"time_utc_ns": T.to_numpy("datetime64[ns]").astype(np.int64), **{f"{a}_{b}": d[b] for a in ("bid", "ask") for b in ("open", "high", "low", "close")}})
            d.to_parquet(TMP / "deu.parquet"); del d, T
        cols = [f"{a}_{b}" for a in ("bid", "ask") for b in ("open", "high", "low", "close")]; P = []
        f = pq.ParquetFile(TMP / "deu.parquet" if s == "DEUIDXEUR" else ROOT / f"data/dukascopy_m1/{s}_m1.parquet")
        for g in range(f.num_row_groups):
            d = f.read_row_group(g, columns=["time_utc_ns"] + cols).to_pandas(); d = d[d.time_utc_ns < holdout.HOLDOUT_APERTURA_UTC_NS]
            t = pd.to_datetime(d.time_utc_ns.to_numpy(), unit="ns", utc=True).tz_convert("America/New_York").tz_localize(None) + pd.Timedelta(hours=6)
            ses = (t.year * 10000 + t.month * 100 + t.day).to_numpy(np.int64); m = (t.hour * 60 + t.minute).to_numpy(); u, i = np.unique(ses, return_inverse=True)
            k = desc(u)[i] & (m < 1380) & (t.dayofweek.to_numpy() < 5) if len(u) else np.zeros(0, bool)
            P.append(pd.DataFrame(dict(ses=ses, m=m, sp=(d.ask_open - d.bid_open).to_numpy(float), **{q: ((d["bid_" + w] + d["ask_" + w]) / 2).to_numpy(float) for q, w in zip("ohlc", ("open", "high", "low", "close"))}))[k])
        D = pd.concat(P).sort_values(["ses", "m"], kind="stable").drop_duplicates(["ses", "m"]); D = D[D.sp >= 0]
        n = D.groupby("ses").m.transform("size"); D = D[n >= 300]; fe, G = _agrupa(D.ses.to_numpy(), D.m.to_numpy(), *(D[q].to_numpy(float) for q in "ohlc"), D.sp.to_numpy(float))
        t = pd.to_datetime(pd.Series(fe).astype(str)); hueco = np.r_[99, np.diff(t.to_numpy()).astype("timedelta64[D]").astype(int)] > 5; bid = np.cumsum(hueco); emp = np.zeros(len(fe), bool)
        h, l = np.nanmax(G["H"], 1), np.nanmin(G["L"], 1); c = pd.DataFrame(G["C"]).ffill(axis=1).to_numpy()[:, -1]; cp = np.where(hueco, np.nan, np.r_[np.nan, c[:-1]])
        atr = pd.Series(np.fmax(h, cp) - np.fmin(l, cp)).rolling(20, min_periods=15).mean().shift(1).to_numpy()
    assert desc(fe).all() and fe.max() < 20261001
    np.savez(TMP / f"{s}.npz", fe=fe, atr=atr, emp=emp, bid=bid, **G); print(s, len(fe), fe.min(), fe.max(), "ATR med", np.nanmedian(atr), flush=True)

class P:
    def __init__(s, sym):
        z = np.load(TMP / f"{sym}.npz"); s.__dict__.update({k: z[k] for k in z.files}); s.sym = sym; s.n = len(s.fe); s.mes = s.fe // 100
        s.Cf = pd.DataFrame(s.C).ffill(axis=1).to_numpy(float); s.dt = pd.DatetimeIndex(pd.to_datetime(pd.Series(s.fe).astype(str))); s.dow = s.dt.dayofweek.to_numpy()
        s.contig = np.r_[False, s.bid[1:] == s.bid[:-1]] & ~s.emp; s.cfd = sym in CFD; s.fr = None if s.cfd else costos.friccion_rt_puntos(sym, "base")
        c16 = s.sig("16:00"); s.r1 = np.full(s.n, np.nan); s.r1[1:] = c16[1:] - c16[:-1]; s.r1[~s.contig] = np.nan; s.r1 /= s.atr; s.c16 = c16   # cierre 16:00 a cierre 16:00
    def px(s, t, tol=3):                          # apertura de la vela de 5 min que arranca en t, o de las 3 siguientes
        k = col(t); a = s.O[:, k].astype(float).copy()
        for j in range(1, tol + 1):
            if k + j < NB: a = np.where(np.isfinite(a), a, s.O[:, k + j])
        return a
    def sig(s, t): return s.Cf[:, col(t) - 1].astype(float)
    def costo(s, t0, t1):
        if not s.cfd: return np.full(s.n, s.fr)
        if s.sym == "DEUIDXEUR": return 1.25 * .0094 * s.atr + .6e-4 * s.c16      # horquilla mediana medida en s2i_neon_temporada, en ATR
        q = lambda t: np.nanmean(s.SP[:, max(col(t) - 1, 0):col(t) + 3], 1)
        with np.errstate(all="ignore"): return 1.25 * (q(t0) + q(t1)) / 2 + .6e-4 * s.c16
    def ops(s, lado, t0, t1, stop=None, lim=None):
        """Mercado en t0 (o límite a `lim` ATR del precio de t0, llenado sólo si lo atraviesa) y salida en t1. Stop en ATR; en la vela del llenado del límite el stop también cuenta."""
        a, b = s.px(t0), s.px(t1); L = np.nan_to_num(np.broadcast_to(np.asarray(lado, float), (s.n,))).copy(); i, j = col(t0), col(t1); ok = (L != 0) & np.isfinite(a) & np.isfinite(b) & (s.atr > 0) & ~s.emp
        ent = a.copy(); ini = np.full(s.n, i); lleno = np.ones(s.n, bool)      # un límite sin llenar cuenta como 0 en el día: el tamaño por mercado se fija antes
        if lim is not None:
            tick = 0.0 if s.cfd else costos.tick_size(s.sym); ent = a - L * lim * s.atr;
            toca = np.where(L[:, None] > 0, s.L[:, i:j] <= (ent - tick)[:, None] - 1e-9, s.H[:, i:j] >= (ent + tick)[:, None] + 1e-9); lleno = toca.any(1); ini = i + toca.argmax(1)
        g = L * (b - ent)
        if stop is not None:
            niv = ent - L * stop * s.atr; q = np.arange(i, j)[None, :] >= ini[:, None]
            mal = np.where(L[:, None] > 0, s.L[:, i:j] <= niv[:, None], s.H[:, i:j] >= niv[:, None]) & q; k = mal.any(1); jj = mal.argmax(1) + i; o = s.O[np.arange(s.n), jj].astype(float)
            sal = np.where((jj > ini) & (L * (o - niv) < 0), o, niv); g = np.where(k, L * (sal - ent), g)      # si abre más allá del stop, sale a esa apertura
        c = s.costo(t0, t1); ok &= np.isfinite(c)
        return pd.DataFrame(dict(sym=s.sym, f=s.fe, lado=L, bruto=g / s.atr, neto=(g - c) / s.atr, pb=(g - c) / a * 1e4)).assign(lleno=lleno, bruto=np.where(lleno, g / s.atr, 0.0), neto=np.where(lleno, (g - c) / s.atr, 0.0))[ok]

def res(X, meses):
    """Por operación, y serie diaria = R medio entre mercados del día (1 R por día en la canasta). t por día; Sharpe mensual con meses vacíos en 0."""
    if len(X) < 15: return dict(n=len(X))
    db = X.groupby("f").bruto.mean(); d = X.groupby("f").neto.mean(); X = X[X.lleno]; m = d.groupby(d.index // 100).sum().reindex(meses, fill_value=0.0); y = m.groupby(m.index // 100).sum(); Y = d.index // 10000; sh = lambda v: float(v.mean() / v.std() * 12 ** .5) if v.std() > 0 else np.nan
    e = lambda k: round(float(d[k].mean()), 3) if k.any() else np.nan
    return dict(n=len(X), dias=X.f.nunique(), dm=round(X.f.nunique() / len(meses), 2), bruto=round(X.bruto.mean(), 4), costo=round((X.bruto - X.neto).mean(), 4), neto=round(X.neto.mean(), 4), pb=round(X.pb.mean(), 1), tb=round((lambda b: b.mean() / b.std() * len(b) ** .5)(db), 2),
                t=round(d.mean() / d.std() * len(d) ** .5, 2), Sh=round(sh(m), 2), Sh3=round(sh(m.sort_values().iloc[:-3]), 2), a_17=e(Y < 2018), a18=e(Y >= 2018), a22=e(Y >= 2022), par=e(Y % 2 == 0), imp=e(Y % 2 == 1), anios=f"{int((y > 0).sum())}/{int((y != 0).sum())}", merc=" ".join(f"{k[:3]}{v:+.2f}" for k, v in X.groupby("sym").neto.mean().items()))
if __name__ == "__main__":
    for q in sys.argv[1:]: construir(q)
