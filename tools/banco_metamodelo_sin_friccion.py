"""Reentreno del metamodelo de replicabilidad SIN fric_r (pedido de RONDA2.md, decisión 7) con la misma medición del banco (PR 210).

  python tools/banco_metamodelo_sin_friccion.py candidatas edgelab.research.<familia> salida.csv [--reps 2000] [--mundo realista]
  python tools/banco_metamodelo_sin_friccion.py comparar cand_realista_*.csv --neto cand_neto_*.csv --salida dir/

`candidatas` es `banco_plantado.candidatas` sin cambios (misma semilla 20261212, mismos 2.000 mundos por familia que el PR 210), así que
el modelo completo debe reproducir `metamodelo_validacion.csv`. `comparar` deja afuera una familia por vez y mide, para el modelo
completo, el modelo sin fric_r y ordenar por t: AUC fuera de familia (todas las congeladas y sólo la primera), y los falsos al congelar
1 o 3 por mundo según cada orden. Con --neto también entrena en el mundo realista y mide en el mundo neto_cero, donde no hay artefacto de
fricción (cada celda nula rinde 0 neto). Con --mezcla entrena con los dos mundos de las otras familias (exploratorio, anexo 2).
"""
from __future__ import annotations

import argparse
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from edgelab.discovery import banco_plantado as BP  # noqa: E402
from edgelab.discovery import metamodelo as MM  # noqa: E402

COMPLETO = tuple(BP.RASGOS)
SIN_FRIC = tuple(r for r in BP.RASGOS if r != "fric_r")


def _falsos_al_congelar(te: pd.DataFrame, score: np.ndarray, k: int) -> dict:
    """Por mundo (familia, rep) se congelan las k con mayor score. Devuelve, en los mundos con señal plantada, la tasa de acierto
    (la plantada quedó entre las k) y las falsas medias congeladas; en los mundos sin señal todo lo congelado es falso por construcción."""
    d = te.assign(_s=score)
    d = d.sort_values(["rep", "_s"], ascending=[True, False]).groupby("rep", sort=False).head(k)
    con = d[d.efecto > 0].groupby("rep").verdadera.agg(["max", "sum", "size"])
    return dict(acierto=float(con["max"].mean()), falsas_medias=float((con["size"] - con["sum"]).mean()),
                frac_falsas=float(1 - con["sum"].sum() / con["size"].sum()))


def comparar(C: pd.DataFrame, N: pd.DataFrame | None, l2: float = 1.0, mezcla: bool = False) -> pd.DataFrame:
    """mezcla=True entrena con los dos mundos juntos (realista + neto_cero) de las otras familias."""
    filas = []
    for fam in sorted(C.familia.unique()):
        tr, te = C[C.familia != fam], C[C.familia == fam]
        if mezcla:
            tr = pd.concat([tr, N[N.familia != fam]], ignore_index=True)
        modelos = {"completo": MM.ajustar_logistica(tr[list(COMPLETO)].to_numpy(), tr.verdadera.to_numpy(), l2),
                   "sin_fric": MM.ajustar_logistica(tr[list(SIN_FRIC)].to_numpy(), tr.verdadera.to_numpy(), l2)}
        ras = {"completo": COMPLETO, "sin_fric": SIN_FRIC}
        bases = [("realista", te)] + ([("neto_cero", N[N.familia == fam])] if N is not None else [])
        for mundo, T in bases:
            scores = {"t": T.t_desc.to_numpy()}
            for nom, m in modelos.items():
                scores[nom] = MM.predecir(m, T[list(ras[nom])].to_numpy())
            for nom, s in scores.items():
                top1 = (T.rango == 1).to_numpy()
                fila = dict(familia_afuera=fam, mundo_prueba=mundo, orden=nom, candidatas=len(T),
                            auc=MM.auc(T.verdadera, s), auc_top1=MM.auc(T.verdadera[top1], s[top1]))
                for k in (1, 3):
                    for c, v in _falsos_al_congelar(T, s, k).items():
                        fila[f"{c}_k{k}"] = v
                filas.append(fila)
    return pd.DataFrame(filas)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("modo", choices=["candidatas", "comparar"])
    ap.add_argument("entrada", nargs="+")
    ap.add_argument("--salida", required=True)
    ap.add_argument("--reps", type=int, default=2000)
    ap.add_argument("--mundo", default="realista", choices=["realista", "neto_cero"])
    ap.add_argument("--neto", nargs="*", default=None)
    ap.add_argument("--mezcla", action="store_true")
    a = ap.parse_args(argv)
    if a.modo == "candidatas":
        P = BP.panel_desde_tabla(a.entrada[0])
        BP.candidatas(P, a.reps, mundo=a.mundo).to_csv(a.salida, index=False)
        return
    C = pd.concat([pd.read_csv(f) for f in a.entrada], ignore_index=True)
    N = pd.concat([pd.read_csv(f) for f in a.neto], ignore_index=True) if a.neto else None
    os.makedirs(a.salida, exist_ok=True)
    R = comparar(C, N, mezcla=a.mezcla)
    suf = "_mezcla" if a.mezcla else ""
    R.to_csv(os.path.join(a.salida, f"metamodelo_sin_friccion_validacion{suf}.csv"), index=False)
    coef = pd.DataFrame({"completo": MM.coeficientes(C, COMPLETO), "sin_fric": MM.coeficientes(C, SIN_FRIC)})
    coef.to_csv(os.path.join(a.salida, f"metamodelo_sin_friccion_coef{suf}.csv"))
    pd.set_option("display.width", 220)
    print(R.round(3).to_string())
    print(coef.round(3).to_string())
    piv = R.pivot_table(index=["mundo_prueba", "familia_afuera"], columns="orden", values="auc")
    piv["ganancia_sin_fric"] = piv.sin_fric - piv.t
    print(piv.round(3).to_string())
    print(R.groupby(["mundo_prueba", "orden"])[[c for c in R.columns if c.startswith(("auc", "acierto", "frac"))]].mean().round(3).to_string())


if __name__ == "__main__":
    main()
