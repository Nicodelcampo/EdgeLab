"""Las reglas congeladas en mercados que no las eligieron. Uso: no_vistos.py MATRICES NUEVAS_MATRICES"""
# K68: no aplica — contado y CFD, sin cambio de contrato; EMD usa las matrices ajustadas de base.py.
import sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
import base as B, reglas as R, segunda as S
from edgelab.holdout import a5_bloque
from edgelab.sdk.datos import media_previa, raiz_datos
J = "_jforex"
IDX = dict(DAX=("m1dk/DEUIDXEUR-M1-.csv", "Europe/Berlin", 540), CAC=("dukascopy_m1/FRAIDXEUR_m1.parquet", "Europe/Paris", 540), FTSE=("dukascopy_m1/GBRIDXGBP_m1.parquet", "Europe/London", 480),
           SMI=(f"dukascopy_m1/CHEIDXCHF_m1{J}.parquet", "Europe/Zurich", 540), ASX=("dukascopy_m1/AUSIDXAUD_m1.parquet", "Australia/Sydney", 600), NIKKEI=("dukascopy_m1/JPNIDXJPY_m1.parquet", "Asia/Tokyo", 540))
FX = {k: (f"dukascopy_m1/{k}_m1{J}.parquet", "America/New_York", 570) for k in ("AUDUSD", "USDCHF", "GBPUSD")}


def armar(x):
    s, (f, tz, ap), d = x; p = raiz_datos() / f; W = ["open", "high", "low", "close"]
    if f.startswith("/"):
        # HistData bajado con bajar_ohlc.py: carpeta/par:desde:hasta (días), varios tramos con «+»; `t` en minutos UTC, ya sellado
        P = []
        for a in Path(f).name.split("+"):
            par, i, j = a.split(":"); h = pd.concat([pd.read_parquet(z) for z in sorted(Path(f).parent.glob(f"{par}_*.parquet"))]); q = pd.to_datetime(h.t.astype("int64") * 60, unit="s", utc=True); k = (q >= pd.Timestamp(i, tz="UTC")) & (q < pd.Timestamp(j, tz="UTC")); P.append(h[k].assign(q=q[k]))
        h = pd.concat(P).drop_duplicates("t").sort_values("t"); u = h.q.reset_index(drop=True); X = h[list("ohlc")].to_numpy(float); sp = np.full(len(h), np.nan)
    elif f.endswith(".csv"):
        # reloj del archivo: UTC (la apertura de Fráncfort cae 08:00 en enero y 07:00 en julio); no es Nueva York + 7
        t = pd.read_csv(p); u = pd.to_datetime(t.Date.astype(str) + " " + t.Time).dt.tz_localize("UTC"); X = t[["Open", "High", "Low", "Close"]].to_numpy(float); sp = np.full(len(t), np.nan); ok = u.notna().to_numpy(); u, X, sp = u[ok], X[ok], sp[ok]
    else: t = pd.read_parquet(p, columns=["time_utc_ns", *("bid_" + w for w in W), "ask_open"]); u = pd.Series(pd.to_datetime(t.time_utc_ns.astype("int64"), utc=True)); X = t[["bid_" + w for w in W]].to_numpy(float); sp = (t.ask_open - t.bid_open).to_numpy(float)
    l = u.dt.tz_convert(tz).dt.tz_localize(None) + pd.Timedelta(minutes=570 - ap); m = (l.dt.hour * 60 + l.dt.minute).to_numpy(); dia = l.dt.normalize(); dia = dia.where(m < 1080, dia + pd.Timedelta(days=1)); m = np.where(m >= 1080, m - 1440, m)
    plano = (X[:, 1] == X[:, 2]) & (X[:, 0] == X[:, 3]); q = (m - B.M0 < B.Q.COLUMNAS_MIN) & (dia.dt.dayofweek < 5).to_numpy() & (dia < "2026-10-01").to_numpy(); q &= ~(plano & pd.Series(plano).rolling(30, min_periods=1).min().astype(bool).to_numpy())
    ses = np.unique(dia[q].dt.strftime("%Y%m%d").astype(int)); i = np.searchsorted(ses, dia[q].dt.strftime("%Y%m%d").astype(int).to_numpy()); A = {k: np.full((len(ses), B.Q.COLUMNAS_MIN), np.nan) for k in "OHLC"}
    for j, k in enumerate("OHLC"): A[k][i, m[q] - B.M0] = X[q, j]
    rth = np.isfinite(A["C"][:, 570 - B.M0:955 - B.M0]).sum(1) >= 200; A = {k: v[rth] for k, v in A.items()}; ses = ses[rth]; f_ = pd.to_datetime(ses.astype(str)); cont = np.r_[False, np.diff(f_.to_numpy()) <= np.timedelta64(5, "D")]
    h, lo = np.nanmax(A["H"], 1), np.nanmin(A["L"], 1); c = pd.DataFrame(A["C"]).ffill(axis=1).to_numpy(); cp = np.r_[np.nan, c[:-1, -1]]; tr = np.where(cont, np.fmax(h, cp) - np.fmin(lo, cp), h - lo); un = media_previa(tr, cont, 20, 15); desc = np.array([a5_bloque(int(z)) == "DESC" for z in ses])
    for k in "OHLC": np.save(d / f"{s}_{k}.npy", A[k].astype(np.float32))
    np.save(d / f"{s}_V.npy", np.isfinite(A["C"]).astype(np.int8)); np.save(d / f"{s}_F.npy", c.astype(np.float32)); np.savez(d / f"{s}_s.npz", ses=ses, u=un, ok=desc & cont & np.isfinite(un), cont=cont)
    e = q & (m > 570) & (m < 840); g = np.nanmedian(sp[e] / 1.0) if np.isfinite(sp).any() else np.nan; return s, dict(ses=len(ses), desc=int(desc.sum()), desde=int(ses[0]), noche=round(float(np.isfinite(A["C"][:, :570 - B.M0]).mean()), 2), spread_atr=round(float(g / np.nanmedian(un)), 4))


