"""Reglas congeladas. Uso: tanda3.py finmes | w impar|par | indices impar|par | w_afuera"""
import sys, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
from flujos import *
pd.set_option("display.width", 230); pd.set_option("display.max_colwidth", 70)
E = lambda p, h, mi=0: p.hora("Europe/Berlin", h, mi); L = lambda p, h, mi=0: p.hora("Europe/London", h, mi)
MERC = ("6E", "6B", "GC")


def piernas(p, atraso=0, tope=0.025, corr=0):
    """W con costo bajo: vender antes del fix que manda en ese mercado y comprar después, sólo si el costo previsto es menor que `tope` ATR. `corr` corre el reloj (placebo)."""
    ok = (p.c < tope) if not p.sym.islower() else (p.u / p.px(-355, 30) > tope); fix = L(p, 15) if p.sym in ("GC", "SI", "xauusd", "xagusd") else E(p, 14, 15)
    ini = L(p, 13) if p.sym in ("GC", "SI", "xauusd", "xagusd") else E(p, 8); f = firma_usd(p.sym)
    return op(p, ini + corr, fix + corr, np.where(ok, -f, 0), atraso).assign(pata="antes"), op(p, fix + 5 * (fix == L(p, 15)) + corr, np.minimum(1010, 1010 + corr), np.where(ok, f, 0), atraso).assign(pata="después")


