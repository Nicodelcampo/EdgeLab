"""¿Los picos por delante son lo mismo que «ayer quieto»? ¿Vale en plata, cobre, platino y paladio? Uso: cruce.py <matrices> <oanda>. Mirado después de `madrugada.py`: no es una prueba limpia."""
# K68: ajusta — mismas matrices que `noche.py`; OANDA al contado.
import sys
from pathlib import Path
import numpy as np, pandas as pd
AQ = Path(__file__).resolve().parent; sys.path.insert(0, str(AQ))
import noche as N, afuera as A
FIN = N.m("16:30") - N.M0


def tabla(P):
    f, j, l = N.madrugada(P); T = N.ops(P, f, j, l, FIN, .75); x = (P.dH - P.dL) / P.u; T["ayer"] = np.where(P.cont[f], x[np.maximum(f - 1, 0)], np.nan); T["mov"] = np.abs(P.F[f, np.maximum(j - 4, 0)] - P.F[f, 60]) / P.u[f]
    for k in (2, 4, 8):
        for b in (.15, .25, .35, .5): q = N.picos(P.h15, P.l15, P.u, P.cad, f, np.nan_to_num(T.ent.to_numpy()), T.pe.to_numpy(), l, k, b); T[f"suma k{k} {b}"] = q[:, 5]; T[f"cuantos k{k} {b}"] = q[:, 7]
    return T[np.isfinite(T.bruto)]


t = lambda x: x.mean() / x.std() * len(x) ** .5 if len(x) > 15 else np.nan
d, o = sys.argv[1:3]; pd.set_option("display.width", 200); G = tabla(N.futuro("GC", Path(d))); c = "suma k8 0.25"; cor = G[c].median(); L = []
for k in [c for c in G if c.startswith(("suma", "cuantos"))]:
    h = G[k] > G[k].median(); y = G.fecha // 10000; L.append(dict(puntaje=k, con=h.sum(), neto_con=G.neto[h].mean(), t=t(G.neto[h]), sin=(~h).sum(), neto_sin=G.neto[~h & G[k].notna()].mean(), con_impar=G.neto[h & (y % 2 == 1)].mean(), con_par=G.neto[h & (y % 2 == 0)].mean(), con_de20=G.neto[h & (y >= 2020)].mean(), con_antes=G.neto[h & (y < 2020)].mean()))
print(pd.DataFrame(L).round(3).to_string(index=False)); V = G.dropna(subset=[c, "ayer"]); a, b = V[c] > cor, V.ayer < V.ayer.median(); print("\ncorrelación de rangos con ayer:", round(V[[c, "ayer"]].rank().corr().iloc[0, 1], 2), "| con lo ya movido:", round(V[[c, "mov"]].rank().corr().iloc[0, 1], 2))
for n, q in (("picos y ayer quieto", a & b), ("picos, ayer agitado", a & ~b), ("sin picos, ayer quieto", ~a & b), ("sin picos, ayer agitado", ~a & ~b), ("al menos uno", a | b)): x = V.neto[q]; w = np.sort(x)[::-1]; y = V.fecha[q] // 10000; print(f"{n:26s} ops {len(x):4d} neto {x.mean():+.3f} t {t(x):.1f} | desde 2020 {x[y >= 2020].mean():+.3f} | sin las 10 mejores {w[10:].mean():+.3f}")
h, u = np.linalg.lstsq(np.c_[np.ones(len(V)), V[c].rank(pct=True), V.ayer.rank(pct=True)], V.neto, rcond=None)[0][1:]; print(f"juntos en una recta: picos {h:+.3f}, ayer {u:+.3f} (de menos a más)")
for g, Ps in (("plata y cobre", [N.futuro(s, Path(d)) for s in ("SI", "HG")]), ("platino y paladio", [A.contado(s, o) for s in ("XPTUSD", "XPDUSD")]), ("oro 2005-2008", [A.contado("XAUUSD", o)])):
    X = pd.concat([tabla(p) for p in Ps]); X = X[X[c].notna()]; f = lambda q: X[q].groupby("fecha").bruto.mean(); p, s = f(X[c] > cor), f(X[c] <= cor); print(f"{g}: con picos {len(p)} días bruto {p.mean():+.3f} (t {t(p):.1f}); sin picos {len(s)} días {s.mean():+.3f} (t {t(s):.1f})")
