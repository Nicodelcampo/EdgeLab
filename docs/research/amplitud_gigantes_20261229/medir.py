"""K68: no aplica, acciones sin contratos. Mide las cuatro reglas de IDEAS.md en las 60 acciones más operadas del mes anterior, con su control.
Cada decisión en el minuto t usa cierres hasta t-1 y entra en la apertura de t. Uso: medir.py CARPETA -> TABLA.csv"""
import re, sys, warnings
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
from bajar import anterior, meses_desc
D = Path(__file__).resolve().parent; HORAS = np.r_[np.arange(30, 361, 30), 385]; warnings.filterwarnings("ignore")
PRUEBA = re.compile(r'^(Z[A-Z]ZZ|ZTEST|[NCZ]?TEST|CBO$|CBX$|ATEST|ZTST|ZEXIT|ZIEXT|ZBZX|ZXIET)')   # símbolos de prueba de las bolsas
RAZ = np.array([1.5, 2, 3, 4, 5, 6, 7, 8, 10, 15, 20, 25, 30, 50]); VIEJOS = "QQQQ TVIX XIV UGAZ DGAZ OIH SMH BBH RTH PPH HHH SWH IIH BHH UYG SKF SRS URE DXD QID QLD MDY IWM DIA SPY JNUG JDST NUGT DUST HOLX.X EEM EFA USO UNG UWT DWT UWTI DWTI VXX RSX SVXY FXP DUG DIG DXO TZA TNA FAS FAZ ERX ERY EDC EDZ BGZ BGU HEDJ GDX GDXJ IVV IWF IWD ITOT SDS SSO SH".split()


def cargar(car, y, m):
    z = np.load(car / f"m_{y}{m:02d}.npz"); return z["A"].astype("f8"), z["tk"], z["dv"], z["ses"]


def lista(car, y, m, etf, n=60):
    A, tk, dv, _ = cargar(car, y, m); p = np.nanmedian(A[1], (1, 2)); q = [i for i in np.argsort(-dv) if tk[i] not in etf and p[i] > 5 and not PRUEBA.match(tk[i])]; return A, tk, q[:n]


def etfs(car):
    e = set(VIEJOS)
    for l in (car / "nt.txt").read_text().splitlines()[1:]:
        c = l.split("|")
        if len(c) > 8 and c[5] == "Y": e.add(c[1])
    return e - {"META"}


def proximo(o, c):
    """apertura del minuto; si no hubo, la primera que sigue; si no hay más, el último cierre."""
    p = pd.DataFrame(o.reshape(-1, 390)).bfill(axis=1); return p.fillna(pd.DataFrame(c.reshape(-1, 390)).ffill(axis=1)).to_numpy().reshape(o.shape)


def bandas(pos, px, w, cos, cob):
    """retorno por acción y día de una posición por tramo de media hora; w lleva a rangos medios."""
    r = px[:, :, 1:] / px[:, :, :-1] - 1
    if cob is not None: r = r - cob[0][:, :, None] * (cob[1][None, :, 1:] / cob[1][None, :, :-1] - 1)
    ca = np.abs(np.diff(np.concatenate([np.zeros_like(pos[:, :, :1]), pos, np.zeros_like(pos[:, :, :1])], 2), axis=2)).sum(2) / 2; b = np.nansum(np.nan_to_num(pos * r), 2) * w; return b, ca * cos * w, ca


def base(A):
    """precios, rango medio y costo por acción y día; todo lo que decide usa sesiones anteriores o velas cerradas."""
    o, c, dv = A; px = proximo(o, c); cf = pd.DataFrame(c.reshape(-1, 390)).ffill(axis=1).to_numpy().reshape(c.shape); o0 = px[:, :, 0]; cl = cf[:, :, -1]; pc = np.c_[np.full(len(o), np.nan), cl[:, :-1]]
    rz = o0 / pc; sp = (np.abs(np.log(rz)) > .35) & (np.abs(np.maximum(rz, 1 / rz)[..., None] / RAZ - 1) < .035).any(-1); pc = np.where(sp, np.nan, pc); g = o0 / pc - 1
    ran = (np.nanmax(cf, 2) - np.nanmin(cf, 2)) / o0; S = lambda x, k, mn: pd.DataFrame(x.T).rolling(k, min_periods=mn).mean().shift(1).to_numpy().T
    rm = S(ran, 14, 10); pr = S(cl, 5, 3); pr = np.where(np.isfinite(pr), pr, o0); cos = np.maximum(.01 / pr, 1e-4) + .007 / pr + 1e-4; H = HORAS[:-1]
    dec = cf[:, :, H - 1]; return o, c, dv, px, cf, o0, cl, pc, sp, g, S, rm, cos, H, dec


