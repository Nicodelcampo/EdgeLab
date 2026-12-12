"""Mini-Builder y SQX sobre el banco de señales plantadas (2026-12-11; complemento de `banco_plantado.py`, PR 210).

El banco de PR 210 midió la cadena estándar, discovery y MetaSimu V3, pero dejó NO MEDIDOS a Mini-Builder y SQX. Este módulo agrega sus
PROCESOS DE DECISIÓN como protocolos del mismo banco (mismas 4 tablas DESC usadas como ruido, mismos mundos con la misma semilla, misma
definición de detección y de falso), así las cifras se comparan de a pares con `docs/research/BANCO_PLANTADO_RESULTADOS_20261211.md`.

Qué se emula y qué no (detalle y razones en docs/research/BANCO_GENERADORES_PREREGISTRO_20261211.md):
  - Las CELDAS del banco hacen de «combinaciones» (Mini-Builder) o de «estrategias del databank» (SQX). No se corre el compositor de
    bloques sobre precios ni el algoritmo genético de StrategyQuant X: se mide la ESTADÍSTICA de selección y confirmación de cada uno.
  - Mini-Builder (`tools/kaggle_mini_builder/fase1_gpu_matricial.py` + `run_motor_mini_builder.py`):
      fase 1   t diario sobre todos los días pseudo-DESC (ceros incluidos), 5 nulos internos por desplazamiento circular de días de los
               retornos BRUTOS contra la señal fija (preserva la deriva; `generar_nulos_con_tendencia`, semilla 20261203, desplazamiento
               ≥ 20 días), menos la fricción de la celda; t_max_nulo, delta_t, pctl_nulo; ops/mes = operaciones / (días/21).
      Top-30   celdas con ops/mes ≥ 2 ordenadas por (pctl_nulo, delta_t, t).
      motor    R/op neto en pseudo-REP de cada elegida (evaluable con ≥ 10 operaciones); estadístico = mediana; 39 corridas nulas que
               eligen su Top-30 sobre la pseudo-DESC con los días permutados en bloques de 5 (`generar_precio_nulo_bloques_dias`);
               p = (1 + #{nulo ≥ real}) / 40. Pasa con p ≤ 0,05 y mediana real > 0 (regla de `motor_mini_builder_k68`).
      El «retorno bruto de un día» de una celda es N_celda(día) × media bruta de los eventos de esa ejecución ese día: el análogo en tablas
      de «la señal fija multiplicada por el retorno de otra barra».
  - SQX Builder + contrato de calidad (`edgelab/research/sqx_calidad.py`): el Builder se emula como la búsqueda que maximiza la aptitud en
    la ventana de construcción (pseudo-DESC); pasan al databank las 10 mejores por t; cada una pasa por el contrato `REQ` con todas las
    comprobaciones que el banco puede calcular (R neto ≥ 0,10, t sobre el p95 del máximo nulo de la búsqueda, ≥ 200 operaciones, 12–400
    por año, ≥ 4/5 bloques, tramo sin usar positivo = pseudo-REP mirada una vez, otros mercados ≥ 0,6 con R > 0, DD ≤ 20 R, racha ≤ 12,
    top-5 ≤ 0,5, peor ≥ −3 R, gaps ≤ 0,3). Correlación con cartera y diversificación no aplican (no hay cartera): se omiten.
"""
from __future__ import annotations

import numpy as np

from edgelab.discovery import banco_plantado as BP
from edgelab.research.sqx_calidad import REQ

# ------------------------------------------------------------------------------------------------------------------ Mini-Builder
MB_TOP_K = 30
MB_OPS_MES_MIN = 2.0
MB_NULOS_INTERNOS = 5
MB_SEMILLA_NULOS = 20261203
MB_MIN_SHIFT = 20
MB_NULOS_MOTOR = 39
MB_BLOQUE_DIAS = 5
MB_MIN_TRADES = 10
MB_F1 = dict(t_min=1.5, delta_t_min=0.5, pctl_min=0.90, ops_mes_min=2.0)


