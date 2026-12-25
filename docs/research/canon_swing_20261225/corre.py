"""Barrido de rotación de cuentas swing. Uso: INTA=<temporal> python corre.py reproduce|barrido|afina|niveles|propio. Tablas CSV en esta carpeta.
Volatilidad anual como medida de riesgo: en T+R+Z, 1 % por operación equivale a 20 % anual. EUR/USD supuesto 1,17 (no verificado)."""
import itertools, os, sys, time
from pathlib import Path

import numpy as np
import pandas as pd

A = Path(__file__).resolve().parent; ROOT = A.parents[2]; R = A.parent; sys.path[:0] = [str(ROOT), str(A)]
import rotacion as Z  # noqa: E402
from edgelab.holdout import a5_bloque  # noqa: E402
from edgelab.propfirm import cuenta as Q  # noqa: E402

EUR = 1.17; I = Z.INF; N = 600; SERIES = pd.read_pickle(Path(os.environ["INTA"]) / "series.pkl")


def trz():
    d = pd.read_csv(R / "canasta_correlacion_20261120/SERIES_DIARIAS_R.csv.gz", index_col=0)[["T", "R", "ZB"]]; d.index = d.index.str.replace("-", "").astype(int); d = d[[a5_bloque(int(x)) == "DESC" for x in d.index]] * [1, .5, .5]
    return d.sum(axis=1), d.clip(upper=0).sum(axis=1)                      # mínimo: las que pierden, antes que las que ganan


def carteras():
    """nombre -> (resultado, mínimo, días por año, costo de quedar plano) con volatilidad anual 1."""
    e, c = SERIES["e"], SERIES["c"]; o = {}
    def pon(n, g, l, dias, plano=0.0): sd = g.std() * dias ** .5; o[n] = (g.to_numpy() / sd, l.to_numpy() / sd, dias, plano / sd)
    a, b = trz(); pon("TRZ", a, b, 252)
    for v in ("CFD", "FUT"):
        pon(f"IBS_{v}", e[f"IBS_{v}"], e[f"IBS_{v}_min"], 252); pon(f"PAN_{v}", e[f"PAN_{v}"], e[f"PAN_{v}_min"], 252); x, y = 1 / e[f"IBS_{v}"].std(), 1 / e[f"PAN_{v}"].std()
        g, l = x * e[f"IBS_{v}"] + y * e[f"PAN_{v}"], x * e[f"IBS_{v}_min"] + y * e[f"PAN_{v}_min"]; pon(f"PI_{v}", g, l, 252)
        k = a.index.intersection(g.index); pon(f"TRZPI_{v}", (2 * a[k] / a.std() + g[k] / g.std()), (2 * b[k] / a.std() + l[k] / g.std()), 252)
    pon("COMBO", c.COMBO, c.COMBO_min, 365, .002 * .885); pon("RUP", c.RUP, c.RUP_min, 365); pon("C2R1", c.C2R1, c.C2R1_min, 365, .002 * .885 * 2 / 3 / c.COMBO.std()); return o


CAR = carteras(); M = {}; SEMILLA = [5]


def P_(car, f, T, tres=False):
    k = (car, f, T, tres)
    if k not in M:
        g, l, dias, _ = CAR[car]; G, L = Z.nivel(g, l, f); p, lo = Z.caminos(G, L, N, T, seed=SEMILLA[0] + len(car))
        if tres: G2, L2 = Z.nivel(g, l, f / 2); p2, lo2 = Z.caminos(G2, L2, N, T, seed=SEMILLA[0] + len(car)); h = T // 8; p, lo = p.copy(), lo.copy(); p[:, :h], lo[:, :h] = p2[:, :h], lo2[:, :h]
        M[k] = (p, lo)
    return M[k]


# saldo K -> precio USD
def plan(n, k):
    ftm2 = {10: 89, 25: 250, 50: 345, 100: 540}; ftm1 = {10: 79, 25: 199, 50: 319, 100: 499}; b = dict(saldo=k * 1000, tope_dia=I, consist=I, r_max=I, r_cada=10, min_dias=4, movil=0, reparto=.8, devuelve=1, total=.10)
    hy = b | dict(tope_dia=.4, r_max=.05, r_cada=1)
    return {"FTMO_2P": lambda: b | dict(precio=ftm2[k] * EUR, obj1=.10, obj2=.05, dia=.05), "FTMO_2P_3": lambda: b | dict(precio=ftm2[k] * EUR, obj1=.10, obj2=.06, dia=.03), "FTMO_1P": lambda: b | dict(precio=ftm1[k] * EUR, obj1=.10, obj2=0, dia=.03, movil=1, consist=.5, reparto=.9, devuelve=0, min_dias=0),
            "THE5ERS": lambda: b | dict(precio={10: 69, 25: 176}[k], obj1=.10, obj2=.05, dia=.05, min_dias=3, reparto=.8 * .965), "FUNDEDNEXT": lambda: b | dict(precio={25: 220}[k], obj1=.08, obj2=.05, dia=.05, min_dias=5, reparto=.8 * .965),
            "HYRO_1P": lambda: hy | dict(precio={5: 69, 10: 129, 25: 299, 50: 499, 100: 749}[k], obj1=.10, obj2=0, dia=.04, total=.08, min_dias=3), "HYRO_2P": lambda: hy | dict(precio={5: 59, 10: 119, 25: 249, 50: 379, 100: 579}[k], obj1=.10, obj2=.05, dia=.05),
            "HYRO_CORE": lambda: hy | dict(precio={5: 19, 10: 39, 25: 99, 50: 189, 100: 349}[k], obj1=.10, obj2=0, dia=.03, total=.05, devuelve=0)}[n]()


