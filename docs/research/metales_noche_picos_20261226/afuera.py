"""Una lectura de LECTURA.md en platino y paladio (OANDA) y en oro, plata y cobre viejos. Uso: afuera.py <matrices> <oanda>."""
# K68: no aplica en OANDA (al contado, sin vencimientos); los futuros ajustan en `noche.py`.
import sys
from pathlib import Path
import numpy as np, pandas as pd
AQ = Path(__file__).resolve().parent; sys.path.insert(0, str(AQ))
import noche as N
from edgelab.holdout import a5_bloque
FIN = {"XAUUSD": 20080220, "XAGUSD": 20080304, "XCUUSD": 20120506}


def contado(s, T):
    d = pd.concat([pd.read_parquet(f) for f in sorted(Path(T).glob(f"{s}_*.parquet"))]); ny = pd.to_datetime(d.time, unit="s", utc=True).dt.tz_convert("America/New_York").dt.tz_localize(None) + pd.Timedelta(hours=6)
    ses = ny.dt.strftime("%Y%m%d").astype(int).to_numpy(); mi = (ny.dt.hour * 60 + ny.dt.minute).to_numpy(); ok = {x: a5_bloque(int(x)) == "DESC" and x <= FIN.get(s, 99999999) and pd.Timestamp(str(x)).weekday() < 5 for x in np.unique(ses)}
    k = np.array([ok[x] for x in ses]) & (mi < 1365); q, i = np.unique(ses[k], return_inverse=True); P = np.full((5, len(q), 1380), np.nan)
    for j, c in enumerate(("open", "high", "low", "close", "volume")): P[j, i, mi[k]] = d[c].to_numpy()[k]
    n = np.isfinite(P[0]).sum(1); P, q = P[:, n > 200], q[n > 200]; f = pd.to_datetime(q.astype(str)); cont = np.r_[False, np.diff(f).astype("timedelta64[D]").astype(int) <= 5]
    u = pd.Series(np.nanmax(P[1], 1) - np.nanmin(P[2], 1)).groupby(np.cumsum(~cont)).transform(lambda y: y.rolling(20, min_periods=10).mean().shift(1)).to_numpy(); return N.Panel(s, *P, u, q, np.isfinite(u), cont, lambda a, b: np.zeros(len(a)))


def con_picos(Ps, k, ks=(2, 4, 8), lims=(.25, .5)):
    R = []
    for p in Ps:
        f, j, l = N.golpe(p, k); T = N.ops(p, f, j, l, 480); T["sigue"] = N.ops(p, f, j, l, 480, sigue=4).bruto; T["tarde5"] = N.ops(p, f, j, l, 480, tarde=5).bruto
        for a in ks:
            for b in lims: q = N.picos(p.h15, p.l15, p.u, p.cad, f, np.nan_to_num(T.ent.to_numpy()), T.pe.to_numpy(), np.asarray(l), a, b); T[f"suma k{a} {b}"] = q[:, 0]; T[f"cuantos k{a} {b}"] = q[:, 2]
        R.append(T)
    T = pd.concat(R, ignore_index=True); return T[np.isfinite(T.bruto)]


def dif(T, q, col="bruto"):
    a, b = (T[z].groupby("fecha")[col].mean() for z in (q, ~q)); e = lambda x: x.var() / len(x); return dict(no_hay=len(T[q]), bruto_no=a.mean(), t_no=a.mean() / e(a) ** .5, hay=len(T[~q]), bruto_hay=b.mean(), dif=a.mean() - b.mean(), t=(a.mean() - b.mean()) / (e(a) + e(b)) ** .5)


if __name__ == "__main__":
    d, o = sys.argv[1:3]; pd.set_option("display.width", 220); Fu = [N.futuro(s, Path(d)) for s in N.FUT]; G = {"platino y paladio": [contado(s, o) for s in ("XPTUSD", "XPDUSD")], "oro, plata y cobre viejos": [contado(s, o) for s in ("XAUUSD", "XAGUSD", "XCUUSD")]}; S = []
    for k in (.2, .3):
        F0 = con_picos(Fu, k)
        for g, Ps in {"futuros (eligió)": Fu, **G}.items():
            T = con_picos(Ps, k); x = T.groupby("fecha")[["bruto", "sigue"]].mean(); z = x.sigue - x.bruto; print(f"\n{g}, golpe {k}: {len(T)} operaciones, bruto {x.bruto.mean():+.3f}; siguiendo picos {x.sigue.mean():+.3f}, diferencia {z.mean():+.4f} (t {z.mean() / z.std() * len(z) ** .5:.1f})")
            for c in [c for c in T if c.startswith(("suma", "cuantos"))]:
                W = T[np.isfinite(T[c])]; m = np.nanmedian(F0[c]); r = dict(grupo=g, golpe=k, puntaje=c, **dif(W, (W[c] <= m).to_numpy())); a, b = np.nanquantile(F0[c], [1 / 3, 2 / 3]); y = lambda q: W[q].groupby("fecha").bruto.mean().mean(); S.append({**r, "t33_no": y(W[c] <= a), "t33_medio": y((W[c] > a) & (W[c] <= b)), "t33_hay": y(W[c] > b)})
            if k == .2 and g.startswith("plat"):
                c = "suma k4 0.5"; W = T[np.isfinite(T[c])]; q = (W[c] <= np.nanmedian(F0[c])).to_numpy(); print("PRINCIPAL", {a: round(float(b), 3) for a, b in dif(W, q).items()}); print(" 5 min tarde", {a: round(float(b), 3) for a, b in dif(W, q, "tarde5").items()})
                for s in ("XPTUSD", "XPDUSD"): w = (W.sym == s).to_numpy(); print(" ", s, {a: round(float(b), 3) for a, b in dif(W[w], q[w]).items()})
                for n, w in (("hasta 2017", W.fecha < 20180101), ("desde 2018", W.fecha >= 20180101)): w = w.to_numpy(); print(" ", n, {a: round(float(b), 3) for a, b in dif(W[w], q[w]).items()})
    S = pd.DataFrame(S).round(3); S.to_csv(AQ / "AFUERA.csv", index=False); print(S.to_string(index=False))
