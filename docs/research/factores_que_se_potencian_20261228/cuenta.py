"""«Bonos contra índice con miedo» en la cuenta prop, contra ORB_NQ y contra las reglas de la boleta, y control de futuro. Uso: cuenta.py <matrices> [carpeta de operaciones locales]."""
# RECORRIDO: sólo mide el peor momento de operaciones ya cerradas; no cambia ninguna.
# K68: ajusta — matrices sin el salto de contrato; la sesión del empalme y la siguiente no se operan.
import contextlib, io, sys
from pathlib import Path
import numpy as np, pandas as pd
from edgelab import costos
from edgelab.sdk import en_cuenta as E
AQ = Path(__file__).resolve().parent; sys.path.insert(0, str(AQ))
with contextlib.redirect_stdout(io.StringIO()): import bonos_miedo as BM
B, D = BM.B, BM.D


def dolares(T):
    L = []
    for s, x in T.groupby("sym"):
        M = D[s]; i = np.searchsorted(M.ses, x.fecha); c = M.p(960); hoy = c[M.ok & np.isfinite(c)][-1]; k = E.contrato(s); mae = np.array([np.nanmax(np.r_[0, (pe - np.asarray(M.L[j, a - B.M0:b - B.M0 + 1], float)) if g > 0 else (np.asarray(M.H[j, a - B.M0:b - B.M0 + 1], float) - pe)]) for j, a, b, pe, g in zip(i, x.ent.astype(int), x.sal.astype(int), x.pe, x.lado)]) / x.u.to_numpy()
        L.append(x.assign(clase="EVENTO", mercado=s, mae=np.minimum(mae, 1.05), usd=x.u.to_numpy() / c[i] * hoy * costos.tick_value_usd(k) / costos.tick_size(k), costo_usd=float(costos.friccion_rt_usd(k, "base"))))
    return pd.concat(L)


if __name__ == "__main__":
    for nom, k in (("VIX en su tercio alto", {}), ("VIX en su quinto alto", dict(corte=.8))):
        T = dolares(BM.ops(**k)); print("\n", nom)
        for fam in ("caida_en_indices", "otra"):
            q = E.conservacion()[fam]; X = E.por_mercado(T, q); print(f"  si conserva {q:.0%} ({fam})")
            for m, r in X.items(): print("   ", m, {a: r[a] for a in ("dias_mes", "bruto_usd", "costo_usd", "neto_usd", "t", "pares", "impares", "corr_orb", "sola_neto", "sola_pierde", "con_orb_neto", "con_orb_pierde", "veredicto")})
    if len(sys.argv) > 2:
        T = BM.ops(); d = T.groupby("fecha").n.sum()
        for r in "TRZ":
            y = pd.read_pickle(Path(sys.argv[2]) / f"{r}_NQ.pkl"); c = next(k for k in y if k in ("fecha", "ses", "dia")); v = next(k for k in y if k in ("n", "neto", "R", "bruto")); w = y.groupby(y[c].astype(int))[v].sum(); u = d.index.union(w.index); print(r, "en común", len(d.index.intersection(w.index)), "de", len(d), "corr", round(float(np.corrcoef(d.reindex(u).fillna(0), w.reindex(u).fillna(0))[0, 1]), 2))
    a = BM.ops().set_index(["sym", "fecha"]); f = np.unique(a.index.get_level_values(1))[::12]; n = mal = 0
    for M in D.values():
        i = np.flatnonzero(np.isin(M.ses, f))
        for k in "OHLCVF": z = np.array(getattr(M, k)); z[i, 601 - B.M0:] *= 1.1 if k != "V" else 5; setattr(M, k, z)
    b = BM.ops().set_index(["sym", "fecha"]); ia = {x for x in a.index if x[1] in set(f)}; ib = {x for x in b.index if x[1] in set(f)}; print("control de futuro: señales revisadas", len(ia), "| distintas", len(ia ^ ib) + int((a.lado.loc[list(ia & ib)] != b.lado.loc[list(ia & ib)]).sum()))
