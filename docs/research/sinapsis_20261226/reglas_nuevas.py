# K68: excluye — las fichas dejan afuera la sesión con empalme y la siguiente.
"""¿La red anticipa qué estados favorecen a reglas que nunca se midieron? Arma 60 (cada disparador del SDK × lado × ventana) en 14 mercados, predice y después mide. Sólo DESC.

La predicción sale sólo de otras campañas y de los años de entrenamiento; el resultado se mira en los otros años. Una regla nueva no trae datos propios:
lo único que la red sabe de ella es su clase de mercado y lo que aprendieron las demás."""
from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
from itertools import product
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from edgelab.sinapsis import red as RE
from edgelab.sinapsis.memoria import CLASE, Memoria

MERCADOS = ("ES", "NQ", "YM", "RTY", "EMD", "GC", "SI", "HG", "CL", "NG", "ZN", "ZB", "6E", "6B")
VENTANAS = {"noche": ("18:05", "03:00"), "europa": ("03:00", "09:25"), "dia": ("09:30", "15:55")}


def candidatas(vistas: set[str]) -> list[dict[str, Any]]:
    """Todo disparador del SDK con sus parámetros de fábrica × lado × ventana, sin las que ya tienen huella."""
    from edgelab.sdk import disparadores as DI, fichas as F
    out = []
    for (v, w), d, lado in product(VENTANAS.items(), (*DI.DISPARADORES, *DI.DOS_LADOS), (1, -1)):
        if d in DI.DOS_LADOS and lado < 0: continue
        f = dict(id=f"{d}__{v}" + ("" if d in DI.DOS_LADOS else "__compra" if lado > 0 else "__venta"), senal="SIEMPRE", parametros=dict(lado=lado), mercados=list(MERCADOS), ventana=list(w), unidad="sesion20", entrada=dict(disparador=d))
        try: h = F.huella(f)
        except ValueError: continue
        if h not in vistas: out.append(f)
    return out


def _mercado(x: tuple[str, list[dict[str, Any]]]) -> list[tuple[str, str, pd.DataFrame]]:
    from edgelab.sdk import fichas as F
    M = F.cargar(x[0]); out = []
    for f in x[1]:
        o = F.operar(M, F.completar(f)); o = o[o.clase == "EVENTO"]; out.append((f["id"], x[0], o.groupby("fecha")[["bruto", "costo"]].sum().astype(np.float32)))
    return out


def medir(fichas: list[dict[str, Any]], procesos: int = 3) -> list[tuple[str, str, pd.DataFrame]]:
    """Bruto y costo por sesión de cada ficha en cada mercado, sólo DESC. Hasta 1 GB por proceso."""
    with ProcessPoolExecutor(procesos) as ex: return [y for r in ex.map(_mercado, [(m, fichas) for m in MERCADOS]) for y in r]


def nuevas(R: list[tuple[str, str, pd.DataFrame]], ses: np.ndarray, campana: str, minimo: int = 200) -> tuple[Memoria, np.ndarray]:
    """Las reglas recién medidas en el formato de la memoria (neto en desvíos propios) y su costo medio en la misma unidad."""
    Y, C, q = [], [], []
    for i, m, d in R:
        d = d[np.isin(d.index, ses)]
        if len(d) < minimo: continue
        n = d.bruto - d.costo; s = float(n.std()); y = np.full(len(ses), np.nan, np.float32); y[np.searchsorted(ses, d.index)] = np.clip(n / s, -6, 6); Y.append(y); C.append(float(d.costo.mean()) / s); q.append((i, m, CLASE[m]))
    a = lambda k: np.array([x[k] for x in q]); return Memoria(np.array(Y), ses, np.full(len(q), campana), a(0), a(1), a(2)), np.array(C)


def predecir_nuevas(M: Memoria, N: Memoria, Z: np.ndarray, dias: np.ndarray) -> np.ndarray:
    """Sinapsis de reglas sin medir, con la memoria `M` y los `dias` de entrenamiento. No toca ningún resultado de `N`."""
    T = Memoria(np.concatenate([M.Y, np.full((len(N.Y), len(M.ses)), np.nan, np.float32)]), M.ses, *(np.concatenate([getattr(M, k), getattr(N, k)]) for k in ("campana", "regla", "mercado", "clase")))
    return RE.predecir(T, Z, dias)["ajena"][len(M.Y):]


def _prueba(x: tuple[Memoria, Memoria, Memoria, np.ndarray, str, int]) -> dict[str, float]:
    M, N, B, Z, c, g = x; Z = np.roll(Z, g, axis=0); m = RE.CORTES[c](M.ses // 10000); p = predecir_nuevas(M, N, Z, m); out: dict[str, float] = dict(g=g)
    for k, q in (("neto", N), ("bruto", B)): z = RE.medir(q.Y[:, ~m], Z[~m]); f = np.isfinite(z); out[k] = float(np.corrcoef(p[f], z[f])[0, 1])
    return out


if __name__ == "__main__":
    from edgelab.sinapsis import memoria as ME, neuronas as NE
    raiz = Path(__file__).resolve().parents[3]; F_ = candidatas(set()); R = medir(F_, 4); M, _, _ = ME.cargar(raiz); Zt, _ = NE.cargar(raiz); i = np.isin(M.ses, Zt.index); M = Memoria(M.Y[:, i], M.ses[i], M.campana, M.regla, M.mercado, M.clase); Z = Zt.loc[M.ses].to_numpy(float)
    N, _ = nuevas(R, M.ses, "nuevas"); B, _ = nuevas([(a, b, d.assign(costo=0 * d.costo)) for a, b, d in R], M.ses, "nuevas"); G = np.random.default_rng(5).choice(np.arange(60, len(Z) - 60), 8, replace=False)
    with ProcessPoolExecutor(4) as ex: d = pd.DataFrame(ex.map(_prueba, [(M, N, B, Z, c, int(g)) for g in (0, *G) for c in RE.CORTES])).groupby("g").mean()
    print(f"{len(N.Y)} reglas; correlación entre lo predicho y lo medido en años no vistos"); print("real", d.loc[0].round(3).to_dict(), "| máximo de 8 gemelos", d.loc[d.index > 0].max().round(3).to_dict())
