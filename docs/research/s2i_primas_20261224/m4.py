"""I7: una sola canasta con lo único que ganó neto (pre-FOMC en dos sesiones y temporada tras caída), y control del arnés contra el DAX ya publicado."""
import contextlib, io
with contextlib.redirect_stdout(io.StringIO()): import m3
from m3 import *
P1 = {s: P(s) for s in I}; f = pd.concat([P1[s].ops(np.where(a, 1, 0), t0, t1, stop=1.5) for s in I for a, t0, t1 in ((ayer(P1[s], fo(P1[s])), "09:30", "15:55"), (fo(P1[s]), "18:05", "13:55"))])
t = pd.concat([M[s].ops(np.where(temp(M[s]) & baja(M[s], 5, 1.0), 1, 0), *W[s], stop=1.5) for s in CFD]); mm = np.unique(np.r_[P1["ES"].mes, mes]); mm = mm[mm >= 201601]
a, b = (x[x.f >= DS].groupby("f").neto.mean() for x in (f, t)); m = lambda x: x.groupby(x.index // 100).sum().reindex(mm, fill_value=0.0); sh = lambda v: round(v.mean() / v.std() * 12 ** .5, 2)
A_, B_ = m(a), m(b); S_ = A_ + B_; print("2016+, stop 1,5: FOMC", sh(A_), "temporada", sh(B_), "juntas", sh(S_), "sin 3 mejores", sh(S_.sort_values().iloc[:-3]), "corr", round(A_.corr(B_), 2), "R/mes", round(S_.mean(), 3), "días/mes", round((len(a) + len(b)) / len(mm), 2), "2022+", sh(S_[S_.index >= 202200]))
for t1 in ("15:55",):
    p = M["DEUIDXEUR"]; x = p.ops(np.where(temp(p), 1, 0), "09:30", t1, stop=1.5); x = x[x.f >= 20160101]; print("DAX temporada 15:30-21:55 CET", len(x), "bruto", round(x.bruto.mean(), 4), "neto", round(x.neto.mean(), 4), "publicado: +0,030 y +0,021")
# costo de micro en las dos formas de la Fed, y 2018+
MIC = dict(ES="MES", NQ="MNQ", YM="MYM"); 
for nom, filtro, W2 in (("víspera + noche", "todos", 2), ("noche con miedo", "miedo", 1)):
    X = []
    for s in I:
        p = P1[s]; d = fo(p, filtro); p.fr = costos.friccion_rt_puntos(MIC[s], "base")
        X += [p.ops(np.where(a, 1, 0), t0, t1) for a, t0, t1 in ((d, "18:05", "13:55"), (ayer(p, d), "09:30", "15:55"))[:W2]]
    x = pd.concat(X); r = res(x, np.unique(P1["ES"].mes)); y = x[x.f >= 20180101].groupby("f").neto.mean(); print("micro", nom, {k: r[k] for k in ("n", "bruto", "costo", "neto", "t", "Sh")}, "2018+ días", len(y), "t", round(y.mean() / y.std() * len(y) ** .5, 2))
