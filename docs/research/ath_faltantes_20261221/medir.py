"""Las plantillas de AlgoTradingHub que faltaban: Turnaround Tuesday DAX (SMA40), IBS Japón (<0,30) y la canasta IBS de 4 índices. Sólo DESC.
Dukascopy M1 bid/ask 2016+: compra al ask y vende al bid del cierre de la vela. Unidad R = ATR de hasta 20 sesiones previas, mínimo 5 (corte 17:00 NY).
K68: no aplica — CFD continuo, sin contratos ni empalmes. Los indicadores se calculan sólo con velas DESC, dentro de cada tramo contiguo."""
import json
from pathlib import Path
import numpy as np, pandas as pd, pyarrow.dataset as ds
from edgelab.costos import swap_overnight_r
from edgelab.holdout import a5_bloque
from edgelab.sdk.stats import bootstrap_p_mensual, sharpe_ic90_bloques

AQUI = Path(__file__).parent; H7 = pd.Timedelta(hours=7); RF = dict(DEUIDXEUR=0.01, JPNIDXJPY=0.0)   # tasa media aproximada 2016–2026
DIAS = [x for x in pd.date_range("2016-01-01", "2026-09-30") if a5_bloque(int(x.strftime("%Y%m%d"))) == "DESC"]          # por día: hay embargos en los bordes de mes
MESES = sorted({x.to_period("M") for x in DIAS}); MESES = [m for m in MESES if sum(x.to_period("M") == m for x in DIAS) >= 15]


def velas(s):
    ns = lambda x: int((x - H7).tz_localize("America/New_York").tz_convert("UTC").value); f = None  # noqa: E731
    q = pd.Series(DIAS); uno = pd.Timedelta(days=1)
    for _, w in q.groupby((q.diff() != uno).cumsum()): g = (ds.field("time_utc_ns") >= ns(w.iloc[0])) & (ds.field("time_utc_ns") < ns(w.iloc[-1] + uno)); f = g if f is None else f | g
    c = ["time_utc_ns"] + [f"{a}_{b}" for a in ("bid", "ask") for b in ("high", "low", "close")]
    d = ds.dataset(f"E:/dukascopy_parquet_dev/{s}/{s}_m1.parquet").to_table(columns=c, filter=f).to_pandas().sort_values("time_utc_ns")
    u = pd.to_datetime(d.time_utc_ns.to_numpy() + 60 * 10**9, unit="ns", utc=True)                       # hora de CIERRE de la vela
    d["ny"] = u.tz_convert("America/New_York").tz_localize(None); d["tk"] = u.tz_convert("Asia/Tokyo").tz_localize(None)
    d["ses"] = (d.ny - pd.Timedelta(minutes=1) + H7).dt.normalize(); d = d[d.ses.dt.weekday < 5].reset_index(drop=True)
    assert {a5_bloque(int(x.strftime("%Y%m%d"))) for x in d.ses.unique()} == {"DESC"}
    S = d.groupby("ses").agg(h=("bid_high", "max"), l=("bid_low", "min"), c=("bid_close", "last"), n=("bid_close", "size")); S = S[S.n >= 200]
    S["tramo"] = (S.index.to_series().diff() > pd.Timedelta(days=15)).cumsum(); g = S.groupby("tramo"); pc = g.c.shift()
    tr = np.fmax(S.h, pc) - np.fmin(S.l, pc); S["atr"] = tr.groupby(S.tramo).transform(lambda x: x.rolling(20, min_periods=5).mean().shift())
    S["s39"] = g.c.transform(lambda x: x.rolling(39).sum().shift()); return d.join(S[["atr", "s39", "tramo"]], on="ses").dropna(subset=["atr"])


def ops(s, E, X):
    """E: velas de entrada; X: velas de salida (misma longitud)."""
    a = E.atr.to_numpy(); mid = lambda v: ((v.bid_close + v.ask_close) / 2).to_numpy(); sp = ((E.ask_close - E.bid_close).to_numpy() + (X.ask_close - X.bid_close).to_numpy()) / 2  # noqa: E731
    b = (mid(X) - mid(E)) / a; dias = (X.ny.to_numpy() - E.ny.to_numpy()) / np.timedelta64(1, "D")
    sw = np.array([swap_overnight_r(p, q, x, RF[s]) for p, q, x in zip(mid(E), a, dias)])
    return pd.DataFrame(dict(fecha=E.ses.to_numpy(), bruto=b, costo=sp / a, R=b - sp / a, R_adv=b - 2 * sp / a, R_swap=b - sp / a - sw, dias=dias))