def _estaticos(P):
    """Fricción por celda y día (suma de la fricción de sus eventos), j de cada celda. Se cachean en el panel."""
    if getattr(P, "_gen", None) is None:
        BP._incidencia(P)
        Fc = BP.sumas(P, np.where(np.isfinite(P.fr), P.fr, 0.0), "dia")
        P._gen = dict(Fc=Fc, js=P.celdas.j.to_numpy())
    return P._gen


def _media_bruta_dia(P, Y):
    """(J, D): media del R BRUTO (neto + fricción) de los eventos de cada ejecución en cada día; NaN → 0 (como el loader de Mini-Builder)."""
    G = Y + np.where(np.isfinite(P.fr), P.fr, 0.0)
    D = len(P.fechas); J = G.shape[1]
    out = np.zeros((J, D))
    for j in range(J):
        ok = np.isfinite(G[:, j])
        s = np.bincount(P.dia_ev[ok], weights=G[ok, j], minlength=D)
        n = np.bincount(P.dia_ev[ok], minlength=D)
        out[j] = np.where(n > 0, s / np.maximum(n, 1), 0.0)
    return out


def _t_mb(X):
    """t de Mini-Builder por fila: media / (desvío ddof=1 / √N) sobre TODAS las columnas (días, ceros incluidos)."""
    n = X.shape[1]
    if n < 3: return np.zeros(X.shape[0])
    m = X.mean(1); s = X.std(1, ddof=1)
    return np.where(s > 1e-12, m / np.where(s > 1e-12, s, 1) * np.sqrt(n), 0.0)


