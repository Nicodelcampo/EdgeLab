"""Protocolo de control de Nullius contra la cadena estándar, en el banco de señales plantadas (2026-12-11).

Pre-registro: `docs/research/evaluador_nullius_banco_20261211/PREREGISTRO.md`. Depende del banco de PR 210
(`edgelab/discovery/banco_plantado.py`): mismos paneles, mismos mundos (misma semilla), misma partición pseudo-DESC / pseudo-REP y la
misma exploración (las K_MAX mejores elegibles por t en pseudo-DESC). Sólo cambia cómo se confirma en pseudo-REP.

Protocolos (todos devuelven las celdas que declaran confirmadas):
  E        la cadena estándar (`banco_plantado.cadena_tablas`): p por signo de sesión, BH q 0,10, ≥ 4/5 bloques, R neto > 0,
           MDE80 ≤ 0,1 R, ≥ 30 sesiones.
  E0       la misma sin la puerta MDE80 (`cadena_tablas_sin_mde`; la ronda 2 la reemplaza por potencia antes de gastar la REP).
  N        Nullius completo: p contra 10.000 corridas al azar con la misma forma de operación (misma ejecución = mismos stops y
           objetivos, mismo corte = mismo mercado o todos, entradas sorteadas entre todos los eventos pseudo-REP de esa forma), BH q
           0,10, R neto > 0, «sin el 5 % mejor de las operaciones sigue > 0», «con slippage doble sigue > 0», ≥ 30 sesiones.
  N_ctrl   sólo el control al azar (BH, R neto > 0, ≥ 30 sesiones): separa el aporte del control del de las dos puertas.
  N_rec    media recortada al 5 % contra el control recortado igual (la variante que eligió la ronda 2, EVALUADOR_NULLIUS.md).
  E0_np    E0 más las dos puertas de Nullius (concentración y slippage doble) como filtros extra.

Lectura de las tablas: `cargar_tabla_desc_estricta` lee primero SÓLO la columna de sesión, marca las sesiones DESC de A5 y después
parsea únicamente esas filas (`skiprows`). Ninguna fila de REP, HOLDOUT, EMBARGO o TERMINAL llega a parsearse.
"""
from __future__ import annotations

import json
import math

import numpy as np
import pandas as pd

from edgelab.holdout import a5_bloque

B_CONTROL = 10_000
Q_TOP = 0.05
Q_BH = 0.10
SES_MIN = 30
PROTOCOLOS = ("E", "E0", "N", "N_ctrl", "N_rec", "E0_np", "Z", "Z_ctrl", "Z_rec")
NUEVOS = ("N", "N_ctrl", "N_rec", "E0_np", "Z", "Z_ctrl", "Z_rec")


# ------------------------------------------------------------------------------------------------------------------ datos
def cargar_tabla_desc_estricta(modulo: str, tablas=None) -> pd.DataFrame:
    """Como `banco_plantado.cargar_tabla_desc`, pero sin parsear filas fuera de DESC: primero la columna `ses`, después sólo DESC."""
    from edgelab.discovery import banco_plantado as BP
    tablas = BP.TABLAS if tablas is None else tablas
    partes = []
    for js in sorted(tablas.glob("*/tablas/*.json")):
        if "NO_VIGENTE" in js.name or "SIN_CALENDARIO" in js.name:
            continue
        d = json.loads(js.read_text(encoding="utf-8"))
        if d.get("modulo") != modulo or d.get("sellado"):
            continue
        gz = js.with_name(js.name.replace(".json", ".csv.gz"))
        ses = pd.read_csv(gz, usecols=["ses"]).ses.to_numpy()
        blq = {s: a5_bloque(s) for s in pd.unique(ses)}
        keep = np.array([blq[s] == "DESC" for s in ses])
        if not keep.any():
            continue
        T = pd.read_csv(gz, skiprows=lambda i: i > 0 and not keep[i - 1])
        assert len(T) == int(keep.sum()) and (T.ses.to_numpy() == ses[keep]).all()
        f = d["fuente"]
        T["fuente"] = f[3:] if f.startswith("DK:") else f
        partes.append(T)
    if not partes:
        raise FileNotFoundError(f"sin tablas de {modulo}")
    T = pd.concat(partes, ignore_index=True)
    assert {a5_bloque(s) for s in pd.unique(T.ses)} == {"DESC"}
    return T


