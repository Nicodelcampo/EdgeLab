"""Junta las patas en micros enteros a precio actual, con el mínimo del día a 1 minuto de TODA la canasta, y la pasa por la rotación existente.
Uso: python canasta.py <patas.pkl> <series.npz de canon_props_intradia_20261225>"""
import itertools
import sys
from pathlib import Path

import numpy as np
import pandas as pd

AQ = Path(__file__).resolve().parent; sys.path[:0] = [str(AQ.parents[2]), str(AQ.parent / "canon_props_intradia_20261225")]
from rotacion import PLANES, indices, lflex, rotar  # noqa: E402
from edgelab.costos import friccion_rt_puntos  # noqa: E402

VP = {"NQ": 2.0, "ES": 5.0, "YM": 0.5, "RTY": 5.0}; MIC = {"NQ": "MNQ", "ES": "MES", "YM": "MYM", "RTY": "M2K"}; Z = pd.read_pickle(sys.argv[1]); S = np.load(sys.argv[2]); T, PX = Z["T"], Z["PX"]
CAL = S["cal"]; IX = {int(f): i for i, f in enumerate(CAL)}; N = len(CAL); FR = {s: friccion_rt_puntos(MIC[s]) for s in VP}; NM = PX["NQ"]["O"].shape[1]; FI = {s: {int(f): i for i, f in enumerate(PX[s]["fe"])} for s in PX}; meses = len(np.unique(CAL // 100)); ANIO = CAL // 10000
T = T[T.f.isin(IX)].sort_values(["f", "ini", "pata", "sym"]).reset_index(drop=True)


def camino(r):
    """Por minuto y por micro, en USD a precio actual: peor valor dentro del minuto y valor al cierre; fuera de la posición, cero antes y el resultado después. El costo entero se carga al entrar."""
    X = PX[r.sym]; d = FI[r.sym][r.f]; k = X["ref"] / r.ent * VP[r.sym]; c = X["Cf"][d]; a = X["L"][d] if r.lado > 0 else X["H"][d]; a = np.where(np.isfinite(a), a, c).astype(float); i, j = int(r.ini), int(r.fin); fin = r.lado * (r.sal - r.ent) * k; co = FR[r.sym] * VP[r.sym]
    m, z = np.zeros(NM), np.zeros(NM); m[i:j] = r.lado * (a[i:j] - r.ent) * k; z[i:j] = r.lado * (c[i:j] - r.ent) * k
    if r.pata == "ORB": piso = min(fin, -.4 * r.atr * k); m[i:j] = np.maximum(m[i:j], piso); z[i:j] = np.maximum(z[i:j], piso)      # el stop de 0,4 ATR ya salió
    m[j:] = z[j:] = fin; m[i:] -= co; z[i:] -= co; return m, z, fin, co


def armar(q, topes=False, sin=()):
    """Serie diaria: neto, bruto, mínimo conjunto a 1 minuto, suma de mínimos por pata, y operaciones."""
    p, b, lo, los, n = (np.zeros(N) for _ in range(5)); par_ = {}; usa = T[[(a, s) in q and a not in sin for a, s in zip(T.pata, T.sym)]]
    for f, g in usa.groupby("f"):
        i = IX[f]; M = np.zeros(NM); C = np.zeros(NM); ocupado = -1; ls = 0.0
        if topes: dv = g[g.pata == "DEVUELVE"].nlargest(2, "fuerza").index; g = g[(g.pata != "DEVUELVE") | g.index.isin(dv)]
        for r in g.itertuples():
            if topes:
                if r.sym == "NQ" and r.ini < ocupado: continue
                if r.ini > 0 and C[int(r.ini) - 1] <= -600: continue
                if r.sym == "NQ": ocupado = r.fin
            m, z, fin, co = camino(r); w = q[(r.pata, r.sym)]; M += w * m; C += w * z; p[i] += w * (fin - co); par_.setdefault((r.pata, r.sym), np.zeros(N))[i] += w * (fin - co); b[i] += w * fin; ls += w * min(m.min(), 0); n[i] += 1
        lo[i] = min(M.min(), p[i], 0); los[i] = min(ls, p[i], 0)
    return dict(p=p, b=b, lo=lo, los=los, n=n, partes=par_)


sh = lambda x: float(x.mean() / x.std() * 252 ** .5) if x.std() > 0 else np.nan
def fila(nom, s):
    p, lo = s["p"], s["lo"]; m = pd.Series(p).groupby(CAL // 100).sum(); y = pd.Series(p).groupby(ANIO).sum(); a = p != 0; q = m.sort_values().iloc[:-3]; ac = p.cumsum()
    return dict(serie=nom, ops_mes=round(s["n"].sum() / meses, 1) if "n" in s else np.nan, dias_mes=round(a.sum() / meses, 1), bruto_mes=round(s["b"].sum() / meses) if "b" in s else np.nan, neto_mes=round(p.sum() / meses), desvio_dia_activo=round(p[a].std()), sharpe=round(sh(p), 2), sin_3_mejores=round(q.mean() / q.std() * 12 ** .5, 2), pares=round(sh(p[ANIO % 2 == 0]), 2), impares=round(sh(p[ANIO % 2 == 1]), 2), desde_2024=round(sh(p[CAL > 20240000]), 2), anios=f"{(y > 0).sum()}/{(y != 0).sum()}", peor_dia=round(p.min()), peor_minimo=round(lo.min()), dias_toca_1200=int((lo <= -1200).sum()), peor_caida=round((ac - np.maximum.accumulate(ac)).min()))


D = {("DEVUELVE", s): 1 for s in VP}; O, V3 = {("ORB", "NQ"): 1}, {("VIERNES3", "NQ"): 1}; DB = {k: 1 for k in D if k[1] != "NQ"}; RB = {("REVERSION", s): 1 for s in ("ES", "YM", "RTY")}
A = {**O, **D, **V3}; B = {**O, **DB, **V3}
C = {"ORB sola": armar(O), "DEVUELVE 4 micros": armar(D), "DEVUELVE sin MNQ": armar(DB), "REVERSION sin MNQ": armar(RB), "VIERNES3": armar(V3), "A: 1 micro cada una": armar(A), "B: riesgo parejo": armar(B), "C: A con topes": armar(A, True)}
for nom, q, t in (("A", A, False), ("B", B, False), ("C", A, True)):
    for x in ("ORB", "DEVUELVE", "VIERNES3"): C[f"{nom} sin {x}"] = armar(q, t, (x,))
C["B con REVERSION en vez de DEVUELVE"] = armar({**O, **RB, **V3})
for k in "TRZO": C[k + " (series.py)"] = dict(p=S[k + "_p"], lo=S[k + "_lo"])
C["T+R+Z"] = dict(p=sum(S[k + "_p"] for k in "TRZ"), lo=sum(S[k + "_lo"] for k in "TRZ"))
F = pd.DataFrame([fila(k, s) for k, s in C.items()]); F.to_csv(AQ / "T1_PATAS_Y_CANASTAS.csv", index=False); pd.set_option("display.width", 300); print(F.to_string(index=False))
print("ORB mía contra series.py: diferencia media por día", round(float(np.abs(C["ORB sola"]["p"] - S["O_p"]).mean()), 2), "| ATR por micro en USD 2025+", {s: round(float((T[(T.sym == s) & (T.f > 20250000)].atr / T[(T.sym == s) & (T.f > 20250000)].ent).median() * PX[s]["ref"] * VP[s])) for s in VP})
print("mínimo conjunto contra suma de mínimos, días activos (media):", {k: (round(C[k]["lo"][C[k]["p"] != 0].mean()), round(C[k]["los"][C[k]["p"] != 0].mean())) for k in ("A: 1 micro cada una", "B: riesgo parejo", "C: A con topes")})

# --- posiciones opuestas a la vez
od = T[T.pata == "ORB"].merge(T[T.pata == "DEVUELVE"], on="f", suffixes=("", "_d")); od = od[(od.fin > od.ini_d) & (od.ini < od.fin_d)]; op = od[od.lado != od.lado_d]
print("días con ORB y DEVUELVE abiertas a la vez:", od.f.nunique(), "| en contra:", op.f.nunique(), "| en contra en el mismo NQ:", op[op.sym_d == "NQ"].f.nunique(), "| VIERNES3 contra ORB largo:", int(T[(T.pata == "ORB") & (T.lado > 0) & (T.ini < 91) & T.f.isin(T[T.pata == "VIERNES3"].f)].f.nunique()))

# --- correlaciones diarias y en los días malos
K = {"ORB": C["ORB sola"]["p"], **{"DEV_" + s: armar({("DEVUELVE", s): 1})["p"] for s in VP}, "DEV_sin_MNQ": C["DEVUELVE sin MNQ"]["p"], "VIERNES3": C["VIERNES3"]["p"], "T+R+Z": C["T+R+Z"]["p"], "B": C["B: riesgo parejo"]["p"]}; X = pd.DataFrame(K); X.corr().round(2).to_csv(AQ / "T2_CORRELACION.csv"); print(X.corr().round(2).to_string())
pe = X.ORB <= X.ORB[X.ORB != 0].quantile(.1); pt = X["T+R+Z"] <= X["T+R+Z"][X["T+R+Z"] != 0].quantile(.1); print("peores 10 % de días de ORB: media por día", X[pe].mean().round(0).to_dict()); print("peores 10 % de T+R+Z:", X[pt].mean().round(0).to_dict()); ab = (X.ORB != 0) & (X.DEV_sin_MNQ != 0); print("días en que operan las dos", int(ab.sum()), "correlación", round(X[ab].ORB.corr(X[ab].DEV_sin_MNQ), 2))

# --- elegir en unos años y medir en los otros
par = ANIO % 2 == 0; six = ["ORB", "DEV_NQ", "DEV_ES", "DEV_YM", "DEV_RTY", "VIERNES3"]; cm = [c for r in range(1, 7) for c in itertools.combinations(six, r)]; G = pd.DataFrame([dict(patas="+".join(c), pares=sh(X[list(c)].sum(axis=1).to_numpy()[par]), impares=sh(X[list(c)].sum(axis=1).to_numpy()[~par])) for c in cm]); G.round(3).to_csv(AQ / "T3_ELECCION_CRUZADA.csv", index=False)
for a, b in (("pares", "impares"), ("impares", "pares")): g = G.sort_values(a, ascending=False); print("elige en", a, "->", g.iloc[0].patas, g.iloc[0][a].round(2), "| en", b, g.iloc[0][b].round(2), "| ORB sola en", b, G[G.patas == "ORB"][b].iloc[0].round(2), "| puesto fuera", int((G[b] > g.iloc[0][b]).sum()) + 1, "de 63")

# --- placebo de DEVUELVE: misma regla con la señal corrida de fecha
co = sorted({x for x in T.pata.unique() if x.startswith("CORRIDA")}); usd = T.lado * (T.sal - T.ent) / T.ent * T.sym.map({s: PX[s]["ref"] * VP[s] for s in VP}) - T.sym.map({s: FR[s] * VP[s] for s in VP}); nq = T.sym == "NQ"
for et, k in (("4 micros", nq | ~nq), ("sin MNQ", ~nq)): r = usd[(T.pata == "DEVUELVE") & k].mean(); c = np.array([usd[(T.pata == x) & k].mean() for x in co]); print("placebo DEVUELVE", et, "real", round(r, 1), "USD por operación | corridas: media", c.mean().round(1), "máx", c.max().round(1), "p", round((1 + (c >= r).sum()) / (1 + len(c)), 3))

# --- rotación existente: Lucid Flex 50K, consistencia 50 %, 500 USD por cuenta; reporta la mitad de caminos que no eligió nada
PL = lflex(3000, 2000, 1200, 150, 2000, 97.6, cons_e=.5, dmin=2); J = indices(1200, 504, N, 11)
def nivel(p, lo, f): a = p != 0; m = p.sum() / a.sum() * (1 - f); g = np.where(a, p - m, 0); return g, np.minimum(np.minimum(np.where(a, lo - m, 0), g), 0)
DURO = {("ORB", "NQ"): .39, ("DEVUELVE", "NQ"): .16}            # las demás, a cero (LECTURA.md)
def duro(p, lo, partes):
    m = sum(np.where(v != 0, v.sum() / (v != 0).sum() * (1 - DURO.get(k, 0.)), 0) for k, v in partes.items()); g = p - m; return g, np.minimum(np.minimum(lo - m, g), 0)
def rota(p, lo, k, mic=1):
    P, L = np.stack([p, p]), np.stack([lo, lo]); u = np.ones(k); return rotar(J, P, L, np.stack([PL] * k), np.zeros(k, np.int64), u * mic, u * mic, 500. * k, 1., 1, 10, 10, 0, 1e18, 0, 0., 0., 0., -1, 10, 0)[1::2]
def linea(nom, niv, k, p, lo, mic=1):
    R = rota(p, lo, k, mic); ok = R[:, 7] >= 0; return dict(serie=nom, micros=mic, ventaja=niv, cuentas=k, neto12=round(R[:, 0].mean()), mediana12=round(np.median(R[:, 0])), P_perder12=round((R[:, 0] < 0).mean(), 2), neto24=round(R[:, 1].mean()), P_perder24=round((R[:, 1] < 0).mean(), 2), mes_1er_cobro=round(np.median(R[ok, 7]) / 21, 1) if ok.any() else np.nan, P_cobrar=round(ok.mean(), 2), quemadas24=round(R[:, 4].mean(), 1))
W = []; REV = [x for x in C if "(series" not in x and not x.startswith(("DEVUELVE", "REVERSION", "VIERNES3"))]
for nom in REV:
    s = C[nom]
    for niv, f in (("medida", 1.), ("mitad", .5), ("cero", 0.)):
        for k in (1, 2): W.append(linea(nom, niv, k, *nivel(s["p"], s["lo"], f)))
    if s.get("partes"):
        for k in (1, 2): W.append(linea(nom, "recorte por pata", k, *duro(s["p"], s["lo"], s["partes"])))
for nom in ("A: 1 micro cada una", "B: riesgo parejo", "C: A con topes"): W.append(linea(nom + ", suma de mínimos", "mitad", 1, *nivel(C[nom]["p"], C[nom]["los"], .5)))
s = C["ORB sola"]
for f, niv in ((1., "medida"), (.5, "mitad"), (.39, "recorte por pata"), (0., "cero")): W.append(linea("ORB sola", niv, 1, *nivel(s["p"], s["lo"], f), 2))
W = pd.DataFrame(W); W.to_csv(AQ / "T4_ROTACION.csv", index=False); print(W[W.ventaja.eq("recorte por pata") & W.cuentas.eq(1)].to_string(index=False))
for nom, ar in (("B: riesgo parejo", "SERIE_DIARIA_B.csv"), ("C: A con topes", "SERIE_DIARIA_C.csv"), ("ORB sola", "SERIE_DIARIA_ORB.csv"), ("B sin DEVUELVE", "SERIE_DIARIA_ORB_VIERNES3.csv")): s = C[nom]; pd.DataFrame(dict(fecha=CAL, bruto=s["b"].round(2), neto=s["p"].round(2), minimo=s["lo"].round(2), operaciones=s["n"].astype(int))).to_csv(AQ / ar, index=False)
