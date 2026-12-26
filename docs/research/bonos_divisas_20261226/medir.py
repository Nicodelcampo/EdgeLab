"""Seguir el movimiento de ayer en bonos y divisas con volatilidad propia alta; pares al contado de control. Uso: PYTHONPATH=. python medir.py futuros | contado <carpeta de bajar_histdata.py>"""
import sys, warnings; warnings.filterwarnings("ignore")
from pathlib import Path
import numpy as np, pandas as pd
from edgelab.holdout import a5_bloque
from edgelab.sdk import senales as Q
from edgelab.sdk.fichas import costo_puntos

HS = (-355, 120, 500, 571, 572, 630, 840, 955)
CONTADO = 0.034                                      # costo supuesto de ida y vuelta en unidades de rango medio, el mismo de futuros_flujos_hora_fija_20261225
t = lambda x: x.mean() / x.std() * len(x) ** .5 if len(x) > 9 and x.std() > 0 else np.nan


def arma(ses, u, cie, ent, P, c):
    """`cie` y `ent`: cierre 15:55 y apertura 09:31 de la víspera contigua."""
    x = (cie - ent) / u; sd = pd.Series(x).rolling(60, min_periods=30).std().shift(1).to_numpy()
    return dict(ses=ses, u=u, x=x / sd, p=pd.Series(u / cie).rolling(250, min_periods=100).rank(pct=True).to_numpy(), P=P, c=c)


def futuro(m):
    M = Q.cargar(m); assert all(a5_bloque(int(s)) == "DESC" for s in M.ses); u = np.asarray(Q.ancho_sesion(M), float)
    return arma(M.ses, u, M.previo(M.ultimo(955)), M.previo(M.primera(M.O, 571, 5)), {h: M.primera(M.O, h, 5) for h in HS}, costo_puntos(m, "base") / u)