def turnaround(d, dia=0, filtro=True):
    """Desde las 02:05 NY del día `dia` (0 = lunes): primera vez que el bid está bajo la SMA40 con el día en curso; sale el día siguiente 15:55 NY."""
    hm = d.ny.dt.hour * 60 + d.ny.dt.minute; en = d[(d.ses.dt.weekday == dia) & (hm >= 125) & (hm < 955) & d.s39.notna()]
    if filtro: en = en[en.bid_close < (en.s39 + en.bid_close) / 40]
    en = en.groupby("ses").head(1); sal = d[(hm >= 955) & (hm < 1020)].groupby("ses").head(1).set_index("ses"); f = en.ses + pd.Timedelta(days=1)
    ok = f.isin(sal.index).to_numpy(); return ops("DEUIDXEUR", en[ok], sal.loc[f[ok]])


def dias_japon(d):
    m = d.tk.dt.hour * 60 + d.tk.dt.minute; j = d[(m > 540) & (m <= 925)].copy(); j["d"] = j.tk.dt.normalize(); g = j.groupby("d")
    u = g.tail(1).set_index("d"); hi, lo, n = g.bid_high.max(), g.bid_low.min(), g.size(); u["ibs"] = (u.bid_close - lo) / (hi - lo)
    return u[(n >= 350) & (hi > lo) & (u.tk.dt.hour * 60 + u.tk.dt.minute >= 924)]


def ibs_japon(u, rng=None):
    en, sal, i = [], [], 0; I, T = u.ibs.to_numpy(), u.tramo.to_numpy()
    while i < len(u):
        if I[i] < .3:
            k = i + 1
            while k < len(u) and T[k] == T[i] and I[k] <= .5: k += 1
            if k < len(u) and T[k] == T[i]: en.append(i); sal.append(k); i = k; continue
        i += 1
    en, sal = np.array(en), np.array(sal)
    if rng is not None: h = sal - en; en = rng.integers(0, len(u) - h.max(), len(h)); sal = en + h; ok = T[en] == T[sal]; en, sal = en[ok], sal[ok]
    return ops("JPNIDXJPY", u.iloc[en], u.iloc[sal])


def mens(x, col="R"): return x.groupby(pd.DatetimeIndex(x.fecha).to_period("M"))[col].sum().reindex(MESES, fill_value=0.0)


def resumen(m, x=None):
    v = m.to_numpy(float); sh, ic = sharpe_ic90_bloques(v, seed=20261221); a = m.groupby(m.index.year).sum()
    r = dict(R_mes=v.mean(), sharpe=sh, ic90=list(ic), p=bootstrap_p_mensual(v, seed=20261221), anios_pos=f"{(a > 0).sum()}/{len(a)}")
    if x is not None: r |= dict(ops=len(x), ops_mes=len(x) / len(MESES), dias=x.dias.mean(), **{k: x[k].mean() for k in ("bruto", "costo", "R", "R_adv", "R_swap")}, desde_2022=x.R[pd.DatetimeIndex(x.fecha).year >= 2022].mean())
    return json.loads(json.dumps(r, default=float), parse_float=lambda z: round(float(z), 4))


if __name__ == "__main__":
    R = {}; d = velas("DEUIDXEUR"); x = turnaround(d); R["TT_DAX"] = resumen(mens(x), x); x.to_csv(AQUI / "OPS_TT_DAX.csv.gz", index=False)
    for k, n in ((1, "mar"), (2, "mie"), (3, "jue")): y = turnaround(d, k); R[f"control_{n}_bajo_SMA"] = resumen(mens(y), y)
    y = turnaround(d, 0, False); R["control_lunes_sin_SMA"] = resumen(mens(y), y); del d
    u = dias_japon(velas("JPNIDXJPY")); x = ibs_japon(u); R["IBS_JP"] = resumen(mens(x), x); x.to_csv(AQUI / "OPS_IBS_JP.csv.gz", index=False)
    rng = np.random.default_rng(20261221); pl = np.array([ibs_japon(u, rng).R.mean() for _ in range(300)]); R["IBS_JP"] |= dict(placebo=round(float(pl.mean()), 4), p_placebo=round(float((1 + (pl >= x.R.mean()).sum()) / 301), 4))
    J = mens(x); C = {"JP": J}
    for k, f in (("NQ", "IBS"), ("YM", "IBS-YM"), ("ES", "IBS-ES")): z = pd.read_csv(AQUI.parent / "ath_plantillas_20261209" / f"OPS_{f}_DESC.csv.gz"); C[k] = mens(z.assign(fecha=pd.to_datetime(z.entrada)))
    C = pd.DataFrame(C); R["CANASTA_4"] = resumen(C.mean(axis=1)); R["CANASTA_3_EEUU"] = resumen(C[["NQ", "YM", "ES"]].mean(axis=1)); R["patas"] = {k: resumen(C[k]) for k in C}; R["corr_JP"] = C.corr().JP.round(2).to_dict(); R["meses"] = len(MESES)
    (AQUI / "MEDIDAS.json").write_text(json.dumps(R, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    for k, v in R.items(): print(k, v)
