"""Hechos con minuto exacto: ¿sigue o se devuelve el movimiento de los 5 minutos posteriores? Uso: minutos.py carpeta_descargas pres.parquet → MINUTOS.csv, REDONDOS.csv

K68: excluye — entrada y salida en la misma sesión; empalme, siguiente y tras hueco afuera."""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

DIR = Path(__file__).resolve().parent; ROOT = DIR.parents[2]; sys.path[:0] = [str(ROOT), str(DIR)]
import series as SR  # noqa: E402
from edgelab.sdk import fichas as F, senales as S  # noqa: E402

GIGANTES = (320193, 789019, 1018724, 1652044, 1326801, 1318605, 1045810, 1730168); SAL = (30, 60, 120, 0); MERC = {"trump": ("NQ", "ES", "CL", "GC", "ZN", "6E"), "gigante": ("NQ", "ES"), "sismo": ("NKD", "6J")}


def hechos(pres):
    p = SR.posteos(); H = {f"trump_{n}": p.ny[p.x.str.contains(r)] for n, r in SR.PALABRAS.items()}; H["trump_todos"] = p.ny
    d = pd.read_parquet(pres, columns=["cik", "form", "acceptanceDateTime"]); d = d[d.cik.isin(GIGANTES) & d.form.astype(str).eq("8-K")]; H["gigante_8k"] = pd.to_datetime(d.acceptanceDateTime, utc=True, format="ISO8601").dt.tz_convert("America/New_York")
    q = pd.read_csv(SR.X / "quakes.csv"); q = q[(q.mag >= 6.5) & q.latitude.between(28, 46) & q.longitude.between(128, 148)]; H["sismo_japon"] = pd.to_datetime(q.time, utc=True).dt.tz_convert("America/New_York"); out = {}
    for k, t in H.items():
        t = pd.Series(np.sort(t.dt.tz_localize(None).to_numpy())); t = t[t.diff().isna() | (t.diff() > pd.Timedelta(minutes=30))]; m = t.dt.hour * 60 + t.dt.minute + 1; f = t.dt.normalize() + pd.to_timedelta((m >= 1080).astype(int), unit="D"); m = np.where(m >= 1080, m - 1440, m); out[k] = np.c_[f.dt.strftime("%Y%m%d").astype(int), m]
    return out


def _base(sym):
    M = S.cargar_con_pasado(sym, ("DESC",)); ok = M.pedidas() & M.contigua & ~M.empalme & ~np.r_[False, M.empalme[:-1]]; C = pd.DataFrame(M.C).ffill(axis=1, limit=5).to_numpy(); u = S.ancho_sesion(M); ok &= np.isfinite(u); return M, ok, C, u, F.costo_puntos(S.MICRO.get(sym, sym), "base")


def _mira(C, u, i, m):
    """Para sesiones i y minutos m: movimiento de los 5 minutos siguientes y retorno posterior, los dos en ATR."""
    j = m - S.M0; z = lambda q: C[i, np.clip(q, 0, C.shape[1] - 1)]; e = z(j + 5); mov = (e - z(j - 1)) / u[i]; fin = 955 - S.M0; return mov, np.array([np.where(j + 5 + h <= C.shape[1] - 1, z(j + 5 + h), np.nan) - e if h else np.where(j + 5 < fin - 15, C[i, fin] - e, np.nan) for h in SAL]) / u[i]


def _mercado(a):
    sym, H = a; M, ok, C, u, co = _base(sym); pos = pd.Series(range(len(M.ses)), index=M.ses); lim = np.flatnonzero(ok); rng = np.random.default_rng(3); F_ = []
    for k, h in H.items():
        if sym not in MERC[k.split("_")[0]]: continue
        i = pos.reindex(h[:, 0]).to_numpy(); q = np.isfinite(i) & (h[:, 1] > S.M0 + 5) & (h[:, 1] < 940); i, m = i[q].astype(int), h[q, 1]; q = ok[i]; i, m = i[q], m[q]; mov, r = _mira(C, u, i, m); q = np.isfinite(mov) & (mov != 0); i, m, mov, r = i[q], m[q], mov[q], r[:, q]
        if len(i) < 15: continue
        cerca = lambda a0, n: lim[np.clip(np.searchsorted(lim, a0)[:, None] + rng.integers(-250, 251, (len(a0), n)), 0, len(lim) - 1)]
        J = cerca(i, 200); mc, rc = _mira(C, u, J.ravel(), np.repeat(m, 200)); mc = mc.reshape(J.shape); rc = rc.reshape(4, *J.shape); par = (np.abs(mc) > np.abs(mov)[:, None] * .67) & (np.abs(mc) < np.abs(mov)[:, None] * 1.5) & (J != i[:, None])
        for corte in (0, .05, .1):
            s = np.abs(mov) >= corte
            for n, v in enumerate(SAL):
                x = np.sign(mov) * r[n]; w = s & np.isfinite(x); y = np.where(par & np.isfinite(rc[n]), np.sign(mc) * rc[n], np.nan)[w]; y = np.nanmean(y, 1); w2 = np.isfinite(y); d = x[w][w2] - y[w2]
                if w2.sum() >= 30: a_ = M.ses[i[w]][w2] // 10000 % 2 == 0; F_.append(dict(hecho=k, mercado=sym, corte=corte, salida=v or "15:55", n=int(w2.sum()), tamano_contra_normal=float(np.median(np.abs(mov)) / np.nanmedian(np.abs(mc))), sigue=float(x[w][w2].mean()), control=float(y[w2].mean()), t_exceso=float(d.mean() / d.std() * len(d) ** .5), par=float(d[a_].mean()), impar=float(d[~a_].mean()), costo=float((co / u[i[w]][w2]).mean())))
    return F_


