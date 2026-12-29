"""K68: intrasesión — todo entra y sale en la misma rueda. VIXY como reemplazo del VIX en 2020-2022 para N, T y ORB_NQ. Uso: medir.py VIXY.parquet CARPETA_MODULOS TRES.pkl -> TABLA.csv"""
import sys
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import numpy as np, pandas as pd
AQ = Path(__file__).resolve().parent; _d = AQ.parent / "vix_minuto_20261228"; _s = spec_from_file_location("vix_minuto", _d / "vix_minuto.py"); X = module_from_spec(_s); _s.loader.exec_module(X)
from edgelab.holdout import a5_bloque  # noqa: E402
from edgelab.sdk import senales as S  # noqa: E402
HASTA = 20221005                                               # desde el 6 ya se usó el VIX de Dukascopy para elegir la regla


def vixy(f):
    """{sesión: (minuto de cierre de cada vela, precio)} con la apertura de las 09:30 al frente; sólo DESC y días con vela de las 09:30."""
    d = pd.read_parquet(f); d = d.assign(s=d.datetime.dt.strftime("%Y%m%d").astype(int), m=d.datetime.dt.hour * 60 + d.datetime.dt.minute); d = d[d.s <= HASTA]
    return {s: (np.r_[570, g.m + 5], np.r_[g.open.iloc[0], g.close]) for s, g in d.groupby("s") if g.m.iloc[0] == 570 and a5_bloque(int(s)) == "DESC"}


def reemplazo(f):
    v = pd.read_parquet("data/m1nt8/cboe_volatility_daily.parquet"); v.index = pd.to_datetime(v.index).strftime("%Y%m%d").astype(int); d = pd.read_parquet(f); g = d.groupby(d.datetime.dt.strftime("%Y%m%d").astype(int)); y = (g.close.last() / g.open.first() - 1).to_frame("y").join((v.vix_close / v.vix_open - 1).rename("v")).dropna(); y = y[(y.index <= HASTA) & (y.y != 0) & (y.v != 0)]
    return len(y), float((np.sign(y.y) == np.sign(y.v)).mean()), float(y.y.corr(y.v))


if __name__ == "__main__":
    n, igual, corr = reemplazo(sys.argv[1]); print(f"reemplazo: {n} días, mismo signo {igual:.3f}, correlación {corr:.3f}"); assert igual >= .8, "VIXY no reemplaza al VIX"
    V = vixy(sys.argv[1]); T = {a: (M, x) for a, s, M, x in X.tablas(Path(sys.argv[2])) if a == "N"}; M = T["N"][0]; T |= {a: (M, x) for a, x in pd.read_pickle(sys.argv[3]).items() if a in ("T", "ORB_NQ")}; F = []; az = np.random.default_rng(7); C = pd.DataFrame(M.C).ffill(axis=1, limit=5).to_numpy()
    for a in ("N", "T", "ORB_NQ"):
        x = T[a][1]; m = x.m0.to_numpy(int) + S.M0; x = x[x.fecha.isin(V) & (m >= 576) & (m < 960)]; m = x.m0.to_numpy(int) + S.M0; L = x.lado.to_numpy()
        z = np.array([(lambda k, p: p[k <= b][-1] / p[0] - 1)(*V[f]) for f, b in zip(x.fecha, m)]); i = pd.Series(np.arange(len(M.ses)), M.ses).reindex(x.fecha).to_numpy(int); p = L * (C[i, x.m0.to_numpy(int) - 1] - M.O[i, X.W(570)]) / x.a.to_numpy(); r = (x.b - x.costo).to_numpy(); q = (z != 0) & np.isfinite(p) & np.isfinite(r); c, r, p, y = (-L * z > 0)[q], r[q], p[q], (x.fecha.to_numpy() // 10000)[q]
        d, t = X.dif(r, c); F.append(dict(regla=a, n=len(r), a_favor=int(c.sum()), neto_favor=r[c].mean(), neto_contra=r[~c].mean(), dif=d, t=t, p=X.sorteo(r, c, y, az), p_mismo_precio=X.sorteo(r, c, y * 10 + pd.qcut(p, 3, labels=False), az), dif_2020=X.dif(r[y == 2020], c[y == 2020])[0], dif_2021=X.dif(r[y == 2021], c[y == 2021])[0], dif_2022=X.dif(r[y == 2022], c[y == 2022])[0]))
    F = pd.DataFrame(F); F["pasa"] = (F.p <= .025) & (F.p_mismo_precio <= .05) & F.regla.isin(["N", "T"]); F.round(4).to_csv(AQ / "TABLA.csv", index=False); print(F.round(3).to_string())
