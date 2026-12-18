"""Control real del buscador con IBS (plan: docs/research/M1_V5_CONTROL_IBS_PLAN.md).

Familia de 5 columnas (IBS en ES, NQ, YM, RTY, EMD) sobre meses DESC de A5. La regla es la congelada de
`forward_ideas_baratas.ops_ibs`; aquí sólo se arma la matriz sesión × columna y se aplican los dos buscadores
(`base` y `completo_ambos`) de `recuperacion_dr`/`recuperacion_dr2`, con el nulo familiar de `banco_m1.elegir`.
"""
from __future__ import annotations

import json
import sys

import numpy as np
import pandas as pd

from edgelab.discovery import banco_m1 as B
from edgelab.discovery import forma_m1 as F
from edgelab.discovery.scan import cell_z
from edgelab.generador_prior import forward_ideas_baratas as FI
from edgelab.metasimu import roll_nt8 as RN
from edgelab.research import catalogo_condiciones as CC

INDICES = ("ES", "NQ", "YM", "RTY", "EMD")


def operaciones(root, s, desde, hasta):
    """Operaciones IBS netas (R) de `s` en sesiones DESC; el índice de `forma_m1` marca la apertura y aquí pasa a cierre."""
    m, _ = F.leer(root, s, desde, hasta)
    m.index = m.index + pd.Timedelta(minutes=1)
    S, T = FI.sesiones(m, CC.saltos_por_empalme(m, s, RN))
    return FI.ops_ibs(S, T, FI.friccion(s)), S.index.to_numpy()


def matriz(ops, sesiones):
    """(días, M, N): suma neta y cantidad por sesión de entrada (filas) y columna."""
    dias = np.unique(np.concatenate([np.asarray(x) for x in sesiones]))
    pos = {int(d): i for i, d in enumerate(dias)}
    M = np.zeros((len(dias), len(ops)))
    N = np.zeros_like(M)
    for k, lista in enumerate(ops):
        for o in lista:
            M[pos[o["dia"]], k] += o["x"]
            N[pos[o["dia"]], k] += 1
    return dias, M, N


def detectores(M, N, seed):
    mitad = len(M) // 2
    W = np.ones(len(M))
    d, r = (M[:mitad], N[:mitad], W[:mitad]), (M[mitad:], N[mitad:], W[mitad:])
    j = B.elegir(d, False, [*seed, 4])
    base = dict(columna=j, confirma=bool(j is not None and B.elegir(r, False, [*seed, 5], j) == j))
    k = B.elegir((M, N, W), False, [*seed, 6])
    comp = dict(columna=k, confirma=bool(k is not None and M[:mitad, k].sum() > 0 and M[mitad:, k].sum() > 0))
    return dict(base=base, completo_ambos=comp, corte=mitad)


def correr(root, salida, semilla, desde=2016, hasta=2025):
    ops, ses = [], []
    for s in INDICES:
        o, f = operaciones(root, s, desde, hasta)
        ops.append(o)
        ses.append(f)
        print(s, len(o), "operaciones", len(f), "sesiones", flush=True)
    dias, M, N = matriz(ops, ses)
    res = detectores(M, N, [semilla])
    z, _, cols, _ = cell_z(M, N, 30)
    mitad = res["corte"]
    columnas = []
    for k, s in enumerate(INDICES):
        zk = float(z[list(cols).index(k)]) if k in cols else None
        columnas.append(dict(indice=s, n=int(N[:, k].sum()), media=float(M[:, k].sum() / max(N[:, k].sum(), 1)), z=zk,
                             suma_1=float(M[:mitad, k].sum()), suma_2=float(M[mitad:, k].sum()),
                             n_1=int(N[:mitad, k].sum()), n_2=int(N[mitad:, k].sum())))
    for nombre in ("base", "completo_ambos"):
        c = res[nombre]["columna"]
        res[nombre]["indice"] = None if c is None else INDICES[c]
    out = dict(semilla=semilla, desde=desde, hasta=hasta, sesiones=int(len(dias)), primera=int(dias[0]), ultima=int(dias[-1]),
               corte_en=int(dias[mitad]), columnas=columnas, **{k: res[k] for k in ("base", "completo_ambos")})
    with open(salida, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1)
    print(json.dumps(out, indent=1))
    return out


if __name__ == "__main__":
    correr(sys.argv[1], sys.argv[2], int(sys.argv[3]))
