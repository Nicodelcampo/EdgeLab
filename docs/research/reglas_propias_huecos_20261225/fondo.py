"""Segunda vuelta (elegida después de ver TABLA.csv): refugio, hueco rechazado y noche con miedo. Uso: PYTHONPATH=. python fondo.py"""
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from edgelab import costos
from edgelab.sdk import senales as Q
t_ = lambda x: x.mean() / x.std() * len(x) ** .5 if len(x) > 8 else np.nan
P = {}


def ver(n, L):
    """L: [(serie bruta por sesión, costo)] por mercado; imprime por día."""
    g = pd.concat([a for a, _ in L], axis=1).dropna(how="all"); x = pd.concat([a - c for a, c in L], axis=1).dropna(how="all"); y, b = x.mean(axis=1), g.mean(axis=1); a = y.index // 10000; P[n] = y
    m = y.groupby(y.index // 100).sum(); f = lambda q: f"{y[q].mean():+.3f}({t_(y[q]):+.1f})"
    print(f"{n:46s} ops {int(x.count().sum()):5d} días {len(y):4d} bruto {b.mean():+.3f}({t_(b):+.1f}) neto {y.mean():+.3f}({t_(y):+.1f}) | -2019 {f(a<=2019)} 2020+ {f(a>=2020)} par {f(a%2==0)} imp {f(a%2==1)} años {(y.groupby(a).mean()>0).sum()}/{a.nunique()} sin3m {(y.sum()-m.nlargest(3).sum())/len(y):+.3f}")


vix = Q._cboe()["vix_close"].dropna(); MM = {s: Q.cargar(s) for s in ("ES", "NQ", "YM", "RTY", "ZN", "ZB", "6E", "6B")}; U = {s: Q.ancho_sesion(M) for s, M in MM.items()}; OK = {s: M.contigua & ~M.empalme & (U[s] > 0) for s, M in MM.items()}
C = {s: costos.friccion_rt_puntos(Q.MICRO.get(s, s)) for s in MM}


def tramo(s, lado, a, b):
    M = MM[s]; k = (lado != 0) & OK[s]; r = lado * (M.primera(M.O, b, 5) - M.primera(M.O, a, 5)) / U[s]; return pd.Series(r[k], M.ses[k], name=s).dropna(), pd.Series(C[s] / U[s][k], M.ses[k], name=s)


print("== refugio"); dv = {s: Q._de_la_vispera(MM[s], vix.pct_change()) for s in MM}
for s in ("ZN", "ZB"): ver(f"{s} vende 18:30-15:55 VIX>8%", [tramo(s, -1. * (dv[s] > .08), -330, 955)])
for s in ("6E", "6B"): ver(f"{s} compra 18:30-15:55 VIX>8%", [tramo(s, 1. * (dv[s] > .08), -330, 955)])
for a, b, n in ((-330, 180, "18:30-03:00"), (180, 500, "03:00-08:20"), (500, 600, "08:20-10:00"), (600, 720, "10:00-12:00"), (720, 900, "12:00-15:00"), (900, 955, "15:00-15:55")): ver("bonos " + n, [tramo(s, -1. * (dv[s] > .08), a, b) for s in ("ZN", "ZB")])
ayer = {}
for s in ("ZN", "ZB"): M = MM[s]; c = M.ultimo(960, 900); d = np.where(M.empalme, np.nan, c - M.previo(c)); ayer[s] = M.previo(d) / U[s]
ver("bonos, y ayer subieron > 0,2", [tramo(s, -1. * ((dv[s] > .08) & (ayer[s] > .2)), -330, 955) for s in ayer]); ver("bonos, y ayer NO subieron > 0,2", [tramo(s, -1. * ((dv[s] > .08) & (ayer[s] <= .2)), -330, 955) for s in ayer]); ver("bonos subieron > 0,2 sin salto del VIX", [tramo(s, -1. * ((dv[s] <= .08) & (ayer[s] > .2)), -330, 955) for s in ayer])
print("== hueco rechazado, 0,2 a las 10:30"); X = {}
for s in ("ES", "NQ", "YM", "RTY"):
    M = MM[s]; o = M.primera(M.O, 570, 5); gap = (o - M.previo(M.ultimo(960, 900))) / U[s]; d = (M.ultimo(630, 600) - o) / U[s]; X[s] = np.sign(d) * ((abs(gap) > .2) & (d * np.sign(gap) < -.1)), np.sign(d) * ((abs(gap) > .2) & (d * np.sign(gap) > .1)), np.sign(d) * ((abs(gap) <= .2) & (abs(d) > .1)); ver(s, [tramo(s, X[s][0], 631, 955)])
IN = ("ES", "NQ", "YM", "RTY"); ver("control: el movimiento confirma el salto", [tramo(s, X[s][1], 631, 955) for s in IN]); ver("control: sin salto", [tramo(s, X[s][2], 631, 955) for s in IN])
r = {s: Q._de_la_vispera(MM[s], vix / vix.rolling(10).mean()) for s in IN}; con = {s: Q.contexto_ruptura(MM[s])["lados"] for s in IN}
ver("con VIX sobre su media", [tramo(s, X[s][0] * (r[s] > 1), 631, 955) for s in IN]); ver("con VIX bajo su media", [tramo(s, X[s][0] * (r[s] <= 1), 631, 955) for s in IN])
q = {s: np.where(X[s][0] > 0, con[s][:, 0], con[s][:, 1]) for s in IN}; ver("con 2 de 3 contextos de ORB", [tramo(s, X[s][0] * q[s], 631, 955) for s in IN]); ver("sin contexto de ORB", [tramo(s, X[s][0] * ~q[s], 631, 955) for s in IN])
print("== noche con miedo")
for s in IN:
    M = MM[s]; X[s] = Q.panico(M)["activa"], M.previo(Q.ibs_bajo_con_miedo(M)["activa"].astype(float)) == 1, Q.ibs(M)["activa"], M.previo((M.ultimo(955, 900) - M.primera(M.O, 570, 5)) / U[s])
for n, f in (("PANICO", lambda x: x[0]), ("IBS_CON_MIEDO sin PANICO", lambda x: x[1] & ~x[0]), ("miedo", lambda x: x[0] | x[1]), ("ayer cayó > 0,3 sin miedo", lambda x: (x[3] < -.3) & ~x[0] & ~x[1]), ("siempre", lambda x: np.isfinite(x[3]))):
    for a, b, h in ((-355, 565, "18:05-09:25"), (571, 955, "09:31-15:55")): ver(f"{n} {h}", [tramo(s, 1. * f(X[s]), a, b) for s in IN])
K = pd.DataFrame(P); print(K[["ZN vende 18:30-15:55 VIX>8%", "NQ", "miedo 18:05-09:25", "miedo 09:31-15:55"]].corr(min_periods=15).round(2).to_string())
