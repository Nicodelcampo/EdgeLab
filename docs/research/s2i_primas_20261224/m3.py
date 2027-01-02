"""Meseta y pruebas en contra de la única pista de I5: en temporada de balances, tras 5 sesiones en baja, comprar el tramo largo. Post hoc, sólo DESC."""
import contextlib, io, itertools
with contextlib.redirect_stdout(io.StringIO()):
    import m2
from m2 import *
SAL.clear(); M = {s: P(s) for s in (*CFD, "ES", "NQ", "YM", "RTY")}; m2.M = M; mes = np.unique(np.concatenate([M[s].mes for s in CFD])); FUTI = ("ES", "NQ", "YM", "RTY")
W = {**LARGA, **{s: ("18:05", "15:55") for s in FUTI}}
def baja(p, n, u): return pd.Series(np.nan_to_num(p.r1)).rolling(n).sum().shift(1).to_numpy() < -u
def corre(id_, syms, n=5, u=1.0, desde=DS, W=W, hasta=99999999, **k):
    c = {s: baja(M[s], n, u) for s in syms}; return mide(id_, {s: [(temp(M[s]) & c[s] & (M[s].fe < hasta), 1, *W[s])] for s in syms}, np.unique(np.concatenate([M[s].mes for s in syms])), {s: c[s] & ~temp(M[s]) & (M[s].fe < hasta) for s in syms}, desde, **k)
for n, u in itertools.product((2, 3, 5, 8, 10), (.5, 1.0, 1.5, 2.0)): corre(f"meseta|{n} sesiones|<-{u}", CFD, n, u)
X = corre("base", CFD); 
for st in (1.0, 1.5): corre(f"stop {st}", CFD, stop=st)
corre("DAX+CAC 03:00-11:30", CFD[:2], W={s: ("03:00", "11:30") for s in CFD}); corre("DAX+CAC 02:05-11:30", CFD[:2], W={s: ("02:05", "11:30") for s in CFD})
corre("Japón+Australia", CFD[2:]); corre("DAX+CAC", CFD[:2]); corre("DAX 2013-2015", CFD[:1], desde=20130101, hasta=20160101)
corre("EE.UU. 2016+", FUTI); corre("EE.UU. 2006-2015", FUTI, desde=20060101, hasta=20160101); corre("EE.UU. 2016+ sólo día", FUTI, W={s: ("09:30", "15:55") for s in FUTI})
d = pd.DataFrame(SAL); d.to_csv(Path(__file__).parent / "I5_MESETA.csv", index=False); pd.set_option("display.width", 290, "display.max_columns", 40); print(d.drop(columns=["dias"]).to_string())
# azar: correr la ventana de temporada al azar en cada trimestre, y quedarse con el mejor t de los 14 cortes de I5 + 20 de la meseta (misma búsqueda)
rng = np.random.default_rng(11); T = {s: M[s].ops(np.ones(M[s].n), *W[s]).query("f>=@DS") for s in CFD}
def dq(p):
    lu = p.dt - pd.to_timedelta(p.dow, unit="D"); q = pd.to_datetime(dict(year=lu.year, month=(lu.month - 1) // 3 * 3 + 1, day=1)) - pd.Timedelta(days=1); return (lu - pd.DatetimeIndex(q)).days.to_numpy(), lu.year.to_numpy() * 4 + (lu.month.to_numpy() - 1) // 3
Q = {s: dq(M[s]) for s in CFD}; CO = [(n, u) for n, u in itertools.product((2, 3, 5, 8, 10), (.5, 1.0, 1.5, 2.0))]; B = {(s, c): np.isin(T[s].f, M[s].fe[baja(M[s], *c)]) for s in CFD for c in CO}; I_ = {s: np.searchsorted(M[s].fe, T[s].f) for s in CFD}
fechas = np.unique(np.concatenate([T[s].f for s in CFD])); K = {s: np.searchsorted(fechas, T[s].f) for s in CFD}
def tes(corr):
    out = []
    for c in CO:
        S_, N_ = np.zeros(len(fechas)), np.zeros(len(fechas))
        for s in CFD: k = B[s, c] & (((Q[s][0] - corr[Q[s][1] % 400]) % 91 - 10) % 91 <= 35)[I_[s]]; np.add.at(S_, K[s][k], T[s].neto.to_numpy()[k]); np.add.at(N_, K[s][k], 1)
        x = S_[N_ > 0] / N_[N_ > 0]; out.append(x.mean() / x.std() * len(x) ** .5 if len(x) > 20 else 0)
    return np.array(out)
o = tes(np.zeros(400, int)); PL = np.array([tes(rng.integers(0, 91, 400)) for _ in range(600)]); i = CO.index((5, 1.0))
print("t real base", round(o[i], 2), "p", round((PL[:, i] >= o[i]).mean(), 3), "| mejor celda", round(o.max(), 2), "p del máximo", round((PL.max(1) >= o.max()).mean(), 3), "| media de las 20", round(o.mean(), 2), "p", round((PL.mean(1) >= o.mean()).mean(), 3), "p de la base contra el máximo de 20", round((PL.max(1) >= o[i]).mean(), 3))
dd = X.groupby("f").neto.mean().sort_values(); print("sin los 10 mejores días", round(dd.iloc[:-10].mean(), 4), "peor día", round(dd.iloc[0], 2), "semanas distintas", pd.to_datetime(dd.index.astype(str)).to_period("W").nunique())
