"""K68: ajusta — matrices de base.py; entra y sale en la misma rueda. ¿El cierre del Nasdaq con tensión suma a T y ORB_NQ? Uso: medir.py MATRICES TRES.pkl -> CSV. En USD por micro."""
import sys
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import numpy as np, pandas as pd
AQ = Path(__file__).resolve().parent; _s = spec_from_file_location("base_mom", AQ.parent / "momentum_con_motivo_20261226/base.py"); B = module_from_spec(_s); sys.modules["base_mom"] = B; _s.loader.exec_module(B)
PUNTO = dict(NQ=2., ES=5., YM=.5, RTY=5.)                                  # USD por punto del micro


def tension(ses, nivel):
    """(tensión, hay dato) de cada sesión con el último VIX publicado ANTES de esa fecha."""
    v = pd.read_parquet("data/m1nt8/cboe_volatility_daily.parquet", columns=["vix_close", "vix9d_close"]).dropna(); k = pd.to_datetime(v.index).strftime("%Y%m%d").astype(int).to_numpy(); j = np.searchsorted(k, ses, "left") - 1
    d = (pd.to_datetime(ses.astype(str)) - pd.to_datetime(k[np.maximum(j, 0)].astype(str))).days.to_numpy(); a = v.to_numpy()[np.maximum(j, 0)]; return (a[:, 0] > nivel) | (a[:, 1] > a[:, 0]), (j >= 0) & (d <= 5)


