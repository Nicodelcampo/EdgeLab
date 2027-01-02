"""YEN_PAGO medida en el futuro 6J real y, los mismos días, en USDJPY al contado de Dukascopy. Sólo se muestran días DESC.
K68: excluye — el motor de fichas no opera la sesión del cambio de contrato ni la siguiente."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(ROOT))
from edgelab import costos  # noqa: E402
from edgelab.sdk import fichas as F, senales as S  # noqa: E402

AQUI = Path(__file__).parent; M0 = S.M0
FICHA = dict(id="YEN_PAGO", senal="PAGO_JAPON", mercados=["6J"], ventana=["09:55", "02:00"], zona="Asia/Tokyo", unidad="tr20", costo="hora")


def contado():
    """USDJPY (compra) por sesión y minuto de Nueva York. El reloj del archivo es Nueva York + 7 h todo el año (se comprueba abajo contra 6J)."""
    b = pd.read_csv(ROOT / "data/m1dk/USDJPY_M1_dukas-M1-.csv", usecols=["Date", "Time", "Open", "High", "Low", "Close"], dtype={"Date": str})
    b = b[b.Date < "20260930"]; t = pd.to_datetime(b.Date + b.Time, format="%Y%m%d%H:%M:%S") - pd.Timedelta(hours=7); return b.assign(t=t).set_index("t")[["Open", "High", "Low", "Close"]].set_axis(list("ohlc"), axis=1)


def como_mercado(b, M):
    """Las velas al contado puestas en las mismas sesiones que 6J, con el signo del yen (precio negativo de USDJPY) para que «comprar» sea comprar yenes."""
    ses = pd.to_datetime(M.ses.astype(str)); f = (b.index + pd.Timedelta(hours=6)).normalize(); m = ((b.index - f) / pd.Timedelta(minutes=1)).to_numpy().astype(int)
    i = ses.searchsorted(f); i = np.minimum(i, len(ses) - 1); ok = (ses[i] == f) & (m >= M0) & (m - M0 < M.O.shape[1]); X = {}
    for k in "ohlc": X[k] = np.full(M.O.shape, np.nan); X[k][i[ok], m[ok] - M0] = -b[k].to_numpy(float)[ok]
    return X["o"], X["l"], X["h"], X["c"]


def med(x, fecha):
    x = pd.Series(np.asarray(x, float)); n = len(x); a = x.groupby(np.asarray(fecha) // 10000).sum()
    return dict(n=n, media=round(x.mean(), 3), t=round(x.mean() / x.std() * n ** .5, 1) if n > 2 else np.nan, aciertos=round((x > 0).mean(), 2), anios=f"{(a > 0).sum()}/{len(a)}")


def main():
    M = S.cargar_con_pasado("6J"); out = []; pinta = lambda n, d: out.append(dict(corte=n, **d))
    D = F.operar(M, FICHA, detalle=True); E = D[D.clase == "EVENTO"].copy(); N = D[D.clase == "NADA"]; pv = costos.tick_value_usd("6J") / costos.tick_size("6J")
    E["usd"] = E.R * E.riesgo_pts * pv; print("6J", M.ses[0], M.ses[-1], "eventos", len(E), "costo medio", E.costo.mean().round(4), "unidad USD", round((E.riesgo_pts * pv).median()))
    pinta("6J bruto", med(E.bruto, E.fecha)); pinta("6J neto", med(E.R, E.fecha)); pinta("6J neto adverso", med(E.R_adv, E.fecha)); pinta("placebo: días sin pago, bruto", med(N.bruto, N.fecha)); pinta("placebo: días sin pago, neto", med(N.R, N.fecha))
    dia = E.fecha % 100; fin = ~dia.isin([23, 24, 25])
    for n, q in (("hasta 2012", E.fecha < 20130101), ("2013-2019", E.fecha.between(20130101, 20191231)), ("desde 2020", E.fecha >= 20200101), ("años pares", E.fecha // 10000 % 2 == 0), ("años impares", E.fecha // 10000 % 2 == 1), ("día 25", ~fin), ("último hábil", fin)):
        pinta(f"neto, {n}", med(E.R[q], E.fecha[q]))
    s = E.R.sort_values(); pinta("neto, sin los 10 mejores", med(s[:-10], E.fecha[s.index[:-10]]))
    for k in (1, 5, 10, 30): x = F.operar(M, {**FICHA, "espera": k}); x = x[x.clase == "EVENTO"]; pinta(f"neto, {k} min tarde", med(x.R, x.fecha))
    for h in ("23:30", "00:30", "03:00", "04:00"): x = F.operar(M, {**FICHA, "ventana": ["09:55", h]}); x = x[x.clase == "EVENTO"]; pinta(f"neto, salida {h}", med(x.R, x.fecha))
    # dos días al azar por mes entre los DESC con dato
    T = pd.concat([E, N]); g = [v for _, v in T.groupby(T.fecha // 100).bruto.apply(np.array).items()]; ne = E.groupby(E.fecha // 100).size().reindex(sorted(set(T.fecha // 100)), fill_value=0).to_numpy(); r = np.random.default_rng(7)
    az = np.array([np.concatenate([r.choice(v, k, replace=False) for v, k in zip(g, ne)]).mean() for _ in range(3000)]); print("azar: media", az.mean().round(3), "máx", az.max().round(3), "p", ((az >= E.bruto.mean()).sum() + 1) / 3001)
    # los mismos días al contado
    b = contado(); O, H, L, C = como_mercado(b, M); r6 = np.diff(np.log(M.C), axis=1); rc = np.diff(-np.log(-C), axis=1); an = M.ses // 10000; pd_ = M.pedidas(); cor = {}
    for y in sorted(set(an)):
        q = (an == y) & pd_; v = [(lambda a, c: np.corrcoef(a[z := np.isfinite(a) & np.isfinite(c)], c[z])[0, 1])(r6[q][:, 60:-60].ravel(), np.roll(rc[q], k, 1)[:, 60:-60].ravel()) if q.any() else np.nan for k in (-60, 0, 60)]; cor[int(y)] = np.round(v, 2).tolist()
    print("correlación por minuto 6J-contado con reloj corrido -60/0/+60:", cor)
    X = S.Mercado("6J", M.ses, M.bloque, M.contigua, np.zeros(len(M.ses), bool), O, H, L, C, M.S, None); X.pide = M.pide; h, l = X.rango(M0, 1000); cs = X.ultimo(1000); pc = np.r_[np.nan, cs[:-1]]; pc[~M.contigua] = np.nan
    tr = np.fmax(h, pc) - np.fmin(l, pc); u = pd.Series(tr).rolling(20, min_periods=15).mean().shift(1).to_numpy(); W = F.operar(X, {**FICHA, "costo": "fijo"}, unidad=u, detalle=True); e = W[W.clase == "EVENTO"]; n = W[W.clase == "NADA"]
    pinta("contado bruto, desde 2006", med(e.bruto, e.fecha)); pinta("contado, días sin pago, bruto", med(n.bruto, n.fecha))
    j = E.merge(e, on="fecha", suffixes=("", "_c")); print("mismos días", len(j), "corr", j.bruto.corr(j.bruto_c).round(3)); pinta("mismos días: 6J bruto", med(j.bruto, j.fecha)); pinta("mismos días: contado bruto", med(j.bruto_c, j.fecha))
    # compra y venta reales de 2023 en adelante
    p = pd.read_parquet(ROOT / "data/dukascopy_m1/USDJPY_m1.parquet", columns=["time_utc_ns", "bid_open", "ask_open"]); t = pd.to_datetime(p.time_utc_ns, utc=True).dt.tz_convert("America/New_York").dt.tz_localize(None); p = p.assign(s=p.ask_open - p.bid_open, t=t).drop_duplicates("t").set_index("t").s
    x = e[e.fecha >= 20230101]; f = pd.to_datetime(x.fecha.astype(str)); sp = lambda m: p.reindex(f + pd.to_timedelta(m, unit="m")).to_numpy(); c = (sp(x.m_ent) + sp(x.m_sal)) / 2 / x.unidad.to_numpy(); q = np.isfinite(c); print("spread al contado 2023+, en rango medio", np.nanmean(c).round(4), "n", q.sum()); pinta("contado neto con spread real, 2023+", med(x.bruto.to_numpy()[q] - c[q], x.fecha[q]))
    pinta("contado bruto menos ese spread, desde 2006", med(e.bruto - np.nanmean(c), e.fecha))
    R = pd.DataFrame(out); print(R.to_string(index=False)); R.to_csv(AQUI / "TABLA.csv", index=False)
    a = E.groupby(E.fecha // 10000).agg(n=("R", "size"), neto=("R", "sum"), usd=("usd", "sum")).round(2); print(a.T.to_string()); print("USD por op", E.usd.mean().round(1), "desde 2020", E.usd[E.fecha >= 20200101].mean().round(1), "desvío", E.usd.std().round(0), "peor", E.usd.min().round(0), "peor recorrido", (E.mae * E.riesgo_pts * pv).max().round(0), "por mes DESC", round(len(E) / len(set(T.fecha // 100)), 2))
    E[["fecha", "bruto", "costo", "R", "usd"]].round(4).to_csv(AQUI / "SERIE_6J.csv", index=False)


if __name__ == "__main__": main()