def pools(P) -> dict:
    """(corte, j) → índices de todos los eventos de esa forma de operación (misma ejecución) en ese corte (todas las definiciones
    y filtros). Es el universo del que el control sortea entradas."""
    C = P.celdas
    out = {}
    for (corte, j), g in C.groupby(["corte", "j"]):
        out[(corte, int(j))] = np.unique(np.concatenate([P.A[c] for c in g.index]))
    return out


# ------------------------------------------------------------------------------------------------------------------ estadísticos
def media_sin_top(y: np.ndarray, q: float | None = None) -> float:
    q = Q_TOP if q is None else q
    y = np.sort(np.asarray(y, float))
    k = max(1, int(math.ceil(q * len(y))))
    return float(y[:-k].mean()) if len(y) > k else float("nan")


def p_control(y: np.ndarray, pool: np.ndarray, rng: np.random.Generator, B: int | None = None, recortar: bool = False) -> float:
    """p unilateral de la celda contra B corridas al azar del mismo tamaño sorteadas del pool (con reposición). Con `recortar`, el
    estadístico de la celda y el de cada corrida es la media sin el 5 % mejor."""
    B = B_CONTROL if B is None else B
    n = len(y)
    if n < 2 or len(pool) < 2:
        return 1.0
    obs = media_sin_top(y) if recortar else float(np.mean(y))
    k = max(1, int(math.ceil(Q_TOP * n)))
    cnt, hecho, paso = 0, 0, max(1, min(B, 2_000_000 // max(n, 1)))
    while hecho < B:
        b = min(paso, B - hecho)
        G = pool[rng.integers(0, len(pool), (b, n))]
        if recortar and n > k:
            top = np.partition(G, n - k, axis=1)[:, n - k:].sum(1)
            st = (G.sum(1) - top) / (n - k)
        else:
            st = G.mean(1)
        cnt += int((st >= obs).sum()); hecho += b
    return (1 + cnt) / (B + 1)


def p_control_dias(k: np.ndarray, obs: float, pool_v: np.ndarray, pool_ini: np.ndarray, pool_len: np.ndarray,
                   rng: np.random.Generator, B: int | None = None, recortar: bool = False) -> float:
    """Control centrado en cero con sorteo por días enteros (pre-registro docs/research/evaluador_nullius_dias_20261211/).

    `k[d]` = operaciones de la celda en su d-ésimo día. Cada corrida sortea, para cada día de la celda, un día del pool (con
    reposición) y dentro de ese día k[d] entradas (con reposición): las operaciones de un mismo día salen del mismo día, como en la
    celda. `pool_v` ya viene centrado en cero (se le restó su media): la pregunta es «¿gana más que cero?», no «¿gana más que una
    entrada al azar?». `obs` es la media (o la media sin el 5 % mejor, con `recortar`) de la celda."""
    B = B_CONTROL if B is None else B
    n = int(k.sum()); m = len(pool_len)
    if n < 2 or m < 2:
        return 1.0
    dia_de = np.repeat(np.arange(len(k)), k)                     # a qué día de la celda pertenece cada operación
    q = max(1, int(math.ceil(Q_TOP * n)))
    cnt, hecho, paso = 0, 0, max(1, min(B, 2_000_000 // max(n, 1)))
    while hecho < B:
        b = min(paso, B - hecho)
        D = rng.integers(0, m, (b, len(k)))[:, dia_de]            # día del pool para cada operación (compartido dentro del día)
        G = pool_v[pool_ini[D] + (rng.random((b, n)) * pool_len[D]).astype(np.int64)]
        if recortar and n > q:
            top = np.partition(G, n - q, axis=1)[:, n - q:].sum(1)
            st = (G.sum(1) - top) / (n - q)
        else:
            st = G.mean(1)
        cnt += int((st >= obs).sum()); hecho += b
    return (1 + cnt) / (B + 1)


def _pool_dias(pi: np.ndarray, dia_ev: np.ndarray, v: np.ndarray, cache: dict | None = None):
    """Eventos del pool ordenados por día: valores centrados en cero, inicio y largo de cada día. El orden sólo depende del pool."""
    key = (id(pi), len(pi))
    if cache is not None and key in cache:
        o, ini, ln = cache[key]
    else:
        o = np.argsort(dia_ev[pi], kind="stable")
        _, ini, ln = np.unique(dia_ev[pi][o], return_index=True, return_counts=True)
        ini, ln = ini.astype(np.int64), ln.astype(np.int64)
        if cache is not None:
            cache[key] = (o, ini, ln)
    return v[o] - v.mean(), ini, ln


def _bh(ps, q=None):
    from edgelab.discovery.banco_plantado import _bh as _bh_banco
    return _bh_banco(ps, Q_BH if q is None else q)


def congeladas(P, Y, rep_mask) -> np.ndarray:
    """La exploración de `cadena_tablas`, idéntica: K_MAX mejores elegibles por t en pseudo-DESC."""
    from edgelab.discovery import banco_plantado as BP
    Sd = BP.sumas(P, Y, "dia"); N = P._N_dia; des = ~rep_mask
    t = BP._t(Sd[:, des]); fric = P.celdas.fric_r.to_numpy()
    eleg = (N[:, des].sum(1) >= BP.N_MIN) & (fric <= BP.FRICCION_MAX_R)
    cand = np.flatnonzero(eleg)
    return cand[np.argsort(-t[cand])][:BP.K_MAX]


def evaluar(P, Y, rep_mask, seeds: tuple, pool_ix: dict, mundo: str, B: int | None = None) -> dict:
    """Los seis protocolos sobre el mismo mundo. E y E0 con el mismo rng que el banco (reproducen sus números)."""
    B = B_CONTROL if B is None else B
    from edgelab.discovery import banco_plantado as BP
    out = {"E": BP.cadena_tablas(P, Y, rep_mask, np.random.default_rng(seeds + (7,)))[0],
           "E0": BP.cadena_tablas_sin_mde(P, Y, rep_mask, np.random.default_rng(seeds + (7,)))[0]}
    hip = congeladas(P, Y, rep_mask)
    rep_dia = rep_mask[P.dia_ev]
    rng = np.random.default_rng(seeds + (11,))
    rng_z = np.random.default_rng(seeds + (13,))                 # aparte: N, N_ctrl y N_rec quedan iguales a la corrida anterior
    js = P.celdas.j.to_numpy(); cortes = P.celdas.corte.to_numpy()
    filas = []
    for c in hip:
        j = int(js[c]); idx = P.A[c]
        idx = idx[rep_dia[idx] & np.isfinite(Y[idx, j])]
        y = Y[idx, j]
        pool = P._pool_cache.get((cortes[c], j))
        if pool is None:
            pi = pool_ix[(cortes[c], j)]
            pi = pi[rep_dia[pi] & np.isfinite(Y[pi, j])]
            pool = P._pool_cache[(cortes[c], j)] = pi
        pv = Y[pool, j]
        dias_c, k = np.unique(P.dia_ev[idx], return_counts=True) if len(idx) else (np.array([]), np.array([], int))
        ses = len(dias_c)
        zv, zi, zl = _pool_dias(pool, P.dia_ev, pv, P.__dict__.setdefault("_dias_cache", {})) if len(pool) else (pv, np.array([], np.int64), np.array([], np.int64))
        adv = Y[idx, j] - np.nan_to_num(P.fr[idx, j])            # slippage doble: una fricción más por operación
        filas.append(dict(c=int(c), n=len(y), ses=ses, media=float(y.mean()) if len(y) else 0.0,
                          sin_top=media_sin_top(y) if len(y) else float("nan"), adv=float(adv.mean()) if len(adv) else 0.0,
                          p=p_control(y, pv, rng, B), p_rec=p_control(y, pv, rng, B, recortar=True),
                          pz=p_control_dias(k, float(y.mean()) if len(y) else 0.0, zv, zi, zl, rng_z, B),
                          pz_rec=p_control_dias(k, media_sin_top(y) if len(y) else 0.0, zv, zi, zl, rng_z, B, recortar=True)))
    if not filas:
        return {**out, **{k: [] for k in NUEVOS}}
    F = pd.DataFrame(filas)
    base = (F.ses >= SES_MIN) & (F.media > 0)
    np_ok = (F.sin_top > 0) & (F.adv > 0)
    bh = _bh(F.p.to_numpy()); bh_rec = _bh(F.p_rec.to_numpy())
    out["N_ctrl"] = F.c[bh & base].tolist()
    out["N"] = F.c[bh & base & np_ok].tolist()
    out["N_rec"] = F.c[bh_rec & base].tolist()
    ok_np = set(F.c[np_ok])
    out["E0_np"] = [c for c in out["E0"] if c in ok_np]
    bz = _bh(F.pz.to_numpy()); bz_rec = _bh(F.pz_rec.to_numpy())
    out["Z_ctrl"] = F.c[bz & base].tolist()
    out["Z"] = F.c[bz & base & np_ok].tolist()
    out["Z_rec"] = F.c[bz_rec & base].tolist()
    return out


# ------------------------------------------------------------------------------------------------------------------ banco
def correr(P, efectos, reps: int, mundo: str = "realista", seed: int = 20261211, B: int | None = None, rep_mask=None) -> pd.DataFrame:
    """Una fila por (protocolo, efecto, réplica). Mismos mundos que `banco_plantado.correr` (misma semilla y orden)."""
    B = B_CONTROL if B is None else B
    from edgelab.discovery import banco_plantado as BP
    rep_mask = BP.particion_meses(P.fechas) if rep_mask is None else rep_mask
    BP._incidencia(P)
    pool_ix = pools(P); P._pool_cache = {}
    filas = []
    for ef in efectos:
        for r in range(reps):
            s = (seed, int(round(ef * 1e4)), r)
            rng = np.random.default_rng(list(s) + [1 if mundo == "realista" else 2])
            Y, info = BP.replica(P, ef, rng, mundo)
            fv = BP.verdad(P, info)
            res = evaluar(P, Y, rep_mask, s, pool_ix, mundo, B)
            for pn in PROTOCOLOS:
                d = res[pn]; v = [c for c in d if fv[c] >= BP.FRAC_VERDAD]
                filas.append(dict(familia=P.familia, mundo=mundo, protocolo=pn, efecto=ef, rep=r, descubiertas=len(d),
                                  verdaderas=len(v), falsas=len(d) - len(v), detecto=bool(v)))
    return pd.DataFrame(filas)


def resumir(D: pd.DataFrame) -> pd.DataFrame:
    g = D.groupby(["mundo", "protocolo", "efecto"])
    out = g.agg(reps=("rep", "size"), potencia=("detecto", "mean"), p_algun_falso=("falsas", lambda x: float((x > 0).mean())),
                falsas=("falsas", "sum"), total=("descubiertas", "sum")).reset_index()
    out["fdr"] = np.where(out.total > 0, out.falsas / out.total.where(out.total > 0, 1), np.nan)
    return out.drop(columns=["falsas", "total"])


def diferencia_pareada(D: pd.DataFrame, a: str, b: str, mundo: str, efecto: float, medida: str, n_boot: int = 2000,
                       seed: int = 1) -> dict:
    """a − b en `medida` («detecto» o «algun_falso») sobre los mismos mundos (pareado por familia y réplica); IC 95 % bootstrap."""
    X = D[(D.mundo == mundo) & (D.efecto == efecto) & D.protocolo.isin([a, b])].copy()
    X["algun_falso"] = X.falsas > 0
    W = X.pivot_table(index=["familia", "rep"], columns="protocolo", values=medida, aggfunc="first").astype(float)
    d = (W[a] - W[b]).to_numpy()
    rng = np.random.default_rng(seed)
    bs = d[rng.integers(0, len(d), (n_boot, len(d)))].mean(1)
    return dict(a=a, b=b, mundo=mundo, efecto=efecto, medida=medida, n=len(d), dif=float(d.mean()),
                lo=float(np.percentile(bs, 2.5)), hi=float(np.percentile(bs, 97.5)))
