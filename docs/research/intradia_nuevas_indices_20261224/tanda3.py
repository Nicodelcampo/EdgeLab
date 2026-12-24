"""Tanda 3: a fondo la devolucion, en la sesion siguiente, del movimiento 15:30-15:50 de ayer. Meseta, epocas, lado, IBS/miedo, regresion, stop, azar de la busqueda."""
from tanda1 import *
import tanda1, tanda2
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 999); pd.set_option("display.max_columns", 40)
Ps = [P(s) for s in SYMS]; M = sorted(set(Ps[0].mes)); ms = lambda s: sorted(set(Ps[SYMS.index(s)].mes))
mov = lambda p, a, b: p.prev((p.sig(b) - p.px(a)) / p.atr)
def fila(nom, f, t0="09:31", t1="15:55", syms=SYMS[:4]):
    X = pd.concat([ops(p, f(p), t0, t1) for p in Ps if p.sym in syms]); return dict(v=nom, **res(X, M if syms != ("RTY",) else ms("RTY")))
R = []
print("== meseta (neto NQ / canasta 4)")
G = []
for a in ("15:15", "15:20", "15:25", "15:30", "15:35", "15:40"):
    for b in ("15:45", "15:50", "15:55", "16:00"):
        for u in (.1, .15, .2):
            f = lambda p: -sg(mov(p, a, b), u); q, c = fila("", f, syms=("NQ",)), fila("", f)
            G.append(dict(ini=a, fin=b, u=u, NQ_n=q["n"], NQ=q["neto"], NQ_Sh=q["Sh"], NQ22=q["a22"], C4=c["neto"], C4_Sh=c["Sh"], C22=c["a22"]))
G = pd.DataFrame(G); G.to_csv(Path(__file__).parent / "MESETA.csv", index=False); print(G.to_string(index=False)); print("positivas NQ", (G.NQ > 0).mean(), "C4", (G.C4 > 0).mean(), "C22", (G.C22 > 0).mean())
base = lambda p, u=.15: -sg(mov(p, "15:30", "15:50"), u)
def ibs(p):
    k = slice(col("09:30"), col("15:55")); h, l = np.nanmax(np.where(np.isfinite(p.H[:, k]), p.H[:, k], -1e9), 1), np.nanmin(np.where(np.isfinite(p.L[:, k]), p.L[:, k], 1e9), 1); return p.prev((p.sig("15:55") - l) / (h - l))
