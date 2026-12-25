"""Señales congeladas y sus seis ejecuciones. Cada función devuelve {variante: tabla por señal}; una señal no llenada o salteada queda con pts 0 y lleno False.

Columnas: id, sym, ses, u (rango medio previo, por tramo), px, pts (bruto en puntos), cp (costo en puntos), lleno. Límite: se llena si una vela posterior pasa el nivel
por `tk` ticks o más, al precio del nivel. Los paneles son copias ya filtradas a DESC (futuros m1nt8, última operación)."""
import importlib.util, json, os, sys, warnings
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
RAIZ = Path("/home/user/EdgeLab"); R = RAIZ / "docs/research"; AQUI = R / "ejecucion_limite_20261225"
TMP = Path("/tmp/claude-0/-home-user-EdgeLab/c1d99ed7-90f8-5ca5-8a93-7e5ff1aefe21/scratchpad"); sys.path.insert(0, str(RAIZ))
from edgelab import costos
from edgelab.holdout import a5_bloque


def _mod(nombre, ruta):
    s = importlib.util.spec_from_file_location(nombre, ruta); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m


MOT, ORB = _mod("mot_metales", R / "metales_reapertura_maximizar_20261225/motor.py"), _mod("mot_orb", R / "orb_canasta_20261224/motor.py")
L2 = json.loads((R / "spread_no_equity_20261217/RESULTADO_LOTE2.json").read_text())["instrumentos"]
MIC = dict(GC="MGC", SI="SIL", HG="MHG", NQ="MNQ", ES="MES")
USD = dict(GC=10., SI=1000., HG=2500., NQ=2., ES=5.)                      # USD por punto de un micro
PX_HOY = {}


