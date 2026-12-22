"""Verificador: reimplementacion propia de REBALANCEO_FIN_MES (cand. 3) y ORO_SIGUE_SESION_CHINA (cand. 4). K68: excluye empalme y la siguiente."""
import json, datetime as dt
from zoneinfo import ZoneInfo
from pathlib import Path
import numpy as np, pandas as pd
from edgelab import costos
from edgelab.research import catalogo_condiciones as CC
A = Path(__file__).parent; rg = np.random.default_rng(7); OUT = {}
MIC = dict(ES="MES", NQ="MNQ", YM="MYM", RTY="M2K", GC="MGC", ZN="ZN")
def mi(h): x = int(h[:2]) * 60 + int(h[3:]); return x - 1440 if x >= 1080 else x
class M:
    def __init__(s, y):
        z = np.load(A / "_c" / f"{y}.npz"); [setattr(s, k, z[k].astype(float) if k in "ohlc" else z[k]) for k in z.files]
        s.n = len(s.ses); s.limpia = s.contigua & ~s.empalme; s.limpia[1:] &= ~s.empalme[:-1]; s.c_ = costos.friccion_rt_puntos(MIC[y]); s.r = np.arange(s.n)
    def p(s, h):                                    # apertura de la vela de 5 min; si falta, hasta 3 velas despues
        j = (np.asarray(mi(h) if isinstance(h, str) else h) + 360) // 5 + np.zeros(s.n, int); v = np.full(s.n, np.nan)
        for q in range(3): v = np.where(np.isfinite(v), v, s.o[s.r, np.minimum(j + q, 271)])
        return v
    def hl(s, a, b):
        x = slice((mi(a) + 360) // 5, (mi(b) + 360) // 5); return pd.DataFrame(s.h[:, x]).max(axis=1).to_numpy(), pd.DataFrame(s.l[:, x]).min(axis=1).to_numpy()
    def atr(s, a, b): h, l = s.hl(a, b); x = np.where(h > l, h - l, np.nan); return pd.Series(x).rolling(20, min_periods=10).mean().shift(1).to_numpy()
    def prev(s, x): y = np.r_[np.nan, np.asarray(x, float)[:-1]]; y[~s.contigua] = np.nan; return y
def sh(m): return round(float(m.mean() / m.std(ddof=1) * 12 ** .5), 2)
def res(x, meses, col="n"):
    d = x.groupby("f")[["b", "n"]].mean(); m = d.n.groupby(d.index // 100).sum().reindex(meses, fill_value=0.); v = np.sort(m.to_numpy()); an = d.n.groupby(d.index // 10000).sum(); a = m[m != 0].to_numpy()
    B = m.to_numpy()[rg.integers(0, len(m), (4000, len(m)))].mean(1)
    return dict(dias=len(d), dm=round(len(d) / len(m), 2), bruto=round(float(x.b.mean()), 3), neto=round(float(x.n.mean()), 3), neto_dia=round(float(d.n.mean()), 3), sh=sh(m), sin3=sh(v[:-3]), sh22=sh(m[m.index > 202200]), sh_pre22=sh(m[m.index < 202200]), p=round(float((B <= 0).mean()), 4), meses_activos=len(a), meses_pos=round(float((a > 0).mean()), 2), anios=f"{(an > 0).sum()}/{len(an)}")
I = ("ES", "NQ", "YM", "RTY"); K = {s: M(s) for s in (*I, "ZN")}; MESES = np.unique(K["ES"].ses // 100)
# IBS10 por sesion, 18:30 -> 15:55
def ibs(k): h, l = k.hl("09:30", "15:55"); return k.prev((k.p("15:55") - l) / (h - l)) < .10
memo = {}
def pos(ses):
    a = np.zeros(len(ses), int); b = a.copy()
    for i, f in enumerate(ses):
        y, m = f // 10000, f // 100 % 100; h = memo.setdefault((y, m), [d.year * 10000 + d.month * 100 + d.day for d in CC._habiles_del_mes(int(y), int(m))]); j = int(np.searchsorted(h, f)); a[i], b[i] = j + 1, len(h) - j
    return a, b
for s in I: k = K[s]; k.u = k.atr("09:30", "15:55"); k.ini, k.fin = pos(k.ses); k.R = (k.p("15:55") - k.p("18:30")) / k.u; k.ok = k.limpia & np.isfinite(k.R); k.ib = ibs(k)
def ret(y):
    k = K[y]; p = k.p("15:55"); r = np.r_[np.nan, p[1:] / p[:-1] - 1]; r[~k.contigua | k.empalme] = np.nan; return pd.Series(r, k.ses)
def zeta(bono=1.):
    d = pd.concat([ret("ES"), ret("ZN")], axis=1, keys=["a", "b"]).dropna(how="all").fillna(0); x = d.a - bono * d.b; me = d.index // 100; g = x.groupby(me).cumsum(); q = x.groupby(me).cumcount() + 1; w = g / q ** .5
    return w / w.rolling(250, min_periods=60).std().shift(1)
def Zp(k, z): v = k.prev(z.reindex(k.ses).to_numpy()); v[np.r_[True, k.ses[1:] // 100 != k.ses[:-1] // 100]] = np.nan; return v
def T(mask, ss=I, mult=1.):
    F = [];
    for s in ss: k = K[s]; e = k.ok & mask(k); F.append(pd.DataFrame(dict(f=k.ses[e], s=s, b=k.R[e], n=(k.R - mult * k.c_ / k.u)[e])))
    return pd.concat(F)
z0 = zeta();
for s in I: K[s].z = Zp(K[s], z0); K[s].zs = Zp(K[s], zeta(0.))
F7 = lambda k: (k.fin <= 7) & (k.ini > 2); R3 = {}
C = T(lambda k: F7(k) & (k.z < -1)); R3["candidato"] = res(C, MESES); R3["por_merc"] = C.groupby("s").n.mean().round(3).to_dict()
R3["costo x2"] = res(T(lambda k: F7(k) & (k.z < -1), mult=2), MESES)
R3["comprado siempre T-7..1"] = res(T(F7), MESES); R3["comprado siempre"] = res(T(lambda k: np.ones(k.n, bool)), MESES); R3["T-7..1 con z>=-1"] = res(T(lambda k: F7(k) & (k.z >= -1)), MESES)
R3["z<-1 resto del mes"] = res(T(lambda k: (k.fin > 7) & (k.ini > 2) & (k.z < -1)), MESES); R3["solo ES en la señal"] = res(T(lambda k: F7(k) & (k.zs < -1)), MESES)
R3["sin IBS10"] = res(T(lambda k: F7(k) & (k.z < -1) & ~k.ib), MESES); R3["IBS10"] = res(T(lambda k: k.ib), MESES)
for th in (-.5, -.75, -1.25, -1.5):
    R3[f"z<{th}"] = res(T(lambda k: F7(k) & (k.z < th)), MESES)
for h in (3, 5, 10, 12): R3[f"T-{h}..1"] = res(T(lambda k: (k.fin <= h) & (k.ini > 2) & (k.z < -1)), MESES)
mm = lambda x: (lambda d: d.groupby(d.index // 100).sum().reindex(MESES, fill_value=0.))(x.groupby("f").n.mean()); c, ib = mm(C), mm(T(lambda k: k.ib)); R3["corr_ibs"] = round(c.corr(ib), 2)
R3["sh_ibs"], R3["sh_mezcla"] = sh(ib), sh(c / c.std() + ib / ib.std()); R3["mayores_meses"] = c.sort_values().iloc[[0, 1, 2, -3, -2, -1]].round(2).to_dict(); R3["por_anio"] = c.groupby(c.index // 10000).sum().round(2).to_dict()
# placebo por mes entero: el estado del mes se toma de otro mes (misma posicion desde el final)
al = pd.concat([pd.DataFrame(dict(f=K[s].ses, fin=K[s].fin, n=np.where(K[s].ok, K[s].R - K[s].c_ / K[s].u, np.nan)))[F7(K[s])] for s in I]).groupby(["f", "fin"]).n.mean().reset_index(); al["m"] = al.f // 100
es = K["ES"]; act = pd.Series(np.where(F7(es), es.z < -1, False), pd.MultiIndex.from_arrays([es.ses // 100, es.fin])); act = act[~act.index.duplicated()]; G = al.pivot_table(index="m", columns="fin", values="n").reindex(MESES); W = act.unstack().reindex(index=MESES, columns=G.columns).fillna(False).to_numpy(bool); g = G.to_numpy()
def st(w): x = np.where(w, g, np.nan); return np.nanmean(x), (lambda v: v.mean() / v.std(ddof=1) * 12 ** .5)(np.nansum(x, 1))
o = st(W); pl = np.array([st(W[rg.permutation(len(W))]) for _ in range(5000)]); R3["placebo_mes_permutado"] = dict(obs=[round(float(v), 3) for v in o], media=pl.mean(0).round(3).tolist(), p_neto=float((pl[:, 0] >= o[0]).mean()), p_sh=float((pl[:, 1] >= o[1]).mean()))
OUT["REBALANCEO"] = R3
# ---- candidato 4
k = M("GC"); NY, SH = ZoneInfo("America/New_York"), ZoneInfo("Asia/Shanghai"); MG = np.unique(k.ses // 100)
def tz(f, h): d = dt.datetime(f // 10000, f // 100 % 100, f % 100, h, tzinfo=SH).astimezone(NY); x = d.hour * 60 + d.minute; return x - 1440 if x >= 1080 else x
TT = np.array([tz(int(f), 15) for f in k.ses]); U = k.atr("18:00", "16:40")
def oro(t, th, stop=.75, sal="16:30", lado=None, d=5, cost=None, ini="19:00"):
    x = (k.p(t) - k.p(ini)) / U; s = np.where(np.abs(x) > th, np.sign(x), 0) if lado is None else lado; e, y = k.p(t + d), k.p(sal); u = stop * U; je = (np.asarray(t) + d + 360) // 5 + np.zeros(k.n, int); jx = (mi(sal) + 360) // 5; ok = k.limpia & np.isfinite(x) & np.isfinite(e) & np.isfinite(y) & (U > 0) & (s != 0); F = []
    for i in np.flatnonzero(ok):
        r = None
        for j in range(je[i], jx):
            if not np.isfinite(k.o[i, j]): continue
            if j > je[i] and s[i] * (k.o[i, j] - e[i]) <= -u[i]: r = s[i] * (k.o[i, j] - e[i]); break
            if (e[i] - k.l[i, j] if s[i] > 0 else k.h[i, j] - e[i]) >= u[i]: r = -u[i]; break
        if r is None: r = s[i] * (y[i] - e[i])
        F.append((k.ses[i], s[i], r / u[i], (r - (cost or k.c_)) / u[i], TT[i]))
    return pd.DataFrame(F, columns=["f", "l", "b", "n", "t"])
R4 = {}; X = oro(TT, .3); R4["candidato"] = res(X, MG); R4["compra/venta"] = X.groupby("l").n.agg(["size", "mean", "sum"]).round(3).to_dict("index"); R4["invierno(120)/verano(180)"] = X.groupby("t").n.agg(["size", "mean", "sum"]).round(3).to_dict("index"); R4["por_anio"] = X.groupby(X.f // 10000).n.sum().round(2).to_dict()
R4["costo madrugada real +0,045pt"] = res(oro(TT, .3, cost=k.c_ + .045), MG); R4["costo adverso"] = res(oro(TT, .3, cost=costos.friccion_rt_puntos("MGC", "adverso")), MG)
for th in (.2, .25, .35, .4): R4[f"umbral {th}"] = res(oro(TT, th), MG)
for nm, t in (("fijo 01:00", 60), ("fijo 02:00", 120), ("fijo 03:00", 180), ("fijo 04:00", 240), ("T-60", TT - 60), ("T+60", TT + 60)): R4[f"corte {nm}"] = res(oro(np.zeros(k.n, int) + t, .3), MG)
R4["sin stop (stop 9)"] = res(oro(TT, .3, stop=9.), MG)
s0 = np.where(np.abs((k.p(TT) - k.p("19:00")) / U) > .3, np.sign(k.p(TT) - k.p("19:00")), 0); pl = []
Lg, Sh_ = oro(TT, 0, lado=np.ones(k.n)), oro(TT, 0, lado=-np.ones(k.n)); a, b = Lg.set_index("f").n, Sh_.set_index("f").n; sg = pd.Series(s0, k.ses).reindex(a.index).to_numpy(); mes = np.asarray(a.index // 100)
def shs(sg): v = np.where(sg > 0, a, np.where(sg < 0, b, 0)); m = pd.Series(v).groupby(mes).sum().reindex(MG, fill_value=0.); return v[sg != 0].mean(), sh(m)
o = shs(sg); pc = np.array([shs(np.roll(sg, int(q))) for q in rg.integers(20, len(sg) - 20, 2000)]); q = np.flatnonzero(sg != 0); pp = []
for _ in range(2000): w = sg.copy(); w[q] = w[rg.permutation(q)]; pp.append(shs(w))
pp = np.array(pp); R4["placebo"] = dict(obs=[float(v) for v in o], corrido=[pc.mean(0).round(3).tolist(), float((pc[:, 0] >= o[0]).mean()), float((pc[:, 1] >= o[1]).mean())], lados_permutados=[pp.mean(0).round(3).tolist(), float((pp[:, 0] >= o[0]).mean())])
xm, ig = mm(X).reindex(MG, fill_value=0.), ib.reindex(MG, fill_value=0.); xm = X.groupby(X.f // 100).n.sum().reindex(MG, fill_value=0.); mz = xm / xm.std() + ig / ig.std(); ix = rg.integers(0, len(MG), (4000, len(MG))); f = lambda v: v.to_numpy()[ix].mean(1) / v.to_numpy()[ix].std(1)
R4["ibs"] = dict(corr=round(xm.corr(ig), 2), sh_ibs=sh(ig), sh_mezcla=sh(mz), p_no_mejora=float((f(mz) <= f(ig)).mean())); OUT["ORO"] = R4
(A / "v_fut.json").write_text(json.dumps(OUT, indent=1, default=str), encoding="utf-8")
for n, R in OUT.items():
    print("==", n)
    for q, v in R.items(): print(q, v)
# ---- nulo de seleccion del rebalanceo: maximo sobre umbral x ventana con el estado de meses permutado
ex = lambda x: (x.b.mean(), x.n.mean()); GG, WW = {}, []
alt = pd.concat([pd.DataFrame(dict(f=K[s].ses, fin=K[s].fin, n=np.where(K[s].ok & (K[s].ini > 2), K[s].R - K[s].c_ / K[s].u, np.nan))) for s in I]).groupby(["f", "fin"]).n.mean().reset_index(); alt["m"] = alt.f // 100; g = alt.pivot_table(index="m", columns="fin", values="n").reindex(MESES)
zz = pd.Series(es.z, pd.MultiIndex.from_arrays([es.ses // 100, es.fin])); zz = zz[~zz.index.duplicated()].unstack().reindex(index=MESES, columns=g.columns).to_numpy(); g = g.to_numpy(); fi = np.arange(1, g.shape[1] + 1)
def mx(zz): return np.array([(lambda v: v.mean() / v.std(ddof=1) * 12 ** .5)(np.nansum(np.where((s * zz > t) & (fi <= h), g, np.nan), 1)) for s in (1, -1) for t in (0., .5, 1.) for h in (3, 5, 7, 12)])
ob = mx(zz); nu = np.array([mx(zz[rg.permutation(len(zz))]).max() for _ in range(2000)]); print("nulo seleccion 24 celdas (compra tras rezago o tras ventaja)", round(ob.max(), 2), np.quantile(nu, [.5, .95]).round(2), float((nu >= 1.02).mean()))
f1, f2 = T(lambda k: F7(k) & (k.z < -1)), T(lambda k: (k.fin > 7) & (k.ini > 2) & (k.z < -1)); a, b = (x.groupby("f").n.mean() for x in (f1, f2)); a, b = (x.groupby(x.index // 100).agg(["sum", "size"]).reindex(MESES, fill_value=0) for x in (a, b)); j = rg.integers(0, len(MESES), (4000, len(MESES)))
q = lambda x: x["sum"].to_numpy()[j].sum(1) / x["size"].to_numpy()[j].sum(1); print("p fin de mes no supera al resto con la misma señal", float((q(a) <= q(b)).mean()), "meses activos 2022+", int((a["size"][a.index > 202200] > 0).sum()), a["sum"][a["size"] > 0].round(2).to_dict())
