"""Tanda 3: índices de Asia y Europa (Dukascopy M1, spread propio de la hora): ETF apalancados hacia el cierre local, pausa de almuerzo y vuelta del cierre."""
import sys, json
import numpy as np, pandas as pd
from base import resumen, holdout, Path
from edgelab.sdk.datos import raiz_datos
rng = np.random.default_rng(11); FILAS = []; D = {}
CIE = {"JPNIDXJPY": ("Asia/Tokyo", 540, 900), "AUSIDXAUD": ("Australia/Sydney", 600, 960), "FRAIDXEUR": ("Europe/Paris", 540, 1050), "GBRIDXGBP": ("Europe/London", 480, 990)}
for s, (tz, ap, ci) in CIE.items():
    c = ["time_utc_ns", "bid_open", "ask_open", "bid_close", "ask_close"]; M = pd.read_parquet(raiz_datos() / "dukascopy_m1" / f"{s}_m1.parquet", columns=c); M = M[M.time_utc_ns < holdout.HOLDOUT_APERTURA_UTC_NS]
    t = pd.to_datetime(M.time_utc_ns.to_numpy(), unit="ns", utc=True).tz_convert(tz).tz_localize(None); f = (t.year * 10000 + t.month * 100 + t.day).to_numpy(); m = (t.hour * 60 + t.minute).to_numpy(); b = {int(x): holdout.a5_bloque(int(x)) == "DESC" for x in np.unique(f)}
    ok = np.array([b[int(x)] for x in f]) & (m >= ap) & (m < 1080); M = M[ok]; f, m = f[ok], m[ok]; X = pd.DataFrame(dict(f=f, k=m, o=(M.bid_open + M.ask_open).to_numpy() / 2, c=(M.bid_close + M.ask_close).to_numpy() / 2, sp=(M.ask_close - M.bid_close).to_numpy())).drop_duplicates(["f", "k"])
    p = {q: X.pivot(index="f", columns="k", values=q).reindex(columns=range(ap, 1080)) for q in ("o", "c", "sp")}; viv = p["c"].loc[:, ap:ci - 1].notna().mean(axis=1) > .8; p = {q: v[viv] for q, v in p.items()}; F = p["c"].index.to_numpy()
    cc = p["c"].ffill(axis=1).to_numpy(); q = pd.to_datetime(F.astype(str)); cie = np.where((s == "JPNIDXJPY") & (F >= 20241105), 930, ci)
    D[s] = dict(s=s, f=F, ap=ap, ci=cie, c=cc, o=p["o"].bfill(axis=1).to_numpy(), sp=p["sp"].ffill(axis=1).to_numpy(), cont=np.r_[False, np.diff(q.to_numpy()) / np.timedelta64(1, "D") <= 4]); print(s, len(F), flush=True)
def P(z, h, q="c"): i = np.arange(len(z["f"])); return z[q][i, np.broadcast_to(h, len(i)) - z["ap"] - (q != "o")]
def zs(x): return x / pd.Series(x).rolling(60, min_periods=30).std().shift(1).to_numpy()
def prev(z, x): y = np.r_[np.nan, x[:-1]]; y[~z["cont"]] = np.nan; return y
def sg(x, u): return np.where(np.abs(x) > u, np.sign(x), 0.)
def ops(z, s, e, x): en, sa = P(z, e, "o"), P(z, x); g = s * (sa / en - 1) * 1e4; c = P(z, e, "sp") * 1.25 / en * 1e4 + .6; ok = np.isfinite(g) & (np.nan_to_num(s) != 0); return pd.DataFrame(dict(s=z["s"], f=z["f"][ok], g=g[ok], R=(g - c)[ok], pb=(g - c)[ok]))
def dos(idea, var, mk, fn):
    ms = sorted({int(a) // 100 for s in mk for a in D[s]["f"]})
    for nom, l in (("a favor", 1), ("en contra", -1)):
        R = [(D[s], *fn(D[s])) for s in mk]; d = pd.concat([ops(z, l * s, e, x) for z, s, e, x in R]); q = resumen(d, ms); pl = [pd.concat([ops(z, np.roll(np.nan_to_num(l * s), int(r)), e, x) for z, s, e, x in R]).g.mean() for r in rng.integers(7, 300, 60)]
        q["p_plac"] = round((1 + (np.array(pl) >= d.g.mean()).sum()) / 61, 3); FILAS.append(dict(idea=idea, var=f"{var} {nom}", **q))
hoy = lambda z, h: zs(P(z, h) / prev(z, P(z, z["ci"])) - 1)
for u in (1., 2.):
    for nom, mk in (("Japón", ["JPNIDXJPY"]), ("Australia, Francia, R. Unido (control)", ["AUSIDXAUD", "FRAIDXEUR", "GBRIDXGBP"])):
        dos("15 ETF apalancados al cierre local, último 30 min", f"{nom} u{u}", mk, lambda z: (sg(hoy(z, z["ci"] - 30), u), z["ci"] - 30, z["ci"]))
        dos("16 el cierre de ayer se devuelve hoy", f"{nom} u{u}", mk, lambda z: (sg(prev(z, zs(P(z, z["ci"]) / P(z, z["ci"] - 30) - 1)), u), z["ap"] + 5, z["ap"] + 150))
    dos("17 Tokio: la mañana y la pausa", f"u{u}", ["JPNIDXJPY"], lambda z: (sg(zs(P(z, 750) / P(z, 690) - 1), u), 751, z["ci"]))
json.dump(FILAS, open(Path(__file__).parent / "TANDA3_INDICES.json", "w"), ensure_ascii=False, indent=0); pd.set_option("display.width", 250); print(pd.DataFrame(FILAS).to_string())
