"""A y A': subasta de Londres (Sytnyk 2026; Caminschi y Heaney 2014)."""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
from base import *

G, S = panel("GC"), panel("SI"); L = "Europe/London"
FER = {pd.Timestamp(x) for x in "2008-03-24 2008-05-05 2008-05-26 2008-08-25 2009-04-13 2009-05-04 2009-05-25 2009-08-31 2010-04-05 2010-05-03 2010-05-31 2010-08-30 2011-04-25 2011-04-29 2011-05-02 2011-05-30 2011-08-29 2012-04-09 2012-05-07 2012-06-04 2012-06-05 2012-08-27 2013-04-01 2013-05-06 2013-05-27 2013-08-26 2014-04-21 2014-05-05 2014-05-26 2014-08-25 2015-04-06 2015-05-04 2015-05-25 2015-08-31 2016-03-28 2016-05-02 2016-05-30 2016-08-29 2017-04-17 2017-05-01 2017-05-29 2017-08-28 2018-04-02 2018-05-07 2018-05-28 2018-08-27 2019-04-22 2019-05-06 2019-05-27 2019-08-26 2020-04-13 2020-05-08 2020-05-25 2020-08-31 2021-04-05 2021-05-03 2021-05-31 2021-08-30 2022-04-18 2022-05-02 2022-06-02 2022-06-03 2022-08-29 2022-09-19 2023-04-10 2023-05-01 2023-05-08 2023-05-29 2023-08-28 2024-04-01 2024-05-06 2024-05-27 2024-08-26 2025-04-21 2025-05-05 2025-05-26 2025-08-25 2026-04-06 2026-05-04 2026-05-25 2026-08-31 2012-12-26 2013-12-26 2014-12-26 2016-12-27 2017-12-26 2018-12-26 2019-12-26 2020-12-28 2022-12-27 2023-12-26 2024-12-26 2025-12-26".split()}


def corta(p, h, mi, lado=-1, ini=-5, fin=1, atraso=0, filtro=None, f=tr):
    t0 = p.hora(L, h, mi); hab = np.array([x not in FER for x in p.q]); d = f(p, t0 + ini, t0 + fin, np.where(hab, lado, 0), atraso); return d if filtro is None else d[d.ses.isin(p.ses[filtro])]


def vol(p):
    """Mediana de 20 días previos de la suma de movimientos absolutos por minuto 09:25-10:25 de Londres, en pb."""
    a = p.hora(L, 9, 25); X = np.column_stack([p.px(a + k) for k in range(61)]); v = np.nansum(np.abs(np.diff(X, axis=1)), 1) / X[:, 0] * 1e4; return pd.Series(v).rolling(20, min_periods=10).median().shift(1).to_numpy()


if __name__ == "__main__":
    F = []; v = vol(G); alta = v >= 70; print("días con volatilidad alta", np.nanmean(alta).round(2))
    cortes = (("todo", 0, 99999999), ("afuera 2008-may2010", 0, 20100601), ("2010-2016", 20100601, 20170101), ("2017-2019", 20170101, 20200101), ("2020-2024", 20200101, 20250101), ("2025-26", 20250101, 99999999), ("sin 2025-26", 0, 20250101))
    a1 = corta(G, 10, 30); a3 = corta(G, 15, 0)
    for n, d in (("A1 vender 10:25-10:31", a1), ("A3 vender 14:55-15:01", a3), ("A4 A1 con volatilidad", a1[a1.ses.isin(G.ses[alta])]), ("A4 A3 con volatilidad", a3[a3.ses.isin(G.ses[alta])])):
        F += [fila(n, d, *c) for c in cortes]
    t0 = G.hora(L, 10, 30); cayo = (G.px(t0 + 1) / G.px(t0 - 5) - 1) * 1e4 <= -5
    F += [fila("A2 rebote 10:31-10:46", corta(G, 10, 30, 1, 1, 16, filtro=cayo), *c) for c in cortes]
    for n, h, mi in (("A' seguir 10:31-10:35", 10, 30), ("A' seguir 15:01-15:05", 15, 0)):
        t0 = G.hora(L, h, mi); d = corta(G, h, mi, np.sign(G.px(t0 + 1) - G.px(t0)), 1, 5); F += [fila(n, d, "todo"), fila(n, d, "afuera 2013+", 20130101), fila(n, d, "sin 2025-26", 0, 20250101)]
    for n, h, mi in (("placebo oro 09:25", 9, 30), ("placebo oro 11:25", 11, 30), ("placebo oro 13:55", 14, 0)): F += [fila(n, corta(G, h, mi), *c) for c in (cortes[0], cortes[5])]
    t0 = G.hora(L, 10, 30); fer = np.array([x in FER for x in G.q]); F.append(fila("feriados ingleses 10:25", tr(G, t0 - 5, t0 + 1, np.where(fer, -1, 0))))
    for n, h, mi in (("plata 11:55-12:01", 12, 0), ("plata 10:25-10:31", 10, 30), ("plata 14:55-15:01", 15, 0)): d = corta(S, h, mi); F += [fila(n, d), fila(n, d, "desde sep-2014", 20140815), fila(n, d, "2025-26", 20250101)]
    F.append(fila("plata rebote 12:01-12:16", corta(S, 12, 0, 1, 1, 16)))
    for s in ("XAUUSD",): d = corta(oanda(s, 20080220), 10, 30, f=tr_spot); F.append(fila("OANDA oro 2005-08 10:25, sin costo", d)); F.append(fila("OANDA oro 2005-08 14:55, sin costo", corta(oanda(s, 20080220), 15, 0, f=tr_spot)))
    PP = [oanda(s) for s in ("XPTUSD", "XPDUSD")]
    for n, h, mi in (("platino+paladio 09:40-09:46, sin costo", 9, 45), ("platino+paladio 13:55-14:01, sin costo", 14, 0)):
        d = pd.concat([corta(p, h, mi, f=tr_spot) for p in PP]); F += [fila(n, d), fila(n, d, "desde dic-2014", 20141201)]
    for k in (1, 2, 5): F.append(fila(f"A1 atraso {k}", corta(G, 10, 30, atraso=k), "todo")) if k < 5 else None
    ver(F, "A_SUBASTA.csv"); print(a1.groupby(a1.ses // 10000)[["pb", "cpb", "b", "n", "nb"]].mean().round(3).to_string())
