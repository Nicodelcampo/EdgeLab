"""Seis descartes por costo rehechos a precio de hoy (LECTURA.md). Uso: medir.py. La regla 1 corre el código original de factores_transferibles."""
import re, sys, types
from pathlib import Path
sys.path.insert(0, "/home/user/EdgeLab/docs/research/metales_oportunidades_repo_20261225")
import base as B
from base import np, pd, costos, fut, medio_spread, MICRO, RAIZ, a5_bloque, lru_cache
AQUI = Path(__file__).parent; R = RAIZ / "docs/research"; TK = {s: costos.tick_size(m) for s, m in MICRO.items()}; CIEN = types.SimpleNamespace()
min_ny = lambda h: B.H(h)


# ---------- panel y motor originales, con las rutas y los datos externos (que estas reglas no usan) reemplazados
def original():
    q = (R / "cien_ideas_20261222/motor.py").read_text(encoding="utf-8").replace("np.load(f'm1/{i}.npy')", "_A(i)").replace("np.load(f'm1/{i}_ses.npy')", "_S(i)")
    ns = {}
    @lru_cache(None)
    def F(i):
        from edgelab.sdk.senales import cargar
        M = cargar(i, ("DESC",)); k = np.isfinite(M.O).sum(1) > 400; return np.stack([np.asarray(getattr(M, c))[k].astype("f4") for c in "OHLCV"], 2), np.asarray(M.ses)[k].astype(int)
    ns.update(_A=lambda i: F(i)[0], _S=lambda i: F(i)[1]); ns["__name__"] = "orig"; exec(q.replace("cache=True", "cache=False"), ns); ns["cb"] = lambda X, f: np.full(X.n, np.nan); ns["examen"] = lambda f: np.zeros(len(f), bool); ns["nb"] = __import__("numba")
    p5 = (R / "factores_transferibles_20261223/pan5.py").read_text(encoding="utf-8").replace("from vara import *", "").replace("cache=True", "cache=False"); exec(p5, ns); ns["orbS"] = None
    m = (R / "factores_transferibles_20261223/medir.py").read_text(encoding="utf-8"); exec(re.search(r"def orbS.*?return S,H,L\n", m, re.S).group(0), ns)
    g = (R / "factores_transferibles_20261223/gen.py").read_text(encoding="utf-8").replace("from factores import *;", "").replace("from medir import orbS", ""); g = g[g.index("MK="):g.index("SAL=")]; exec(g, ns); ns["IDX"] = ["ES", "NQ", "YM", "RTY"]; return ns


SEIS = ["orb30", "orb60", "banda1.5", "pull_vwap", "orb5", "vela_volumen"]


def cuatro(ns, i, tarde=0, rot=0):
    z = ns["PN"](i); D = ns["disparos"](i); O = []
    for n in SEIS:
        o = ns["ops"](i, ns["prim"](D[n]), st=.4)
        d, k, L = o.d.to_numpy(int), o.k.to_numpy(int), o.lado.to_numpy(float); a = z.at[:, None]; c6 = np.c_[np.repeat(z.op[:, None], 6, 1), z.c[:, :-6]]
        o["n"] = (z.rv[d, k] > 1.15).astype(int) + ((((z.c - c6) / a)[d, k] * L) > .15) + ((z.ru[d, k] * L) > 1.) + (-z.prg[d] > -.95); o["regla"] = n
        if tarde or rot:
            o = o[o.n == 4]; S = np.zeros_like(z.c); S[o.d, np.minimum(o.k + tarde, 77)] = o.lado; r = ns["ops"](i, S, st=.4, k1=78, rot=rot); r["n"] = 4; r["regla"] = n; o = r
        O.append(o)
    o = pd.concat(O, ignore_index=True); o["sym"] = i; o["u"] = z.at[o.d]; o["px"] = z.X.P[o.d, o.e]; o["hoy"] = float(z.X.P[-1, -1])
    if i in MICRO: o["cp"] = (costos.friccion_rt_ticks(MICRO[i]) - costos.spread_ticks(MICRO[i]) + medio_spread(i, o.e.to_numpy()) + medio_spread(i, o.s.to_numpy())) * TK[i]
    else: o["cp"] = z.X.k
    return o


def cp(s, a, b): return (costos.friccion_rt_ticks(MICRO[s]) - costos.spread_ticks(MICRO[s]) + medio_spread(s, a) + medio_spread(s, b)) * TK[s]
precio = lambda s: pd.Series(fut(s).C[:, 1364], index=fut(s).ses).astype(float)


def guardadas(f, col, s, u, r, a, b, ctrl=None):
    x = pd.read_csv(R / f, compression="gzip"); x = x[(x.bloque == "DESC") & (x.inst == s)]; O = []
    for c, n in ((col, "regla"), (ctrl, "control")):
        if c: y = x[x[c].astype(bool)]; O.append(pd.DataFrame(dict(sym=s, ses=y.ses.astype(int), lado=y.lado, g=y[r], u=y[u], cp=cp(s, B.H(a), B.H(b)), clase=n)))
    o = pd.concat(O); p = precio(s); o["px"] = o.ses.map(p); o["hoy"] = p.iloc[-1]; return o


def etf(s, liq, tarde=0, k=.5):
    p = fut(s); L = B.H(liq); q = lambda m: B.px(p.O, m); a = p.cont & ~p.emp & ~np.r_[False, p.emp[:-1]]; r = (q(L - 65) - B.prev(p, q(L))) / p.u; l = np.where(np.abs(r) > k, np.sign(r), 0); e, x = q(L - 60 + tarde), q(L); g = l * (x - e) / p.u
    ok = a & (l != 0) & np.isfinite(g); return pd.DataFrame(dict(sym=s, ses=p.ses, lado=l, g=g, u=p.u, cp=cp(s, L - 60, L), px=e, hoy=precio(s).iloc[-1]))[ok]


