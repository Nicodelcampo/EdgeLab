"""Una lectura de la regla congelada (LECTURA.md) en OANDA. Uso: probar.py <carpeta_temporal>."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, "/home/user/EdgeLab")
from edgelab.holdout import a5_bloque
T, AQUI = Path(sys.argv[1]), Path(__file__).parent
FIN = {"XAUUSD": 20080220, "XAGUSD": 20080304, "XCUUSD": 20120506}          # hasta donde la muestra de futuros no había empezado
NM = 1365                                                                  # minutos desde 18:00 hasta 16:45 NY


def panel(s):
    d = pd.concat([pd.read_parquet(f, columns=["time", "open", "high", "low"]) for f in sorted(T.glob(f"{s}_*.parquet"))])
    ny = pd.to_datetime(d.time, unit="s", utc=True).dt.tz_convert("America/New_York").dt.tz_localize(None) + pd.Timedelta(hours=6)
    ses = ny.dt.strftime("%Y%m%d").astype(int).to_numpy(); m = (ny.dt.hour * 60 + ny.dt.minute).to_numpy()
    ok = {x: a5_bloque(int(x)) == "DESC" and x <= FIN.get(s, 99999999) and pd.Timestamp(str(x)).weekday() < 5 for x in np.unique(ses)}
    k = np.array([ok[x] for x in ses]) & (m < NM); q, i = np.unique(ses[k], return_inverse=True); P = np.full((3, len(q), NM), np.nan)
    for j, c in enumerate(("open", "high", "low")): P[j, i, m[k]] = d[c].to_numpy()[k]
    n = np.isfinite(P[0]).sum(1); P, q = P[:, n > 200], q[n > 200]
    r = np.nanmax(P[1], 1) - np.nanmin(P[2], 1); u = pd.Series(r).rolling(20, min_periods=10).mean().shift(1).to_numpy()
    return q, P, u


def px(O, m, esp=5):
    """Primera apertura disponible en [m, m+esp)."""
    r = np.full(len(O), np.nan); m = np.broadcast_to(m, len(O)); i = np.arange(len(O))
    for e in range(esp): c = np.minimum(m + e, NM - 1); r = np.where(np.isnan(r), O[i, c], r)
    return r


def regla(s, ref=5, tope=120, sal=480, k=.2):
    q, (O, H, L), u = panel(s); p0 = px(O, ref); w = slice(ref + 1, tope); lo, hi = p0 - k * u, p0 + k * u
    with np.errstate(invalid="ignore"): c, v = L[:, w] < lo[:, None], H[:, w] > hi[:, None]
    jc, jv = np.where(c.any(1), c.argmax(1), 9999), np.where(v.any(1), v.argmax(1), 9999); lado = np.where(jc < jv, 1, np.where(jv < jc, -1, 0)); j = np.minimum(jc, jv) + ref + 1; ex = px(O, sal)
    d = pd.DataFrame(dict(sym=s, ses=q, lado=lado, limite=lado * (ex - np.where(lado > 0, lo, hi)) / u))
    for a in (1, 6, 16): d[f"m{a}"] = lado * (ex - px(O, np.minimum(j + a, NM - 1))) / u
    d["pb_atr"] = u / p0 * 1e4; return d[(lado != 0) & np.isfinite(d.m1)]


def fila(n, d):
    r = dict(corte=n, ops=len(d), dias=d.ses.nunique())
    for c in ("limite", "m1", "m6", "m16"): x = d.groupby("ses")[c].mean().dropna(); r[c] = round(x.mean(), 4); r["t_" + c] = round(x.mean() / x.std() * len(x) ** .5, 2)
    x = d.groupby("ses").m1.mean().sort_values(); r["sin10"] = round(x.iloc[:-10].mean(), 4); a = d.groupby(d.ses // 10000).m1.mean(); r["anios+"] = f"{(a > 0).sum()}/{len(a)}"; r["atr_pb"] = round(d.pb_atr.mean()); return r


if __name__ == "__main__":
    PR, SE = ["XPTUSD", "XPDUSD"], ["XAUUSD", "XAGUSD", "XCUUSD"]; A = {s: regla(s) for s in PR + SE}; J = lambda l, X=A: pd.concat([X[s] for s in l]); p = J(PR); R = [fila("PRINCIPAL platino+paladio", p)] + [fila(s, A[s]) for s in PR]
    R += [fila(f"principal {n}", p[(p.ses >= a) & (p.ses < b)]) for n, a, b in (("2005-2011", 0, 20120101), ("2012-2018", 20120101, 20190101), ("2019-2026", 20190101, 99999999))]
    R += [fila("SEGUNDA oro+plata+cobre antes", J(SE))] + [fila(s, A[s]) for s in SE]
    for n, a, b, c in (("placebo 09:30", 930, 1045, 1355), ("placebo 12:00", 1080, 1195, 1355)): R.append(fila(n + " platino+paladio", pd.concat([regla(s, a, b, c) for s in PR])))
    R = pd.DataFrame(R); R.to_csv(AQUI / "PRUEBA.csv", index=False); print(R.to_string(index=False))
