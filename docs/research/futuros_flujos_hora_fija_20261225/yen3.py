"""Vuelta del fix de Tokio en días de pago: (a) por tipo de día en impares, pares y 2021+; (b) con compra y venta reales de Dukascopy 2023-2026 (otra fuente), costo de contado."""
import warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
from flujos import *
from yen2 import pagos, reg
pd.set_option("display.width", 230); out = []; p = panel("usdjpy"); an = p.ses // 10000
G = [("impares hasta 2019", (an % 2 == 1) & (an <= 2019)), ("pares hasta 2020", (an % 2 == 0) & (an <= 2020)), ("2021-2025", an >= 2021)]
print("Bruto (t) neto con costo de 6J, por tipo de día")
for n, k in [(str(a), pagos(p, (a,), False)) for a in (5, 10, 15, 20, 25)] + [("último", pagos(p, (), True)), ("25 y último", pagos(p, (25,), True)), ("5 a 20", pagos(p, (5, 10, 15, 20), False)), ("resto", ~pagos(p))]:
    f = [];
    for g, m in G: r = med(reg(p, k=k & m), n); f.append(f"{g}: {r['bruto']:+.3f} ({r['tb']:+.1f}) neto {r['neto']:+.3f}"); out.append(dict(r, regla=f"{n} | {g}"))
    print(f"{n:12s}", " | ".join(f))
# (b) Dukascopy con bid y ask
D = []
for f in ("USDJPY_m1",):
    x = pd.read_parquet(f"/home/user/EdgeLab/data/dukascopy_m1/{f}.parquet", columns=["time_utc_ns", "bid_open", "ask_open"]); loc = pd.to_datetime(x.time_utc_ns, utc=True).dt.tz_convert("America/New_York").dt.tz_localize(None)
    dia = (loc + pd.Timedelta(hours=6)).dt.normalize(); x["ses"] = dia.dt.strftime("%Y%m%d").astype(int); x["m"] = ((loc - dia) / pd.Timedelta(minutes=1)).astype(int); ok = {s: a5_bloque(int(s)) == "DESC" for s in x.ses.unique()}; x = x[x.ses.map(ok) & x.m.between(M0, M0 + NM - 1)]
ses, i = np.unique(x.ses, return_inverse=True); B = np.full((len(ses), NM), np.nan); A = B.copy(); B[i, x.m - M0] = x.bid_open; A[i, x.m - M0] = x.ask_open; bien = np.isfinite(B).sum(1) > 300; ses, A, B = ses[bien], A[bien], B[bien]
from flujos import _unidad
r_, u = _unidad((A + B) / 2); qb = Panel("usdjpy", ses, B, u, np.zeros(len(ses), bool), None); qa = Panel("usdjpy", ses, A, u, qb.mala, None)
k = np.intersect1d(ses, p.ses); a1 = pd.Series(qb.mv(120, 600), ses).reindex(k); a2 = pd.Series(p.mv(120, 600), p.ses).reindex(k); ms = k // 100 % 100
print("Dukascopy", len(ses), ses[0], ses[-1], "correlación con histdata invierno/verano", round(a1[np.isin(ms, [1, 2, 12])].corr(a2[np.isin(ms, [1, 2, 12])]), 3), round(a1[np.isin(ms, [5, 6, 7, 8])].corr(a2[np.isin(ms, [5, 6, 7, 8])]), 3))
fx = qb.hora("Asia/Tokyo", 9, 55); com = 0.00007                                         # comisión y deslizamiento de contado: 0,7 pb ida y vuelta, supuesto declarado
sp = lambda m: np.nanmedian((qa.px(m) - qb.px(m)) * 100); print("spread mediano en pips: 09:55 Tokio", round(sp(fx), 2), "| 02:00 NY", round(sp(120), 2), "| 0,7 pb =", round(np.nanmedian(qb.px(480, 60)) * com * 100, 2), "pips | rango medio", round(np.nanmean(u) * 100), "pips")
for n, kk in (("días de pago", pagos(qb)), ("25 y último", pagos(qb, (25,), True)), ("resto", ~pagos(qb))):
    for at in (0, 1, 5):
        med_ = (qa.px(fx + at) + qb.px(fx + at)) / 2 - (qa.px(120) + qb.px(120)) / 2; net = qb.px(fx + at) - qa.px(120) - com * qb.px(fx + at); g = med_ / u; z = net / u; ok = kk & np.isfinite(z)
        r = med(pd.DataFrame(dict(sym="d", ses=ses[ok], g=g[ok], c=(g - z)[ok])), f"Dukascopy 2023-2026, {n}, {at} min tarde, costo de contado"); out.append(r); print(r)
for esc, c in (("contado 0,013 ATR", .013),):
    d = reg(p); d["c"] = .00007 * 1.7 / (p.u / p.px(480, 60))[np.searchsorted(p.ses, d.ses)]                                              # 0,7 pb + ~0,5 pb de spread = 1,2 pb
    for a, b in ((2000, 2026), (2000, 2012), (2013, 2020), (2021, 2026)): r = med(d[(d.ses // 10000 >= a) & (d.ses // 10000 <= b)], f"histdata {a}-{b}, costo de contado 1,2 pb"); out.append(r); print(r)
pd.DataFrame(out).to_csv(AQUI / "T11_YEN_TIPOS_Y_CONTADO.csv", index=False)
