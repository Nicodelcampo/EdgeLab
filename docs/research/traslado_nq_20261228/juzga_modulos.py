"""K68: excluye — lee las operaciones locales que dejó `modulos.py` y publica sólo el resumen. Uso: juzga_modulos.py CARPETA."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
AQUI = Path(__file__).parent


def t(x): x = np.asarray(x, float); return x.mean() / x.std(ddof=1) * len(x) ** .5 if len(x) > 20 else np.nan


def main():
    L = []; me = {}
    for p in sorted(Path(sys.argv[1]).glob("*_*.pkl")):
        k, s = p.stem.rsplit("_", 1); o = pd.read_pickle(p); d = o.groupby("fecha")[["b", "R"]].sum(); e = np.digitize(d.index, [20140101, 20200101])
        L.append(dict(modulo=k, sym=s, ops=len(o), dias=len(d), bruto=o.b.mean(), neto=o.R.mean(), t=t(d.R), t_bruto=t(d.b), **{f"e{q}": d.R[e == q].mean() for q in range(3)})); me[k, s] = d
    D = pd.DataFrame(L); n = D[D.sym == "NQ"].set_index("modulo"); mal = n.index[~((n.neto > 0) & (n.t >= 2))]; C = D[(D.sym != "NQ") & D.modulo.isin(mal)]; D.round(4).to_csv(AQUI / "MODULOS.csv", index=False)
    M = np.unique(np.concatenate([x.index.to_numpy() // 100 for x in me.values()])); W = np.array([np.bincount(np.searchsorted(M, me[a, b].index.to_numpy() // 100), me[a, b].R - me[a, b].R.mean(), len(M)) for a, b in zip(C.modulo, C.sym)]); sg = np.random.default_rng(20261228).choice([-1.0, 1.0], (1000, len(M))); az = (sg @ (W / np.sqrt((W ** 2).sum(1))[:, None]).T).max(1)
    print(f"fallan en NQ {len(mal)}: {', '.join(mal)}; celdas {len(C)}, ganan neto {(C.neto > 0).sum()}, máximo t {C.t.max():.2f}, tope del azar {np.quantile(az, .95):.2f}")
    print(C.sort_values("t", ascending=False).head(12).round(3).to_string(index=False)); F = []
    for m in D.modulo.unique():
        s = [x for x in D.sym.unique() if x != "NQ" and (m, x) in me]; R = pd.concat([me[m, x].R for x in s], axis=1).mean(axis=1); B = pd.concat([me[m, x].b for x in s], axis=1).mean(axis=1); F.append(dict(modulo=m, en_nq=n.neto[m], t_nq=n.t[m], mercados=len(s), ganan=int((D[(D.modulo == m) & (D.sym != "NQ")].neto > 0).sum()), bruto=B.mean(), t_bruto=t(B), neto=R.mean(), t=t(R)))
    F = pd.DataFrame(F).sort_values("t", ascending=False); F.round(4).to_csv(AQUI / "MODULOS_JUNTOS.csv", index=False); print(F.round(3).to_string(index=False))


if __name__ == "__main__": main()