def regla(M, nivel=22., ent=902):
    """Una fila por rueda con dato: neto en USD de un micro, tensión y tamaño del movimiento desde las 09:30."""
    te, hay = tension(M.ses, nivel); a, b = (np.asarray(M.O[:, x - B.M0], float) for x in (570, ent - 2)); mv = b - a; i = np.flatnonzero(M.ok & hay & (M.ses >= 20120101) & np.isfinite(mv) & (mv != 0)); u = M.u[i]
    riesgo = 236. / PUNTO[M.sym]; x = B.operar(M, i, ent, 955, np.sign(mv[i]), stop=riesgo / u); f = pd.Series(np.arange(len(M.ses)), M.ses).reindex(x.fecha).to_numpy(int); q = x.u.to_numpy() * PUNTO[M.sym]
    return x.assign(te=te[f], tam=np.abs(mv[f]) / x.u, bruto=x.bruto * q, neto=(x.bruto - x.costo) * q, y=x.fecha // 10000)


def t(r): r = np.asarray(r, float); return r.mean() / r.std(ddof=1) * np.sqrt(len(r)) if len(r) > 5 else np.nan


def fila(que, x):
    r = x.neto; return dict(que=que, n=len(x), bruto=x.bruto.mean(), neto=r.mean(), t=t(r), total=r.sum(), sin5=np.sort(r)[:-5].sum() if len(r) > 5 else np.nan)


def sorteo(x, az, n=4000):
    """p de una cola: diferencia con y sin tensión, repartiendo la etiqueta dentro de año × tercio de tamaño."""
    g = (x.y * 10 + x.groupby("y").tam.transform(lambda s: pd.qcut(s.rank(method="first"), 3, labels=False))).to_numpy(int); r, c = x.neto.to_numpy(), x.te.to_numpy(); o = np.argsort(g, kind="stable"); r, c, g = r[o], c[o], g[o]; w = np.zeros(len(r)); R = r - pd.Series(r).groupby(g).transform("mean").to_numpy()
    d = R[c].mean(); s = [R[c[np.lexsort((az.random(len(r)), g))]].mean() for _ in range(n)]; return r[c].mean() - r[~c].mean(), d, (1 + np.sum(np.array(s) >= d)) / (n + 1)


def main():
    dir_, az = Path(sys.argv[1]), np.random.default_rng(11); M = B.Mkt("NQ", dir_); X = regla(M); P = {k: v for k, v in pd.read_pickle(sys.argv[2]).items() if k in ("T", "ORB_NQ")}; F = []; R20 = X[X.y >= 2020]; E = R20[R20.te]
    for n, x in (("con tensión 2012-2019", X[X.te & (X.y < 2020)]), ("con tensión desde 2020", E), ("2020-2022", E[E.y <= 2022]), ("2023-2026", E[E.y >= 2023]), ("sin tensión desde 2020", R20[~R20.te]), ("compras", E[E.lado > 0]), ("ventas", E[E.lado < 0])): F.append(fila(n, x))
    for y, x in E.groupby("y"): F.append(fila(str(y), x))
    dif, difc, p = sorteo(R20, az)
    cal = M.ses[M.ok & (M.ses >= 20200101)]; col = lambda x, v: pd.Series(np.asarray(v, float), x.fecha.to_numpy()).groupby(level=0).sum().reindex(cal).fillna(0.); D = {k: col(x, (x.b - x.costo) * x.a * 2) for k, x in P.items()}; D["CIERRE"] = col(E, E.neto); D = pd.DataFrame(D)
    ab = {k: col(x, x.lado * ((x.m0 + B.M0 < 902) & (x.y0 + B.M0 > 902))) for k, x in P.items()}; l = col(E, E.lado); s = pd.DataFrame(ab).sum(axis=1); et = np.where(s == 0, "ninguna abierta", np.where(s * l > 0, "abiertas para el mismo lado", "abiertas en contra")); et = pd.Series(et, cal).reindex(E.fecha).to_numpy()
    for k in ("ninguna abierta", "abiertas para el mismo lado", "abiertas en contra"): F.append(fila(k, E[et == k]))
    q = np.isin(cal, E.fecha); A = np.c_[np.ones(q.sum()), D.loc[q, ["T", "ORB_NQ"]]]; y = D.CIERRE.to_numpy()[q]; be, *_ = np.linalg.lstsq(A, y, rcond=None); e = y - A @ be; I = np.linalg.inv(A.T @ A); se = np.sqrt(np.diag(I @ (A.T * e ** 2) @ A @ I))
    sh = lambda Z: Z.mean() / Z.std(ddof=1) * np.sqrt(252); b0, b1 = D[["T", "ORB_NQ"]].sum(axis=1).to_numpy(), D.sum(axis=1).to_numpy(); libre = b0 + D.CIERRE.to_numpy() * (s == 0).to_numpy(); n = len(b0); ix = (az.integers(0, n, (4000, n // 10 + 1))[:, :, None] + np.arange(10)).reshape(4000, -1)[:, :n] % n
    ca = lambda Z: float((np.maximum.accumulate(np.r_[0, Z.cumsum()]) - np.r_[0, Z.cumsum()]).max()); Q = []
    for nom, Z in (("T + ORB_NQ", b0), ("más el cierre", b1), ("más el cierre sólo si están cerradas", libre)): g = Z[ix]; g0 = b0[ix]; Q.append(dict(canasta=nom, usd_mes=Z.mean() * 21, sharpe=sh(Z), caida=ca(Z), mejora=sh(Z) - sh(b0), p_mejora=float(np.mean(g.mean(1) / g.std(1) <= g0.mean(1) / g0.std(1))) if nom != "T + ORB_NQ" else np.nan))
    V = [fila(f"NQ VIX {v:g} entrada {h}", (lambda x: x[x.te & (x.y >= 2020)])(regla(M, v, h))) for v in (18., 20., 22., 25.) for h in (872, 902, 932)]
    for m in ("ES", "YM", "RTY"): x = regla(B.Mkt(m, dir_)); x = x[x.y >= 2020]; V += [fila(f"{m} con tensión", x[x.te]), fila(f"{m} sin tensión", x[~x.te])]
    C = pd.DataFrame([dict(prueba="1 dos períodos", valor=min(E[E.y <= 2022].neto.mean(), E[E.y >= 2023].neto.mean()), pasa=min(E[E.y <= 2022].neto.mean(), E[E.y >= 2023].neto.mean()) > 0), dict(prueba="2 la tensión separa: diferencia", valor=dif, p=p, pasa=p <= .05), dict(prueba="3 queda descontando T y ORB_NQ", valor=be[0], t=be[0] / se[0], pasa=be[0] / se[0] >= 2), dict(prueba="4 con las dos cerradas", valor=E.neto[et == "ninguna abierta"].mean(), t=t(E.neto[et == "ninguna abierta"]), pasa=E.neto[et == "ninguna abierta"].mean() > 0)])
    print("diferencia a igual tamaño", round(difc, 2), "pendientes T/ORB", be[1:].round(3), "correlación diaria", D.corr().CIERRE.round(3).to_dict(), "correl. días con regla", D[q].corr().CIERRE.round(3).to_dict())
    for nom, Z in (("TABLA", pd.DataFrame(F)), ("CRITERIOS", C), ("CANASTA", pd.DataFrame(Q)), ("VECINOS", pd.DataFrame(V))): Z.round(4).to_csv(AQ / f"{nom}.csv", index=False); print(nom); print(Z.round(3).to_string())


if __name__ == "__main__": main()
