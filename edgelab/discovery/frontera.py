"""Frontera de detectabilidad V2 (delegación de Astra, 2026-12-18). Plan: docs/research/OPUS_DETECTABILITY_FRONTIER_V2.md.

Mismos mundos, cuatro detectores y cuatro tamaños anidados:
- A, oráculo informado: conoce mecanismo, instrumento, reglas y dirección; prueba una sola serie (no busca).
- B, familia conocida: busca sólo entre las reglas del mecanismo (en los dos índices).
- C, motor actual (`completo_ambos`): máximo z sobre las 20 reglas, nulo de signos y consistencia por mitades.
- D, control simple: t por regla, unilateral normal, Bonferroni sobre las reglas elegibles.

N1 ⊂ N2 ⊂ N3 ⊂ N4: el mundo se extiende con réplicas nuevas del mismo generador (mismos parámetros, misma
ventaja), cada una con innovaciones propias; N1 es la primera, N2 las dos primeras, etc. Las etiquetas verdaderas
(`verdad`) nunca entran a los detectores. Sólo sintético."""
from __future__ import annotations

import json
import math
import os
import sys
import time

import numpy as np

from edgelab.discovery import banco_dr as D, recuperacion_dr as R, recuperacion_dr2 as X
from edgelab.discovery.scan import cell_z, max_null, p_value

NIVELES = (1, 2, 4, 8)  # réplicas anidadas
# centro de intensidad por mecanismo para que el efecto esperado ronde 0,074 R (de la calibración 1, tramo D)
CENTRO = dict(asia=.40, inventario=.22, londres=.85)


def _matrices(P):
    """Paneles por mitades → matriz completa por índice (sesiones × reglas), en orden de tiempo."""
    return {s: tuple(np.concatenate([P[s][0][j], P[s][1][j]], 0) for j in range(3)) for s in P}


def _une(lista, s):
    return tuple(np.concatenate([x[s][j] for x in lista], 0) for j in range(3))


def _pfam(M, N, seed, sorteos):
    """Máximo z con nulo de signos (el mismo estadístico del motor) sobre las columnas dadas."""
    z, _, cols, panel_z = cell_z(M, N, 30)
    if not len(z):
        return dict(col=None, z=None, p=1.)
    k = int(z.argmax())
    if z[k] <= 0 or M[:, cols[k]].sum() <= 0:
        return dict(col=int(cols[k]), z=float(z[k]), p=1.)
    return dict(col=int(cols[k]), z=float(z[k]), p=float(p_value(z[k], max_null(panel_z, sorteos, seed, one_sided=True))))


def _t(x):
    v = float((x ** 2).sum())
    return float(x.sum() / math.sqrt(v)) if v > 0 else 0.


