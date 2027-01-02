"""Ideas 1, 2 y 6: la misma empresa en dos plazas y los bonos argentinos, sólo DESC. Uso: python medir.py <seis.pkl> <salida.json>. K68: sin futuros; divisiones y ratios limpiados en `sdk.acciones_ar`."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from edgelab.holdout import a5_bloque
from edgelab.sdk.acciones_ar import limpiar
from edgelab.sdk.desvio import medir, posiciones
from edgelab.sdk.tanda import exigir_subido

exigir_subido(Path(__file__).parent)
D = pd.read_pickle(sys.argv[1]); S = {}
LOCAL = "GGAL YPFD BMA PAMP BBAR CEPU TGSU2 TECO2 LOMA EDN SUPV CRES IRSA".split(); ADR = "GGAL YPF BMA PAM BBAR CEPU TGS TEO LOMA EDN SUPV CRESY IRS".split()


def tabla(claves, col="c"): return pd.DataFrame({n: D[k].drop_duplicates("date").set_index("date")[col].astype(float) for n, k in claves.items() if k in D}).sort_index()


def tramos(H, R, costo, f): return {n: {k: v for k, v in medir(H, R, costo, f, filtro=(f >= a) & (f < b)).items() if k in ("ops", "bruto", "neto", "t")} for n, a, b in (("hasta 2019-08", 0, 20190901), ("cepo 2019-09 a 2025-04-14", 20190901, 20250415), ("desde 2025-04-15", 20250415, 20261001))}


def dos_plazas(nombre, loc, ext, cuantas=None):
    """Desvío del precio local contra el de afuera, medido contra la mediana del grupo."""
    A = tabla({a: f"{'stocks' if nombre == '1' else 'cedears'}/{a}" for a in loc}); V = tabla({a: f"{'stocks' if nombre == '1' else 'cedears'}/{a}" for a in loc}, "v"); B = tabla({a: f"usa_stocks/{b}" for a, b in zip(loc, ext)})
    i = A.index.intersection(B.index); i = i[(A.loc[i].notna().sum(axis=1) >= 5)]; c = [s for s in A if s in B]; A, B, V = A.loc[i, c], B.loc[i, c], V.loc[i, c]
    plata = (A * V).rolling(20, min_periods=15).median(); hay = A.notna() & B.notna() & (V > 0) & (plata.rank(axis=1, ascending=False) <= (cuantas or 99))
    Ra, Rb = limpiar(A), limpiar(B); d = np.log1p(Ra).fillna(0) - np.log1p(Rb).fillna(0); d = d.where(d.abs() < .25, np.nan); d = d.sub(d.where(hay).median(axis=1), axis=0).fillna(0.)     # lo común es el dólar
    L = d.cumsum(); Z = (L - L.rolling(20, min_periods=20).median().shift(1)).where(hay).to_numpy(); f = i.str.replace("-", "").astype(int).to_numpy()
    solo = Ra.sub(Ra.where(hay).mean(axis=1), axis=0).fillna(0.).to_numpy(); k = np.array([a5_bloque(int(x)) == "DESC" for x in f]); cierre = d.to_numpy(); rng = np.random.default_rng(5); q = {"acciones": len(c), "desde": str(i[0]), "ruedas_desc": int(k.sum())}
    for et, th, esp in (("principal 2 %", .02, 1), ("3 %", .03, 1), ("4 %", .04, 1), ("2 %, un día más tarde", .02, 2)):
        H = posiciones(Z, th, .005, 10, esp, vender=False)
        q[et] = {"cierre del desvío": medir(H, cierre, .014, f, rng), "adverso": medir(H, cierre, .022, f)["neto"], "sólo comprar, contra el grupo": medir(H, solo, .014, f, rng), "tramos": tramos(H, cierre, .014, f)}
    o = np.flatnonzero((np.abs(np.diff(H := posiciones(Z, .02, .005, 10, 1, vender=False), axis=0)).sum(0) > 0)); q["por_accion_bruto"] = {c[j]: medir(H[:, [j]], cierre[:, [j]], 0., f).get("bruto") for j in o}
    return q


def bonos():
    P = tabla({b: f"bonds/{b}" for b in "GD35 GD38 GD41 AL35 AE38 AL41".split()}).ffill(limit=1).dropna(); f = P.index.str.replace("-", "").astype(int).to_numpy(); par = (("GD35", "AL35"), ("GD38", "AE38"), ("GD41", "AL41"), ("GD35", "GD38"), ("GD38", "GD41"), ("GD35", "GD41"))
    X = np.log(pd.DataFrame({f"{a}/{b}": P[a] / P[b] for a, b in par})); X = X.where((X - X.rolling(5, center=True, min_periods=1).median()).abs() < .08).ffill(); m = X.rolling(20).mean().shift(1); Z = ((X - m) / X.rolling(20).std().shift(1)).to_numpy(); R = X.diff().fillna(0.).to_numpy(); rng = np.random.default_rng(6); q = {"ruedas_desc": int(sum(a5_bloque(int(x)) == "DESC" for x in f))}
    for et, th, cols in (("principal 1,5", 1.5, slice(None)), ("2 desvíos", 2., slice(None)), ("sólo ley", 1.5, slice(0, 3)), ("sólo curva", 1.5, slice(3, 6))):
        H = posiciones(Z[:, cols], th, .5, 20); q[et] = {**medir(H, R[:, cols], .0036, f, rng), "adverso": medir(H, R[:, cols], .008, f)["neto"], "tramos": tramos(H, R[:, cols], .0036, f)}
    return q


S["1 Buenos Aires contra Nueva York"] = dos_plazas("1", LOCAL, ADR)
ced = sorted(k[8:] for k in D if k.startswith("cedears/") and "usa_stocks/" + k[8:] in D); S["2 CEDEAR contra original"] = dos_plazas("2", ced, ced, 20)
S["6 bonos con banda"] = bonos()
Path(sys.argv[2]).write_text(json.dumps(S, indent=1, ensure_ascii=False))
for a, b in S.items():
    print("==", a, {k: v for k, v in b.items() if not isinstance(v, dict)})
    for k, v in b.items():
        if isinstance(v, dict): print("  ", k, json.dumps(v, ensure_ascii=False))