def senal(o0, pc, cf, c, dv, dec, S, H):
    """BANDA: +1, 0 o -1 en cada media hora."""
    vol = np.nan_to_num(dv / c); vw = (np.cumsum(np.nan_to_num(dv), 2) / np.maximum(np.cumsum(vol, 2), 1e-9))[:, :, H - 1]; mv = np.abs(dec / o0[..., None] - 1); sg = np.stack([S(mv[:, :, k], 14, 10) for k in range(len(H))], 2)
    hi, lo = np.fmax(o0, pc)[..., None] * (1 + sg), np.fmin(o0, pc)[..., None] * (1 - sg); p1 = np.where((dec > hi) & (dec > vw), 1., np.where((dec < lo) & (dec < vw), -1., 0.)); p1[~np.isfinite(sg)] = 0
    return p1, vol


def mes(a):
    car, y, m = a; etf = etfs(car); P, tp, q = lista(car, *anterior(y, m), etf); M, tm, _, ses = cargar(car, y, m); ix = {k: i for i, k in enumerate(tm)}; q = [i for i in q if tp[i] in ix]; j = [ix[tp[i]] for i in q]
    A = np.concatenate([P[:, q], M[:, j]], 2); n0 = P.shape[2]; nd = A.shape[2]; o, c, dv, px, cf, o0, cl, pc, sp, g, S, rm, cos, H, dec = base(A)
    ref = [k for k in ("QQQ", "QQQQ", "SPY") if k in ix and (k in tp)][0]; ip = int(np.flatnonzero(tp == ref)[0]); R = np.concatenate([P[:, [ip]], M[:, [ix[ref]]]], 2); qp = proximo(R[0], R[1])[0]
    pt = np.concatenate([px[:, :, HORAS]], 2); qt = qp[:, HORAS]; tar = px[:, :, np.minimum(HORAS + 1, 389)]; qta = qp[:, np.minimum(HORAS + 1, 389)]
    # 1 BANDA
    p1, vol = senal(o0, pc, cf, c, dv, dec, S, H)
    # 2 BANDA_PROPIA: movimiento menos beta por el del grupo
    L = np.log(cf / o0[..., None]); G = np.nanmean(L, 0); G0 = np.nanmean(np.log(1 + g), 0); rs = np.diff(np.concatenate([np.zeros_like(L[:, :, :1]), L[:, :, 29::30]], 2), axis=2); rg = np.nanmean(rs, 0); rq = np.diff(np.log(qp[:, np.r_[0, 29:390:30]]), axis=1)
    acum = lambda z: pd.DataFrame(z.T).rolling(20, min_periods=10).sum().shift(1).to_numpy().T; be = acum(np.nansum(rs * rg[None], 2)) / acum(np.nansum(rg ** 2, 1)[None]); bq = acum(np.nansum(rs * rq[None], 2)) / acum(np.nansum(rq ** 2, 1)[None])
    X = L - be[..., None] * G[None]; x0 = -(np.log(1 + g) - be * G0[None]); mx = X[:, :, H - 1]; sx = np.stack([S(np.abs(mx[:, :, k]), 14, 10) for k in range(len(H))], 2); vx = (np.cumsum(np.nan_to_num(X) * vol, 2) / np.maximum(np.cumsum(vol, 2), 1e-9))[:, :, H - 1]
    p2 = np.where((mx > np.fmax(0, x0)[..., None] + sx) & (mx > vx), 1., np.where((mx < np.fmin(0, x0)[..., None] - sx) & (mx < vx), -1., 0.)); p2[~np.isfinite(sx)] = 0
    d = np.arange(n0, nd); rng = np.random.default_rng(y * 100 + m); out = {}; w = 1 / rm
    for n, p, cob, cob1, k in (("BANDA", p1, None, None, cos), ("BANDA_PROPIA", p2, (bq, qt), (bq, qta), cos + 1e-4 * np.abs(np.nan_to_num(bq)))):
        b, co, ca = bandas(p, pt, w, k, cob); bt = bandas(p, tar, w, k, cob1)[0]; v = np.isfinite(w[:, d]); f = lambda z: np.where(v, z[:, d], 0.).sum(0) / v.sum(0); pl = []
        for _ in range(100):
            s = np.take_along_axis(p[:, d], np.stack([np.roll(np.arange(len(d)), rng.integers(1, len(d))) for _ in q])[..., None], 1); pp = p.copy(); pp[:, d] = s; pl.append(f(bandas(pp, pt, w, k, cob)[0]))
        out[n] = (f(b), f(co), f(bt), f(ca), np.array(pl))
    # 3 y 4: canastas neutras de 10 y 10, en porcentaje sobre lo comprado más lo vendido
    dia = np.log(cl / o0); u = pd.DataFrame(np.where(sp, np.nan, dia).T).rolling(20, min_periods=15).mean().shift(1).to_numpy().T; r = px[:, :, 385] / px[:, :, 15] - 1; rt = px[:, :, 385] / px[:, :, 16] - 1
    for n, s in (("NOCHE_SE_DEVUELVE", -g), ("TIRONEO", u)):
        z = []
        for t in d:
            i = np.flatnonzero(np.isfinite(s[:, t]) & np.isfinite(r[:, t]) & np.isfinite(rt[:, t])); e = i[np.argsort(-s[i, t], kind="stable")]; l, h = e[:10], e[-10:]; pe = np.array([rng.permutation(i)[:20] for _ in range(100)])
            z.append((*[(x[l, t].sum() - x[h, t].sum()) / 20 for x in (r, )], cos[np.r_[l, h], t].mean(), (rt[l, t].sum() - rt[h, t].sum()) / 20, 1., (r[pe[:, :10], t].sum(1) - r[pe[:, 10:], t].sum(1)) / 20))
        out[n] = tuple(np.array([x[k] for x in z]) for k in range(4)) + (np.array([x[4] for x in z]).T,)
    return [(n, int(ses[i]), v[0][i], v[1][i], v[2][i], v[3][i], *v[4][:, i]) for n, v in out.items() for i in range(len(ses))], [str(tp[i]) for i in q]