def años(d, resto): return d[(d.ses // 10000) % 2 == resto] if resto is not None else d


def w(resto, syms=MERC, **k):
    return años(pd.concat([x for s in syms for x in piernas(panel(s), **k)]), resto)


def finmes(p, ent=-355, sal=660, dia=1, u=1.0, atraso=0, lado=1, todos=False):
    a = pd.Series(acciones_mes()).reindex(p.ses).to_numpy(); s = np.where(np.abs(a) > u, np.sign(a), 0) * firma_usd(p.sym) * lado
    k = habil_desde_fin(p) == dia if not todos else (habil_desde_fin(p) > 5) & (habil_desde_inicio(p) > 5); return op(p, ent, sal, np.where(k, s, 0), atraso)


if __name__ == "__main__":
    que = sys.argv[1]; out = []
    if que == "finmes":
        viejas = {**{s: 2015 for s in ("audusd", "nzdusd", "usdcad", "usdchf")}, "eurusd": 2005, "gbpusd": 2005, "usdsek": 9999, "usdnok": 9999}
        hay = [s for s in viejas if list((N3 / "hd").glob(f"{s}_*.parquet"))]
        def nuevo(f, syms=hay): return pd.concat([x[x.ses // 10000 <= viejas[s]] for s in syms for x in [f(panel(s))]])
        print("pares", hay)
        out.append(med(pd.concat([finmes(panel(s)) for s in ("6E", "6B")]), "DONDE NACIÓ: 6E y 6B, 18:05 a 11:00"))
        if True:
            out += [med(nuevo(finmes), "PRUEBA congelada: 18:05 a 11:00, pares y años sin usar"),
                    med(nuevo(lambda p: finmes(p, atraso=1)), "  con 1 min de atraso"), med(nuevo(lambda p: finmes(p, atraso=5)), "  con 5 min de atraso"),
                    med(nuevo(lambda p: finmes(p, todos=True)), "  placebo: hábiles del medio del mes"), med(nuevo(lambda p: finmes(p, ent=660, sal=955, lado=-1)), "PRUEBA vuelta: 11:00 a 15:55"),
                    med(nuevo(lambda p: finmes(p, ent=660, sal=955, lado=-1, todos=True)), "  placebo de la vuelta")]
            for s in hay: out.append(med(nuevo(finmes, [s]), f"  sólo {s}"))
            d = nuevo(finmes)
            for a, b in ((2000, 2007), (2008, 2013), (2014, 2026)): out.append(med(d[(d.ses // 10000 >= a) & (d.ses // 10000 <= b)], f"  {a}-{b}"))
            out.append(med(nuevo(lambda p: finmes(p, ent=540, sal=660)), "  descriptivo: sólo 09:00 a 11:00 (hora previa del trabajo)"))
            q = d[np.isin(d.ses // 100 % 100, [3, 6, 9, 12])]; out += [med(q, "  fin de trimestre"), med(d.drop(q.index) if d.index.is_unique else d[~np.isin(d.ses // 100 % 100, [3, 6, 9, 12])], "  fin de mes que no es trimestre")]
    elif que in ("w", "indices"):
        R = 1 if sys.argv[2] == "impar" else 0
        if que == "w":
            d = w(R); out += [med(d, "W con costo < 0,025: 6E, 6B y GC"), med(w(R, atraso=1), "  1 min de atraso"), med(w(R, atraso=5), "  5 min de atraso"),
                              med(w(R, tope=9), "  sin filtro de costo")]
            for c in (-120, -60, 60, 120): out.append(med(w(R, corr=c), f"  placebo: reloj corrido {c:+d} min"))
            for (s, t), x in d.groupby(["sym", "pata"], sort=False): out.append(med(x, f"  {s} {t}"))
            d.groupby("ses").agg(bruto=("g", "sum"), costo=("c", "sum"), patas=("g", "size")).round(4).to_csv(AQUI / f"SERIE_W_{sys.argv[2]}.csv")
        else:
            def cae(p, k=1.5, at=0, h=900): v = (p.px(h - 1) - pd.Series(p.px(959)).shift(1).to_numpy()) / p.u; return op(p, h, 959, np.where((v < -k) & (p.ses // 10000 % 2 == R), -1, 0), at)
            I = ["ES", "NQ", "YM", "RTY"]
            for k in (1.5, 1.25, 1.0): out.append(med(pd.concat([cae(panel(s), k) for s in I]), f"índices caen más de {k}: vender 15:00 a 15:59"))
            out.append(med(pd.concat([cae(panel(s), 1.5, 1) for s in I]), "  1,5 con 1 min de atraso"))
    elif que == "w_afuera":
        S = ["audusd", "nzdusd", "usdcad", "usdchf", "usdsek", "usdnok"]; d = w(None, S, tope=.007)
        out += [med(d, "W afuera, rango > 0,7 %: 6 pares"), med(w(None, S, tope=0.), "  sin filtro")] + [med(w(None, S, tope=.007, corr=c), f"  placebo: reloj {c:+d} min") for c in (-120, -60, 60, 120)]
        out += [med(x, f"  {s} {t}") for (s, t), x in d.groupby(["sym", "pata"], sort=False)]
        for s, a, b in (("eurusd", 2000, 2005), ("gbpusd", 2000, 2005)): x = w(None, [s], tope=.007); out.append(med(x[(x.ses // 10000 >= a) & (x.ses // 10000 <= b)], f"  {s} {a}-{b}, antes de los futuros"))
        for a, b in ((2000, 2007), (2008, 2013), (2014, 2019), (2020, 2026)): out.append(med(d[(d.ses // 10000 >= a) & (d.ses // 10000 <= b)], f"  {a}-{b}"))
        for s in ("6E", "6B", "GC"):
            for a, b in ((2006, 2013), (2014, 2019), (2020, 2026)): x = w(None, [s]); out.append(med(x[(x.ses // 10000 >= a) & (x.ses // 10000 <= b)], f"  futuro {s} {a}-{b}"))
    elif que == "epocas":                                              # fin de mes por época, todos los pares (los usados y los no usados): descriptivo
        S = ["eurusd", "gbpusd", "audusd", "nzdusd", "usdcad", "usdchf", "usdsek", "usdnok"]; F = ["6E", "6B"]
        for nom, k in (("18:05 a 11:00", {}), ("07:00 a 11:00", dict(ent=420)), ("10:00 a 11:00", dict(ent=600)), ("vuelta 11:00 a 15:55", dict(ent=660, sal=955, lado=-1))):
            for G, g in ((S, "8 pares"), (F, "6E y 6B")):
                d = pd.concat([finmes(panel(s), **k) for s in G])
                for a, b in ((2000, 2007), (2008, 2013), (2014, 2017), (2018, 2026)): out.append(med(d[(d.ses // 10000 >= a) & (d.ses // 10000 <= b)], f"{nom} {g} {a}-{b}"))
    T = pd.DataFrame(out); T.to_csv(AQUI / f"T3_{'_'.join(sys.argv[1:])}.csv", index=False); print(T.to_string(index=False))
