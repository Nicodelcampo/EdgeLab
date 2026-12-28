"""K68: excluye — operaciones sin empalmes. Parte A de IDEAS.md: cada ficha intradía y cada módulo ya medido, contra la suma de T, R, Z y ORB_NQ desde 2018; sólo DESC. Las operaciones de los módulos no se publican.
Uso: existentes.py REPASO_OPS.parquet CARPETA_GRUPO CARPETA_MODULOS"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

AQUI = Path(__file__).resolve().parent; sys.path[:0] = [str(AQUI.parent / "grupo_rupturas_20261228")]
from acompanada import dolares  # noqa: E402
from grupo import tablas  # noqa: E402

from edgelab import costos  # noqa: E402
from edgelab.sdk import en_cuenta as E  # noqa: E402


def aparte(Y, g):
    """Ordenada y t de cada columna contra el grupo, por día. Vacío no: el día que no opera vale cero."""
    X = np.c_[np.ones(len(g)), g]; I = np.linalg.inv(X.T @ X); b = I @ X.T @ Y; r = Y - X @ b; s = np.sqrt((r ** 2).sum(0) / (len(g) - 2) * I[0, 0]); return b[0], b[0] / np.maximum(s, 1e-9), r


def main(ops, grupo, modulos):
    G = pd.read_pickle(grupo / "GRUPO.pkl"); ses, k = G["T"][0], G["T"][0] >= 20180101; ses = ses[k]; g = (G["T+R+Z"][1] + G["ORB_NQ"][1])[k]; S = {}
    o = pd.read_parquet(ops); o = o[o.fecha >= 20180101]
    for (n, m), x in o.groupby(["ficha", "mercado"]): S[f"{n} · {m}"] = x
    for n, x in o.groupby("ficha"):
        if x.mercado.nunique() > 1: S[f"{n} · todos"] = x
    Y = {n: (lambda d: (d.bruto - d.costo).reindex(ses))(E.por_dia(x)) for n, x in S.items()}
    for n, s, M, x in tablas(modulos):
        c = E.contrato(s); u, _ = dolares(M, x, c, costos.tick_value_usd(c) / costos.tick_size(c)); Y[f"módulo {n} · {s}"] = pd.Series(u).groupby(x.fecha.to_numpy()).sum().reindex(ses)
    Y = pd.DataFrame(Y); dias = Y.notna().sum(); Y = Y.loc[:, dias >= 40]; dias = dias[Y.columns]; nombres = np.array(Y.columns); Z = Y.fillna(0).to_numpy(); Z = Z / Z.std(0); propias = np.array([("ORB_NQ" in n) or n.startswith(("módulo T ·", "módulo R ·", "módulo Z ·")) for n in nombres])
    a, t, r = aparte(Z, g); imp = (ses // 10000) % 2 == 1; _, ti, _ = aparte(Z[imp], g[imp]); _, tp, _ = aparte(Z[~imp], g[~imp]); mal = g < 0; q = np.random.default_rng(4); mx = []
    for _ in range(400): mx.append(aparte(r * q.choice([-1.0, 1.0], len(ses))[:, None], g)[1].max())
    p95 = np.quantile(mx, .95); print(len(nombres), "series; máximo al azar, p95:", round(p95, 2), "| máximo real:", t[~propias].max().round(2), "| p:", np.mean(np.array(mx) >= t[~propias].max()))
    for q1, q2, n in ((ti, tp, "elegidas en impares, vistas en pares"), (tp, ti, "elegidas en pares, vistas en impares")): e = (q1 >= 2) & ~propias; print(n, int(e.sum()), "| t medio al elegir", q1[e].mean().round(2), "| t medio afuera", q2[e].mean().round(2), "| ganan afuera", (q2[e] > 0).mean().round(2))
    D = pd.DataFrame(dict(serie=nombres, dias_mes=dias.to_numpy() / len(np.unique(ses // 100)), sharpe=Z.mean(0) * 252 ** .5, corr=[np.corrcoef(Z[:, j], g)[0, 1] for j in range(Z.shape[1])], t_aparte=t, t_impares=ti, t_pares=tp, usd_dia_malo=Y.fillna(0)[mal].mean().to_numpy(), usd_dia_bueno=Y.fillna(0)[~mal].mean().to_numpy(), propia=propias)).sort_values("t_aparte", ascending=False)
    D["pasa"] = ~D.propia & (D.t_aparte >= 3) & (D.t_impares > 0) & (D.t_pares > 0) & (D.usd_dia_malo > 0) & (D.t_aparte >= p95); D.round(3).to_csv(AQUI / "EXISTENTES.csv", index=False); print(D[~D.propia].head(45).round(2).to_string()); Y.to_pickle(grupo / "PATAS.pkl")


if __name__ == "__main__": main(*map(Path, sys.argv[1:]))