def main():
    car = Path(sys.argv[1]); M = [x for x in meses_desc() if (car / f"m_{x[0]}{x[1]:02d}.npz").exists() and (car / "m_{}{:02d}.npz".format(*anterior(*x))).exists()]; print("meses", len(M))
    with ProcessPoolExecutor(3) as ex: Z = list(ex.map(mes, [(car, *x) for x in M]))
    T = pd.DataFrame([r for z, _ in Z for r in z], columns=["regla", "fecha", "bruto", "costo", "tarde", "cambios"] + [f"p{i}" for i in range(100)]); T.to_pickle(car / "diario.pkl"); f = []
    for n, g in T.groupby("regla", sort=False):
        for e, a, b in (("todo", 0, 3e7), ("hasta 2012", 0, 20129999), ("2013-2017", 2013e4, 20179999), ("desde 2018", 2018e4, 3e7), ("desde 2022", 2022e4, 3e7)):
            k = g[(g.fecha > a) & (g.fecha < b)]; ne = k.bruto - k.costo; sh = lambda z: z.mean() / z.std() * 252 ** .5; pl = k.filter(regex=r"^p\d").mean()
            f.append(dict(regla=n, epoca=e, dias=len(k), cambios=k.cambios.mean(), bruto=1e4 * k.bruto.mean(), t_bruto=k.bruto.mean() / k.bruto.std() * len(k) ** .5, costo=1e4 * k.costo.mean(), neto=1e4 * ne.mean(), t_neto=ne.mean() / ne.std() * len(k) ** .5, sharpe=sh(ne), sharpe_bruto=sh(k.bruto), tarde=1e4 * (k.tarde - k.costo).mean(), costo_doble=1e4 * (ne - k.costo).mean(), control=1e4 * pl.mean(), p_control=(1 + (pl >= k.bruto.mean()).sum()) / 101))
    F = pd.DataFrame(f).round(3); F.to_csv(D / "TABLA.csv", index=False); print(F.to_string()); c = pd.Series([x for _, l in Z for x in l]).value_counts(); print(len(c), list(c.index[:400]))


if __name__ == "__main__": main()
