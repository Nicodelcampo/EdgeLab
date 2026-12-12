"""Evaluador que agrupa la canasta de mercados de cada idea (pooling parcial entre mercados), en el banco de señales plantadas.

Pre-registro: `docs/research/evaluador_canasta_20261211/PREREGISTRO.md`. Depende del banco de PR 210
(`edgelab/discovery/banco_plantado.py`) y de la canasta por correlación de PR 205 (`edgelab/generador_prior/transferir.py`,
`canasta_que_suma`). Mismos paneles, misma partición pseudo-DESC / pseudo-REP y la misma exploración que E0 (las K_MAX mejores
elegibles por t en pseudo-DESC). Sólo cambia el p de la confirmación en pseudo-REP; las demás puertas de E0 quedan iguales
(≥ 30 sesiones, ≥ 4/5 bloques, R neto propio > 0, BH q 0,10 sobre las 10 congeladas).

Una «idea» es (definición, ejecución, filtro); su canasta son sus celdas de corte por mercado. Para una celda congelada c de un
mercado, con canasta B (c incluida):
  τ²  = max(0, var(m_b) − media(se_b²)) entre las celdas de B en pseudo-DESC (método de momentos; dispersión real entre mercados)
  μ̂   = media de B en pseudo-REP ponderada por 1 / (se_b² + τ²)
  θ̂_c = w·m_c + (1 − w)·μ̂, con w = τ² / (τ² + se_c²)     (encoge la celda hacia su canasta según cuánto difieren los mercados)
  p   = sorteo del signo de cada DÍA de pseudo-REP, el mismo para todos los mercados (respeta la dependencia entre mercados de un
        mismo día, que es el nulo del banco); los pesos quedan fijos.
Las celdas de corte «todos» ya agrupan todos los mercados: para ellas J = E0_fecha.

Protocolos:
  E, E0     los de `banco_plantado` (reproducen el banco y las mediciones anteriores).
  E0_fecha  E0 con el p calculado con los mismos sorteos por día que J (referencia pareada: J − E0_fecha es sólo el agrupamiento).
  J         canasta = todos los mercados de la idea.
  J_corr    canasta = `canasta_que_suma` de PR 205 desde el mercado de la celda (suma un mercado sólo si agrega ≥ 0,2 de N efectivo),
            con la correlación de las sumas diarias de R bruto por mercado en la tabla DESC real.

Escenarios de siembra:
  una_celda el del banco de PR 210: el efecto va a UNA celda plantable (idénticos mundos).
  parcial   la idea funciona en la MITAD de sus mercados (redondeando hacia arriba), sorteados, incluido el de una celda plantable
            elegida al azar: el efecto va a las celdas de esa idea en esos mercados. Es el caso heterogéneo, para el que sirve encoger
            parcialmente (el corte «todos» queda diluido y cada mercado solo tiene poca muestra).
  canasta   la idea funciona en su canasta: se elige una celda plantable de un mercado y el efecto va a TODAS las celdas de esa idea
            en los mercados de `canasta_que_suma` de ese mercado. Es el caso para el que se agrupa (y favorece a J_corr por
            construcción: se declara así en el pre-registro).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

MINIMO_NEFF = 0.2
N_PERM = 2000
SES_MIN = 30
PROTOCOLOS = ("E", "E0", "E0_fecha", "J", "J_corr")
ESCENARIOS = ("una_celda", "parcial", "canasta")


# ------------------------------------------------------------------------------------------------------------------ canastas
def correlacion_fuentes(P, fuente_ev: np.ndarray) -> dict:
    """Correlación sin centrar (coseno) de las sumas diarias de R bruto (primera ejecución) por mercado, en la tabla DESC real.
    En el banco el signo de cada día se sortea junto para todos los mercados: los productos por día no cambian, así que esta
    correlación es la misma en todos los mundos y no depende del efecto plantado."""
    fu = np.asarray(fuente_ev).astype(str)
    nombres = sorted(set(fu))
    D = len(P.fechas)
    r0 = np.nan_to_num(P.r[:, 0])
    X = np.vstack([np.bincount(P.dia_ev[fu == f], weights=r0[fu == f], minlength=D) for f in nombres])
    nrm = np.sqrt((X ** 2).sum(1)); nrm[nrm == 0] = 1.0
    C = (X @ X.T) / np.outer(nrm, nrm)
    return {a: {b: float(C[i, k]) for k, b in enumerate(nombres)} for i, a in enumerate(nombres)}


def cestas_por_fuente(corr: dict, minimo: float | None = None) -> dict:
    minimo = MINIMO_NEFF if minimo is None else minimo
    from edgelab.generador_prior.transferir import canasta_que_suma
    fs = sorted(corr)
    return {f: canasta_que_suma([f], [g for g in fs if g != f], corr, minimo)["canasta"] for f in fs}


def mapa_ideas(P) -> tuple[np.ndarray, dict]:
    """Clave de idea por celda y, por idea, {mercado: celda} de sus cortes por mercado."""
    C = P.celdas
    clave = (C.defn.astype(str) + "|" + C.ejec.astype(str) + "|" + C.filtro.astype(str)).to_numpy()
    por_idea: dict = {}
    for c, (k, corte) in enumerate(zip(clave, C.corte.to_numpy())):
        if corte != "todos":
            por_idea.setdefault(k, {})[corte] = c
    return clave, por_idea


def cesta_de(c: int, P, clave, por_idea, cestas: dict | None) -> list:
    """Celdas de la canasta de la celda c (c primero). Corte «todos» → sólo c. cestas=None → todos los mercados de la idea."""
    corte = P.celdas.corte.iat[c]
    if corte == "todos":
        return [c]
    m = por_idea.get(clave[c], {})
    fuentes = list(m) if cestas is None else [f for f in cestas.get(corte, [corte]) if f in m]
    return [c] + [m[f] for f in fuentes if m[f] != c]


# ------------------------------------------------------------------------------------------------------------------ mundos
def replica(P, efecto: float, rng: np.random.Generator, mundo: str, escenario: str, clave=None, por_idea=None, cestas=None):
    """«una_celda» = `banco_plantado.replica` (mismos mundos). «parcial» y «canasta» = mismo tipo de ruido, efecto en varias celdas de
    la misma idea (la mitad de sus mercados, o los de la canasta por correlación del mercado elegido)."""
    from edgelab.discovery import banco_plantado as BP
    if escenario == "una_celda" or efecto <= 0:
        return BP.replica(P, efecto, rng, mundo)
    D = len(P.fechas)
    sg = rng.choice(np.array([-1.0, 1.0]), D)
    Y = P.r * sg[P.dia_ev][:, None] - P.fr if mundo == "realista" else (P.r - P.fr) * sg[P.dia_ev][:, None]
    C = P.celdas
    cand = np.flatnonzero(C.plantable.to_numpy() & (C.corte.to_numpy() != "todos"))
    c0 = int(rng.choice(cand)); j = int(C.j.iat[c0])
    if escenario == "parcial":
        m = por_idea[clave[c0]]; otros = [m[f] for f in m if m[f] != c0]
        k = int(np.ceil(len(m) / 2)) - 1
        celdas = [c0] + [otros[i] for i in rng.permutation(len(otros))[:k]]
    else:
        celdas = cesta_de(c0, P, clave, por_idea, cestas)
    idx = np.unique(np.concatenate([P.A[c] for c in celdas]))
    Y[idx, j] += efecto + (P.fr[idx, j] if mundo == "realista" else 0.0)
    return Y, dict(plantada=c0, efecto=efecto, j=j, eventos=idx, n_celdas_plantadas=len(celdas))


# ------------------------------------------------------------------------------------------------------------------ confirmación
def puertas_e0(P, Y, rep_mask, hip) -> pd.DataFrame:
    """Lo determinista de la confirmación de `cadena_tablas` (unidad mercado|fecha): sesiones, bloques positivos, media propia."""
    from edgelab.discovery import banco_plantado as BP
    Su = BP.sumas(P, Y, "uni")[hip]
    rep_u = np.isin(P.unidad_fecha, P.fechas[rep_mask])
    filas, cols = BP._incidencia(P)
    Nu = BP._agrupar(P, filas, cols, None, "uni", celdas=hip)[:, rep_u]
    Su = Su[:, rep_u]; fu = P.unidad_fecha[rep_u]
    out = []
    for i, c in enumerate(hip):
        act = np.flatnonzero(Nu[i] > 0); su = Su[i, act]; ntot = Nu[i, act].sum()
        if ntot < 10:
            out.append(dict(c=int(c), ses=0, bloques=0, media=0.0)); continue
        o = np.argsort(fu[act], kind="stable")
        bpos = sum(su[b].sum() > 0 for b in np.array_split(o, min(5, len(act))) if len(b))
        out.append(dict(c=int(c), ses=len(act), bloques=int(bpos), media=float(su.sum() / ntot)))
    return pd.DataFrame(out)


def _media_se(S: np.ndarray, N: np.ndarray):
    """Por fila: media por operación, error estándar como `cadena_tablas` (sumas por día activas) y sesiones activas."""
    m, se, ses = [], [], []
    for s, n in zip(S, N):
        act = n > 0; k = int(act.sum()); nt = n[act].sum()
        if k < 2 or nt <= 0:
            m.append(np.nan); se.append(np.inf); ses.append(k); continue
        su = s[act]
        m.append(su.sum() / nt); se.append(float(su.std(ddof=1) * np.sqrt(k) / nt)); ses.append(k)
    return np.array(m), np.array(se), np.array(ses)


def coeficientes(Sd_des, Nd_des, Sd_rep, Nd_rep) -> tuple[np.ndarray, dict]:
    """Pesos por celda de la canasta (fila 0 = la celda) tales que θ̂ = Σ_b coef_b · suma_b en pseudo-REP. Devuelve (coef, info)."""
    k = Sd_rep.shape[0]
    n_rep = Nd_rep.sum(1)
    coef = np.zeros(k)
    if n_rep[0] <= 0:
        return coef, dict(w=1.0, tau2=0.0, n_cesta=1)
    md, sed, _ = _media_se(Sd_des, Nd_des)
    mr, ser, sesr = _media_se(Sd_rep, Nd_rep)
    okd = np.isfinite(md) & np.isfinite(sed)
    tau2 = max(0.0, float(np.var(md[okd], ddof=1) - np.mean(sed[okd] ** 2))) if okd.sum() >= 2 else np.inf
    ok = np.isfinite(mr) & np.isfinite(ser) & (sesr >= 2)
    if k == 1 or not ok[0] or ok.sum() < 2 or not np.isfinite(tau2):
        coef[0] = 1.0 / n_rep[0]
        return coef, dict(w=1.0, tau2=float(tau2) if np.isfinite(tau2) else -1.0, n_cesta=int(ok.sum()))
    prec = np.where(ok, 1.0 / (ser ** 2 + tau2), 0.0)
    u = prec / prec.sum()
    w = tau2 / (tau2 + ser[0] ** 2)
    coef = (1 - w) * u / np.where(n_rep > 0, n_rep, 1)
    coef[0] += w / n_rep[0]
    return coef, dict(w=float(w), tau2=tau2, n_cesta=int(ok.sum()))


def p_signo_dias(g: np.ndarray, F: np.ndarray) -> float:
    """p unilateral de Σ g contra el sorteo del signo de cada día (filas de F)."""
    obs = g.sum()
    return float((1 + ((F @ g) >= obs - 1e-12).sum()) / (F.shape[0] + 1))


def evaluar(P, Y, rep_mask, seeds: tuple, clave, por_idea, cestas, n_perm: int | None = None) -> tuple[dict, list]:
    n_perm = N_PERM if n_perm is None else n_perm
    from edgelab.discovery import banco_plantado as BP
    from edgelab.discovery import control_nullius as CN
    out = {"E": BP.cadena_tablas(P, Y, rep_mask, np.random.default_rng(seeds + (7,)))[0],
           "E0": BP.cadena_tablas_sin_mde(P, Y, rep_mask, np.random.default_rng(seeds + (7,)))[0]}
    hip = CN.congeladas(P, Y, rep_mask)
    if not len(hip):
        return {**out, "E0_fecha": [], "J": [], "J_corr": []}, []
    G = puertas_e0(P, Y, rep_mask, hip)
    Sd = BP.sumas(P, Y, "dia"); Nd = P._N_dia
    des, rep = ~rep_mask, rep_mask
    F = np.random.default_rng(seeds + (17,)).choice(np.array([-1.0, 1.0]), (n_perm, int(rep.sum())))
    p0, pj, pc, diag = [], [], [], []
    for c in hip:
        p0.append(p_signo_dias(Sd[c, rep] / max(Nd[c, rep].sum(), 1), F))
        for nombre, ces, lista in (("J", None, pj), ("J_corr", cestas, pc)):
            B = cesta_de(int(c), P, clave, por_idea, ces)
            coef, info = coeficientes(Sd[B][:, des], Nd[B][:, des], Sd[B][:, rep], Nd[B][:, rep])
            lista.append(p_signo_dias(coef @ Sd[B][:, rep], F))
            diag.append(dict(c=int(c), protocolo=nombre, tam=len(B), **info))
    base = ((G.ses >= SES_MIN) & (G.bloques >= 4) & (G.media > 0)).to_numpy()
    for nombre, ps in (("E0_fecha", p0), ("J", pj), ("J_corr", pc)):
        out[nombre] = [int(c) for c, ok in zip(hip, CN._bh(ps) & base) if ok]
    return out, diag


# ------------------------------------------------------------------------------------------------------------------ banco
def correr(P, fuente_ev, efectos, reps: int, mundo: str = "realista", escenario: str = "una_celda", seed: int = 20261211,
           rep_mask=None, n_perm: int | None = None) -> pd.DataFrame:
    """Una fila por (protocolo, efecto, réplica). En «una_celda» los mundos son los de `banco_plantado.correr`."""
    n_perm = N_PERM if n_perm is None else n_perm
    from edgelab.discovery import banco_plantado as BP
    rep_mask = BP.particion_meses(P.fechas) if rep_mask is None else rep_mask
    BP._incidencia(P)
    clave, por_idea = mapa_ideas(P)
    cestas = cestas_por_fuente(correlacion_fuentes(P, fuente_ev))
    filas = []
    for ef in efectos:
        for r in range(reps):
            s = (seed, int(round(ef * 1e4)), r)
            extra = {"una_celda": [], "parcial": [5], "canasta": [6]}[escenario]
            rng = np.random.default_rng(list(s) + [1 if mundo == "realista" else 2] + extra)
            Y, info = replica(P, ef, rng, mundo, escenario, clave, por_idea, cestas)
            fv = BP.verdad(P, info)
            res, diag = evaluar(P, Y, rep_mask, s, clave, por_idea, cestas, n_perm)
            w_med = {k: float(np.median([d["w"] for d in diag if d["protocolo"] == k])) if diag else np.nan for k in ("J", "J_corr")}
            for pn in PROTOCOLOS:
                d = res[pn]; v = [c for c in d if fv[c] >= BP.FRAC_VERDAD]
                filas.append(dict(familia=P.familia, mundo=mundo, escenario=escenario, protocolo=pn, efecto=ef, rep=r,
                                  descubiertas=len(d), verdaderas=len(v), falsas=len(d) - len(v), detecto=bool(v),
                                  w_mediana=w_med.get(pn, np.nan)))
    return pd.DataFrame(filas)
