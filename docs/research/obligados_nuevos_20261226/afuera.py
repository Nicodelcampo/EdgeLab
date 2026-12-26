"""Prueba congelada de BCE_SIGUE en bancos y años que no la eligieron. Uso: afuera.py MATRICES HISTDATA DIVISAS"""
# K68: ajusta — futuros con las matrices de base.py; las divisas al contado no tienen cambio de contrato.
import sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
import segunda as S, no_vistos as N
from reglas import B, en, armar
from edgelab.sdk.senales import minuto_en_zona
REAL = B.costo; SPREAD = dict(EURUSD=.01, GBPUSD=.0081, AUDUSD=.0143, USDCHF=.0146)


def regla(M, hhmm, zona, dias, saca=frozenset(), x=0.25, antes=5, espera=106, dura=384, stop=0.5):
    T = minuto_en_zona(M, hhmm, zona); F = np.asarray(M.F, float); i = np.arange(len(T)); p = lambda a: F[i, np.clip(a - B.M0 - 1, 0, F.shape[1] - 1)]
    d = (p(T + espera - 1) - p(T - antes)) / M.u; v = en(M, dias); q = (np.abs(d) >= x) & ~en(M, saca); return armar_min(M, v & q, ~v & q, np.sign(d), T + espera, T + espera + dura, stop)
def armar_min(M, q, c, lado, a, b, stop):
    x = np.where(q, 1, np.where(c, 0, -1)); i = np.flatnonzero(x >= 0); return B.operar(M, i, a[i], np.minimum(b[i], 1015), lado[i], stop, x[i])


def mercado(s, dir): B.costo = REAL if s not in SPREAD else (lambda y, a, b: (np.full(np.shape(a), np.nan), True)); return B.Mkt(s, Path(dir))
def con(T, s): return T.assign(costo=SPREAD[s]) if s in SPREAD else T
BCE = ("13:45", "Europe/Berlin"); BOE = ("12:00", "Europe/London"); RBA = ("14:30", "Australia/Sydney"); SNB = ("09:30", "Europe/Zurich"); E = S.FE


def pruebas(FA, HD, FX, **k):
    L = {}
    for s in ("EURUSD", "GBPUSD"):
        if not (HD / f"{s}_s.npz").exists(): N.armar((s, (f"{HD}/{s.lower()}:2001-01-01:2006-01-30", "America/New_York", 570), HD))
    for n, s, d, T, dias, saca in (("A BCE 2001-2005", "EURUSD", HD, BCE, "BCE", ()), ("B Inglaterra 2001-2005", "GBPUSD", HD, BOE, "BOE", "BCE"), ("B Inglaterra", "6B", FA, BOE, "BOE", "BCE"), ("C Australia", "AUDUSD", FX, RBA, "RBA", ()), ("D Suiza", "USDCHF", FX, SNB, "SNB", ())):
        M = mercado(s, d); L[n] = con(regla(M, *T, E[dias], frozenset(E[saca]) if saca else frozenset(), **k), s)
    return L


if __name__ == "__main__":
    FA, HD, FX = map(Path, sys.argv[1:4]); L = pruebas(FA, HD, FX); pd.to_pickle(L, FA.parent / "w/afuera.pkl")
    M = mercado("EURUSD", HD); r = pd.DataFrame(M.H[:, 480 - B.M0:600 - B.M0] - M.L[:, 480 - B.M0:600 - B.M0]); f = M.fecha; nf = (f.dayofweek == 4) & (f.day <= 7)
    for q, t in ((f.month.isin([6, 7, 8]), "verano"), (f.month.isin([12, 1, 2]), "invierno")): print("reloj: minuto más movido el día de empleo,", t, 480 + int(r[nf & q].mean().argmax()), "(510 = 08:30)")
    f2 = lambda T: {k: B.medir(T).get(k) for k in ("n", "dias", "bruto", "t_b", "costo", "neto", "t_n", "ctrl", "t_dif")}
    print(B.tabla([dict(prueba=n, sesiones=T.fecha.nunique(), **f2(T)) for n, T in L.items()])); print(B.tabla([dict(prueba="CONJUNTO", **f2(pd.concat(L.values()))), dict(prueba="sin A", **f2(pd.concat([T for n, T in L.items() if n[0] != "A"])))]))