SEM = {}; UN = np.random.default_rng(9).random((N, 400))


def corre(car, pl, k, bolsa, n=1, vE=.16, ratio=1.0, rmin=.01, gap=0, pausa=0, tope=0, reinv=1.0, crece=0, f=.5, tres=False, niega=0.0, cierra=False, crudo=False):
    dias = CAR[car][2]; T = 2 * dias; SEM.setdefault(T, Z.semillas(T)); p, lo = P_(car, f, T, tres); mes = 21 if dias == 252 else 30
    x = Z.rotar(p[None].copy(), lo[None].copy(), np.zeros(n, np.int64), Z.reglas(plan(pl, k))[None], np.array([vE]), np.array([vE * ratio]), np.array([rmin]), np.array([CAR[car][3]]), float(bolsa), int(gap), int(pausa), int(tope), float(reinv), int(crece),
                2, 3 if dias == 252 else 2, float(niega), 9 * mes if cierra else 0, UN, SEM[T], mes)
    if crudo: return x
    r = dict(cartera=car, plan=pl, K=k, bolsa=bolsa, n=n, vE=vE, ratio=ratio, rmin=rmin, gap=gap, pausa=pausa, tope=tope, reinv=reinv, crece=crece, f=f); h = N // 2
    return r | {"elige": round(x[:h, 1].mean())} | Z.resumen(x[h:], mes, T)


def reproduce():
    e = CAR["COMBO"]; pl = Q.planes(); F = []
    for v, pub in ((.15, (.503, 2613)), (.20, (.61, 3114))): G, L = Z.nivel(e[0], e[1], .5); z = Q.resumir(Q.correr(G * v, L * v, pl["HYRO_UN_PASO"], caminos=6000, dias=730, costo_plano=e[3] * v), 365); F.append(("COMBO Hyro 1P 100K mitad", v, z["p_retiro12"], pub[0], z["neto12"], pub[1]))
    a, b = trz(); G, L = Z.nivel(a, b, .5); 
    for rr, pub in ((.005, .29), (.0075, .55), (.01, .72)): z = Q.resumir(Q.correr(G * rr, L * rr, pl["FTMO_DOS_PASOS"], caminos=6000, dias=504), 252); F.append(("TRZ FTMO 2P 100K mitad (NQ, pesos 1/0,5/0,5)", rr, z["p_retiro12"], pub, z["neto12"], None))
    F.append(("Capa de rotación contra _sim_cuenta, 180 caminos: mayor diferencia USD", None, Z.verificar(), 0, None, None)); D = pd.DataFrame(F, columns="prueba riesgo P12 P12_publicado neto12 neto12_publicado".split()); D.to_csv(A / "REPRODUCE.csv", index=False); print(D.to_string())


def corre_lista(L, nom, limite=1e9):
    t = time.time(); F = []
    for i, q in enumerate(L):
        F.append(corre(**q))
        if i % 100 == 99: pd.DataFrame(F).to_csv(A / nom, index=False); print(i, round(time.time() - t), flush=True)
        if time.time() - t > limite: print("CORTADO en", i); break
    D = pd.DataFrame(F); D.to_csv(A / nom, index=False); print(nom, len(D), round(time.time() - t)); return D


FT = {"TRZ": ("FTMO_2P", "FTMO_2P_3", "FTMO_1P"), "PI_CFD": ("FTMO_2P", "FTMO_2P_3"), "PAN_CFD": ("FTMO_2P", "FTMO_1P"), "TRZPI_CFD": ("FTMO_2P", "FTMO_2P_3"), "IBS_CFD": ("FTMO_2P",)}; HY = ("HYRO_1P", "HYRO_2P", "HYRO_CORE")
def barrido():
    """Cartera × plan × tamaño × bolsillo × cuentas × riesgo × riesgo en fondeada; el resto fijo. A mitad de ventaja."""
    L = []
    for b in (200, 500, 1000, 2500, 5000):
        for c, ps in FT.items():
            for p in ps:
                for k in (10, 25, 50, 100):
                    pr = plan(p, k)["precio"]
                    for n in (1, 2, 3, 5, 10):
                        if pr * n > b or n * k > 400 or (n > 1 and pr * n < b / 8): continue
                        for v, r in itertools.product((.10, .15, .20, .25), (1.0, .6)): L.append(dict(car=c, pl=p, k=k, bolsa=b, n=n, vE=v, ratio=r))
        for c, p, k, v, r in itertools.product(("COMBO", "C2R1"), HY, (5, 10, 25, 50, 100), (.10, .15, .20, .25), (1.0, .6)):
            if b / 12 < plan(p, k)["precio"] <= b: L.append(dict(car=c, pl=p, k=k, bolsa=b, vE=v, ratio=r))
    print(len(L), "combinaciones"); return L


if __name__ == "__main__":
    q = sys.argv[1]
    if q == "reproduce": reproduce(); print({k: round(v[0].mean() * v[2] / 1, 2) for k, v in CAR.items()}); t = time.time(); print(corre("TRZ", "FTMO_2P", 10, 500, n=3)); t = time.time(); print(corre("TRZ", "FTMO_2P", 10, 500, n=5, vE=.2)); print(time.time() - t); t = time.time(); print(corre("C2R1", "HYRO_1P", 10, 500)); print(time.time() - t)
    if q == "barrido": L = barrido(); i, n = map(int, sys.argv[2].split("/")); corre_lista(L[i::n], f"BARRIDO_{i}.csv")
