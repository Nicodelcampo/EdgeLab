"""K68: intrasesión — todo entra y sale en la misma rueda. VIX por minuto contra el índice, sólo DESC: la pista de la apertura con control por tamaño, y el VIX como filtro de las reglas. Uso: vix_minuto.py VIX.parquet CARPETA_LOCAL"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

AQUI = Path(__file__).parent; sys.path.insert(0, str(AQUI.parent / "optimizar_intradia_20261228"))
from base import tablas  # noqa: E402

from edgelab import costos  # noqa: E402
from edgelab.holdout import a5_bloque  # noqa: E402
from edgelab.sdk import senales as S  # noqa: E402

VENTANAS, SORTEOS, ARRASTRE = (15, 30), 2000, 30          # Dukascopy sólo anota una vela cuando el VIX cambia: el último precio sigue valiendo
W = lambda m: m - S.M0


def cargar_vix(f, ses):
    """Último precio del VIX al cierre de cada minuto, una fila por sesión de `ses`; se arrastra `ARRASTRE` minutos como mucho. Lo que no es DESC no entra."""
    d = pd.read_parquet(f); t = d.ts.dt.tz_convert("America/New_York").dt.tz_localize(None); n = t + pd.Timedelta(hours=6); s = (n.dt.year * 10000 + n.dt.month * 100 + n.dt.day).to_numpy(); j = (n.dt.hour * 60 + n.dt.minute).to_numpy(); ok = {x for x in np.unique(s) if a5_bloque(int(x)) == "DESC"}
    i = pd.Series(np.arange(len(ses)), ses).reindex(s).to_numpy(); q = np.isfinite(i) & np.isin(s, list(ok)) & (j < S.COLUMNAS_MIN); X = np.full((len(ses), S.COLUMNAS_MIN), np.nan); X[i[q].astype(int), j[q]] = d.close.to_numpy(float)[q]; return pd.DataFrame(X).ffill(axis=1, limit=ARRASTRE).to_numpy()


def dif(r, c): a, b = r[c], r[~c]; return a.mean() - b.mean(), (a.mean() - b.mean()) / (a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b)) ** .5


def sorteo(r, c, g, azar):
    """Probabilidad de una diferencia así de grande si «confirma» se reparte al azar dentro de cada grupo."""
    d = dif(r, c)[0]; o = np.argsort(g, kind="stable"); z = 0
    for _ in range(SORTEOS): k = np.lexsort((azar.random(len(g)), g)); p = np.empty(len(g), bool); p[o] = c[k]; z += r[p].mean() - r[~p].mean() >= d
    return (z + 1) / (SORTEOS + 1)


def apertura(f):
    G = []; az = np.random.default_rng(3)
    for s in ("NQ", "ES", "RTY", "YM"):
        M = S.cargar_con_pasado(s, ("DESC",)); Q = cargar_vix(f, M.ses); a = S.ancho_sesion(M); C = pd.DataFrame(M.C).ffill(axis=1, limit=5).to_numpy(); ab = M.O[:, W(570)]
        for v in VENTANAS:
            m = C[:, W(570 + v - 1)] - ab; x = Q[:, W(570 + v - 1)] - Q[:, W(569)]; r = np.sign(m) * (C[:, W(954)] - M.O[:, W(570 + v)]) / a; q = np.isfinite(r) & np.isfinite(x) & (m != 0) & (x != 0) & M.pedidas() & ~M.empalme
            r, c, t, y = r[q], (np.sign(m) != np.sign(x))[q], np.abs(m / a)[q], M.ses[q] // 10000; h = pd.Series(t).groupby(y).rank(pct=True).to_numpy(); g = y * 10 + np.minimum((h * 3).astype(int), 2); d, td = dif(r, c); co = costos.friccion_rt_usd({"NQ": "MNQ", "ES": "MES", "RTY": "M2K", "YM": "MYM"}[s], "base") / {"NQ": 2, "ES": 5, "RTY": 5, "YM": .5}[s] / np.nanmean(a[q][-60:]); k = len(r) // 2
            G.append(dict(mercado=s, ventana=v, n=len(r), confirma=int(c.sum()), neto_confirma=r[c].mean() - co, t_confirma=r[c].mean() / r[c].std() * c.sum() ** .5, neto_desmiente=r[~c].mean() - co, dif=d, t_dif=td, p_control=sorteo(r, c, g, az), dif_mitad1=dif(r[:k], c[:k])[0], dif_mitad2=dif(r[k:], c[k:])[0], tam_confirma=t[c].mean(), tam_desmiente=t[~c].mean()))
    return pd.DataFrame(G)


def filtros(f, local):
    G, T = [], []; az = np.random.default_rng(4)
    for n, s, M, x in tablas(local):
        Q = cargar_vix(f, M.ses); i, m = x.i.to_numpy(int), x.m0.to_numpy(int); r = (x.b - x.costo).to_numpy(); L = x.lado.to_numpy(); y = x.fecha.to_numpy() // 10000
        for nom, desde in (("desde_apertura", np.full(len(x), W(569))), ("30_minutos", m - 31)):
            z = np.where((m > desde + 1) & (desde >= 0) & (m > W(575)), Q[i, np.maximum(m - 1, 0)] - Q[i, np.clip(desde, 0, S.COLUMNAS_MIN - 1)], np.nan); q = np.isfinite(z) & (z != 0) & np.isfinite(r); c = (L * z < 0)[q]
            if min(c.sum(), (~c).sum()) < 20: continue
            T.append(pd.DataFrame(dict(regla=n, filtro=nom, r=r[q], c=c, y=y[q]))); d, td = dif(r[q], c); G.append(dict(regla=n, filtro=nom, n=int(q.sum()), a_favor=int(c.sum()), neto_favor=r[q][c].mean(), neto_contra=r[q][~c].mean(), dif=d, t_dif=td, p=sorteo(r[q], c, y[q], az)))
    T = pd.concat(T)
    for nom, h in T.groupby("filtro"): d, td = dif(h.r.to_numpy(), h.c.to_numpy()); G.append(dict(regla="TODAS", filtro=nom, n=len(h), a_favor=int(h.c.sum()), neto_favor=h.r[h.c].mean(), neto_contra=h.r[~h.c].mean(), dif=d, t_dif=td, p=sorteo(h.r.to_numpy(), h.c.to_numpy(), pd.factorize(h.regla + h.y.astype(str))[0], az)))
    G = pd.DataFrame(G); q = G.p.rank() / len(G) * .1; G["pasa_bh"] = G.p <= max((p for p, u in zip(G.p, q) if p <= u), default=-1); return G


def main():
    f, local = sys.argv[1], Path(sys.argv[2]); pd.set_option("display.width", 230, "display.max_columns", 30); A = apertura(f); A.round(4).to_csv(AQUI / "APERTURA.csv", index=False); print(A.round(3).to_string()); B = filtros(f, local); B.round(4).to_csv(AQUI / "FILTROS.csv", index=False); print(B.round(3).to_string())


if __name__ == "__main__": main()
