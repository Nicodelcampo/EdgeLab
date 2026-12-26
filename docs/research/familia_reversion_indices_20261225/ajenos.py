"""La regla ya elegida en datos que no eligieron nada: ETF de EE. UU. hasta 2005, ETF de países y seis índices de afuera en M1.
INTA=<paneles> python ajenos.py <carpeta temporal para diarios de Yahoo>"""
import importlib.util
import sys

import numpy as np
import pandas as pd

import regla as G
from edgelab.sdk.senales import media_previa

RAIZ, AQUI = G.B.ROOT, G.AQUI; P2 = AQUI.parent / "pistas_datos_no_vistos_20261225"; sys.path.insert(1, str(P2)); _s = importlib.util.spec_from_file_location("ind_afuera", P2 / "indices.py"); X = importlib.util.module_from_spec(_s); _s.loader.exec_module(X)
rng = np.random.default_rng(20261225)


def mide(nombre, T, forma, r, c, reps=2000):
    """Peso por votos; suma por día entre mercados. Placebo: el día se cambia por otro del mismo año, con los mismos mercados y pesos."""
    T = T[np.isfinite(T[r]) & np.isfinite(T[c])]; w = np.minimum(T.votos, 3) / 3 if forma == "C" else (T.votos >= 2) * 1.0; T = T.assign(w=w); q = T[w > 0]
    if len(q) < 10: return dict(dato=nombre, forma=forma, ops=len(q))
    neto = ((q[r] - q[c]) * q.w).groupby(q.f).sum(); R, Wt = (T.pivot(index="f", columns="sym", values=k) for k in (r, "w")); Wv, Rv = Wt.fillna(0).to_numpy(), R.to_numpy(); an = R.index.to_numpy() // 10000; s = np.zeros(reps); u = np.zeros(reps); act = np.flatnonzero(Wv.sum(1) > 0)
    for i in act: g = np.flatnonzero(an == an[i]); k = rng.choice(g, reps); v = Rv[k]; ok = np.isfinite(v); s += np.where(ok, v, 0) @ Wv[i]; u += ok @ Wv[i]
    b = (q[r] * q.w).sum() / q.w.sum(); pl = s / u; y = neto.groupby(neto.index // 10000).sum()
    return dict(dato=nombre, forma=forma, ops=len(q), dias=len(neto), desde=int(q.f.min() // 10000), hasta=int(q.f.max() // 10000), bruto=round(b, 3), placebo=round(pl.mean(), 3), p=round((1 + (pl >= b).sum()) / (reps + 1), 3), neto=round(((q[r] - q[c]) * q.w).sum() / q.w.sum(), 3), t=round(neto.mean() / neto.std() * len(neto) ** .5, 2), siempre=round((T[r]).mean(), 3), anios=f"{(y > 0).sum()}/{len(y)}")


class Diario(X.Base):
    def __init__(s, sym, d):
        s.sym = sym; s.fe = d.f.to_numpy(np.int64); s.fin(); s.o, h, l, s.c = (d[k].to_numpy(float) for k in ("open", "high", "low", "close")); s.H, s.L = h[:, None], l[:, None]; cp = np.where(s.contig, np.r_[np.nan, s.c[:-1]], np.nan); s.atr = media_previa(np.fmax(h, cp) - np.fmin(l, cp), s.contig, 20, 10); s.ibs = (s.c - l) / np.where(h > l, h - l, np.nan); s.cp = cp

    def sig(s, t): return s.c


def diario(sym, d, V):
    p = Diario(sym, d); ca, _, _ = G.DV.caida(p); C = p.prev(ca); M, rel = (p.prev(V[k].reindex(p.fe).to_numpy(float)) for k in ("m", "rel")); no, di = p.prev((p.o - p.cp) / p.atr), p.prev((p.c - p.o) / p.atr); v = [p.prev(p.ibs) < .1, (C >= 3) & (M >= 2), (C >= 2) & (rel > 1.2), (no > .3) & (di < -.3)]
    ok = np.isfinite(p.prev(p.ibs)) & np.isfinite(M) & (p.atr > 0); R = pd.DataFrame(dict(sym=sym, f=p.fe, votos=sum(x.astype(int) for x in v), ses=(p.c - p.cp) / p.atr, dia=(p.c - p.o) / p.atr, costo=2e-4 * p.o / p.atr, **{f"v{i}": x for i, x in enumerate(v)})); return R[ok]


def afuera(sym, W):
    class E(X.Externo):
        def rango(s, h, l, cl): cp = np.where(s.contig, np.r_[np.nan, cl[:-1]], np.nan); s.atr = media_previa(np.fmax(h, cp) - np.fmin(l, cp), s.contig, 20, 10)
    p = E(sym); R = G.votos(p, W, None); i = np.arange(p.n); k = (p.ini - 1080) % 1440; ap = p.O[i, k].astype(float)
    for q in (1, 2, 3): ap = np.where(np.isfinite(ap), ap, p.O[i, k + q])
    ci = p.sig("15:55"); R["NOCHE"] = (p.prev((ap - p.prev(ci)) / p.atr) > .3) & (p.prev((ci - ap) / p.atr) < -.3); a, b, c = p.opera(); T = pd.DataFrame(dict(sym=sym, f=p.fe, votos=R[G.VOTOS].astype(int).sum(axis=1), dia=(b - a) / p.atr, costo=c / p.atr)); return T[R.hay & p.entera & (p.atr > 0)]


if __name__ == "__main__":
    F = []; V = pd.read_parquet(RAIZ / "data/carril2_etf/VIX.parquet"); V.index = V.index.astype("datetime64[ns]"); V["f"] = V.index.strftime("%Y%m%d").astype(int); V = V[X.desc(V.f)]; g = G.tramo(V.index); V["rel"] = V.c / V.c.groupby(g).transform(lambda x: x.rolling(10, min_periods=5).mean()); V["m"] = (V.rel > 1.1).astype(int) + ((V.c - V.l) / (V.h - V.l) > .9); V = V.set_index("f")
    U = pd.concat([diario(s, X.yahoo(s), V) for s in ("SPY", "QQQ", "DIA", "IWM", "MDY")]); Pz = []
    for s in "EWA EWC EWG EWH EWJ EWP EWS EWT EWU EWW EWY EWZ".split():
        d = pd.read_parquet(RAIZ / f"data/carril2_etf/{s}.parquet"); d["f"] = d.index.strftime("%Y%m%d").astype(int); d = d[X.desc(d.f)].rename(columns=dict(o="open", h="high", l="low", c="close")); Pz.append(diario(s, d, V))
    Pz = pd.concat(Pz); EA = Pz[Pz.sym.isin("EWG EWP EWU EWA EWH EWJ EWS EWT EWY".split())]
    for r, fo in (("ses", "C"), ("dia", "B"), ("dia", "C")):
        for n, T in (("ETF EE. UU. hasta 2005", U), ("ETF países hasta 2005", Pz[Pz.f < 20060000]), ("ETF Europa y Asia 2006+", EA[EA.f > 20060000])): F.append(dict(horario="cierre a cierre" if r == "ses" else "apertura a cierre", **mide(n, T, fo, r, "costo")))
    for i, n in enumerate(("IBS", "PANICO", "VIX", "NOCHE")): F.append(dict(horario="cierre a cierre", **mide(f"ETF EE. UU. hasta 2005, voto {n}", U.assign(votos=U[f"v{i}"] * 3), "C", "ses", "costo")))
    W = G.vol(); E = pd.concat([afuera(s, W) for s in X.EXT])
    for fo in "BC":
        F.append(dict(horario="día local", **mide("Seis índices de afuera, M1", E, fo, "dia", "costo")))
        for n, L in (("Europa", ("DAX", "CAC", "SMI", "FTSE")), ("Asia", ("NIK", "ASX"))): F.append(dict(horario="día local", **mide(n + ", M1", E[E.sym.isin(L)], fo, "dia", "costo")))
    R = pd.DataFrame(F); pd.set_option("display.width", 230, "display.max_columns", 30); print(R.to_string()); R.to_csv(AQUI / "AJENOS.csv", index=False)