REG = ("STOPS_FRESCOS", "IMAN_DE_STOPS", "STOPS_VARIOS_DIAS", "NOCHE_ATRAPADA_FRESCA")


def una(x):
    n, s, d = x; R.DIR = Path(d); R.mk.cache_clear(); B.costo = lambda sym, a, b: (np.zeros(np.shape(a)), True); T = S.V2[n][0](R.mk(s)); return T.assign(regla=n)


if __name__ == "__main__":
    d = Path(sys.argv[2]); d.mkdir(exist_ok=True); L = []
    with Pool(3) as p:
        if not (d / "GBPUSD_s.npz").exists():
            for r in p.imap_unordered(armar, [(s, v, d) for s, v in {**IDX, **FX}.items()]): print(*r, flush=True)
        L = p.map(una, [(n, s, str(d)) for s in IDX for n in REG] + [(n, s, str(d)) for s in FX for n in REG[:3]], chunksize=1) + p.map(una, [(n, "EMD", sys.argv[1]) for n in ("NOCHE_ATRAPADA_FRESCA", "ACUERDO_FRESCO")], chunksize=1)
    T = pd.concat(L, ignore_index=True); T.to_pickle(str(d) + ".pkl"); T["g"] = np.where(T.sym == "EMD", "EMD", np.where(T.sym.isin(list(FX)), "FX", "INDICES")); pd.set_option("display.width", 250)
    def f(t): E, N = t[t.clase == 1], t[t.clase == 0]; return pd.Series(dict(n=len(E), dias=E.fecha.nunique(), bruto=E.bruto.mean(), t=B.t_dia(E.bruto, E.fecha), control=N.bruto.mean(), n_ctrl=len(N), pre20=E.bruto[E.fecha < 20200000].mean(), de20=E.bruto[E.fecha >= 20200000].mean()))
    print(T.groupby(["regla", "g"]).apply(f).to_string(float_format="%.3f")); print(T.groupby("regla").apply(f).to_string(float_format="%.3f")); print(T[T.clase == 1].pivot_table(index="regla", columns="sym", values="bruto").to_string(float_format="%.3f"))
