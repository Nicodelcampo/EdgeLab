"""K68: excluye — ver `estado.py`. Parte C de IDEAS.md: las reglas ya medidas, con el estado O contra sin él; sólo DESC. Las operaciones de los módulos no se publican. Uso: reglas.py REPASO_OPS.parquet CARPETA_GRUPO CARPETA_MODULOS"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

AQUI = Path(__file__).resolve().parent; sys.path[:0] = [str(AQUI), str(AQUI.parent / "grupo_rupturas_20261228")]
from estado import con_y_sin, mercado, tabla  # noqa: E402
from grupo import tablas  # noqa: E402

PROPIAS = ("ORB_NQ", "T", "R", "Z")


def main(ops, grupo, modulos):
    M, v, ok, _, _ = mercado("NQ"); dia = M.ses[ok]; w = (v[ok] == 1).astype(float); S = {}; o = pd.read_parquet(ops); o = o[(o.clase == "EVENTO") & o.usd.notna()]; o["neto"] = o.bruto * o.usd - o.costo_usd
    for (n, m), x in o.groupby(["ficha", "mercado"]): S[f"{n} · {m}"] = x.groupby("fecha").neto.sum()
    T = {n: (x.b - x.costo).groupby(x.fecha).sum() for D in (modulos, grupo) for n, s, _, x in tablas(D) if s == "NQ" or n not in PROPIAS}; Y = pd.DataFrame({n: T[n].reindex(dia) for n in PROPIAS}); P = tabla(Y, w, dia); P.round(4).to_csv(AQUI / "C_PROPIAS.csv", index=False); print("C. propias, rangos netos por día"); print(P.round(3).to_string())
    S |= {f"módulo {n}": x for n, x in T.items() if n not in PROPIAS}; Y = pd.DataFrame({n: x.reindex(dia) for n, x in S.items()}); k = dia >= 20180101; Y = Y.loc[:, (Y[k].notna().sum() >= 60).to_numpy()]; Y = Y / Y[k].std(); L = Y.T.groupby(lambda n: "TODA LA TANDA " + n.split("|")[0] if "|" in n else n).mean().T; L = L[[c for c in L if c.startswith("TODA")]]; Y = pd.concat([Y, L], axis=1); print(Y.shape[1], "series con", L.shape[1], "tandas")
    D = tabla(Y, w, dia, n=400); a = dia // 10000 % 2 == 1; X = Y.to_numpy(float); D["t_impares"], D["t_pares"] = con_y_sin(X[k & a], w[k & a])[0][0], con_y_sin(X[k & ~a], w[k & ~a])[0][0]; D["pasa"] &= (D.t_impares * D.t > 0) & (D.t_pares * D.t > 0); D = D.sort_values("t", ascending=False); D.round(3).to_csv(AQUI / "C_REGLAS.csv", index=False); print(D.head(18).round(2).to_string()); print(D.tail(10).round(2).to_string()); print("pasan", int(D.pasa.sum()))
    for et, q, z in (("|t| mayor que 2 en impares", D.t_impares, D.t_pares), ("|t| mayor que 2 en pares", D.t_pares, D.t_impares)): e = (q.abs() >= 2) & z.notna(); u = z[e] * np.sign(q[e]); print(et, int(e.sum()), "t al elegir", q[e].abs().mean().round(2), "t en los otros años", u.mean().round(2), "mismo signo", (u > 0).mean().round(2))


if __name__ == "__main__": main(*map(Path, sys.argv[1:]))
