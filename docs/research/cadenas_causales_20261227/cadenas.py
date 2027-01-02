"""K68: trabaja sobre la tabla de `medir.py`; no vuelve a tocar precios. Las diez cadenas, sin un eslabón, con fechas corridas y con un día más de atraso; y la búsqueda de tríos."""
import sys
import numpy as np, pandas as pd
from medir import INDICES, puesto
AQUI = __file__.rsplit("/", 1)[0]; R = pd.read_pickle(sys.argv[1]); DESDE = 20180101; g = np.random.default_rng(7)

def condiciones(f):
    q = {c: puesto(f[c]) for c in f}; A, B = {c: q[c] > 2 / 3 for c in q}, {c: q[c] < 1 / 3 for c in q}; s = lambda c: np.sign(f[c].to_numpy()); mucho = puesto(f.obligado.abs()) > 2 / 3; ob = s("obligado")
    hoy = f.hoy * f.tamano; uno = np.ones(len(f))                                                  # condiciones y lado de cada cadena, tal como están en IDEAS.md
    return {1: ([mucho, s("cierre_ayer") == ob, s("contado") != ob], -ob), 2: ([mucho, s("cierre_ayer") == ob, s("contado") == ob], ob),
            3: ([A["publico"], s("ayer") < 0, s("salto") < 0], -uno), 4: ([B["publico"], s("ayer") > 0, s("salto") > 0], uno),
            5: ([A["proteccion"], A["seguro"], s("salto") > 0], uno), 6: ([B["proteccion"], B["seguro"], s("salto") < 0], -uno),
            7: ([A["corto"], s("ayer") > 0, s("salto") > 0], uno), 8: ([puesto(hoy.abs()) > 2 / 3, A["seguro"], s("hoy") == s("ayer")], s("hoy")),
            9: ([mucho, s("salto") == ob, A["seguro"]], -ob), 10: ([A["contado5"], B["publico"], s("seguro_cambio") < 0], uno)}

def usd(t, lado, v):
    """Neto y bruto por día, en dólares de hoy, con el lado pedido (0 = no opera)."""
    c, w = t[f"{v}_c_bruto"].to_numpy(), t[f"{v}_v_bruto"].to_numpy(); k = t[f"{v}_c_costo_usd"].to_numpy(); b = np.where(lado > 0, c, np.where(lado < 0, w, np.nan)); return b, b - k

def junta(dic): return pd.DataFrame(dic).sum(axis=1, min_count=1)
def resumen(b, n):
    n = n.dropna(); b = b.reindex(n.index); y = n.index.to_numpy() // 10000; dias = len(CAL); s = n.std()
    return dict(dias=len(n), dias_mes=len(n) / dias * 21, bruto=b.mean(), neto=n.mean(), t=n.mean() / s * len(n) ** .5, pares=n[y % 2 == 0].mean(), impares=n[y % 2 == 1].mean()) if len(n) > 20 else dict(dias=len(n))
CAL = R["NQ"][0].index; CAL = CAL[CAL >= DESDE]
L = {}
for atraso, k in ((0, 1), (1, 2)):
    for s in INDICES:
        t, f = R[s][0], R[s][k]; C = condiciones(f)
        for i, (cs, l) in C.items():
            for nom, usa in [("completa", (0, 1, 2)), ("sin quien presiona", (1, 2)), ("sin quien absorbe", (0, 2)), ("sin el estado", (0, 1))] if not atraso else [("un dia mas tarde", (0, 1, 2))]:
                z = pd.Series(np.where(np.logical_and.reduce([np.asarray(cs[j]) for j in usa]), l, 0), f.index).reindex(CAL).fillna(0).to_numpy(); L[(i, nom, s)] = z
T = {s: R[s][0].reindex(CAL) for s in INDICES}; ven = lambda i: "tarde" if i == 8 else "dia"; F = []; NETO = {}
for i in range(1, 11):
    for nom in ("completa", "sin quien presiona", "sin quien absorbe", "sin el estado", "un dia mas tarde"):
        q = {s: usd(T[s], L[(i, nom, s)], ven(i)) for s in INDICES}
        for quien, ss in (("cuatro", INDICES), ("NQ", ("NQ",))):
            b, n = (junta({s: pd.Series(q[s][j], CAL) for s in ss}) for j in (0, 1)); r = dict(cadena=i, version=nom, mercado=quien, **resumen(b, n)); NETO[(i, nom, quien)] = n
            if nom == "completa":                                       # fechas corridas: misma cadena con los resultados de otros días
                m = []
                for d in g.integers(25, len(CAL) - 25, 300): m.append(junta({s: pd.Series(usd(T[s].iloc[np.roll(np.arange(len(CAL)), d)], L[(i, nom, s)], ven(i))[1], CAL) for s in ss}).mean())
                r["azar_p"] = (1 + (np.array(m) >= n.mean()).sum()) / 301; r["azar_media"] = np.mean(m)
            F.append(r)
D = pd.DataFrame(F).round(3); D.to_csv(AQUI + "/CADENAS.csv", index=False); print(D[D.version != "un dia mas tarde"].to_string())
A = D[D.version == "un dia mas tarde"]; print(A[["cadena", "mercado", "dias", "neto", "t"]].to_string())
for quien in ("cuatro", "NQ"):
    n = junta({i: NETO[(i, "completa", quien)] for i in range(1, 11)}); print("suma de las diez (neto)", quien, {k: v for k, v in resumen(n, n).items() if "bruto" not in k})
pd.to_pickle(NETO, "/dev/shm/flu/NETO.pkl")
