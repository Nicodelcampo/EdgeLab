"""Los seis votos y el resultado de comprar de sesión (18:05-15:55) y de día (09:31-15:55), por índice. Sólo DESC.
INTA=<paneles de intradia_nuevas_indices_20261224> python regla.py <salida.pkl>"""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

AQUI = Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI.parent / "intradia_nuevas_indices_20261224"), str(AQUI.parents[2])]
import base as B  # noqa: E402
from edgelab import costos  # noqa: E402
from edgelab.holdout import a5_bloque  # noqa: E402
from edgelab.sdk.senales import media_previa  # noqa: E402

_s = importlib.util.spec_from_file_location("devuelve", AQUI.parent / "devuelve_vs_panico_20261224/medir.py"); DV = importlib.util.module_from_spec(_s); _s.loader.exec_module(DV)
VOTOS = ["IBS", "PANICO", "VIX", "CIERRE", "NOCHE", "ID08"]
MICRO = dict(NQ="MNQ", ES="MES", YM="MYM", RTY="M2K")
EXTRA_1805 = dict(NQ=(8.45 - 3.03) / 2, ES=(1.331 - 1.086) / 2, YM=(6.403 - 1.727) / 2, RTY=(3.6 - 1.8) / 2)   # ticks por entrar 18:05-18:15, medidos
hm = DV.h
es_desc = lambda f: np.array([a5_bloque(int(x)) == "DESC" for x in f], bool)


def tramo(ix):
    """Número de tramo: cambia donde hay más de 5 días corridos sin datos."""
    return (pd.Series(ix, index=ix).diff() > pd.Timedelta(days=5)).cumsum()


def vol():
    """Medidas de miedo al cierre de cada día DESC, con la media de 10 y las memorias dentro del tramo."""
    V = pd.read_parquet(B.ROOT / "data/m1nt8/cboe_volatility_daily.parquet", columns=["vix_high", "vix_low", "vix_close", "vix9d_close"]); V.index = V.index.astype("datetime64[ns]"); V = V[V.index < "2026-10-01"]; V = V[es_desc(V.index.strftime("%Y%m%d"))].dropna(subset=["vix_close"])
    X = pd.read_csv(AQUI.parent / "cripto_panico_y_canastas_20261224/VOL.csv", index_col=0, parse_dates=True).reindex(V.index); g = tramo(V.index); c = V.vix_close
    rel = c / c.groupby(g).transform(lambda x: x.rolling(10, min_periods=5).mean()); r9 = V.vix9d_close / c; ant = r9.groupby(g).shift(1)
    cruce = ((r9 < 1) & (ant >= 1) & (r9.groupby(g).transform(lambda x: x.rolling(10, min_periods=1).max()) >= 1.1)).astype(float)
    m = pd.DataFrame(dict(m1=c / X.VIX3M > 1, m2=rel > 1.1, m3=X.VVIX.rolling(252, min_periods=120).rank(pct=True) > .9, m4=(c - V.vix_low) / (V.vix_high - V.vix_low) > .9)).astype(int)
    return pd.DataFrame(dict(miedo=m.sum(axis=1), miedo2=m.m2 + m.m4, rel=rel, id08=cruce.groupby(g).transform(lambda x: x.rolling(3, min_periods=1).max())))


def rango(p):  # mínimo 10, el del SDK
    """ATR de 20 sesiones sin cruzar huecos; las sesiones con cambio de contrato no entran en la media."""
    h, l = (f(np.where(np.isfinite(A), A, x), 1) for f, A, x in ((np.max, p.H, -1e9), (np.min, p.L, 1e9))); cie = p.Cf[:, -1].astype(float); cp = p.prev(cie); tr = np.where(np.isfinite(cp), np.fmax(h, cp) - np.fmin(l, cp), h - l)
    junto = np.r_[False, np.diff(p.dt.to_numpy()) <= np.timedelta64(5, "D")]; return media_previa(np.where(p.emp, np.nan, tr), junto, 20, 10)


