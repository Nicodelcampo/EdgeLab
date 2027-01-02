"""Las que pasaron el tanteo, en todo DESC: cortes, vecinas y fechas al azar. Uso: fondo.py MATRICES"""
# K68: ajusta — usa las matrices de base.py, sin escalones de contrato ni sesiones de empalme.
import sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
import reglas as G
from reglas import B, m, H, EV, I, en, armar
D = Path(sys.argv[1]); A = pd.read_pickle(D.parent / "w/obligados.pkl"); pd.set_option("display.width", 250)


def corta(T, quien):
    T = T.assign(neto=T.bruto - T.costo, y=T.fecha // 10000)
    print(quien, pd.DataFrame({k: dict(n=len(x), bruto=x.bruto.mean(), neto=x.neto.mean(), t_n=B.t_dia(x.neto, x.fecha)) for k, x in T.groupby(quien)}).T.round(3).to_string())


print("TODO DESC"); print(B.tabla([dict(regla=n, **B.medir(T)) for n, T in A.items()]))
for n in ("API_MARTES", "VISPERA_DEL_DATO"):
    T = A[n]; E = T[T.clase == 1].assign(y=lambda x: x.fecha // 10000, tramo=lambda x: pd.cut(x.fecha // 10000, [2005, 2012, 2019, 2026]).astype(str)); print("\n##", n)
    for q in ("sym", "tramo", "lado", "y"): corta(E, q)
    d = (E.bruto - E.costo).groupby(E.fecha).mean().sort_values(); print("sin los 5 mejores días", round(d[:-5].mean(), 4), "| sin los 5 peores", round(d[5:].mean(), 4), "| mediana", round(d.median(), 4))
MM = {s: B.Mkt(s, D) for s in (*I, "CL")}; F = []


def api(M, x=0.1, fin="16:45", ent="18:05", sal="10:25", stop=0.5, dia=2):
    g = M.ayer((M.p(m(fin)) - M.p(989)) / M.u); w = M.fecha.dayofweek; q = np.abs(g) >= x; return armar(M, q & (w == dia), q & np.isin(w, (1, 2, 3, 4)) & (w != dia), np.sign(g), m(ent), m(sal), stop)


def vis(M, ev=("CPI", "NFP_EMPLOYMENT_SITUATION"), ent="09:31", sal="15:55", stop=0.5, corr=1):
    t = set().union(*(EV[e] for e in ev)); S = {H[H.searchsorted(f) - corr] for f in t if H[0] < f <= H[-1]}; todo = EV["CPI"] | EV["NFP_EMPLOYMENT_SITUATION"]; v = en(M, S); return armar(M, v, ~v & ~en(M, todo), -1, m(ent), m(sal), stop)


def fila(n, T): r = B.medir(T); F.append(dict(celda=n, **{k: r.get(k) for k in ("n", "bruto", "t_b", "neto", "t_n", "ctrl", "de20")}))
for x in (0.05, 0.1, 0.15, 0.2):
    for fin in ("16:35", "16:45", "16:58"): fila(f"API golpe {x} hasta {fin}", api(MM["CL"], x, fin))
for ent, sal in (("18:05", "03:00"), ("18:05", "09:00"), ("18:05", "14:25"), ("03:00", "10:25"), ("09:00", "10:25")): fila(f"API {ent}-{sal}", api(MM["CL"], ent=ent, sal=sal))
for dia, no in ((1, "martes"), (3, "jueves"), (4, "viernes")): fila(f"API placebo sesión del {no}", api(MM["CL"], dia=dia))
J = lambda **k: pd.concat([vis(MM[s], **k) for s in I])
for ev in (("CPI",), ("NFP_EMPLOYMENT_SITUATION",)): fila(f"VISPERA {ev[0][:3]}", J(ev=ev))
for ent, sal in (("09:31", "12:00"), ("12:00", "15:55"), ("10:30", "15:55"), ("09:31", "15:30"), ("18:05", "09:25"), ("18:05", "15:55")): fila(f"VISPERA {ent}-{sal}", J(ent=ent, sal=sal))
for s in (0.3, 1.0, 3.0): fila(f"VISPERA stop {s}", J(stop=s))
for c in (0, 2, 3, 4): fila(f"VISPERA corrida {c} días antes del dato", J(corr=c))
print("\nVECINAS"); print(B.tabla(F))
T = J(); base = T[T.clase == 1]; b0 = base.bruto.mean(); t = pd.concat([vis(MM[s], corr=1) for s in I]); L = t.groupby("fecha").bruto.mean(); f = pd.to_datetime(L.index.astype(str)); k = f.year * 100 + f.month; marca = np.isin(L.index, base.fecha.unique()); obs = L[marca].mean(); rg = np.random.default_rng(7)
gr = pd.Series(np.arange(len(L))).groupby(np.asarray(k)).indices; az = []
for _ in range(4000):
    i = np.concatenate([rg.choice(v, marca[v].sum(), replace=False) for v in gr.values()]); az.append(L.to_numpy()[i].mean())
print("\nVISPERA: fechas al azar dentro del mismo mes, obs", round(obs, 4), "azar", round(np.mean(az), 4), "p", (np.sum(np.array(az) >= obs) + 1) / 4001)
T = api(MM["CL"]); x = T.bruto.to_numpy(); q = T.clase.to_numpy() == 1; az = [rg.permutation(x)[:q.sum()].mean() for _ in range(4000)]; print("API: otros días con el mismo golpe, obs", round(x[q].mean(), 4), "azar", round(np.mean(az), 4), "p", (np.sum(np.array(az) >= x[q].mean()) + 1) / 4001)