def detectores(MES, MNQ, reglas, hipotesis, seed, sorteos):
    """MES, MNQ: (M, N, W) sesiones × reglas. `hipotesis`: lista de (mecanismo_objetivo, activos) que A y B
    evalúan (en un nulo, todas; en un plantado, la verdadera). Devuelve el detalle de cada detector."""
    M = np.concatenate([MES[0], MNQ[0]], 1)
    N = np.concatenate([MES[1], MNQ[1]], 1)
    mec = [r["mecanismo"] for r in reglas["ES"]] + [r["mecanismo"] for r in reglas["NQ"]]
    nes = len(reglas["ES"])
    ins = ["ES"] * nes + ["NQ"] * len(reglas["NQ"])
    mitad = len(M) // 2
    out = {}
    # C: motor actual
    W = np.ones(len(M))
    e = R.detalle_completo((M[:mitad], N[:mitad], W[:mitad]), (M[mitad:], N[mitad:], W[mitad:]), [*seed, 1], sorteos=sorteos)
    j = e["columna"]
    out["C"] = dict(p=e["p"], z=e["z"], col=j, mecanismo=None if j is None else mec[j], instrumento=None if j is None else ins[j],
                    m1_suma=e["m1_suma"], m2_suma=e["m2_suma"], m1_t=e["m1_t"], m2_t=e["m2_t"], n=e["n"])
    # D: control simple (t de sesiones, normal unilateral, Bonferroni)
    elig = np.flatnonzero(N.sum(0) >= 30)
    if len(elig):
        ts = np.array([_t(M[:, c]) for c in elig])
        k = int(ts.argmax())
        p1 = 0.5 * math.erfc(ts[k] / math.sqrt(2))
        c = int(elig[k])
        out["D"] = dict(p=min(1., p1 * len(elig)), z=float(ts[k]), col=c, mecanismo=mec[c], instrumento=ins[c],
                        m1_suma=float(M[:mitad, c].sum()), m2_suma=float(M[mitad:, c].sum()), k=len(elig))
    else:
        out["D"] = dict(p=1., z=None, col=None, mecanismo=None, instrumento=None, k=0)
    # A y B por hipótesis
    out["A"], out["B"] = {}, {}
    for h, (obj, activos) in enumerate(hipotesis):
        clave = f"{obj}|{''.join('EN'[a] for a in activos)}"
        cols_obj = [c for c in range(len(mec)) if mec[c] == obj]
        cols_act = [c for c in cols_obj if (c >= nes) in [bool(a) for a in activos]]
        if cols_act:
            serie = M[:, cols_act].sum(1)[:, None]
            nser = N[:, cols_act].sum(1)[:, None]
            a = _pfam(serie, nser, [*seed, 2, h], sorteos)
            out["A"][clave] = dict(p=a["p"], z=a["z"], n=int(nser.sum()), m1_suma=float(serie[:mitad].sum()),
                                   m2_suma=float(serie[mitad:].sum()))
        if cols_obj:
            b = _pfam(M[:, cols_obj], N[:, cols_obj], [*seed, 3, h], sorteos)
            c = None if b["col"] is None else cols_obj[b["col"]]
            out["B"][obj] = dict(p=b["p"], z=b["z"], col=c, instrumento=None if c is None else ins[c],
                                 m1_suma=0. if c is None else float(M[:mitad, c].sum()),
                                 m2_suma=0. if c is None else float(M[mitad:, c].sum()))
    return out


def _efecto_externo(fl, xl, g, e, prm, reglas, obj, inten, cfg, activos, rng, replicas=2):
    """Verdad independiente: efecto incremental, neto plantado y neto base de las reglas objetivo en réplicas
    nuevas (otra corriente de azar), que el detector nunca ve."""
    sel = {s: [r for r in reglas[s] if r["mecanismo"] == obj] for s in reglas}
    tot = [None, None]
    for _ in range(replicas):
        z0 = D.mundo(fl, xl, e, prm, rng)
        z1 = R.plantar(z0, inten, rng, activos=activos, **cfg)
        for q, zz in enumerate((z0, z1)):
            m, n = X._sumas(g, zz, sel)
            tot[q] = (m, n) if tot[q] is None else (tot[q][0] + m, tot[q][1] + n)
    with np.errstate(invalid="ignore", divide="ignore"):
        base, plant = tot[0][0] / tot[0][1], tot[1][0] / tot[1][1]
    k = int(np.nanargmax(plant - base)) if np.isfinite(plant - base).any() else 0
    return dict(efecto=float(plant[k] - base[k]), neto=float(plant[k]), neto_base=float(base[k]), ops=int(tot[1][1][k]))