def votos(p, W, k0="09:30"):
    """Un voto por regla, con datos de la sesión anterior contigua."""
    q = pd.DatetimeIndex(p.dt); U = W.reindex(q); ca, _, _ = DV.caida(p); C = p.prev(ca); M, rel, i8 = (p.prev(U[k].to_numpy(float)) for k in ("miedo", "rel", "id08"))
    k = slice(B.col(k0) if k0 else 0, B.col("15:55")); h, l = (g(np.where(np.isfinite(A[:, k]), A[:, k], x), 1) for g, A, x in ((np.max, p.H, -1e9), (np.min, p.L, 1e9)))
    ibs = p.prev(np.where(p.entera, (p.sig("15:55") - l) / np.where(h > l, h - l, np.nan), np.nan))
    v = p.prev(np.where(p.entera, (np.mean([p.sig(hm(b)) for b in range(945, 956)], 0) - np.mean([p.sig(hm(b)) for b in range(925, 936)], 0)) / p.atr, np.nan))
    ap = p.px("09:30"); no, di = p.prev((ap - p.px("18:05")) / p.atr), p.prev((p.sig("15:55") - ap) / p.atr)
    R = pd.DataFrame(dict(IBS=ibs < .1, PANICO=(C >= 3) & (M >= 2), VIX=(C >= 2) & (rel > 1.2), CIERRE=v < -.14, NOCHE=(no > .3) & (di < -.3), ID08=i8 == 1, AMPLIO=(C >= 2) & (M >= 1), IBS20=ibs < .2)); R["hay"] = np.isfinite(ibs) & np.isfinite(v) & np.isfinite(C) & np.isfinite(M); return R


def tabla(s, W):
    p = B.P(s); assert es_desc(p.fe).all(); viejo = p.atr; p.atr = rango(p); R = votos(p, W); fin = p.px("15:55"); T = costos.tick_size(s); ult = float(np.nanmedian(fin[-20:]))
    R.insert(0, "f", p.fe); R.insert(0, "sym", s); R["atr"], R["precio"] = p.atr, fin
    for n, t0 in (("ses", "18:05"), ("dia", "09:31")):
        a = p.px(t0); R[f"b_{n}"] = (fin - a) / p.atr; x = EXTRA_1805[s] * T * (n == "ses"); R[f"pts_{n}"] = fin - a
        for e, inst in (("micro", MICRO[s]), ("mini", s)):
            c = costos.friccion_rt_puntos(inst, "base") + x; R[f"c_{n}_{e}"] = c / p.atr; R[f"ch_{n}_{e}"] = c / ult * a / p.atr
    ok = R.hay & p.entera & ~p.emp & (p.atr > 0) & np.isfinite(R.b_ses) & np.isfinite(R.b_dia); print(s, p.n, "usables", int(ok.sum()), int(p.fe[ok].min()), int(p.fe[ok].max()), "ATR nuevo/viejo", round(float(np.nanmedian(p.atr / viejo)), 3), "cambia >10%", round(float(np.nanmean(np.abs(p.atr / viejo - 1) > .1)), 3), flush=True)
    return R[ok].drop(columns="hay")


if __name__ == "__main__":
    W = vol(); T = pd.concat([tabla(s, W) for s in ("NQ", "ES", "YM", "RTY")], ignore_index=True); T.to_pickle(sys.argv[1])
    print(T.groupby("sym")[VOTOS + ["AMPLIO"]].sum()); print(T[["c_ses_micro", "ch_ses_micro", "c_dia_micro", "ch_dia_micro", "c_ses_mini"]].groupby(T.sym).mean().round(4))
    for v in VOTOS + ["AMPLIO"]:
        for n in ("ses", "dia"):
            o = T[T[v]]; x = o[f"b_{n}"] - o[f"c_{n}_mini"]; d = x.groupby(o.f).sum(); print(v, n, len(o), o.f.nunique(), round(x.mean(), 3), "t", round(d.mean() / d.std() * len(d) ** .5, 2), end=" | ")
        print()
    o = T[(T.IBS | T.AMPLIO) & T.CIERRE]; x = o.b_dia - o.c_dia_mini; d = x.groupby(o.f).sum(); print("REVERSION control (publicado 481, +0,151, t 2,7):", len(o), round(x.mean(), 3), round(d.mean() / d.std() * len(d) ** .5, 2))