def spread(c, m):
    """Spread en ticks del contrato `c` al minuto m contado desde las 18:00 de Nueva York."""
    m = np.asarray(m)
    if c in ("MGC", "GC"): return np.select([m < 5, m < 15, m < 30, m < 360], [11.7, 6.82, 4.6, 3.97], 3.17) * (1 if c == "MGC" else costos.spread_ticks("GC") / costos.spread_ticks("MGC"))
    if c in ("SI", "SIL", "HG", "MHG", "6J"):
        h = {int(k): v["media"] for k, v in L2[c]["por_hora_ct"].items()}; return np.array([h.get((17 + i) % 24, 3.) for i in range(24)])[np.clip(m // 60, 0, 23)]
    return np.full(m.shape, costos.spread_ticks(c))


def pata(c, m, limite):
    """Costo en puntos de una pata: media comisión, y a mercado además medio spread y un tick."""
    return (costos.comision_rt_usd(c) / costos.tick_value_usd(c) / 2 + np.where(limite, 0., spread(c, m) / 2 + 1)) * costos.tick_size(c)


def unidad(r, ses):
    """Media de los 20 rangos previos sin cruzar huecos de más de 5 días."""
    g = (pd.Series(pd.to_datetime(ses.astype(str))).diff() > pd.Timedelta(days=5)).cumsum().to_numpy(); return pd.Series(r).groupby(g).transform(lambda x: x.rolling(20, min_periods=10).mean().shift(1)).to_numpy()


def tabla(sym, ses, u, px, pts, cp, lleno, id_=None):
    lleno = np.asarray(lleno, bool); return pd.DataFrame(dict(id=ses if id_ is None else id_, sym=sym, ses=ses, u=u, px=px, pts=np.where(lleno, pts, 0.), cp=np.where(lleno, cp, 0.), lleno=lleno))


# ---------------------------------------------------------------- metales
def metal(s):
    p = MOT.futuro(s); p.u = unidad(p.rango, p.ses); PX_HOY[s] = float(p.F[-1, 1379]); return p


def metales(k, tk=1, placebo=False, atraso=0, estricto=False):
    ref, ini, fin = (120, 121, 235) if placebo else (5, 6, 120); V = {i: [] for i in range(7)}
    for s in ("GC", "SI", "HG"):
        p, c, g = metal(s), MIC[s], s; T = costos.tick_size(c); n = np.arange(p.n); p0 = MOT.px(p.O, ref)[0]
        def sale(m, lim=False):
            ex, me = MOT.px(p.O, m); q = np.zeros(p.n, bool)
            return ex, me, q
        j, l = MOT.cruza(p, p0, k * p.u, ini, fin); ent, me = MOT.px(p.O, np.where(l != 0, np.minimum(j + 1 + atraso, 1379), 0)); ex, ms = MOT.px(p.O, 480)
        ok = (l != 0) & np.isfinite(ent) & np.isfinite(ex) & (p.u > 0) & ~p.emp; id_ = np.array([f"{s}{x}" for x in p.ses])
        def orden(dist):
            jl, ll = MOT.cruza(p, p0, dist + tk * T - 1e-9, ini + atraso, fin)
            if estricto:                                                       # el aviso es el cruce: sólo vale una vela posterior al cruce, en el mismo nivel
                jl, ll = np.full(p.n, -1), np.zeros(p.n, int)
                for a in n[ok]:
                    niv = p0[a] - l[a] * dist[a]; w = p.L[a, j[a] + 1:fin] <= niv - tk * T if l[a] > 0 else p.H[a, j[a] + 1:fin] >= niv + tk * T
                    if w.any(): jl[a], ll[a] = j[a] + 1 + w.argmax(), l[a]
            return jl, ll, p0 - ll * dist
        def arma(l_, e_, m_, x_, xm_, c_, lim_e, lim_x): return tabla(s, p.ses, p.u, p0, l_ * (x_ - e_), pata(c_, np.maximum(m_, 0), lim_e) + pata(c_, xm_, lim_x), (l_ != 0) & np.isfinite(e_) & np.isfinite(x_), id_)[ok]
        V[0].append(arma(l, ent, me, ex, ms, c, False, False)); j1, l1, e1 = orden(k * p.u); j2, l2, e2 = orden((k + .05) * p.u)
        a, _ = MOT.px(p.O, 450); W = slice(451, 480); toca = np.where(l1 > 0, np.nanmax(np.nan_to_num(p.H[:, W], nan=-9e9), 1) >= a + tk * T, np.nanmin(np.nan_to_num(p.L[:, W], nan=9e9), 1) <= a - tk * T) & np.isfinite(a)
        ex3, m3 = MOT.px(p.O, 540)
        V[1].append(arma(l1, e1, j1, ex, ms, c, True, False)); V[2].append(arma(l2, e2, j2, ex, ms, c, True, False)); V[3].append(arma(l1, e1, j1, np.where(toca, a, ex), ms, c, True, toca))
        V[4].append(arma(l1, e1, j1, ex3, m3, c, True, False)); V[5].append(arma(l1, e1, j1, ex, ms, g, True, False)); V[6].append(V[1][-1].copy())
    return {i: pd.concat(x, ignore_index=True) for i, x in V.items()}


# ---------------------------------------------------------------- ORB NQ
AP, FIN = 930, 1315


def camina(x, r0, p, s, st, lv):
    """Igual que la regla congelada, desde un llenado en el minuto r0 al precio p. Devuelve (puntos, minuto de salida)."""
    niv, u = p - s * st, p
    for r in range(r0, FIN):
        o, hi, lo, ci = x[r, :4]
        if ci != ci: continue
        j = (r - AP) // 5 - 1
        if r > r0 and (r - AP) % 5 == 0 and j >= 1 and lv[j] == -s and lv[j - 1] == -s: return s * (o - p), r
        if (lo <= niv) if s > 0 else (hi >= niv): return s * ((niv if r == r0 or s * (o - niv) > 0 else o) - p), r
        u = ci
    return s * (u - p), FIN


def llena(x, a, b, niv, s, tk, T, lv=None):
    """Primer minuto en [a, b) que pasa el nivel de una orden límite de lado s; se cancela si el VWAP ya pide salir."""
    for r in range(a, min(b, len(x))):
        o, hi, lo, ci = x[r, :4]
        if lv is not None and r > a and (r - AP) % 5 == 0:
            j = (r - AP) // 5 - 1
            if lv[j] == -s and lv[j - 1] == -s: return -1
        if ci == ci and ((lo <= niv - tk * T + 1e-9) if s > 0 else (hi >= niv + tk * T - 1e-9)): return r
    return -1


def dias(sym): return pd.read_pickle(TMP / f"orbA/dias_{sym}.pkl"), np.load(TMP / f"orbA/min_{sym}.npy", mmap_mode="r")


def orb(tk=1, placebo=False, atraso=0, desde=20080101):
    S, A = dias("NQ"); T = .25; PX_HOY["NQ"] = float(S.px.iloc[-1]); F = []
    for d in np.flatnonzero((S.fe >= desde) & (S.atr > 0)):
        x = np.asarray(A[d]); q = S.iloc[d]; c, h, l, lv = ORB.dia5(x, AP, 78); st = .4 * q.atr
        for n in (3, 12):
            f = np.flatnonzero((c[n:] > h[:n].max()) | (c[n:] < l[:n].min()))
            if not len(f) or f[0] + n >= 66: continue
            k = f[0] + n; s = 1 if c[k] > h[:n].max() else -1; m = AP + 5 * (k + 1); ctx = int(q.ayer) + int(q.calma) + int(s * q.noche > .1)
            if not np.isfinite(x[m, 3]) or (ctx >= 2) == placebo: continue
            m0 = m + atraso; m0 = m if not np.isfinite(x[m0, 0]) else m0; e0 = x[m0, 0]; g0, r0 = camina(x, m0, e0, s, st, lv); o = dict(fecha=int(q.fe), n=n, m=m, s=s, fin=r0, u=q.atr, px=e0, g0=g0)
            for z, (dist, vida) in ((1, (0., 5)), (2, (.02, 15))):
                niv = round((c[k] - s * dist * q.atr) / T) * T; r = llena(x, m0, m + vida, niv, s, tk, T, lv); o[f"r{z}"], o[f"g{z}"] = r, camina(x, r, niv, s, st, lv)[0] if r >= 0 else 0.
            o["g3"], o["pas"] = g0, False
            if r0 > 1305 and np.isfinite(x[1305, 0]):
                r = llena(x, 1306, min(r0, FIN), x[1305, 0], -s, tk, T)
                if r >= 0: o["g3"], o["pas"] = s * (x[1305, 0] - e0), True
            F.append(o)
    F = pd.DataFrame(F).sort_values(["fecha", "m", "n"], kind="stable"); F = F[~(F.m < F.groupby("fecha").fin.shift(1))]; f, u = F.fecha.to_numpy(), F.u.to_numpy(); id_ = F.fecha.astype(str) + "_" + F.n.astype(str); m = F.m.to_numpy()
    def tb(g, c, le, lx, ll): return tabla("NQ", f, u, F.px.to_numpy(), g, pata(c, m, le) + pata(c, m, lx), ll, id_.to_numpy())
    si = np.ones(len(F), bool); r1, r2 = (F.r1 >= 0).to_numpy(), (F.r2 >= 0).to_numpy()
    return {0: tb(F.g0, "MNQ", False, False, si), 1: tb(F.g1, "MNQ", True, False, r1), 2: tb(F.g2, "MNQ", True, False, r2), 3: tb(F.g3, "MNQ", False, F.pas.to_numpy(), si), 4: tb(F.g0, "NQ", False, False, si), 5: tb(F.g1, "NQ", True, False, r1), 6: tb(F.g0, "MNQ", False, False, si)}


# ---------------------------------------------------------------- V con contexto: operaciones ya guardadas, sin recalcular la señal
def v_guardadas(sym):
    """fecha, minuto de entrada desde las 18:00, puntos brutos y minuto de salida (en ES se deduce del precio de salida).
    La hora guardada es el final del minuto; acá se pasa al inicio, como los paneles (en NQ coincide el 100 % de los precios de entrada)."""
    B = R / "m1_largo_20261117"
    if sym == "NQ":
        d = pd.read_csv(B / "CARTERA_Lucid50K_fabrica_NQ.csv.gz"); d = d[d.module == "V"]; a, z = d.entry_time_utc.to_numpy(), d.exit_time_utc.to_numpy(); g = d.pnl_pts.to_numpy(float); pe = d.entry_price.to_numpy(float); salida = d.exit_name.to_numpy(str)
    else:
        d = pd.read_csv(B / f"FS_OPS_{sym}.csv.gz"); d = d[d.modulo == "V"]; a = d.t.to_numpy() * 10 ** 9; z = np.full(len(d), -1); g = (d.side * 0 + d.neto + costos.friccion_rt_puntos(sym)).to_numpy(float); pe = np.full(len(d), np.nan); salida = d.salida.to_numpy(str)
    ny = lambda t: (pd.to_datetime(t, utc=True).tz_convert("America/New_York").tz_localize(None) + pd.Timedelta(hours=6)); q = ny(a); w = ny(z)
    o = pd.DataFrame(dict(fecha=q.strftime("%Y%m%d").astype(int), m=q.hour * 60 + q.minute - 1, fin=np.where(z > 0, w.hour * 60 + w.minute - 1, -1), g=g, pe=pe, s=d.side.to_numpy(), salida=salida)); return o[[a5_bloque(int(x)) == "DESC" for x in o.fecha]].reset_index(drop=True)


def v(tk=1, placebo=False, atraso=0, detalle=False):
    V = {i: [] for i in range(7)}; T = .25; info = {}
    for sym in ("NQ", "ES"):
        S, A = dias(sym); pos = {int(f): i for i, f in enumerate(S.fe)}; F = []; PX_HOY[sym] = float(S.px.iloc[-1]); sin = mal = 0; errf = []
        for o in v_guardadas(sym).itertuples():
            d = pos.get(int(o.fecha))
            if d is None or o.m < AP: sin += 1; continue
            q = S.iloc[d]; ctx = int(q.ayer) + int(q.calma) + int(o.s * q.noche > .1)
            if not q.atr > 0 or (ctx >= 2) == placebo or o.fecha < 20080101: continue
            x = np.asarray(A[d], float); e = x[o.m, 0]
            if not np.isfinite(e): sin += 1; continue
            if o.pe == o.pe and abs(o.pe - e) > .51 * T: mal += 1
            pf = e + o.s * o.g; w = np.arange(o.m + 5, 1380, 5); c = np.flatnonzero(np.abs(x[w, 0] - pf) < .51 * T); fe = w[c[0]] if len(c) else o.m + 60; fin = o.fin if o.fin >= 0 else fe
            if o.fin >= 0 and "STOP" not in o.salida: errf.append(fe - o.fin)
            r_ = dict(fecha=o.fecha, m=o.m, u=q.atr, px=e, g0=o.g, fin=fin, pas=False, g3=o.g); m0 = o.m + atraso
            if atraso and np.isfinite(x[m0, 0]) and fin > m0: r_["g0"] = r_["g3"] = o.s * (pf - x[m0, 0])
            for z, (dist, vida) in ((1, (0., 5)), (2, (.02, 15))):
                niv = round((e - o.s * dist * q.atr) / T) * T; r = llena(x, m0, min(o.m + vida, max(fin, o.m + 1)), niv, o.s, tk, T); r_[f"r{z}"], r_[f"g{z}"] = r, o.s * (pf - niv)
            if "STOP" not in o.salida and fin + 5 < 1370:
                r = llena(x, fin, fin + 5, pf, -o.s, tk, T); r_["pas"] = r >= 0
                if r < 0 and np.isfinite(x[fin + 5, 0]): r_["g3"] = r_["g3"] + o.s * (x[fin + 5, 0] - pf)
            F.append(r_)
        F = pd.DataFrame(F); f, u, m = F.fecha.to_numpy(), F.u.to_numpy(), F.m.to_numpy(); id_ = np.array([f"{sym}{a}_{b}" for a, b in zip(f, m)]); mic = MIC[sym]; si = np.ones(len(F), bool); info[sym] = dict(n=len(F), sin_dato=sin, precio_distinto=mal, salida_deducida_error_mediano=float(np.median(np.abs(errf))) if errf else None, salida_deducida_exacta=float(np.mean(np.array(errf) == 0)) if errf else None)
        def tb(g, c, le, lx, ll): return tabla(sym, f, u, F.px.to_numpy(), g, pata(c, m, le) + pata(c, m, lx), ll, id_)
        r1, r2 = (F.r1 >= 0).to_numpy(), (F.r2 >= 0).to_numpy()
        for i, t in enumerate((tb(F.g0, mic, False, False, si), tb(F.g1, mic, True, False, r1), tb(F.g2, mic, True, False, r2), tb(F.g3, mic, False, F.pas.to_numpy(), si), tb(F.g0, sym, False, False, si), tb(F.g1, sym, True, False, r1), tb(F.g0, mic, False, False, si))): V[i].append(t)
    if detalle: print("control de V:", json.dumps(info))
    return {i: pd.concat(x, ignore_index=True) for i, x in V.items()}


# ---------------------------------------------------------------- yen (USDJPY de HistData, sólo aperturas; costo del 6J)
def _hora(ses, tz, h, mi):
    q = pd.to_datetime(ses.astype(str)); t = (q + pd.Timedelta(hours=h, minutes=mi)).tz_localize(tz).tz_convert("America/New_York").tz_localize(None); return ((t - q) / pd.Timedelta(minutes=1)).to_numpy().astype(int) + 360


def spread_contado():
    """Spread medio de USDJPY en Dukascopy (yenes) a las 09:55 de Tokio y a las 02:00 NY, sólo días DESC de 2023 en adelante."""
    f = AQUI / "SPREAD_USDJPY.json"
    if f.exists(): return json.loads(f.read_text())
    d = pd.read_parquet(RAIZ / "data/dukascopy_m1/USDJPY_m1.parquet", columns=["time_utc_ns", "bid_open", "ask_open"]); t = pd.to_datetime(d.time_utc_ns.to_numpy(), utc=True); tk = t.tz_convert("Asia/Tokyo"); ny = t.tz_convert("America/New_York")
    a = (tk.hour == 9) & (tk.minute >= 54) & (tk.minute <= 57); b = (ny.hour == 2) & (ny.minute <= 2); k = a | b; d, a, t = d[k], a[k], ny[k]; q = np.array([a5_bloque(int(x)) == "DESC" for x in (t.tz_localize(None) + pd.Timedelta(hours=6)).strftime("%Y%m%d")]); s = (d.ask_open - d.bid_open).to_numpy()
    r = dict(entrada=float(s[a & q].mean()), salida=float(s[~a & q].mean()), n=int(q.sum())); f.write_text(json.dumps(r)); return r


def yen(tk=1, placebo=False, atraso=0):
    z = np.load(TMP / "n3/panel2/usdjpy.npz"); ses, P = z["ses"], z["P"].astype(float); u = unidad(z["r"], ses); q = pd.to_datetime(ses.astype(str)); H = set()
    for m in pd.period_range(q[0], q[-1], freq="M"):
        for f in (pd.Timestamp(m.year, m.month, 25), m.to_timestamp("M").normalize()): H.add(f - pd.Timedelta(days=max(0, f.dayofweek - 4)))
    k = np.array([(x in H) != placebo for x in q]); i = np.arange(len(ses)); t0 = _hora(ses, "Asia/Tokyo", 9, 55); en, me = MOT.px(P, t0 + atraso); a, _ = MOT.px(P, t0); ex, _ = MOT.px(P, 480); b, _ = MOT.px(P, 450); T = costos.tick_size("6J") * a ** 2; PX_HOY["6J"] = float(1 / a[np.isfinite(a)][-1])
    def ll(niv, n):
        Q = np.column_stack([P[i, t0 + atraso + j] for j in range(1, n + 1)]); return (np.nan_to_num(Q, nan=-9e9) >= (niv + tk * T)[:, None]).any(1)
    l1, l2 = ll(a, 10), ll(a + .02 * u, 30); toca = (np.nan_to_num(P[:, 451:480], nan=9e9) <= (b - tk * T)[:, None]).any(1); ok = k & np.isfinite(en) & np.isfinite(ex) & np.isfinite(b) & (u > 0); f = a ** 2; ec, sc = np.full(len(ses), 110), np.full(len(ses), 480); xl = np.where(toca, b, ex); sp = spread_contado(); si = np.ones(len(ses), bool)
    def tb(e, x, le, lx, l, c=None): return tabla("6J", ses, u, a, e - x, (pata("6J", ec, le) + pata("6J", sc, lx)) * f if c is None else c, l)[ok]
    return {0: tb(en, ex, False, False, si), 1: tb(a, ex, True, False, l1), 2: tb(a + .02 * u, ex, True, False, l2), 3: tb(a, xl, True, toca, l1), 4: tb(en, xl, False, toca, si), 5: tb(en, ex, False, False, si, (sp["entrada"] + sp["salida"]) / 2 + 2 * T), 6: tb(en, ex, False, False, si)}


# ---------------------------------------------------------------- subasta de Londres
def subasta(tk=1, placebo=False, atraso=0):
    p = metal("GC"); T = .1; src = (R / "metales_literatura_20261225/a_subasta.py").read_text(); fer = set(src.split('"')[src.split('"').index(next(x for x in src.split('"') if x.startswith("2008-03-24")))].split())
    q = pd.to_datetime(p.ses.astype(str)); hab = np.array([x.strftime("%Y-%m-%d") not in fer for x in q]); t0 = _hora(p.ses, "Europe/London", 9 if placebo else 10, 25); i = np.arange(p.n)
    e, _ = MOT.px(p.O, t0 + atraso); a5, _ = MOT.px(p.O, t0); a, _ = MOT.px(p.O, t0 - 10); x, _ = MOT.px(p.O, t0 + 6); x41, _ = MOT.px(p.O, t0 + 16); ok = hab & np.isfinite(e) & np.isfinite(x) & np.isfinite(a) & np.isfinite(x41) & (p.u > 0) & ~p.emp
    alto = lambda j0, j1: np.nanmax(np.column_stack([np.nan_to_num(p.H[i, t0 + j], nan=-9e9) for j in range(j0, j1 + 1)]), 1); bajo = lambda j0, j1: np.nanmin(np.column_stack([np.nan_to_num(p.L[i, t0 + j], nan=9e9) for j in range(j0, j1 + 1)]), 1)
    l1, l2 = alto(1 + atraso, 3) >= a5 + tk * T - 1e-9, alto(-9 + atraso, -1) >= a + tk * T - 1e-9; toca = bajo(7, 16) <= x - tk * T + 1e-9; x3 = np.where(toca, x, x41); si = np.ones(p.n, bool)
    def tb(en, sa, c, le, lx, l): return tabla("GC", p.ses, p.u, e, en - sa, pata(c, t0, le) + pata(c, t0, lx), l)[ok]
    return {0: tb(e, x, "MGC", False, False, si), 1: tb(a5, x, "MGC", True, False, l1), 2: tb(a, x, "MGC", True, False, l2), 3: tb(a, x3, "MGC", True, toca, l2), 4: tb(e, x, "GC", False, False, si), 5: tb(a, x, "GC", True, False, l2), 6: tb(e, x, "MGC", False, False, si)}


PISTAS = {"metales 0,2": lambda **k: metales(.2, **k), "metales 0,3": lambda **k: metales(.3, **k), "ORB NQ": orb, "V NQ+ES": v, "yen": yen, "subasta oro": subasta}
SEIS_SOBRE = {"metales 0,2": 1, "metales 0,3": 1}                             # variante que se saltea en la sexta; en las demás, la base


def usd(d):
    """USD por micro (yen: por contrato de 6J; no hay micro con costo medido)."""
    m = d.sym.map(USD).to_numpy(float); return np.where(d.sym == "6J", 12.5e6 / d.px ** 2, m)


def hoy(d): return np.where(d.sym == "6J", 1., d.px / d.sym.map(lambda s: PX_HOY.get(s, 1.)))       # escala del costo a precio de hoy


def saltea(V, base, clave):
    """Sexta variante: se saltea si el costo previsto supera el bruto medio en años impares de la regla que se opera."""
    b = V[base]; a = (b.ses // 10000) % 2 == 1; l = b.lleno; corte = float((b.pts / b.u)[a & l].mean()); d = V[6]; prev = V[base].cp.where(l, np.nan) / b.u; s = (prev > corte).to_numpy(); d = d.copy(); d["salteada"] = s; d.loc[s, ["pts", "cp"]] = 0.; d.loc[s, "lleno"] = False; V[6] = d; return corte, int(s.sum())