def t(x): return x.mean() / x.std() * len(x) ** .5 if len(x) > 10 and x.std() > 0 else np.nan


def linea(n, o):
    o = o.dropna(subset=["g", "u", "px"]).copy(); o["k"] = o.cp / o.u; o["kh"] = o.k * o.px / o.hoy; w = lambda z, e: z.assign(q=e(z)).groupby("ses").q.mean(); v, r = o[o.ses < 20250101], o[o.ses >= 20250101]
    h = w(v, lambda z: z.g - z.kh); y = h.groupby(h.index // 10000).mean(); b, bt = w(v, lambda z: z.g), w(o, lambda z: z.g); re = w(v, lambda z: z.g - z.k); d2 = w(v, lambda z: z.g - 2 * z.kh); f = lambda x: round(x.mean(), 4)
    ep = {f"real_{a}": f(w(o[(o.ses >= a0) & (o.ses < a1)], lambda z: z.g - z.k)) for a, a0, a1 in (("08_13", 0, 20140101), ("14_19", 20140101, 20200101), ("20_24", 20200101, 20250101), ("25_26", 20250101, 99999999))}
    return dict(corte=n, ops=len(o), ops_viejo=len(v), bruto_op=f(o.g), bruto_viejo=f(b), t_b=round(t(b), 2), neto_real=f(re), t_real=round(t(re), 2), costo_hoy=f(v.kh), NETO_HOY=f(h), t_hoy=round(t(h), 2), anios=f"{(y > 0).sum()}/{len(y)}", hoy_x2=f(d2), t_x2=round(t(d2), 2), sin10=f(h.sort_values().iloc[:-10]), **ep, bruto_25_26=f(w(r, lambda z: z.g)))


if __name__ == "__main__":
    F = []; ns = original(); X = {i: cuatro(ns, i) for i in ("GC", "SI", "HG", "CL")}; A = pd.concat(X.values())
    print("bruto por cantidad de condiciones, 4 materias"); print(A.assign(net=A.g - A.c).groupby("n").agg(ops=("g", "size"), bruto=("g", "mean"), costo=("c", "mean"), neto=("net", "mean")).round(4).to_string()); C = A[A.n == 4]; print(C.groupby("sym").g.agg(["size", "mean"]).round(4).T.to_string())
    M = C[C.sym != "CL"]; F.append(linea("1 cuatro condiciones, GC+SI+HG", M)); F.append(linea("1 una por día y metal", M.sort_values("e").drop_duplicates(["sym", "ses"])))
    for i in X: F.append(linea(f"1 {i}", X[i][X[i].n == 4]))
    F.append(linea("1 placebo: 0 a 2 condiciones, metales", A[(A.sym != "CL") & (A.n <= 2)])); F.append(linea("1 placebo: 3 condiciones, metales", A[(A.sym != "CL") & (A.n == 3)]))
    F.append(linea("1 metales, 5 min tarde", pd.concat([cuatro(ns, i, 1) for i in ("GC", "SI", "HG")]))); F.append(linea("1 placebo: señal en otra sesión", pd.concat([cuatro(ns, i, 0, r) for i in ("GC", "SI", "HG") for r in (37, 101, 223, 347)])))
    o5 = "oro_a5_20261201/OPS_DESC_REP.csv.gz"
    for n, c, a, b in (("2 venta al fix PM, GC", "FIXPM_SESION", "07:00", "10:00"), ("3 venta al fix AM, GC", "FIXAM_SESION", "03:00", "05:30")):
        o = guardadas(o5, c, "GC", "k_P_obj_stop_fin_t", "r_P_obj_stop_fin_t", a, b, "CTRL_" + c); F.append(linea(n, o[o.clase == "regla"])); F.append(linea(n + " (control)", o[o.clase == "control"]))
    for s, h in (("SI", "13:25"), ("GC", "13:30")): F.append(linea(f"4 hacia la liquidación, {s}", etf(s, h))); F.append(linea(f"4 {s}, 5 min tarde", etf(s, h, 5)))
    o = guardadas("flujos_macro_20261119/OPS_DESC_REP.csv.gz", "FM2", "GC", "k_P_obj_stop_fin", "r_P_obj_stop_fin", "10:00", "15:55", "FM2N"); F.append(linea("5 banda ATR (FM2), GC", o[o.clase == "regla"])); F.append(linea("5 FM2, GC (control)", o[o.clase == "control"]))
    r = pd.read_csv(R / "commodities_intradia_20261217/OPS.csv.gz"); r = r[(r.bloque == "DESC") & r.mercado.isin(["SI", "HG"])]; L = []
    for (s, c), y in r.groupby(["mercado", "clase"]): px = y.fecha.map(precio(s)); L.append(pd.DataFrame(dict(sym=s, ses=y.fecha.astype(int), clase=c, g=y.bruto, u=y.unidad_pb / 1e4 * px, cp=cp(s, B.H("08:05"), B.H("14:30")), px=px, hoy=precio(s).iloc[-1])))
    o = pd.concat(L)
    for c in o.clase.unique(): F.append(linea(f"6 relevo de Londres, SI+HG ({c})", o[o.clase == c]))
    F = pd.DataFrame(F); F.to_csv(AQUI / "TABLA.csv", index=False); print(F.to_string(index=False))
