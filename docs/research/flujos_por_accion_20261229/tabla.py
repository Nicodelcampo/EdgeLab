"""K68: no aplica acá, lee lo que dejaron medir.py y futuros.py. Resume cada regla por día y la juzga con lo fijado en IDEAS.md. Uso: tabla.py CARPETA -> TABLA.csv.
Acciones en puntos básicos; futuros (22 a 26) en centésimos de rango medio."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
REPS = 4000; t = lambda x: x.mean() / x.std() * len(x) ** .5 if len(x) > 9 else np.nan


def diario(car):
    A = pd.read_pickle(car / "ops.pkl"); F = pd.read_pickle(car / "futuros.pkl").assign(solo=lambda x: x.bruto, tarde=np.nan, tk=lambda x: x.sym); u = {True: 1e4, False: 1e2}
    c = ["regla", "clase", "fecha", "bruto", "costo", "solo", "tarde", "tk"]; T = pd.concat([A[c].assign(ac=True), F[c].assign(ac=False)]); k = T.ac.map(u)
    for x in ("bruto", "costo", "solo", "tarde"): T[x] = T[x] * k
    return T.groupby(["regla", "clase", "fecha"]).agg(bruto=("bruto", "mean"), costo=("costo", "mean"), solo=("solo", "mean"), tarde=("tarde", "mean"), n=("tk", "size")).reset_index()


def main():
    car = Path(sys.argv[1]); G = diario(car); G["neto"] = G.bruto - G.costo; E = G[G.clase == 1]; r = np.random.default_rng(29); dd = np.unique(E.fecha); S = r.choice([-1., 1.], (REPS, len(dd))); Z, f = [], []
    for k, g in E.groupby("regla"):
        x = g.bruto.to_numpy(); y = S[:, np.searchsorted(dd, g.fecha)] * x; Z.append(y.mean(1) / y.std(1, ddof=1) * len(x) ** .5 if len(x) > 9 else np.full(REPS, np.nan)); c = G[(G.clase == 0) & (G.regla == k)]; h = g.fecha >= 20180101; me = len(np.unique(g.fecha // 100))
        f.append(dict(regla=k, ops=g.n.sum(), dias=len(g), ops_mes=g.n.sum() / me, bruto=x.mean(), t_bruto=t(x), costo=g.costo.mean(), neto=g.neto.mean(), t_neto=t(g.neto), control=c.bruto.mean(), t_dif=(x.mean() - c.bruto.mean()) / np.hypot(x.std() / len(x) ** .5, c.bruto.std() / max(len(c), 1) ** .5), antes18=g.neto[~h].mean(), desde18=g.neto[h].mean(), tarde=(g.tarde - g.costo).mean(), sin_cubrir=(g.solo - g.costo).mean(), gana=(g.neto > 0).mean()))
    T = pd.DataFrame(f); lim = np.nanquantile(np.nanmax(np.array(Z), 0), .95); s = lambda x: x.isna() | (x > 0)
    T["cubre"] = T.bruto > T.costo; T["pasa"] = T.cubre & (T.t_neto >= 2.5) & s(T.antes18) & s(T.desde18) & (T.bruto > T.control) & (T.t_bruto > lim); T.round(3).to_csv(Path(__file__).resolve().parent / "TABLA.csv", index=False)
    print(f"mejor de {len(T)} al azar, 95 %: t {lim:.2f}"); print(T.to_string(index=False, float_format=lambda x: f"{x:.1f}"))


if __name__ == "__main__": main()