def _redondos(sym):
    """Primer toque del día, desde 0,1 ATR de distancia, de un número redondo (paso de 1 o 5 seguido de ceros, no menor que 1 ATR) contra el mismo nivel corrido un tercio y dos tercios del paso."""
    M, ok, C, u, co = _base(sym); G = []; H = {}
    for i in np.flatnonzero(ok):
        e = np.log10(u[i]); paso = min(x for x in (10 ** np.floor(e), 5 * 10 ** np.floor(e), 10 ** np.ceil(e)) if x >= u[i] * .999); a = C[i, 571 - S.M0]
        if not np.isfinite(a): continue
        for corr in (0, 1 / 3, 2 / 3):
            b = np.floor(a / paso - corr) * paso + corr * paso
            for niv, s in ((b, -1), (b + paso, 1)):
                if abs(niv - a) < .1 * u[i]: continue
                X = (M.H if s > 0 else M.L)[i, 571 - S.M0:840 - S.M0]; t = np.flatnonzero((X >= niv) if s > 0 else (X <= niv))
                if len(t):
                    j = 571 - S.M0 + t[0] + 1; e0 = C[i, j]; r = [(C[i, j + h] if h else C[i, 955 - S.M0]) - e0 for h in SAL]; G.append((sym, M.ses[i], corr > 0, *(np.array(r) * s / u[i]), co / u[i]))
    return pd.DataFrame(G, columns=["mercado", "fecha", "falso", "m30", "m60", "m120", "cierre", "costo"])


if __name__ == "__main__":
    H = hechos(sys.argv[2])
    with ProcessPoolExecutor(4) as ex:
        T = pd.DataFrame(sum(ex.map(_mercado, [(s, H) for s in ("NQ", "ES", "CL", "GC", "ZN", "6E", "NKD", "6J")]), [])); Q = pd.concat(ex.map(_redondos, S.FUTUROS_16))
    T.round(3).to_csv(DIR / "MINUTOS.csv", index=False, lineterminator="\n"); print({k: len(v) for k, v in H.items()}); print(len(T), "celdas; |t|>2:", (T.t_exceso.abs() > 2).sum(), "; mismo signo en las dos mitades y |t|>2:", ((T.t_exceso.abs() > 2) & (T.par * T.impar > 0)).sum()); print(T[(T.par * T.impar > 0)].sort_values("t_exceso", key=abs, ascending=False).head(25).round(3).to_string()); print(T[T.corte == 0].groupby("hecho").tamano_contra_normal.mean().round(2).to_dict())
    A = []
    for s, g in [*Q.groupby("mercado"), ("TODOS", Q)]:
        for v in ("m30", "m60", "m120", "cierre"):
            a, b = g[~g.falso].groupby("fecha")[v].mean(), g[g.falso].groupby("fecha")[v].mean(); y = a.index.to_numpy() // 10000 % 2 == 0; yb = b.index.to_numpy() // 10000 % 2 == 0; A.append(dict(mercado=s, salida=v, n=int((~g.falso).sum()), redondo=a.mean(), falso=b.mean(), t=(a.mean() - b.mean()) / (a.var() / a.count() + b.var() / b.count()) ** .5, dif_par=a[y].mean() - b[yb].mean(), dif_impar=a[~y].mean() - b[~yb].mean(), costo=g.costo.mean()))
    A = pd.DataFrame(A); A.round(3).to_csv(DIR / "REDONDOS.csv", index=False, lineterminator="\n"); print(A.sort_values("t", key=abs, ascending=False).head(12).round(3).to_string()); print(A[A.mercado == "TODOS"].round(4).to_string())