def _shifts_internos(D):
    min_shift = MB_MIN_SHIFT
    if D <= 2 * min_shift: min_shift = max(1, D // 4)
    hi = max(min_shift + 1, D - min_shift)
    return np.random.default_rng(MB_SEMILLA_NULOS).integers(min_shift, hi, size=MB_NULOS_INTERNOS)


def _pnl_nulo(N, js, gbar, Fc, mapa):
    """PnL diario de cada celda si a su señal fija le toca el retorno bruto del día `mapa[d]` (menos su fricción)."""
    return N * gbar[js][:, mapa] - Fc


def _seleccion_mb(P, real, N, gbar, Fc, dd):
    """Fase 1 + Top-K sobre los días `dd` (pseudo-DESC). `real` = PnL diario (C, D) del mundo en que se elige."""
    js = P.celdas.j.to_numpy()
    X = real[:, dd]; Nd = N[:, dd]; Fd = Fc[:, dd]; g = gbar[:, dd]
    D = len(dd)
    t = _t_mb(X)
    Tn = np.vstack([_t_mb(_pnl_nulo(Nd, js, g, Fd, np.roll(np.arange(D), int(s)))) for s in _shifts_internos(D)])
    t_max = Tn.max(0); pctl = (Tn < t[None, :]).mean(0); delta = t - t_max
    ops_mes = Nd.sum(1) / max(D / 21.0, 1e-6)
    return dict(t=t, t_max=t_max, pctl=pctl, delta=delta, ops_mes=ops_mes)


def _top_k(f):
    ok = np.flatnonzero(f["ops_mes"] >= MB_OPS_MES_MIN)
    if not len(ok): return np.array([], int)
    o = np.lexsort((-f["t"][ok], -f["delta"][ok], -f["pctl"][ok]))
    return ok[o][:MB_TOP_K]


def _r_op_rep(Sd, N, celdas, rep):
    """Mediana de R/op neto en pseudo-REP de las celdas con ≥ MB_MIN_TRADES operaciones (0 si ninguna es evaluable)."""
    if not len(celdas): return 0.0
    n = N[celdas][:, rep].sum(1); s = Sd[celdas][:, rep].sum(1)
    ev = n >= MB_MIN_TRADES
    return float(np.median(s[ev] / n[ev])) if ev.any() else 0.0


def _bloques_dias(D, L, rng):
    """Permutación de los días en bloques de L consecutivos (análogo de `generar_precio_nulo_bloques_dias`)."""
    bl = [np.arange(i, min(i + L, D)) for i in range(0, D, L)]
    return np.concatenate([bl[k] for k in rng.permutation(len(bl))])


def _mb_mundo(P, Y, rep_mask):
    st = _estaticos(P)
    Sd = BP.sumas(P, Y, "dia"); N = P._N_dia
    gbar = _media_bruta_dia(P, Y)
    dd = np.flatnonzero(~rep_mask)
    return st, Sd, N, gbar, dd


def _sin_plantar(P, Y):
    """El mismo mundo sin el efecto plantado (para las corridas nulas del motor: eligen sobre datos sin la estructura)."""
    info = getattr(P, "_ultimo_plantado", None)
    if not info or info.get("plantada") is None: return Y
    Y0 = Y.copy(); idx, j = info["eventos"], info["j"]
    Y0[idx, j] -= info["efecto"] + (np.where(np.isfinite(P.fr[idx, j]), P.fr[idx, j], 0.0) if info["mundo"] == "realista" else 0.0)
    return Y0


def mini_builder_motor(P, Y, rep_mask, rng):
    st, Sd, N, gbar, dd = _mb_mundo(P, Y, rep_mask)
    sel = _top_k(_seleccion_mb(P, Sd, N, gbar, st["Fc"], dd))
    r_real = _r_op_rep(Sd, N, sel, rep_mask)
    gbar = _media_bruta_dia(P, _sin_plantar(P, Y))
    js = st["js"]; nulos = []
    for _ in range(MB_NULOS_MOTOR):
        mapa = np.arange(len(P.fechas)); mapa[dd] = dd[_bloques_dias(len(dd), MB_BLOQUE_DIAS, rng)]
        g_k = gbar[:, mapa]
        real_k = _pnl_nulo(N, js, gbar, st["Fc"], mapa)
        nulos.append(_r_op_rep(Sd, N, _top_k(_seleccion_mb(P, real_k, N, g_k, st["Fc"], dd)), rep_mask))
    p = (1 + sum(x >= r_real for x in nulos)) / (1 + len(nulos))
    ok = p <= 0.05 and r_real > 0
    return ([int(c) for c in sel] if ok else []), dict(p=p, r_real=r_real)


def mini_builder_top30(P, Y, rep_mask, rng):
    """Diagnóstico: el Top-30 de DESC sin el motor (¿la selección pone a la plantada entre las 30?). No es una regla de decisión."""
    st, Sd, N, gbar, dd = _mb_mundo(P, Y, rep_mask)
    return [int(c) for c in _top_k(_seleccion_mb(P, Sd, N, gbar, st["Fc"], dd))], {}


def mini_builder_f1(P, Y, rep_mask, rng):
    """Diagnóstico: los «CANDIDATO_F1» de la pantalla (t ≥ 1,5, delta_t ≥ 0,5, pctl ≥ 0,9, ops/mes ≥ 2), sólo pseudo-DESC."""
    st, Sd, N, gbar, dd = _mb_mundo(P, Y, rep_mask)
    f = _seleccion_mb(P, Sd, N, gbar, st["Fc"], dd)
    ok = ((f["t"] >= MB_F1["t_min"]) & (f["delta"] >= MB_F1["delta_t_min"]) & (f["pctl"] >= MB_F1["pctl_min"])
          & (f["ops_mes"] >= MB_F1["ops_mes_min"]))
    return [int(c) for c in np.flatnonzero(ok)], {}


# ------------------------------------------------------------------------------------------------------------------ SQX
SQX_DATABANK = 10
SQX_N_PERM = 300


def _contrato(r, anios, t_cand, t_p95, r_reciente, otros):
    """`sqx_calidad.evaluar` reducido a lo calculable en el banco. r: R neto por operación en orden cronológico (construcción)."""
    n = len(r)
    if n < 5: return False
    m = r.mean(); eq = np.cumsum(r)
    dd = float(np.max(np.maximum.accumulate(eq) - eq))
    racha = max((len(x) for x in "".join("p" if v <= 0 else "g" for v in r).split("g")), default=0)
    bl = sum(b.mean() > 0 for b in np.array_split(r, 5))
    top5 = float(np.sort(r)[-5:].sum() / eq[-1]) if eq[-1] > 0 else np.inf
    exceso = float(np.clip(-r - 1.0, 0, None).sum())
    lo, hi = REQ["ops_por_anio"]
    checks = [m >= REQ["r_neto_min"], n >= REQ["ops_min"], lo <= n / anios <= hi, bl >= REQ["bloques_min"], dd <= REQ["dd_max_r"],
              racha <= REQ["racha_perdedora_max"], top5 <= REQ["top5_max"], r.min() >= REQ["peor_op_min_r"],
              exceso <= REQ["gap_r_max"] * max(eq[-1], 1e-9), t_cand > t_p95, r_reciente > 0,
              bool(len(otros)) and np.mean([x > 0 for x in otros]) >= REQ["otros_mercados_min"]]
    return all(checks)


def sqx_contrato(P, Y, rep_mask, rng):
    Sd = BP.sumas(P, Y, "dia"); N = P._N_dia
    des = ~rep_mask
    Sdes = Sd[:, des]; n_des = N[:, des].sum(1)
    t = BP._t(Sdes)
    usa = n_des >= BP.N_MIN
    cand = np.flatnonzero(usa)
    if not len(cand): return [], {}
    hip = cand[np.argsort(-t[cand])][:SQX_DATABANK]
    # nulo de la búsqueda: el mismo Builder sobre una serie sin estructura → máximo t; umbral = p95 (como nulo_busqueda_p95)
    M = Sdes[usa]; den = np.sqrt((M ** 2).sum(1)); den[den == 0] = np.inf
    F = rng.choice(np.array([-1.0, 1.0]), (SQX_N_PERM, M.shape[1]))
    p95 = float(np.percentile(((F @ M.T) / den).max(1), 95))
    anios = max(des.sum() / 252.0, 1e-9)
    C = P.celdas; js = C.j.to_numpy()
    dia_des = des[P.dia_ev]; dia_rep = rep_mask[P.dia_ev]
    llave = C.defn.astype(str) + "|" + C.ejec.astype(str) + "|" + C.filtro.astype(str)
    out = []
    for c in hip:
        idx = P.A[c]; j = js[c]
        e = idx[dia_des[idx]]
        y = Y[e, j]; ok = np.isfinite(y); e = e[ok]; y = y[ok]
        r = y[np.argsort(P.dia_ev[e], kind="stable")]
        er = idx[dia_rep[idx]]; yr = Y[er, j]; yr = yr[np.isfinite(yr)]
        r_rec = float(yr.mean()) if len(yr) else -np.inf
        sib = np.flatnonzero((llave.to_numpy() == llave.iat[c]) & (C.corte.to_numpy() != C.corte.iat[c]) & (C.corte.to_numpy() != "todos"))
        otros = [Sdes[s].sum() for s in sib if n_des[s] > 0]
        if _contrato(r, anios, t[c], p95, r_rec, otros):
            out.append(int(c))
    return out, dict(p95=p95)


_replica_original = BP.replica


def _replica_con_registro(P, efecto, rng, mundo="realista"):
    """`banco_plantado.replica` sin cambios; deja en el panel qué se plantó (sólo lo usa `_sin_plantar`)."""
    Y, info = _replica_original(P, efecto, rng, mundo)
    P._ultimo_plantado = dict(info, mundo=mundo)
    return Y, info


BP.replica = _replica_con_registro

PROTOCOLOS = dict(mini_builder_motor=mini_builder_motor, mini_builder_top30=mini_builder_top30, mini_builder_f1=mini_builder_f1,
                  sqx_contrato=sqx_contrato)
BP.PROTOCOLOS.update(PROTOCOLOS)
