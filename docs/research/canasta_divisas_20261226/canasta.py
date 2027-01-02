"""YEN_PAGO y Asia atrapada juntas, sólo DESC. Uso: canasta.py MATRICES NUEVAS (las divisas al contado se arman acá si faltan)."""
# K68: ajusta — matrices de momentum_con_motivo_20261226/base.py; el yen usa el motor de fichas, que excluye empalmes.
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
AQUI = Path(__file__).parent; FA, FB = Path(sys.argv[1]), Path(sys.argv[2]); sys.argv = [sys.argv[0], str(FA)]; sys.path.insert(0, str(AQUI.parent / "momentum_con_motivo_20261226"))
import base as B, reglas as R, tercera as T3, no_vistos as V
from edgelab.sdk import calendario_japon as J, fichas as F, senales as S
SPREAD = dict(AUDUSD=.0143, USDCHF=.0146); REAL = B.costo


def yen():
    f = json.loads((AQUI.parent / "yen_mejorar_20261226/FICHA.json").read_text()); D = F.operar(S.cargar_con_pasado("6J"), f, detalle=True); D = D[D.clase == "EVENTO"] if "clase" in D else D; return D


def asia(s):
    B.costo = REAL if s not in SPREAD else (lambda y, a, b: (np.zeros(np.shape(a)), True)); T = T3.asia(R.Mkt(s, FB if s in SPREAD else FA), minimo=.3); T = T[T.clase == 1]; return T.assign(costo=SPREAD[s]) if s in SPREAD else T


def resumen(x, dias, meses):
    """x: ganancia neta en R por operación con índice de fecha; el Sharpe usa todas las sesiones DESC."""
    d = x.groupby(level=0).sum().reindex(dias, fill_value=0.); c = d.cumsum(); y = d.groupby(d.index // 10000).sum(); k = d[d.index >= 20200000]; h = lambda q: q.mean() / q.std() * 252 ** .5
    return dict(ops=len(x), por_mes=len(x) / meses, neto_R=x.mean(), t=d.mean() / d.std() * len(d) ** .5, R_por_mes=x.sum() / meses, sharpe=h(d), sharpe_de20=h(k), neto_de20=x[x.index >= 20200000].mean(), peor_caida=(c.cummax() - c).max(), anios=f"{(y > 0).sum()}/{(y != 0).sum()}", sin_10=(x.sum() - np.sort(d)[-10:].sum()) / len(x))


if __name__ == "__main__":
    FB.mkdir(exist_ok=True)
    for s in SPREAD:
        if not (FB / f"{s}_s.npz").exists(): print(*V.armar((s, V.FX[s], FB)))
    Y = yen(); print(list(Y.columns)); y = pd.Series(Y.R.to_numpy(float), index=Y.fecha.astype(int)); A = pd.concat([asia(s) for s in ("6E", "6B", "6J", *SPREAD)]).sort_values(["fecha", "ent"]); a = pd.Series(((A.bruto - A.costo) / .5).to_numpy(), index=A.fecha.to_numpy()); print("yen: neto por op", round(y.mean(), 4), "asia", round(a.mean(), 4))
    M = R.Mkt("6J", FA); dias = M.ses[M.ok]; dias = np.union1d(dias, np.union1d(y.index, a.index)); meses = len(dias) / 21; prim = ~A.fecha.duplicated(); fut = A.sym.isin(["6E", "6B", "6J"]).to_numpy(); L = {}
    a1, af, af1 = a[prim.to_numpy()], a[fut], a[fut][~A.fecha[fut].duplicated().to_numpy()]
    for n, x in {"yen solo": y, "Asia, toda": a, "Asia, una por día": a1, "Asia, 3 futuros": af, "CANASTA principal": pd.concat([y, a]), "CANASTA una por día": pd.concat([y, a1]), "CANASTA 3 futuros": pd.concat([y, af]), "CANASTA 3 futuros, una por día": pd.concat([y, af1])}.items(): L[n] = resumen(x, dias, meses)
    print(pd.DataFrame(list(L.values()), index=list(L)).to_string(float_format="%.3f")); d = lambda x: x.groupby(level=0).sum().reindex(dias, fill_value=0.).to_numpy(); g = np.random.default_rng(3); sh = lambda v: v.mean(1) / v.std(1) * 252 ** .5; m = np.unique(dias // 100, return_inverse=True)[1]; nm = m.max() + 1
    print("comparten fechas:", len(set(y.index) & set(a.index)), "correlación mensual", round(np.corrcoef(np.bincount(m, d(y)), np.bincount(m, d(a)))[0, 1], 3))
    for n, x in {"principal": a, "una por día": a1, "3 futuros": af, "3 futuros, una por día": af1}.items():
        U = np.c_[d(y), d(y) + d(x)]; ix = np.random.default_rng(3).integers(0, len(dias), (3000, len(dias))); q = sh(U[:, 1][ix]) - sh(U[:, 0][ix]); w20 = dias >= 20200000; ix = ix[:, :w20.sum()] % w20.sum(); q2 = sh(U[w20, 1][ix]) - sh(U[w20, 0][ix]); k = np.linspace(0, 1.5, 31); mejor = k[np.argmax([(U[:, 0] + z * d(x)).mean() / (U[:, 0] + z * d(x)).std() for z in k])]
        print(f"{n}: Sharpe contra yen solo {np.median(q):+.2f} [{np.percentile(q, 5):+.2f}, {np.percentile(q, 95):+.2f}] mejora en {np.mean(q > 0):.0%}; desde 2020 {np.median(q2):+.2f} mejora en {np.mean(q2 > 0):.0%}; peso ideal de Asia mirando todo {mejor:.2f}")
    e = pd.DataFrame({"yen": y.groupby(y.index // 10000).sum(), "asia": a.groupby(a.index // 10000).sum(), "asia1": a1.groupby(a1.index // 10000).sum()}).fillna(0); e["canasta"] = e.yen + e.asia; print(e.T.to_string(float_format="%.1f"))
    pd.concat([pd.DataFrame(dict(fecha=y.index, pata="YEN_PAGO", mercado="6J", R_neto=y.to_numpy())), pd.DataFrame(dict(fecha=a.index, pata="ASIA_ATRAPADA", mercado=A.sym.to_numpy(), R_neto=a.to_numpy()))]).sort_values(["fecha", "pata", "mercado"]).round(4).to_csv(AQUI / "OPERACIONES.csv", index=False, lineterminator="\n")
    b = {n: x for n in sorted((AQUI.parents[1] / "estrategias").glob("*.csv.gz")) for x in [pd.read_csv(n)] if "R_bruto" in x}; c = d(pd.concat([y, a])); z = {}
    for n, x in b.items():
        if n.name.startswith("YEN"): continue
        v = x.assign(s=x.sesion.astype(int)).groupby("s").R_bruto.sum().reindex(dias, fill_value=0.); z[n.name[:-7]] = np.corrcoef(v, c)[0, 1]
    z = pd.Series(z); print("correlación con las demás del repo: máximo", z.abs().idxmax(), round(z[z.abs().idxmax()], 2), "mediana", round(z.median(), 3), "de", len(z))
