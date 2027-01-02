"""B a F: sesiones (Wei), noche de Shanghái, reapertura, prima de volatilidad y calendario. Ver LECTURA.md."""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
from base import *

P = {s: panel(s) for s in ("GC", "SI", "HG")}
NOM = dict(GC="oro", SI="plata", HG="cobre")
T = 99999999


def antes(p, x):
    """Valor de la sesión anterior, sólo si es contigua (hasta 4 días) y sin cambio de contrato."""
    d = np.r_[99, np.diff(p.q.to_numpy()) / np.timedelta64(1, "D")]; return np.where((d <= 4) & ~p.mala, np.r_[np.nan, x[:-1]], np.nan)


def cortes(n, d, af=None):
    F = [fila(n, d), fila(n, d, "sin 2025-26", 0, 20250101), fila(n, d, "2025-26", 20250101)]
    if af: F.insert(1, fila(n, d, "afuera", *af))
    return F


def cruza(p, ent, sal, lado):
    """Entra en la sesión anterior (ent) y sale en ésta (sal): misma unidad y costo que tr."""
    a, z = antes(p, p.px(ent)), p.px(sal); lado = np.broadcast_to(lado, (p.n,)); k = (lado != 0) & np.isfinite(z - a) & np.isfinite(p.u)
    return cierra(pd.DataFrame(dict(sym=p.sym, ses=p.ses, pts=lado * (z - a), u=p.u, px=a, c=costo(p, ent, sal), cb=costo(p, ent, sal, True)))[k])


def B():
    F = []
    for s in ("GC", "SI"):
        p = P[s]; h = lambda x, m=0: p.hora("UTC", x, m); a0, a1, e1 = h(0), h(8), h(14, 30); fin = np.full(p.n, 1010)
        ret = lambda x, y: np.sign(p.px(y) - p.px(x)); asia, eur, eeuu = ret(a0, a1), ret(a1, e1), ret(e1, fin); af = (0, 20240722)
        prev = antes(p, eeuu)
        for n, e, z, l in (("hacia Asia, signo de EE. UU.", a0, a1, prev), ("hacia Asia, sólo compras", a0, a1, np.where(prev > 0, 1, 0)), ("hacia Europa, signo de Asia", a1, e1, asia), ("hacia EE. UU., signo de Europa", e1, fin, eur), ("comprar siempre Asia (placebo)", a0, a1, 1)):
            F += cortes(f"B {NOM[s]} {n}", tr(p, e, z, l), af)
    return F


def C():
    F = []; Z = "Asia/Shanghai"
    for s, fines in (("GC", ((9, 30), (15, 0))), ("SI", ((9, 30), (15, 0))), ("HG", ((15, 0),))):
        p = P[s]; ini = p.hora(Z, 15); noche = p.hora(Z, 21, 30); sg = antes(p, np.sign(p.px(noche) - p.px(ini)))   # el día p.q en Pekín: 15:00 cae 02:00-03:00 NY y 21:30, 08:30-09:30
        for hz in fines:
            e = p.hora(Z, 14 if s == "HG" else 9); z = p.hora(Z, *hz); n = f"C {NOM[s]} {'14:00' if s == 'HG' else '09:00'}-{hz[0]:02d}:{hz[1]:02d} Pekín"; F += cortes(n + ", signo de la noche", tr(p, e, z, sg), (20211021, T)); F += [fila(n + ", comprar siempre", tr(p, e, z, 1))]
    return F


def D():
    F = []
    for s in P:
        p = P[s]; af = (0, 20150101) if s == "GC" else None
        F += cortes(f"D {NOM[s]} comprar 16:30-19:00", cruza(p, 990, -300, 1), af); F += cortes(f"D {NOM[s]} comprar 18:05-19:00", tr(p, -355, -300, 1), af); F.append(fila(f"D {NOM[s]} comprar 12:00-13:00 (placebo)", tr(p, 720, 780, 1)))
    return F


def E():
    F = []; v = pd.read_parquet("/home/user/EdgeLab/data/m1nt8/cboe_volatility_daily.parquet", columns=["gvz_close"]).gvz_close; g = P["GC"]; v = v[[int(x.strftime("%Y%m%d")) in set(g.ses) for x in pd.to_datetime(v.index)]]
    gv = pd.Series(v.to_numpy(float), index=[int(x.strftime("%Y%m%d")) for x in pd.to_datetime(v.index)]).reindex(g.ses).to_numpy(); c = g.px(960); r = np.log(c / antes(g, c)); rv = pd.Series(r).rolling(21, min_periods=15).std().to_numpy() * 252 ** .5 * 100
    pr = pd.Series(gv - rv); alta = np.where(pr > pr.expanding(250).median().shift(1), 1, 0); hay = np.isfinite(pr.expanding(250).median().shift(1).to_numpy() + pr.to_numpy())
    for s in ("GC", "SI"):
        p = P[s]; i = pd.Series(alta, index=g.ses).reindex(p.ses).fillna(0).to_numpy(); j = pd.Series(hay, index=g.ses).reindex(p.ses).fillna(False).to_numpy(float)
        # señal al cierre de la víspera (16:00); se compra 18:30 y se vende 16:00 de la sesión siguiente
        F += cortes(f"E {NOM[s]} prima alta", tr(p, -330, 960, np.nan_to_num(antes(p, i))), (20150101, T)); F += [fila(f"E {NOM[s]} prima baja (placebo)", tr(p, -330, 960, np.nan_to_num(antes(p, np.where((i == 0) & (j > 0), 1, 0))))), fila(f"E {NOM[s]} prima baja (placebo)", tr(p, -330, 960, np.nan_to_num(antes(p, np.where((i == 0) & (j > 0), 1, 0)))), "afuera", 20150101)]
    return F


CNY = [pd.Timestamp(x) for x in "2008-02-07 2009-01-26 2010-02-14 2011-02-03 2012-01-23 2013-02-10 2014-01-31 2015-02-19 2016-02-08 2017-01-28 2018-02-16 2019-02-05 2020-01-25 2021-02-12 2022-02-01 2023-01-22 2024-02-10 2025-01-29 2026-02-17".split()]


def Fm():
    F = []
    for s in ("GC", "SI"):
        p = P[s]; m = p.q.month; dias = np.min([np.where((p.q - c).days >= 0, (p.q - c).days, 999) for c in CNY], 0); x = lambda k: cruza(p, 960, 960, np.where(k, 1, 0)); todo = x(np.ones(p.n, bool))
        for n, k, af in (("sep y nov", np.isin(m, (9, 11)), (20110101, T)), ("ene y ago", np.isin(m, (1, 8)), (20220801, T)), ("14 días desde el Año Nuevo chino", dias <= 14, (20130101, T))):
            F += cortes(f"F {NOM[s]} {n}, sin costo", x(k).assign(n=lambda d: d.b), af)
        F += cortes(f"F {NOM[s]} tener siempre, sin costo", todo.assign(n=lambda d: d.b), (20110101, T))
    return F


if __name__ == "__main__":
    for n, f in (("B", B), ("C", C), ("D", D), ("E", E), ("F", Fm)): print("==", n); ver(f(), f"{n}.csv")
