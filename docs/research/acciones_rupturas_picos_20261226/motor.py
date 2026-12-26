"""Motor de rupturas en acciones con picos: carga, niveles, entradas, picos conocidos a la hora de entrar, salidas y resumen por día."""
# K68: no aplica — acciones al contado; los días de división se sacan en bajar.py.
import re, sys
from pathlib import Path
import numpy as np, pandas as pd
from numba import njit, prange
AQ = Path(__file__).resolve().parent; sys.path[:0] = [str(AQ), str(AQ.parents[2])]
import bajar as BA
E = BA.E; U = E.U; COL = BA.X + ["q5", "q20"]
NIV = ("VELA5", "R5", "R15", "R30", "PRE", "AYER", "D5", "D20"); N0 = dict(VELA5=5, R5=5, R15=15, R30=30, PRE=5, AYER=5, D5=5, D20=5)


def cargar(tmp, cual, meses=None):
    ms = meses or [f"{a}{m:02d}" for b in {"eleccion": E.ELECCION, "reserva": E.RESERVA}[cual] for a, m in E.meses(*b)]; Z = [np.load(f) for x in sorted(ms) if (f := Path(tmp) / f"p_{x}.npz").exists()]
    x = pd.DataFrame(np.concatenate([z["x"] for z in Z]), columns=COL); x["tk"] = np.concatenate([z["tk"] for z in Z]); x["dia"] = np.concatenate([z["dia"] for z in Z]); c = lambda k: np.concatenate([z[k] for z in Z])
    d = lambda a: np.where(a == -32768, np.nan, 1 + a.astype("f4") * np.float32(U)).astype("f4"); G = dict(x=x, p=d(c("p")), v=c("v").astype("f4") / 20, pic=d(c("pic")), dias=c("dias"), mu=c("mu"))
    mal = np.array([bool(re.match(r"Z[A-Z]ZZT|Z[A-Z]ZZ[.]|ZTEST|ZZZ", k)) for k in x.tk]); spy = (x.tk == "SPY").to_numpy(); G["spy"] = np.full((len(G["dias"]), 4, 390), np.nan, "f4"); G["spy"][np.searchsorted(G["dias"], x.dia[spy])] = G["p"][spy]
    q = ~(mal | spy); G["x"] = x[q].reset_index(drop=True); [G.__setitem__(k, G[k][q]) for k in ("p", "v", "pic")]; x = G["x"]; x["pos"] = x.groupby("dia").rv5.rank(ascending=False, method="first"); x["at"] = x.atr * x.ay / x.base; x["cj"] = np.searchsorted(G["dias"], x.dia)
    b = pd.Series(x.dia // 100).rank(method="dense").astype(int); m = np.unique(x.dia // 100); y = m // 100 * 12 + m % 100; b = np.cumsum(np.r_[0, np.diff(y) > 1])[b.to_numpy() - 1]
    g = pd.Series(b).astype(str) + pd.qcut(x.dv14, 5, labels=False).astype(str) + pd.qcut(x.ay, 3, labels=False).astype(str); s = [2 * np.sqrt(np.maximum(-x[k].clip(*x[k].quantile([.005, .995])).groupby(g).transform("median"), 0)) for k in ("s1", "s2")]; tick = .01 / x.base
    x["costo"] = 1e4 * (np.maximum(s[0], tick) / 2 + np.maximum(s[1], tick) / 2 + .007 / x.base) + np.where(x.dv14 >= 300e6, .5, np.where(x.dv14 >= 100e6, 1., 2.))
    x["ssr"] = np.where(x.ret_ay <= -.10, np.inf, .9 * x.ay / x.base); return G


def niveles(G, k):
    x, p = G["x"], G["p"]; n = N0[k]; rel = lambda c: (x[c] / x.base).to_numpy()
    if k in ("VELA5", "R5", "R15", "R30"):
        a, b = p[:, 1, :n].max(1), p[:, 2, :n].min(1)
        if k == "VELA5": s = np.sign(p[:, 3, 4] - p[:, 0, 0]); a, b = np.where(s > 0, a, np.nan), np.where(s < 0, b, np.nan)
        return a.astype("f8"), b.astype("f8"), n
    c = dict(PRE="pre", AYER="ay", D5="d5", D20="d20")[k]; return rel(c + "H"), rel(c + "L"), n


@njit(parallel=True)
def entrar(p, v, A, B, n, modo, tarde, ssr, ult):
    """Primera ruptura de A (arriba) o B (abajo). modo 0 toca; 1 cierra un minuto afuera; 2 cierra 5 minutos afuera; 3 toca con volumen; 4 segunda ruptura. Devuelve lado, minuto, precio."""
    m = len(p); out = np.full((m, 3), np.nan)
    for i in prange(m):
        o, h, l, c = p[i, 0], p[i, 1], p[i, 2], p[i, 3]; a = A[i] if (np.isfinite(A[i]) and c[n - 1] <= A[i]) else np.inf; b = B[i] if (np.isfinite(B[i]) and c[n - 1] >= B[i]) else -np.inf; fa = 0; fb = 0
        for j in range(n, ult):
            up = h[j] >= a; dn = l[j] <= b
            if up and dn: break                                        # una vela rompe los dos lados: no se opera
            s = 0
            if modo == 0: s = 1 if up else (-1 if dn else 0)
            elif modo == 1: s = 1 if c[j] > a else (-1 if c[j] < b else 0)
            elif modo == 2:
                if j % 5 == 4: s = 1 if c[j] > a else (-1 if c[j] < b else 0)
            elif modo == 3:
                if up or dn:
                    if v[i, j] >= 2 * v[i, max(0, j - 30):j].mean(): s = 1 if c[j] > a else (-1 if c[j] < b else 0)
            else:
                if fa == 2 and up: s = 1
                elif fb == 2 and dn: s = -1
                if up and fa == 0: fa = 1
                if dn and fb == 0: fb = 1
                if fa == 1 and c[j] < a: fa = 2
                if fb == 1 and c[j] > b: fb = 2
            if s == 0: continue
            if modo in (0, 4) and tarde == 0: k = j; e = max(a, o[j]) if s > 0 else min(b, o[j])
            else: k = j + (tarde if modo in (0, 4) else 1 + tarde); e = o[k]
            if s < 0 and min(l[i * 0:k].min(), e) <= ssr[i]: break
            out[i, 0] = s; out[i, 1] = k; out[i, 2] = e; break
    return out


@njit(parallel=True)
def picos(p, pic, at, ent, k, lim):
    """Con velas de 5 minutos cerradas antes de entrar. Hacia el stop y hacia adelante, dentro de lim ATR: suma de prominencias, la mayor, cuántos; velas que ya pasaron; distancia al más cercano. En ATR."""
    m = len(p); out = np.full((m, 10), np.nan)
    for i in prange(m):
        s = ent[i, 0]
        if not np.isfinite(s): continue
        e = ent[i, 2]; nb = int(ent[i, 1]) // 5; H = np.empty(390 + nb); L = np.empty(390 + nb); q = 0
        for d in range(5):
            for z in range(78):
                if np.isfinite(pic[i, d, 0, z]) and np.isfinite(pic[i, d, 1, z]): H[q] = pic[i, d, 0, z]; L[q] = pic[i, d, 1, z]; q += 1
        if q < 200: continue
        for z in range(nb): H[q] = p[i, 1, 5 * z:5 * z + 5].max(); L[q] = p[i, 2, 5 * z:5 * z + 5].min(); q += 1
        a = at[i]
        for w in range(2):                                             # 0 hacia el stop, 1 hacia adelante
            g = -s if w == 0 else s; X = H if g > 0 else -L; Y = L if g > 0 else -H; e0 = e * g; su = 0.; ma = 0.; cu = 0; pa = 0; di = np.nan
            for z in range(q):
                if X[z] >= e0 and Y[z] <= e0 + lim * a: pa += 1
                if z < k or z + k >= q: continue
                x = X[z]
                if not (e0 < x <= e0 + 3 * a): continue
                ok = True
                for y in range(1, k + 1):
                    if X[z - y] >= x or X[z + y] > x: ok = False; break
                if not ok: continue
                dd = (x - e0) / a
                if not dd >= di: di = dd
                if dd <= lim: pr = (x - max(Y[max(0, z - 3 * k):z + 1].min(), Y[z:min(q, z + 3 * k + 1)].min())) / a; su += pr; ma = max(ma, pr); cu += 1
            out[i, 5 * w:5 * w + 5] = np.array([su, ma, cu, pa, di])
    return out


@njit(parallel=True)
def salir(p, v, at, ent, st, ob, estira, vol, sigue, fin):
    """st y ob: distancia al stop y al objetivo en ATR (nan = sin objetivo). estira: sale si avanza eso en 5 minutos. vol: sale con volumen de 5 minutos de tantas veces la media del día, a favor. sigue: k del pico que arrastra el stop. Peor orden dentro de la vela."""
    m = len(p); out = np.full((m, 2), np.nan)
    for i in prange(m):
        s = ent[i, 0]
        if not np.isfinite(s): continue
        o, h, l, c = p[i, 0], p[i, 1], p[i, 2], p[i, 3]; e = ent[i, 2]; j = int(ent[i, 1]); a = at[i]; S = e - s * st[i] * a; O = e + s * ob[i] * a; r = np.nan; mi = 389
        if (s > 0 and l[j] <= S) or (s < 0 and h[j] >= S): out[i, 0] = s * (S / e - 1); out[i, 1] = j; continue
        for q in range(j + 1, fin):
            if (s > 0 and l[q] <= S) or (s < 0 and h[q] >= S): r = min(S, o[q]) if s > 0 else max(S, o[q]); mi = q; break
            if np.isfinite(O) and ((s > 0 and h[q] > O) or (s < 0 and l[q] < O)): r = max(O, o[q]) if s > 0 else min(O, o[q]); mi = q; break
            if q >= j + 5 and q + 1 < fin:
                if estira > 0 and s * (c[q] - c[q - 5]) >= estira * a: r = o[q + 1]; mi = q + 1; break
                if vol > 0 and s * (c[q] - c[q - 5]) > 0 and v[i, q - 4:q + 1].mean() >= vol * v[i, 5:q - 4].mean() and q > 15: r = o[q + 1]; mi = q + 1; break
            if sigue > 0 and q % 5 == 4:
                z = q // 5 - sigue
                if z - sigue >= 0 and 5 * z >= j:
                    ok = True
                    if s > 0:
                        x = l[5 * z:5 * z + 5].min()
                        for y in range(1, sigue + 1):
                            if l[5 * (z - y):5 * (z - y) + 5].min() <= x or l[5 * (z + y):5 * (z + y) + 5].min() < x: ok = False; break
                        if ok and x > S: S = x
                    else:
                        x = h[5 * z:5 * z + 5].max()
                        for y in range(1, sigue + 1):
                            if h[5 * (z - y):5 * (z - y) + 5].max() >= x or h[5 * (z + y):5 * (z + y) + 5].max() > x: ok = False; break
                        if ok and x < S: S = x
        if not np.isfinite(r): r = c[389] if fin >= 390 else o[fin]
        out[i, 0] = s * (r / e - 1); out[i, 1] = mi
    return out


def simular(G, niv="VELA5", modo=0, tarde=0, st=1., ob=np.nan, estira=0., vol=0., sigue=0, fin=390, ult=385, ent=None):
    x = G["x"]; m = len(x)
    if ent is None: A, B, n = niveles(G, niv); ent = entrar(G["p"], G["v"], A, B, n, modo, tarde, x.ssr.to_numpy(), min(ult, 383))
    f = lambda a: np.broadcast_to(np.asarray(a, "f8"), m).copy(); r = salir(G["p"], G["v"], x["at"].to_numpy(), ent, f(st), f(ob), float(estira), float(vol), int(sigue), fin)
    T = pd.DataFrame(dict(lado=ent[:, 0], min=ent[:, 1], r=1e4 * r[:, 0], sale=r[:, 1])); ok = np.isfinite(T.r).to_numpy(); T["mk"] = np.nan; T.loc[ok, "mk"] = T.lado[ok] * 1e4 * (G["spy"][x.cj[ok], 3, T.sale[ok].astype(int)] / G["spy"][x.cj[ok], 0, T["min"][ok].astype(int)] - 1); return T, ent


def t(x): return float(x.mean() / x.std() * len(x) ** .5) if len(x) > 5 and x.std() > 0 else np.nan


def res(G, T, q=None, nom=""):
    """Por día: media de las operaciones del día. bruto, exceso contra el mercado, neto con costo por acción."""
    x = G["x"]; k = np.isfinite(T.r).to_numpy() & (np.ones(len(T), bool) if q is None else np.asarray(q)); g = pd.DataFrame(dict(d=x.dia[k], r=T.r[k], e=T.r[k] - T.mk[k], n=T.r[k] - x.costo[k])); D = g.groupby("d")[["r", "e", "n"]].mean()
    if len(D) < 30: return dict(var=nom, ops=len(g), dias=len(D))
    w = D.index < 20170101; return dict(var=nom, ops=len(g), dias=len(D), bruto=D.r.mean(), t_b=t(D.r), exceso=D.e.mean(), t_e=t(D.e), neto=D.n.mean(), t_n=t(D.n), por_op=g.r.mean(), neto_op=g.n.mean(), sin10=np.sort(D.n)[:-10].mean(), hasta16=D.n[w].mean(), desde17=D.n[~w].mean())