def mundo(root, semilla, i, tipo_mundo, sorteos):
    """tipo_mundo: 'nulo' o un mecanismo. Devuelve detectores por nivel y la verdad aparte."""
    t0 = time.time()
    if "datos" not in X._CACHE:
        X._acelerar()
        X._CACHE["datos"] = X.preparar(root)
    if "reglas" not in X._CACHE:          # en Kaggle llegan congeladas (EDGELAB_REGLAS = reglas.json del paquete)
        ruta = os.environ.get("EDGELAB_REGLAS")
        X._CACHE["reglas"] = (json.load(open(ruta, encoding="utf8")) if ruta else
                              {s: X.F.reglas(s) for s in ("ES", "NQ")})
    fl, xl, g, e = X._CACHE["datos"]
    reglas = X._CACHE["reglas"]
    m = None if tipo_mundo == "nulo" else tipo_mundo
    k = [semilla, 0 if m is None else list(X.MECANISMOS).index(m) + 1, i]
    rng = np.random.default_rng(k)
    prm = D.sortear(rng, R.CALMO if i % 3 == 0 else R.AMPLIO)
    formas = list(X.PLANTA)
    verdad = dict(mecanismo=m, tipo=("calmo" if i % 3 == 0 else "amplio"), prm=prm)
    if m:
        planta = formas[(i // 3) % 3]
        activos = X.PLANTA[planta]
        inten = float(CENTRO[m] * np.exp(rng.uniform(np.log(.5), np.log(2.))))
        cfg = X.desalinear({c: v for c, v in X.MECANISMOS[m].items() if c != "objetivo"}, rng)
        obj = X.MECANISMOS[m]["objetivo"]
        hip = [(obj, activos)]
        verdad.update(planta=planta, activos=list(activos), intensidad=inten, objetivo=obj, cfg=cfg)
    else:
        hip = [(X.MECANISMOS[mm]["objetivo"], X.PLANTA[f]) for mm in X.MECANISMOS for f in formas]
    reps, realizado = [], []
    for r in range(max(NIVELES)):
        z = D.mundo(fl, xl, e, prm, rng)
        if m:
            z0, z = z, R.plantar(z, inten, rng, activos=activos, **cfg)
            sel = {s: [x for x in reglas[s] if x["mecanismo"] == obj] for s in reglas}
            realizado.append((X._sumas(g, z0, sel), X._sumas(g, z, sel)))
        reps.append(_matrices(X._paneles(g, z, reglas)))
    niveles = {}
    for n in NIVELES:
        MES, MNQ = _une(reps[:n], "ES"), _une(reps[:n], "NQ")
        det = detectores(MES, MNQ, reglas, hip, [*k, n], sorteos)
        info = dict(sesiones=len(MES[0]), detectores=det)
        if m:
            b = [sum(x[0][q] for x in realizado[:n]) for q in range(2)]
            p_ = [sum(x[1][q] for x in realizado[:n]) for q in range(2)]
            with np.errstate(invalid="ignore", divide="ignore"):
                dif = p_[0] / p_[1] - b[0] / b[1]
            info["efecto_realizado"] = float(np.nanmax(dif)) if np.isfinite(dif).any() else None
        niveles[str(n)] = info
    if m:
        rext = np.random.default_rng([*k, 99])
        verdad["externo"] = _efecto_externo(fl, xl, g, e, prm, reglas, obj, inten, cfg, activos, rext)
    return dict(i=i, semilla=semilla, tipo_mundo=tipo_mundo, verdad=verdad, niveles=niveles, segundos=time.time() - t0)


def lote(root, semilla, tareas, salida, sorteos, procesos):
    """Corre `tareas` [(i, tipo_mundo)] y agrega una línea JSON por mundo a `salida` (punto de control: al
    reanudar salta los ya escritos)."""
    from concurrent.futures import ProcessPoolExecutor
    hechos = set()
    if os.path.exists(salida):
        with open(salida, encoding="utf8") as fh:
            hechos = {(d["i"], d["tipo_mundo"]) for d in map(json.loads, fh)}
    pend = [t for t in tareas if tuple(t) not in hechos]
    with ProcessPoolExecutor(max_workers=procesos) as pool, open(salida, "a", encoding="utf8") as fh:
        futs = [pool.submit(mundo, root, semilla, i, tm, sorteos) for i, tm in pend]
        for f in futs:
            fh.write(json.dumps(f.result(), allow_nan=False, default=float) + "\n")
            fh.flush()


def plan(nulos, plantados):
    return [(i, "nulo") for i in range(nulos)] + [(i, m) for m in X.MECANISMOS for i in range(plantados)]


if __name__ == "__main__":
    root, salida, semilla, desde, hasta, nulos, plantados, sorteos, procesos = sys.argv[1:10]
    todas = plan(int(nulos), int(plantados))
    lote(root, int(semilla), todas[int(desde):int(hasta)], salida, int(sorteos), int(procesos))
