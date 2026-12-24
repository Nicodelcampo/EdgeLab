"""Tanda 2: cripto (BTC, ETH, 15 min). Uso: tanda2_cripto.py <carpeta con BTCUSDT_15m.parquet>. Costo 12 pb ida y vuelta (el usado en opus_nuevo_cripto_20261222)."""
import sys, json
import numpy as np, pandas as pd
from pathlib import Path
from base import resumen, holdout
C = 12.; rng = np.random.default_rng(5); FILAS = []; DAT = {}
for s in ("BTCUSDT", "ETHUSDT"):
    d = pd.read_parquet(f"{sys.argv[1]}/{s}_15m.parquet"); t = d.index.tz_localize("UTC").tz_convert("America/New_York"); f = (t.tz_localize(None) + pd.Timedelta(hours=6)); fe = (f.year * 10000 + f.month * 100 + f.day).to_numpy()
    b = {int(x): holdout.a5_bloque(int(x)) == "DESC" for x in np.unique(fe)}; ok = np.array([b[int(x)] for x in fe]); d = d[ok].astype(float); t = t[ok]; fe = fe[ok]
    k = ((t.hour * 60 + t.minute - 1080) % 1440) // 15; d["f"], d["k"] = fe, k; d = d[~d.duplicated(["f", "k"])]          # sesión 18:00-18:00 NY
    O = d.pivot(index="f", columns="k", values="open").reindex(columns=range(96)); c = d.pivot(index="f", columns="k", values="close").reindex(columns=range(96)); q = pd.to_datetime(O.index.astype(str))
    DAT[s] = dict(s=s, f=O.index.to_numpy(), o=O.to_numpy(), c=c.to_numpy(), dow=q.dayofweek.to_numpy(), cont=np.r_[False, (np.diff(q.to_numpy()) / np.timedelta64(1, "D")) == 1])
MS = sorted({int(x) // 100 for x in DAT["BTCUSDT"]["f"]}); K = lambda h: ((int(h[:2]) * 60 + int(h[3:]) - 1080) % 1440) // 15
def px(z, h): return z["c"][:, K(h) - 1] if K(h) else z["o"][:, 0]
def zs(x, n=60): return x / pd.Series(x).rolling(n, min_periods=20).std().shift(1).to_numpy()
def prev(z, x): y = np.r_[np.nan, x[:-1]]; y[~z["cont"]] = np.nan; return y
def sg(x, u): return np.where(np.abs(x) > u, np.sign(x), 0.)
def ops(z, sig, e, x):
    en = z["o"][:, K(e)]; sa = z["c"][:, (K(x) - 1) % 96]; g = sig * (sa / en - 1) * 1e4; ok = np.isfinite(g) & (np.nan_to_num(sig) != 0)
    return pd.DataFrame(dict(s=z["s"], f=z["f"][ok], lado=sig[ok], g=g[ok], R=g[ok] - C, pb=g[ok] - C))
def dos(idea, var, fn):
    for nom, l in (("a favor", 1), ("en contra", -1)):
        R = [(z, *fn(z)) for z in DAT.values()]; d = pd.concat([ops(z, l * s, e, x) for z, s, e, x in R]); q = resumen(d, MS)
        pl = [pd.concat([ops(z, np.roll(np.nan_to_num(l * s), int(r)), e, x) for z, s, e, x in R]).g.mean() for r in rng.integers(7, 300, 100)]; q["p_plac"] = round((1 + (np.array(pl) >= d.g.mean()).sum()) / 101, 3)
        FILAS.append(dict(idea=idea, var=f"{var} {nom}", **q)); print(idea, var, nom, q, flush=True)
for u in (.8, 1.5):
    dos("9 noche → rueda de EE. UU.", f"u{u}", lambda z: (sg(zs(px(z, "09:30") / z["o"][:, 0] - 1), u), "09:30", "16:00"))
    dos("10 ETF cerrado ayer 16-18 → rueda de hoy", f"u{u}", lambda z: (sg(prev(z, zs(z["c"][:, 95] / px(z, "16:00") - 1)), u), "09:30", "16:00"))
    dos("10b ETF cerrado ayer 16-18 → 18:15 a 16:00", f"u{u}", lambda z: (sg(prev(z, zs(z["c"][:, 95] / px(z, "16:00") - 1)), u), "18:15", "16:00"))
    dos("11 reapertura del CME el domingo", f"u{u}", lambda z: (np.where(z["dow"] == 0, sg(zs(px(z, "19:00") / z["o"][:, 0] - 1), u), 0.), "19:00", "09:30"))
    dos("12 vencimiento semanal Deribit (vie 04:00 NY)", f"u{u}", lambda z: (np.where(z["dow"] == 4, sg(zs(px(z, "04:00") / z["o"][:, 0] - 1), u), 0.), "04:00", "12:00"))
    dos("13 ETH menos BTC de la noche", f"u{u}", lambda z: (sg(zs(px(DAT["ETHUSDT"], "09:30") / DAT["ETHUSDT"]["o"][:, 0] - px(DAT["BTCUSDT"], "09:30") / DAT["BTCUSDT"]["o"][:, 0]), u) * (1 if z["s"][0] == "E" else -1), "09:30", "16:00"))
# cascada: vela de 15 min mayor que u veces el desvío de las 672 previas; entra en la siguiente, sin superponer
for u in (5, 8):
    for h in (4, 16, 32):
        for nom, l in (("a favor", 1), ("en contra", -1)):
            L = []
            for z in DAT.values():
                o, c = z["o"].ravel(), z["c"].ravel(); fe = np.repeat(z["f"], 96); r = c / o - 1; s = pd.Series(r).rolling(672, min_periods=300).std().shift(1).to_numpy(); ix = np.where(np.abs(r) > u * s)[0]; ult = -1
                for i in ix:
                    if i <= ult or i + h >= len(o) or fe[i + h] - fe[i] > 100: continue
                    ult = i + h; g = l * np.sign(r[i]) * (c[i + h] / o[i + 1] - 1) * 1e4; L.append((z["s"], fe[i], g, g - C, g - C))
            d = pd.DataFrame(L, columns=["s", "f", "g", "R", "pb"]).dropna(); q = resumen(d, MS); FILAS.append(dict(idea="14 cascada de 15 min", var=f"u{u} {h // 4}h {nom}", **q))
json.dump(FILAS, open(Path(__file__).parent / "TANDA2_CRIPTO.json", "w"), ensure_ascii=False, indent=0)
pd.set_option("display.width", 250); print(pd.DataFrame(FILAS).to_string())
