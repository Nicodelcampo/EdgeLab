"""Remate de E (límite nocturno) después de su reserva: ¿es artefacto?, ¿qué mercado?, ¿aguanta llenado peor, costo nocturno, otra fuente? Descriptivo: los dos grupos de años ya se vieron."""
import warnings; warnings.filterwarnings("ignore")
from R2_c_e import *


def lim2(s, ini=-355, fin=-240, k=.2, sal=120, extra=1, ref=None, solo_ap=False, un=0.034, peor=0.):
    """Como limite(), con: extra = ticks que el precio debe pasar de largo; ref = 'med' (mediana de 18:00-18:05) o 'ayer' (última de 16:50); solo_ap = sólo aperturas (contado); peor = puntos ATR de peor llenado."""
    p = panel(s); O = p.P; i0, i1 = ini + 1 - M0, fin - M0; p0 = p.px(ini)
    if ref == "med": p0 = np.nanmedian(O[:, ini - 5 - M0:ini + 1 - M0], 1)
    if ref == "ayer": p0 = np.r_[np.nan, p.px(1005, 10)[:-1]]
    if solo_ap: H = B = O[:, i0:i1]; t = 1e-9
    else: z = np.load(OHLCV / f"{s}.npz"); t = float(z["tick"]); H, B = O[:, i0:i1] + z["dH"][:, i0:i1] * t, O[:, i0:i1] + z["dL"][:, i0:i1] * t
    lo, hi = (p0 - k * p.u)[:, None], (p0 + k * p.u)[:, None]
    with np.errstate(invalid="ignore"): c, v = B <= lo - extra * t, H >= hi + extra * t
    jc, jv = np.where(c.any(1), c.argmax(1), 9999), np.where(v.any(1), v.argmax(1), 9999); lado = np.where(jc < jv, 1, np.where(jv < jc, -1, 0)); j = np.minimum(jc, jv)
    g = lado * (p.px(sal) - np.where(lado > 0, lo[:, 0], hi[:, 0])) / p.u - peor * (lado != 0); q = (lado != 0) & np.isfinite(g) & ~p.mala & (p.u > 0)
    tot, li = (un * p.u, un * p.u) if solo_ap else tuple(np.full(p.n, x) for x in partes(s))
    return pd.DataFrame(dict(sym=s, ses=p.ses[q], g=g[q], c=(li / p.u)[q], full=(tot / p.u)[q], lado=lado[q], min=(ini + 1 + j)[q], pts=(g * p.u)[q]))


if __name__ == "__main__":
    T = []; MET = ("GC", "SI", "HG")

    def f(n, d):
        r = med(d, n); r["impar"], r["par"] = [round((x.g - x.c).mean(), 3) for x in (d[IMPAR(d.ses)], d[~IMPAR(d.ses)])]; r["17+"] = round((d.g - d.c)[d.ses > 20170000].mean(), 3); r["mes"] = round(len(d) / d.ses.floordiv(100).nunique(), 1); r["n_compl"] = round((d.g - d.full).mean(), 3); T.append(r)
    J = lambda ms=MET, **k: pd.concat([lim2(s, **k) for s in ms])
    b = J(); f("metales", b); f(" compras", b[b.lado > 0]); f(" ventas", b[b.lado < 0]); q = pd.to_datetime(b.ses.astype(str)).dt.dayofweek.to_numpy(); f(" domingo a la noche", b[q == 0]); f(" demás noches", b[q > 0])
    f(" llenada antes de 18:30", b[b["min"] < -330]); f(" llenada 18:30-19:00", b[(b["min"] >= -330) & (b["min"] < -300)]); f(" llenada 19:00-20:00", b[b["min"] >= -300])
    for s in MET: f(f" {s}", b[b.sym == s])
    for e in (3, 6): f(f" pasa {e} ticks", J(extra=e))
    f(" llena 0,02 ATR peor", J(peor=.02)); f(" ref mediana 18:00-18:05", J(ref="med")); f(" ref cierre de ayer", J(ref="ayer"))
    for a in (-350, -345, -335, -325, -300): f(f" desde {a}", J(ini=a, fin=a + 115))
    for k in (.15, .25, .3): f(f" k {k}", J(k=k))
    for x in (0, 60, 180, 240): f(f" sale {x}", J(sal=x))
    f("contado XAU y XAG, aperturas", pd.concat([lim2(s, solo_ap=True) for s in ("xauusd", "xagusd")])); f("divisas al contado guardadas", pd.concat([lim2(s, solo_ap=True) for s in ("audusd", "nzdusd", "usdcad", "usdchf", "usdjpy")]))
    print(pd.DataFrame(T).drop(columns=["dias"]).to_string(index=False)); pd.DataFrame(T).to_csv("R2_E_remate.csv", index=False)
    print(b.assign(n=b.g - b.c, a=b.ses // 10000).groupby("a").n.agg(["mean", "size"]).round(3).T.to_string())
