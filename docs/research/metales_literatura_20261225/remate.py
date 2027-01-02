"""Remate de lo que quedó: subasta de Londres con costo vigente y Año Nuevo chino. Agrega variantes fuera de la lista: se cuentan aparte."""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
from base import *
from a_subasta import G, L, corta
from b_a_f import CNY, P, cruza


def subasta():
    a1, a3 = corta(G, 10, 30), corta(G, 15, 0); F = []; J = pd.concat([a1, a3])
    # filtro de costo conocido de antemano: esperar 0,013 ATR (bruto publicado, 2010-2024) y operar sólo si el costo previsto es menor
    for n, d in (("diez y media", a1), ("tres de la tarde", a3), ("las dos juntas", J)):
        for corte, a, b in (("todo", 0, 99999999), ("sin 2025-26", 0, 20250101), ("2025", 20250101, 20260101), ("2026", 20260101, 99999999)): F.append(fila(f"{n}, si costo < 0,013 ATR", d[d.c / d.u < .013], corte, a, b))
    r = lambda k: corta(G, 10, 30, atraso=k)
    for k in (1, 2): F.append(fila(f"diez y media, {k} min tarde", r(k), "2025-26", 20250101))
    for i, f in ((-10, 1), (-3, 1), (-5, 5), (-1, 1)): F.append(fila(f"vecina {i} a {f} min", corta(G, 10, 30, ini=i, fin=f), "2025-26", 20250101))
    ver(F, "REMATE_SUBASTA.csv")
    d = a1[a1.ses >= 20250101]; gc = costos.friccion_rt_ticks("GC") - costos.spread_ticks("GC"); usd = pd.DataFrame(dict(MGC=(d.pts - d.c) * 10, GC32=(d.pts - (gc + 3.2) * .1) * 100, GC45=(d.pts - (gc + 4.5) * .1) * 100)); usd.index = d.ses
    print("USD por contrato 2025-26, media / peor caída / por mes\n", pd.DataFrame(dict(media=usd.mean(), t=usd.mean() / usd.std() * len(usd) ** .5, caida=(usd.cumsum() - usd.cumsum().cummax()).min(), por_mes=usd.sum() / len(set(usd.index // 100)))).round(2).to_string()); print("costo en ticks: MGC", d.c.mean() * 10, "GC", gc + 3.2)
    d.assign(neto=d.n, bruto=d.b)[["ses", "bruto", "neto"]].round(4).to_csv(AQUI / "SERIE_SUBASTA_2025_26.csv", index=False)
    todo = a1.assign(anio=a1.ses // 10000); todo["usd_mgc"] = (todo.pts - todo.c) * 10; print("desde 2019, USD por MGC:", todo[todo.ses >= 20190101].usd_mgc.agg(["mean", "sum", "count"]).round(2).to_dict())
    m = pd.read_csv(R / "futuros_flujos_hora_fija_20261225/R2_SERIE_METALES_NOCHE.csv"); print("corr con reapertura", a1.set_index("ses").n.corr(m.set_index("fecha").neto).round(3), "n", len(set(a1.ses) & set(m.fecha)))
    return a1


def chino():
    S = {}
    for s, p in P.items(): S[s] = cruza(p, 960, 960, np.ones(p.n))
    for s, n in (("XPTUSD", "platino"), ("XPDUSD", "paladio")):
        o = oanda(s); a, z = np.r_[np.nan, o.px(960)[:-1]], o.px(960); g = np.r_[99, np.diff(o.q.to_numpy()) / np.timedelta64(1, "D")] <= 4; k = g & np.isfinite(z - a) & np.isfinite(o.u); S[n] = cierra(pd.DataFrame(dict(sym=s, ses=o.ses, pts=z - a, u=o.u, px=a, c=0., cb=0.))[k])
    rng = np.random.default_rng(7); F = []; ini = {c.year: c for c in CNY}; ini.update({2005: pd.Timestamp("2005-02-09"), 2006: pd.Timestamp("2006-01-29"), 2007: pd.Timestamp("2007-02-18")})
    for s, d in S.items():
        d = d[["ses", "b", "pb", "n"]].copy(); q = pd.to_datetime(d.ses.astype(str)); dias = (q - q.dt.year.map(ini)).dt.days
        for a, b in ((-14, -1), (0, 7), (0, 14), (0, 21), (15, 30)):
            k = (dias >= a) & (dias <= b); e = d[k].groupby(d.ses[k] // 10000)[["b", "pb"]].sum(); c = d[(dias >= -30) & (dias <= 60) & ~((dias >= 0) & (dias <= 21))]
            az = []
            for _ in range(2000 if (a, b) == (0, 14) else 0): f = q.dt.year.map({y: rng.integers(-35, 300) for y in ini}); dd = dias - f; az.append(d.b[(dd >= a) & (dd <= b)].mean())
            F.append(dict(metal=s, ventana=f"{a} a {b}", eventos=len(e), ruedas=int(k.sum()), atr_por_rueda=round(d.b[k].mean(), 3), atr_por_evento=round(e.b.mean(), 3), t_evento=round(t(e.b), 1), pb_evento=round(e.pb.mean()), positivos=int((e.b > 0).sum()), desde2013=round(e.b[e.index >= 2013].mean(), 3), t13=round(t(e.b[e.index >= 2013]), 1), sin2526=round(e.b[e.index < 2025].mean(), 3), control_rueda=round(c.b.mean(), 3), p_azar=round(np.mean(np.array(az) >= d.b[k].mean()), 3) if az else np.nan))
    ver(F, "REMATE_CHINO.csv")


if __name__ == "__main__": subasta(); chino()
