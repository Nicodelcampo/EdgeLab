"""Filtros combinados (2026-12-12): ¿varios filtros débiles juntos mejoran el Sharpe aunque ninguno pase solo? (PREREGISTRO_COMBINADOS.md)

  python tools/filtros_combinados.py chequeo     # target-free: la búsqueda vectorizada coincide con FM.condicion_por_operacion
  python tools/filtros_combinados.py correr      # DESC, fuera de muestra por año + nulo de bloques de meses

Por serie: todos sus filtros MEDIBLES de los lotes 1–3 (salvo horarios). Validación dejando un año afuera: en los otros años, cada
filtro vota con el signo de su t (con − sin) si |t| >= 1 y hay >= 30 operaciones de cada lado; en el año afuera se salta la operación
si el voto neto es negativo. Estadístico: Sharpe mensual fuera de muestra filtrado − Sharpe de la madre (mismos meses, ceros incluidos).
Nulo: las condiciones de cada mercado se permutan en bloques de 3 meses (la misma permutación para todos los filtros, así se conserva
la correlación entre filtros) y se repite todo el procedimiento, incluido el aprendizaje.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "tools"))
import filtros_masivos_correr as FMC  # noqa: E402
from edgelab.research import filtros_masivos as FM  # noqa: E402

OUT = FMC.OUT
T_MIN, N_MIN, N_NULO, SEMILLA = 1.0, 30, 500, 20261213


def celdas_por_serie() -> dict:
    out = {}
    for L in (1, 2, 3):
        T = pd.read_csv(OUT / f"CELDAS_LOTE{L}.csv"); T = T[(T.estado == "MEDIBLE") & (T.momento != "entrada")]
        for s, g in T.groupby("serie"):
            out.setdefault(s, []).extend((L, f, m) for f, m in zip(g.filtro, g.momento))
    return out


_COND = {}


def cond(L: int) -> pd.DataFrame:
    if L not in _COND: _COND[L] = pd.read_parquet(FMC.CACHE / f"condiciones_lote{L}.parquet")
    return _COND[L]


def armar(nombre: str, celdas: list, ops=None, condf=None):
    """ops, y por mercado: fechas ordenadas, posición de cada operación, matriz de condiciones por sesión y máscara de disponibilidad."""
    ops = FMC.serie(nombre) if ops is None else ops; cond = condf or globals()["cond"]
    mk = ops["mercado"].to_numpy(); ses = ops["sesion"].to_numpy()
    nombres = [f"L{L}:{f}" for L, f, _ in celdas]
    disp = np.column_stack([FM.disponible(m, ses, ops["ts_entrada"]) for _, _, m in celdas])
    por_mk = {}
    for m in np.unique(mk):
        fechas = np.unique(np.concatenate([cond(L).loc[cond(L).mercado == m, "fecha"].to_numpy() for L in {c[0] for c in celdas}]))
        V = np.full((len(fechas), len(celdas)), np.nan)
        for j, (L, f, _) in enumerate(celdas):
            g = cond(L); g = g[g.mercado == m]
            V[np.searchsorted(fechas, g.fecha.to_numpy()), j] = g[f].to_numpy(float)
        sel = np.flatnonzero(mk == m); pos = np.searchsorted(fechas, ses[sel])
        ok = (pos < len(fechas)) & (fechas[np.minimum(pos, len(fechas) - 1)] == ses[sel])
        por_mk[m] = dict(fechas=fechas, sel=sel, pos=np.where(ok, pos, -1), V=V, B=FM.bloques_de_meses(fechas))
    return ops, nombres, disp, por_mk


def matriz(n: int, k: int, disp, por_mk, src=None) -> np.ndarray:
    X = np.full((n, k), np.nan)
    for m, d in por_mk.items():
        p = d["pos"]; idx = p if src is None else np.where(p >= 0, src[m][np.maximum(p, 0)], -1)
        X[d["sel"]] = np.where((idx >= 0)[:, None], d["V"][np.maximum(idx, 0)], np.nan)
    return np.where(disp, X, np.nan)


def fuera_de_muestra(r: np.ndarray, anio: np.ndarray, X: np.ndarray) -> np.ndarray:
    """Máscara de operaciones tomadas, decidida año por año con pesos aprendidos en los demás años."""
    con = (X == 1).astype(float); sin = (X == 0).astype(float); v = np.nan_to_num(np.where(X == 1, 1.0, np.where(X == 0, -1.0, 0.0)))
    tomar = np.ones(len(r), bool)
    for a in np.unique(anio):
        w = pesos(r, con, sin, (anio != a).astype(float))
        te = anio == a
        tomar[te] = (v[te] @ w) >= 0
    return tomar


def pesos(r, con, sin, tr):
    """Voto de cada filtro aprendido en las operaciones con tr = 1: signo del t de Welch (con − sin) si |t| >= T_MIN y N_MIN por lado."""
    rt = r * tr
    nc, ns = tr @ con, tr @ sin
    mc = (rt @ con) / np.maximum(nc, 1); ms = (rt @ sin) / np.maximum(ns, 1)
    vc = ((rt ** 2) @ con) / np.maximum(nc, 1) - mc ** 2; vs = ((rt ** 2) @ sin) / np.maximum(ns, 1) - ms ** 2
    t = (mc - ms) / np.sqrt(np.maximum(vc, 1e-12) / np.maximum(nc, 1) + np.maximum(vs, 1e-12) / np.maximum(ns, 1))
    return np.where((np.abs(t) >= T_MIN) & (nc >= N_MIN) & (ns >= N_MIN), np.sign(t), 0.0)


def votos(X):
    return np.nan_to_num(np.where(X == 1, 1.0, np.where(X == 0, -1.0, 0.0)))


def sharpe_mes(r, mes, meses):
    s = pd.Series(r).groupby(mes).sum().reindex(meses, fill_value=0.0).to_numpy()
    return float(s.mean() / s.std(ddof=1) * np.sqrt(12)) if s.std(ddof=1) > 0 else 0.0


def chequeo():
    for nombre, celdas in celdas_por_serie().items():
        ops, nombres, disp, por_mk = armar(nombre, celdas)
        X = matriz(len(ops), len(celdas), disp, por_mk)
        for j in range(0, len(celdas), max(1, len(celdas) // 4)):
            L, f, m = celdas[j]
            ref = FM.condicion_por_operacion(ops, cond(L), f, m)
            assert np.array_equal(np.isnan(ref), np.isnan(X[:, j])) and np.allclose(ref[~np.isnan(ref)], X[~np.isnan(ref), j]), (nombre, f)
        print(nombre, len(ops), "ops", len(celdas), "filtros ok", flush=True)


def correr():
    filas = []
    for nombre, celdas in celdas_por_serie().items():
        ops, nombres, disp, por_mk = armar(nombre, celdas)
        r = ops["r_neto"].to_numpy(float); mes = ops["mes"].to_numpy(); anio = mes // 100; meses = np.unique(mes)
        X = matriz(len(r), len(celdas), disp, por_mk)
        tom = fuera_de_muestra(r, anio, X)
        sh0 = sharpe_mes(r, mes, meses); sh1 = sharpe_mes(np.where(tom, r, 0.0), mes, meses); obs = sh1 - sh0
        rng = np.random.default_rng(SEMILLA + sum(map(ord, nombre))); nulo = np.empty(N_NULO)
        for b in range(N_NULO):
            src = {m: FM.permutacion_indices(d["B"], rng, len(d["fechas"])) for m, d in por_mk.items()}
            tb = fuera_de_muestra(r, anio, matriz(len(r), len(celdas), disp, por_mk, src))
            nulo[b] = sharpe_mes(np.where(tb, r, 0.0), mes, meses) - sh0
        filas.append(dict(serie=nombre, n=len(r), filtros=len(celdas), frac_tomada=float(tom.mean()), media_madre=float(r.mean()),
                          media_filtrada=float(r[tom].mean()), sharpe_madre=sh0, sharpe_filtrado=sh1, dif_sharpe=obs,
                          nulo_mediana=float(np.median(nulo)), p=float((1 + (nulo >= obs).sum()) / (N_NULO + 1))))
        print(json.dumps(filas[-1]), flush=True)
    R = pd.DataFrame(filas); R["bh"] = FM.bh(R.p.to_numpy(), 0.10)
    R["nominada"] = R.bh & (R.dif_sharpe > 0) & (R.sharpe_filtrado > 0)
    R.to_csv(OUT / "RESULTADO_COMBINADOS.csv", index=False)
    print(json.dumps(dict(series=len(R), bh=int(R.bh.sum()), nominadas=int(R.nominada.sum()))))


if __name__ == "__main__":
    {"chequeo": chequeo, "correr": correr}[sys.argv[1]]()