def contado(par, carpeta):
    d = pd.concat([pd.read_parquet(f) for f in sorted(Path(carpeta).glob(f"{par}_*.parquet"))]).drop_duplicates("t").sort_values("t")
    loc = pd.to_datetime(d.t.to_numpy("i8") * 60 - 5 * 3600, unit="s"); dia = (loc + pd.Timedelta(hours=6)).normalize()   # etiqueta = hora local de NY
    d = pd.DataFrame(dict(f=np.asarray(dia.year * 10000 + dia.month * 100 + dia.day), m=np.asarray((loc - dia) // pd.Timedelta(minutes=1)), o=d.o.to_numpy(float))); d = d[(d.m < 1019) & (dia.dayofweek < 5)]
    ok = {s: a5_bloque(int(s)) == "DESC" for s in d.f.unique()}; d = d[d.f.map(ok)]; g = d.groupby("f").o; n = g.size(); S = n.index[n > 600]
    d = d[(d.o / d.f.map(g.median()) - 1).abs() < .06]; g = d.groupby("f").o; r = (g.max() - g.min()).reindex(S)
    pr = lambda a, b, z: getattr(d[(d.m >= a) & (d.m < b)].groupby("f").o, z)().reindex(S)
    fe = pd.to_datetime(S.astype(str)); ct = np.r_[False, np.diff(fe) / np.timedelta64(1, "D") <= 4]; prev = lambda x: x.shift(1).where(ct).to_numpy()
    u = r.groupby(np.cumsum(~ct)).transform(lambda y: y.rolling(20, min_periods=10).mean().shift(1)).to_numpy()
    return arma(S.to_numpy(), u, prev(pr(900, 955, "last")), prev(pr(571, 577, "first")), {h: pr(h, h + 6, "first").to_numpy() for h in HS}, np.full(len(S), CONTADO))


def serie(D, ms, e=571, s=955, th=.75, q=.7, baja=False, lado=0, veces=1., rueda=0):
    L, B = [], []
    for m in ms:
        d = D[m]; p = np.roll(d["p"], rueda); y = (d["P"][s] - d["P"][e]) / d["u"]; sg = np.sign(d["x"])
        o = (np.abs(d["x"]) > th) & ((p <= q) if baja else (p > q)) & np.isfinite(y) & np.isfinite(d["c"]) & ((sg == lado) if lado else True)
        L.append(pd.Series((sg * y - veces * d["c"])[o], d["ses"][o])); B.append(pd.Series((sg * y)[o], d["ses"][o]))
    j = lambda A: pd.concat(A, axis=1).mean(axis=1).sort_index()
    return j(L), j(B), sum(map(len, L))


def linea(nom, a):
    x, b, n = a; i = x.index; im = (i // 10000) % 2 == 1; f = lambda q: f"{x[q].mean():+.3f}({t(x[q]):+.1f})" if q.sum() > 9 else "-"; y = x.groupby(i // 10000).sum()
    print(f"{nom:34s} ops {n:5d} dias {len(x):5d} bruto {b.mean():+.3f} t {t(b):+.2f} | NETO {x.mean():+.3f} t {t(x):+.2f} | antes20 {f(i < 20200000)} desde20 {f(i >= 20200000)} | impares {f(im)} pares {f(~im)} | años {(y > 0).sum()}/{len(y)} | sin 10 {(x.sum() - x.nlargest(10).sum()) / len(x):+.3f}", flush=True)


def todo(D, G):
    for m in D: d = D[m]; print(m, "sesiones", len(d["ses"]), d["ses"][0], d["ses"][-1], "validas", int((np.isfinite(d["x"]) & np.isfinite(d["p"])).sum()), "costo/rango", round(np.nanmean(d["c"]), 4))
    rng = np.random.default_rng(3)
    for g, ms in G.items():
        print("==", g); base = serie(D, ms); linea("seguir a ayer, vol alta", base)
        for m in ms: linea("  " + m, serie(D, (m,)))
        for nom, k in {"vol baja (control)": dict(baja=True), "sin filtro": dict(q=-1), "solo compras": dict(lado=1), "solo ventas": dict(lado=-1), "un minuto tarde": dict(e=572), "costo doble": dict(veces=2.)}.items(): linea("  " + nom, serie(D, ms, **k))
        A = []
        for _ in range(300): A.append(serie(D, ms, rueda=int(rng.integers(260, 1200)))[1].mean())
        print("  mismas rachas de vol en otras fechas, bruto: media", round(np.mean(A), 3), "| p", round(np.mean(np.array(A) >= base[1].mean()), 3))
        V = []
        for e in (-355, 120, 500, 571, 630):
            for s in (840, 955):
                for th in (0, .5, .75, 1, 1.25):
                    for q in (.6, .7, .8): x, b, _ = serie(D, ms, e, s, th, q); V.append((e, s, th, q, len(x), b.mean(), x.mean(), t(x), x[x.index < 20200000].mean(), x[x.index >= 20200000].mean()))
        V = pd.DataFrame(V, columns="entra sale umbral perc dias bruto neto t antes20 desde20".split())
        print("  vecinas", len(V), "| bruto>0", round((V.bruto > 0).mean(), 2), "neto>0", round((V.neto > 0).mean(), 2), "neto>0 antes y desde 2020", round(((V.antes20 > 0) & (V.desde20 > 0)).mean(), 2), "| media bruto", round(V.bruto.mean(), 3), "neto", round(V.neto.mean(), 3), "| mejor:", V.loc[V.t.idxmax()].round(3).to_dict())
        for k in ("entra", "sale", "umbral", "perc"): print("   ", k, {a: (round(b.bruto, 3), round(b.neto, 3), round(b.desde20, 3)) for a, b in V.groupby(k)[["bruto", "neto", "desde20"]].mean().iterrows()})


if __name__ == "__main__":
    if sys.argv[1] == "futuros": G = dict(divisas=("6E", "6B"), bonos=("ZN", "ZB")); D = {m: futuro(m) for v in G.values() for m in v}
    else: G = {"contado que no participó": tuple(p for p in ("audusd", "usdchf", "usdjpy", "usdcad") if list(Path(sys.argv[2]).glob(p + "_*")))}; D = {m: contado(m, sys.argv[2]) for v in G.values() for m in v}
    todo(D, G)
