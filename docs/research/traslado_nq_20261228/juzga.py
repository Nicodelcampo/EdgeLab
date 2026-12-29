"""K68: excluye — lee lo que dejó `corre.py`. Junta las celdas regla × mercado de lo que falló en NQ y las juzga con la vara de IDEAS.md. Uso: juzga.py CARPETA."""
import pickle, sys
from pathlib import Path
import numpy as np, pandas as pd
from edgelab.sdk.senales import FUTUROS_16
AQUI = Path(__file__).parent; REPS = 1000


def t(x): x = np.asarray(x, float); return x.mean() / x.std(ddof=1) * len(x) ** .5 if len(x) > 20 and x.std() > 0 else np.nan


def cargar(car):
    D = pd.concat([pd.read_csv(car / f"{s}.csv") for s in FUTUROS_16 if (car / f"{s}.csv").exists()], ignore_index=True); X = {}
    for s in D.sym.unique():
        for k, v in pickle.load(open(car / f"{s}.pkl", "rb")).items():
            if isinstance(k, tuple): X[k[0], s] = v
    return D, X


def fallo_nq(D):
    """No llega a neto positivo con t de 2 y placebo menor que 0,05."""
    n = D[(D.sym == "NQ") & D.t.notna()].set_index("id"); pasa = (n.neto > 0) & (n.t >= 2) & (n.p_placebo.isna() | (n.p_placebo < .05)); return pasa, n


def main():
    car = Path(sys.argv[1]); D, X = cargar(car); pasa, n = fallo_nq(D); malas = set(n.index[~pasa]); C = D[(D.sym != "NQ") & D.id.isin(malas)].copy()
    print(f"reglas en NQ con 30 operaciones o más: {len(n)}; fallaron {len(malas)}. Celdas: {C.estado.value_counts().to_dict()}"); C = C[C.t.notna()].copy(); k = [(a, b) for a, b in zip(C.id, C.sym)]
    f = [X[c].index.to_numpy() for c in k]; me = np.unique(np.concatenate([x // 100 for x in f])); rng = np.random.default_rng(20261228); sg = rng.choice([-1.0, 1.0], (REPS, len(me))); N = np.zeros((len(k), len(me))); G = N.copy()
    for i, c in enumerate(k): j = np.searchsorted(me, f[i] // 100); np.add.at(N[i], j, X[c].R.to_numpy(float)); np.add.at(G[i], j, X[c].bruto.to_numpy(float))
    ops = C.ops.to_numpy(float); cen = N - np.array([np.bincount(np.searchsorted(me, x // 100), minlength=len(me)) for x in f]) * (N.sum(1) / ops)[:, None]
    tn = sg @ (cen / np.sqrt((cen ** 2).sum(1))[:, None]).T; tm = N.sum(1) / np.sqrt((cen ** 2).sum(1)); C["t_mes"] = tm; tope = np.quantile(tn.max(1), .95); costo = G.sum(1) - N.sum(1); az = ((sg @ G.T - costo) > 0).sum(1)
    print(f"celdas {len(k)}; ganan neto {(C.neto > 0).sum()} ({(C.neto > 0).mean():.1%}); por azar {az.mean():.0f}, 95 % {np.quantile(az, .95):.0f}; p {(1 + (az >= (C.neto > 0).sum()).sum()) / (REPS + 1):.3f}")
    print(f"t por meses: máximo {tm.max():.2f}; tope del azar 95 % {tope:.2f}; pasan {(tm > tope).sum()}. Con t de 3 o más: {(tm >= 3).sum()}, azar {(tn >= 3).sum(1).mean():.1f}")
    C["pista"] = (C.t_mes >= 3) & (C.t >= 3) & (C[["e0", "e1", "e2"]].min(axis=1) > 0) & (C.p_placebo.isna() | (C.p_placebo < .01)) & (C.bruto >= 1.5 * C.costo); C["pasa"] = (C.t_mes > tope) & (C.neto > 0)
    R = []
    for a, (e, o) in dict(impares=(1, 0), pares=(0, 1)).items():
        for c, i in zip(k, range(len(k))):
            r = X[c].R.to_numpy(float); y = (f[i] // 10000) % 2 == e
            if y.sum() >= 30 and (~y).sum() >= 30: R.append((a, i, t(r[y]), r[y].mean(), r[~y].mean()))
    R = pd.DataFrame(R, columns="elige i t adentro afuera".split())
    for u in (1.5, 2, 2.5): z = R[(R.t >= u) & (R.adentro > 0)]; print(f"elegidas en un grupo de años con t ≥ {u}: {len(z)}; adentro {z.adentro.mean():+.4f}, afuera {z.afuera.mean():+.4f} ({z.afuera.mean() / z.adentro.mean():.0%}); ganan afuera {(z.afuera > 0).mean():.0%}; todas afuera {R.afuera.mean():+.4f}")
    F = []
    for m, g in C.groupby("id"):
        d = pd.concat([X[m, s].R.rename(s) for s in g.sym], axis=1).mean(axis=1); b = pd.concat([X[m, s].bruto.rename(s) for s in g.sym], axis=1).mean(axis=1); ep = np.digitize(d.index.to_numpy(), [20140101, 20200101])
        F.append(dict(id=m, lote=g.lote.iloc[0], mercados=len(g), ganan=int((g.neto > 0).sum()), dias=len(d), bruto=b.mean(), neto=d.mean(), t_bruto=t(b), t=t(d), **{f"e{q}": d[ep == q].mean() for q in range(3)}, en_nq=n.neto[m], t_nq=n.t[m]))
    F = pd.DataFrame(F).sort_values("t", ascending=False); F.round(4).to_csv(AQUI / "REGLAS.csv", index=False); print(F.head(15).round(3).to_string(index=False)); print("reglas con neto positivo", (F.neto > 0).sum(), "de", len(F), "; t ≥ 3:", ((F.t >= 3) & (F.neto > 0)).sum())
    c = ["id", "sym", "reloj", "notas", "ops", "bruto", "costo", "neto", "t", "t_mes", "e0", "e1", "e2", "p_placebo", "stops", "frec", "pista", "pasa"]; C.sort_values("t_mes", ascending=False)[c].round(4).to_csv(AQUI / "CELDAS.csv", index=False); print(C[C.pista | C.pasa].sort_values("t_mes", ascending=False)[[x for x in c if x != "notas"]].round(3).to_string(index=False))
    print(C.groupby("sym").agg(celdas=("id", "size"), ganan=("neto", lambda x: (x > 0).mean()), bruto=("bruto", "mean"), costo=("costo", "mean"), neto=("neto", "mean"), t3=("t_mes", lambda x: (x >= 3).sum())).round(3).to_string())


if __name__ == "__main__": main()
