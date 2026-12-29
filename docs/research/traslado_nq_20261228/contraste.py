"""K68: excluye — lee lo que dejó `corre.py`. Las positivas fuera de los índices contra el azar, y cómo viajan las reglas que sí ganan en NQ. Uso: contraste.py CARPETA."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
import juzga as J
IDX = ("ES", "YM", "RTY", "EMD")


def main():
    D, X = J.cargar(Path(sys.argv[1])); pasa, n = J.fallo_nq(D); C = D[(D.sym != "NQ") & D.t.notna()]; rng = np.random.default_rng(1); me = np.unique(np.concatenate([X[k].index.to_numpy() // 100 for k in X])); sg = rng.choice([-1.0, 1.0], (1000, len(me)))
    for q, ids in (("fallan en NQ", n.index[~pasa]), ("ganan en NQ", n.index[pasa])):
        for m, g in (("otros índices", C[C.sym.isin(IDX)]), ("resto", C[~C.sym.isin(IDX)])):
            g = g[g.id.isin(ids)]; az = np.zeros(1000); bruto = []; neto = []
            for a, s in zip(g.id, g.sym): x = X[a, s]; w = np.bincount(np.searchsorted(me, x.index.to_numpy() // 100), x.bruto, len(me)); az += (sg @ w - float((x.bruto - x.R).sum())) > 0
            print(f"{q:13s} {m:14s} reglas {g.id.nunique():3d} celdas {len(g):4d} ganan {(g.neto > 0).sum():4d} ({(g.neto > 0).mean():.0%}); azar {az.mean():.0f}, 95 % {np.quantile(az, .95):.0f}; bruto {g.bruto.mean():+.3f} costo {g.costo.mean():.3f} neto {g.neto.mean():+.3f}; t≥3: {(g.t >= 3).sum()}")
    h = C[C.id.isin(n.index[pasa]) & ~C.sym.isin(IDX)].sort_values("t", ascending=False); print(h[["id", "sym", "ops", "bruto", "neto", "t", "e0", "e1", "e2", "p_placebo"]].head(14).round(3).to_string(index=False))


if __name__ == "__main__": main()
