"""Segunda parte: afinar reglas de compra y retiro, niveles de ventaja, sensibilidad, capital propio, mezcla y mínimos. Uso: INTA=<temporal> python etapas.py <etapa>"""
import itertools, os, sys
from pathlib import Path
import numpy as np
import pandas as pd
import corre as C
A = C.A; K0 = "cartera plan K n vE ratio rmin gap pausa tope reinv crece".split()


def base(r, **k): return dict(car=r["cartera"], pl=r["plan"], k=int(r["K"]), bolsa=float(r["bolsa"]), n=int(r["n"]), vE=float(r["vE"]), ratio=float(r["ratio"]), rmin=float(r["rmin"]), gap=int(r["gap"]), pausa=int(r["pausa"]), tope=int(r["tope"]), reinv=float(r["reinv"]), crece=int(r["crece"])) | k


def afina():
    """Sobre la mejor celda de cada cartera y bolsillo con riesgo de hasta 20 % anual (1 % por operación en T+R+Z) que pierde plata a 24 meses en 3 de 10 casos o menos: escalonar, pausar, retirar, reinvertir."""
    D = pd.read_csv(A / "BARRIDO.csv"); L = []; D = D[(D.pierde24 <= .30) & (D.vE <= .20) & D.cartera.isin(["TRZ", "TRZPI_CFD", "C2R1"])]
    for _, g in D.groupby(["bolsa", "cartera"]):
        r = g.loc[g.elige.idxmax()]
        for ga, pa, rm, re, cr, to in itertools.product((0, 20), (0, 21), (.01, .03, .05), (0., 1.), (0, 1), (0, 1)):
            if r.n > 1 or not (ga or cr): L.append(base(r, gap=ga, pausa=pa, rmin=rm, reinv=re, crece=cr, tope=to))
    print(len(L)); C.corre_lista(L, "AFINA.csv")


def frontera():
    """Cuánto conviene quemar: misma cartera y plan, de una cuenta tranquila a diez agresivas, con bolsillo grande y a mitad y cero."""
    L = [dict(car=c, pl=p, k=k, bolsa=b, n=n, vE=v, ratio=1.0, f=f, tope=0, reinv=1.0) for (c, p, k, b) in (("TRZ", "FTMO_2P", 10, 1000), ("TRZ", "FTMO_2P", 25, 2500), ("TRZ", "FTMO_2P", 100, 5000), ("PI_CFD", "FTMO_2P", 10, 1000)) for n in (1, 2, 3, 5, 10) for v in (.06, .08, .10, .15, .20, .25, .30, .40) for f in (.5, 0.) if n * k <= 400]
    L += [dict(car="C2R1", pl=p, k=10, bolsa=1000, n=1, vE=v, ratio=1.0, f=f) for p in C.HY for v in (.06, .08, .10, .15, .20, .25, .30, .40) for f in (.5, 0.)]; print(len(L)); C.corre_lista(L, "FRONTERA.csv")


def firmas():
    """Mismas series en las otras firmas CFD (reglas de terceros)."""
    L = [dict(car=c, pl=p, k=25, bolsa=1500, n=2, vE=v, f=f) for c in ("TRZ", "PI_CFD", "TRZPI_CFD", "PAN_CFD", "IBS_CFD") for p in ("FTMO_2P", "FTMO_2P_3", "FTMO_1P", "THE5ERS", "FUNDEDNEXT") for v in (.10, .15, .20, .25) for f in (.5, 0.)]; print(len(L)); C.corre_lista(L, "FIRMAS.csv")


def temporada_y_3p():
    """TEMPORADA_INTL4 sin swap y Núcleo 3P (días hábiles desde 2022, cripto del fin de semana sumada al lunes, un tercio del riesgo cada una)."""
    t = pd.read_csv(C.R / "curvas_top15_20261224/TEMPORADA_INTL4_DESC_REP.csv", usecols=["fecha", "GER40", "FRA40", "JP225", "AUS200"]).set_index("fecha"); t = t[np.array([C.a5_bloque(int(x)) == "DESC" for x in t.index]) & (t.index >= 20160101)].fillna(0.).sum(axis=1) / 4
    c = C.SERIES["c"].COMBO; d = pd.to_datetime(c.index); h = d + pd.to_timedelta(np.where(d.dayofweek >= 5, 7 - d.dayofweek, 0), unit="D"); c = c.groupby(h.strftime("%Y%m%d").astype(int)).sum(); i = C.SERIES["e"].IBS_FUT
    k = c.index.intersection(i.index); X = pd.DataFrame(dict(c=c[k], i=i[k], t=t.reindex(k).fillna(0.))); print("3P: días", len(k), "Sharpe", {q: round(X[q].mean() / X[q].std() * 252 ** .5, 2) for q in X}, "corr", X.corr().round(2).to_numpy().tolist())
    g = (X / [c.std(), i.std(), t.std()]).sum(axis=1); f = lambda s: (s.to_numpy() / (s.std() * 252 ** .5), np.minimum(s.to_numpy(), 0) / (s.std() * 252 ** .5), 252, 0.0); C.CAR["TEMPORADA"] = f(t); C.CAR["NUCLEO_3P"] = f(g)


def neto_propio(car, v, f):
    p, _ = C.P_(car, f, 2 * C.CAR[car][2]); return np.cumprod(1 + v * p, axis=1) - 1