vix = lambda p: VOL.vix_prev_close.reindex(p.fe).to_numpy(float)
vm = VOL.vix_close.rolling(10).mean().shift(1); mied = lambda p: vix(p) > 1.1 * vm.reindex(p.fe).to_numpy(float)
rd = lambda p: p.prev((p.sig("15:30") - p.prev(p.sig("16:00"))) / p.atr)
for s in SYMS: R.append(fila(f"base {s}", base, syms=(s,)))
R.append(fila("base canasta4", base)); R.append(fila("compras", lambda p: np.maximum(base(p), 0))); R.append(fila("ventas", lambda p: np.minimum(base(p), 0)))
R.append(fila("compras NQ", lambda p: np.maximum(base(p), 0), syms=("NQ",))); R.append(fila("ventas NQ", lambda p: np.minimum(base(p), 0), syms=("NQ",)))
R.append(fila("sin IBS extremo (0,2-0,8)", lambda p: np.where((ibs(p) > .2) & (ibs(p) < .8), base(p), 0))); R.append(fila("con IBS extremo", lambda p: np.where((ibs(p) <= .2) | (ibs(p) >= .8), base(p), 0)))
R.append(fila("sin miedo", lambda p: np.where(mied(p), 0, base(p)))); R.append(fila("con miedo", lambda p: np.where(mied(p), base(p), 0)))
R.append(fila("VIX<20", lambda p: np.where(vix(p) < 20, base(p), 0))); R.append(fila("VIX>=20", lambda p: np.where(vix(p) >= 20, base(p), 0)))
R.append(fila("u30 a favor del dia", lambda p: np.where(rd(p) * base(p) < 0, base(p), 0))); R.append(fila("u30 en contra del dia", lambda p: np.where(rd(p) * base(p) > 0, base(p), 0)))
R.append(fila("control IBS<0,2 largo / >0,8 corto", lambda p: np.where(ibs(p) < .2, 1., np.where(ibs(p) > .8, -1., 0))))
R.append(fila("tope: >0,15 y <0,40", lambda p: np.where(np.abs(mov(p, "15:30", "15:50")) < .4, base(p), 0)))
for a, b in (("18:05", "09:29"), ("18:05", "15:55"), ("09:31", "10:30"), ("10:30", "12:00"), ("12:00", "14:00"), ("14:00", "15:55")): R.append(fila(f"tramo {a}-{b} NQ", base, a, b, ("NQ",))); R.append(fila(f"tramo {a}-{b} c4", base, a, b))
R = pd.DataFrame(R); R.to_csv(Path(__file__).parent / "TANDA3.csv", index=False); print(R.to_string(index=False))
print("== regresion por dia (canasta 4 y NQ): retorno 09:31-15:55 sobre u20, resto del dia, IBS, VIX rel.")
for sy in (("NQ",), SYMS[:4]):
    Q = pd.concat([pd.DataFrame(dict(f=p.fe, y=(p.px("15:55") - p.px("09:31")) / p.atr, u20=mov(p, "15:30", "15:50"), u10=mov(p, "15:50", "16:00"), dia=rd(p), ibs=ibs(p), vix=vix(p) / vm.reindex(p.fe).to_numpy(float), noche=(p.sig("09:30") - p.prev(p.sig("16:00"))) / p.atr))[p.entera & ~p.emp] for p in Ps if p.sym in sy]).dropna().groupby("f").mean()
    for et, k in (("todo", Q.index > 0), ("<2018", Q.index < 20180000), (">=2018", Q.index >= 20180000)):
        q = Q[k]; X = np.c_[np.ones(len(q)), q.drop(columns="y").to_numpy()]; b, *_ = np.linalg.lstsq(X, q.y, rcond=None); e = q.y - X @ b; iX = np.linalg.inv(X.T @ X); se = np.sqrt(np.diag(iX @ (X.T * e.to_numpy() ** 2) @ X @ iX)); print(sy, et, len(q), dict(zip(q.columns[1:], (b[1:] / se[1:]).round(2))), "coef u20", round(b[1], 3))
print("== stop (toque en vela de 1 min; sale en el stop o en la apertura si abre peor)")
for st in (.4, .5, .75, 1.0, 9):
    for sy in (("NQ",), SYMS[:4]):
        Z = []
        for p in Ps:
            if p.sym not in sy: continue
            X = ops(p, base(p), "09:31", "15:55"); i = np.searchsorted(p.fe, X.f); a, L = p.px("09:31")[i], X.lado.to_numpy(); k = slice(col("09:31"), col("15:55"))
            adv = np.where(L[:, None] > 0, p.L[i, k], -p.H[i, k]); lim = L * a - st * p.atr[i]; to = np.where(np.isfinite(adv), adv, 1e9) <= lim[:, None]; hit = to.any(1); j = to.argmax(1); op = p.O[i, k][np.arange(len(i)), j]
            s = np.minimum(lim, L * op); X.loc[hit, "neto"] = ((s - L * a - p.cost) / p.atr[i])[hit]; X["hit"] = hit; Z.append(X)
        Z = pd.concat(Z); r = res(Z, M); print(st, sy[0] if len(sy) == 1 else "c4", "R/op", round(Z.neto.mean() / st, 3), "stops", round(Z.hit.mean(), 2), {k: r[k] for k in ("n", "neto", "t", "Sh", "Sh3", "a08_17", "a18", "a22", "anios")})