def propio():
    """La misma plata operada en cuenta propia: ganancia por dólar a 12 y 24 meses. Sin contar mínimos de contrato (ver MINIMOS.csv)."""
    temporada_y_3p(); F = []
    for c, v, f in itertools.product(("IBS_FUT", "PAN_FUT", "PI_FUT", "TEMPORADA", "NUCLEO_3P", "COMBO", "C2R1", "TRZ"), (.10, .15, .20, .30), (1., .5, 0.)):
        w = neto_propio(c, v, f); T = w.shape[1]; a, b = w[:, T // 2 - 1], w[:, -1]; cai = (1 - (1 + w) / np.maximum.accumulate(np.maximum(1 + w, 1), axis=1)).max(1)
        F.append(dict(cartera=c, vol=v, f=f, neto12=round(a.mean(), 3), neto24=round(b.mean(), 3), med24=round(np.median(b), 3), pierde12=round((a < 0).mean(), 2), pierde24=round((b < 0).mean(), 2), peor10_24=round(np.quantile(b, .1), 3), caida_max_mediana=round(np.median(cai), 3)))
    D = pd.DataFrame(F); D.to_csv(A / "PROPIO.csv", index=False); print(D[D.vol == .15].to_string(index=False))


def minimos():
    """Capital para que UN micro por índice no pase de 15 % de volatilidad anual, con el ATR de la última sesión DESC."""
    ca = Path(os.environ["INTA"]); usd = dict(YM=.5, RTY=5., NQ=2., ES=5.); at = {s: float(pd.Series(np.load(ca / f"{s}.npz")["atr"]).dropna().iloc[-1]) * u for s, u in usd.items()}; e = C.SERIES["e"]; z = 252 ** .5; mg = dict(YM=1722, RTY=1231, NQ=6191, ES=3349)
    F = [dict(estrategia="IBS_US2", contratos="1 MYM + 1 M2K", capital=round(e.IBS_FUT.std() * z * (at["YM"] + at["RTY"]) / .15), garantia=mg["YM"] + mg["RTY"]), dict(estrategia="PANICO", contratos="1 de cada: MYM, M2K, MES, MNQ", capital=round(e.PAN_FUT.std() * z * sum(at.values()) / .15), garantia=sum(mg.values())),
         dict(estrategia="PANICO solo Dow y Russell", contratos="1 MYM + 1 M2K", capital=round(e.PAN_FUT.std() * z * (at["YM"] + at["RTY"]) / .15), garantia=mg["YM"] + mg["RTY"])]
    D = pd.DataFrame(F); D.to_csv(A / "MINIMOS.csv", index=False); print({k: round(v) for k, v in at.items()}); print(D.to_string(index=False))


def niveles():
    """Planes elegidos en caminos NUEVOS: ventaja medida, mitad, tres décimos y cero, y los golpes a mitad. Lee ELEGIDOS.csv."""
    C.SEMILLA[0] = 777; E = pd.read_csv(A / "ELEGIDOS.csv"); F = []
    for _, r in E.iterrows():
        q = base(r)
        for nom, k in (("medida", dict(f=1.)), ("mitad", {}), ("tres décimos", dict(f=.3)), ("cero", dict(f=0.)), ("mitad, 3 meses flojos", dict(tres=True)), ("mitad, niega 1 de 5", dict(niega=.2)), ("mitad, cierra al mes 9", dict(cierra=True)), ("mitad, los tres golpes", dict(tres=True, niega=.2, cierra=True))): F.append(dict(id=r["id"], caso=nom) | C.corre(**(q | k)))
    D = pd.DataFrame(F).drop(columns="elige"); D.to_csv(A / "NIVELES.csv", index=False); print(D["id caso neto12 med12 neto24 med24 pierde12 pierde24 peor10_24 bolsillo_medio compradas quemadas cobran mes_primer_cobro cobrado_por_usd".split()].to_string(index=False))


def mezcla():
    """Mismo bolsillo: todo en cuentas, todo propio, o mitad y mitad (misma cartera, mismos caminos). Lee ELEGIDOS.csv."""
    C.SEMILLA[0] = 777; E = pd.read_csv(A / "ELEGIDOS.csv"); F = []
    for _, r in E.iterrows():
        q = base(r); b = q["bolsa"]; car = q["car"]
        for f in (.5, .3, 0.):
            x = C.corre(**(q | dict(f=f)), crudo=True); y = C.corre(**(q | dict(f=f, bolsa=b / 2, n=max(1, q["n"] // 2))), crudo=True); w = neto_propio(car, .15, f); T = w.shape[1]
            for nom, a, z in (("todo cuentas", x[:, 0], x[:, 1]), ("todo propio, 15 % de volatilidad", b * w[:, T // 2 - 1], b * w[:, -1]), ("mitad y mitad", y[:, 0] + b / 2 * w[:, T // 2 - 1], y[:, 1] + b / 2 * w[:, -1])):
                F.append(dict(id=r["id"], f=f, via=nom, neto12=round(a.mean()), neto24=round(z.mean()), med24=round(np.median(z)), pierde12=round((a < 0).mean(), 2), pierde24=round((z < 0).mean(), 2), peor10_24=round(np.quantile(z, .1))))
    D = pd.DataFrame(F); D.to_csv(A / "MEZCLA.csv", index=False); print(D.to_string(index=False))


if __name__ == "__main__": globals()[sys.argv[1]]()
