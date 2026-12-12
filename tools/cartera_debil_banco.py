"""¿Una cartera de muchas ventajas débiles, elegidas por valor esperado con prior y sin confirmación, gana neto en el forward?

Pre-registro: docs/research/cartera_debil_20261212/PREREGISTRO.md (familia CARTERA_DEBIL, 3 pruebas). Regla: `edgelab.generador_prior.
cartera_debil`. Base de ruido: el banco plantado (PR 210, `edgelab/discovery/banco_plantado.py`), tablas de eventos reales SÓLO de
sesiones DESC de A5, con el signo de cada fecha sorteado ±1 (UNO por fecha para las 4 familias a la vez: la correlación real entre
familias queda intacta). Meses: el último 25 % del calendario es el pseudo-forward; lo anterior es la muestra de la idea.

Ronda = 20 ideas prefijadas (5 celdas plantables por familia). Cada idea es real con probabilidad π del escenario y entonces su celda
rinde δ ~ U{0,05; 0,07; 0,10; 0,15} R neto por operación (δ/2 en el forward en P10_DECAE); si no, rinde lo del mundo nulo.

Uso:
  python tools/cartera_debil_banco.py medir [--ronda 1|2|3|4|5] [--rondas 5000] [--salida DIR] [--procesos 4]
  python tools/cartera_debil_banco.py humo            (20 rondas por escenario, no escribe nada)
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path
from statistics import NormalDist

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO)); sys.path.insert(0, str(REPO / "tools"))

FAMILIAS = ("edgelab.research.reversion_extremos_mc", "edgelab.research.orb_v2_multiclase",
            "edgelab.research.externas_estructurales_a5", "edgelab.research.orb_v3_mecanica")
IDEAS_POR_FAMILIA = 5
EFECTOS = (0.05, 0.07, 0.10, 0.15)
FRAC_FWD = 0.25
PI_REGLA = 0.10            # presupuesto.prior(tipo «economico») = (21+1)/(53+2) × 0,25
PI_REGLA_REGLA = 0.04      # presupuesto.prior(tipo «regla»): descriptivo
SEMILLA = 20261214         # la corrida de humo (20 rondas, vista) usó 20261213: la medición no la reusa
SEMILLA_HUMO = 20261213
SEMILLA_R2 = 20261215      # ronda 2 (PREREGISTRO_R2.md): todo se re-mide con semilla nueva
SEMILLA_R3 = 20261216      # ronda 3 (PREREGISTRO_R3.md): sensibilidad a menos ideas reales
SEMILLA_R4 = 20261217      # ronda 4 (PREREGISTRO_R4.md): tamaño de la tanda y correlación entre ideas
SEMILLA_R5 = 20261218      # ronda 5 (PREREGISTRO_R5.md): regla combinada, prior aprendido y factor de mercado común
SEMILLA_CAL_R6 = 20261219  # ronda 6: calibración del tope de riesgo (vista antes del pre-registro, no se reusa)
SEMILLA_R6 = 20261220      # ronda 6 (PREREGISTRO_R6.md): regla final por tanda con tope de riesgo total
REGLAS_R6 = ("FINAL", "FINAL_SIN_TOPE", "BAYES", "CONFIRMA")
SEMILLA_R7 = 20261222      # ronda 7 (PREREGISTRO_R7.md): holgura del tope elegida con las filas de la ronda 6, medida en mundos nuevos
HOLGURA_R7 = 1.44          # objetivo del tope = 1,44 × 8 R (eleccion_r7.json, filas de la ronda 6, K = 160 FACTOR)
REGLAS_R7 = ("FINAL", "FINAL_HOLGURA", "FINAL_SIN_TOPE")
FACTOR_S = 0.25            # ronda 5: parte de la varianza de cada operación que explica un factor diario común a todas las ideas
MARGEN_NULO_R2 = 0.01      # no inferioridad en los nulos: límite inferior de BAYES − AZAR > −0,01 R/mes
ESCENARIOS = {             # nombre: (π del mundo, mundo, factor del efecto en el forward)
    "NULO_REALISTA": (0.0, "realista", 1.0),
    "NULO_NETO_CERO": (0.0, "neto_cero", 1.0),
    "P04": (0.04, "realista", 1.0),
    "P10": (0.10, "realista", 1.0),
    "P25": (0.25, "realista", 1.0),
    "P10_DECAE": (0.10, "realista", 0.5),
}
ESCENARIOS_R3 = {          # ronda 3: menos ideas reales que el prior de la regla (1 de 20, 1 de 40, y 1 de 40 con decaimiento)
    "P05": (0.05, "realista", 1.0),
    "P025": (0.025, "realista", 1.0),
    "P025_DECAE": (0.025, "realista", 0.5),
}
# ronda 4: nombre: (π, mundo, f_fwd, ideas por tanda, ruido). ruido "CATALOGO" = un signo por fecha para todas las ideas (comparten
# mercado y horario, como el catálogo de 28 condiciones y el generador por transferencia); "INDEP" = un signo por fecha POR IDEA (ideas de
# mercados distintos: mismo ruido marginal, sin correlación entre ideas).
ESCENARIOS_R4 = {f"P025_K{k}_{m}": (0.025, "realista", 1.0, k, m) for m in ("CATALOGO", "INDEP") for k in (20, 40, 80, 160)}
ESCENARIOS_R4.update({f"P10_K20_{m}": (0.10, "realista", 1.0, 20, m) for m in ("CATALOGO", "INDEP")})
TANDAS_R4 = (20, 40, 80, 160)
REGLAS_R4 = ("BAYES", "AZAR", "CONFIRMA", "BAYES_SIN_FRENO")
ESCENARIOS_R5 = {f"P025_K{k}_{m}": (0.025, k, m) for m in ("CATALOGO", "FACTOR") for k in (20, 40, 80, 160)}
REGLAS_R5 = ("BAYES", "CONFIRMA", "BAYES_Y_CONFIRMA", "BAYES_APRENDIDO", "APRENDIDO_Y_CONFIRMA", "AZAR")
CANDIDATAS_R5 = REGLAS_R5[:5]
REGLAS = ("BAYES", "AZAR", "CONFIRMA", "CONFIRMA_REP", "BAYES_SIN_FRENO", "BAYES_IGUAL", "BAYES_PI04", "TODAS")
REGLAS_R3 = REGLAS + ("BAYES_PI_VERDAD",)   # prior de la regla = tasa real del mundo (lo mejor que daría calibrar π)
Q_BH = 0.10
N_MIN = 30
NORMAL = NormalDist()


def cargar():
    from edgelab.discovery import banco_plantado as BP
    paneles = [BP.panel_desde_tabla(m) for m in FAMILIAS]
    for P in paneles:
        BP._incidencia(P)
    fechas = np.unique(np.concatenate([P.fechas for P in paneles]))
    meses = np.unique(fechas // 100)
    corte = meses[int(np.floor(len(meses) * (1 - FRAC_FWD)))]
    es_fwd = (fechas // 100) >= corte
    mes_fwd = np.searchsorted(np.unique(fechas[es_fwd] // 100), fechas // 100)
    for P in paneles:
        P._g = np.searchsorted(fechas, P.fechas)
        P._plant = np.flatnonzero(P.celdas.plantable.to_numpy())
    rep = BP.particion_meses(fechas) & ~es_fwd     # pseudo-REP (7:2 por mes, semilla del banco) dentro de la muestra
    return paneles, dict(fechas=fechas, es_fwd=es_fwd, rep=rep, mes_fwd=mes_fwd, n_meses_fwd=int(len(np.unique(fechas[es_fwd] // 100))),
                         corte=int(corte))


def _ronda_indep(paneles, cal, pi, f_fwd, rng, k_por_fam):
    """Ronda 4, ruido INDEP: cada idea con su propio signo por fecha (sin correlación entre ideas); mundo realista."""
    D = len(cal["fechas"]); es_fwd = cal["es_fwd"]
    ideas = []
    for P in paneles:
        celdas = rng.choice(P._plant, k_por_fam, replace=False)
        reales = rng.random(k_por_fam) < pi
        deltas = rng.choice(np.array(EFECTOS), k_por_fam)
        for c, real, d in zip(celdas, reales, deltas):
            sg = rng.choice(np.array([-1.0, 1.0]), D)
            j = int(P.celdas.j.iat[c]); idx = np.asarray(P.A[c])
            g = P._g[P.dia_ev[idx]]
            o = np.argsort(g, kind="stable"); idx, g = idx[o], g[o]
            x = P.r[idx, j] * sg[g] - P.fr[idx, j]
            if real:
                x = x + np.where(es_fwd[g], d * f_fwd, d) + P.fr[idx, j]
            x = np.nan_to_num(x)
            f = es_fwd[g]
            ideas.append(dict(familia=P.familia, celda=int(c), real=bool(real), delta=float(d) if real else 0.0,
                              fric=float(P.celdas.fric_r.iat[c]), x_is=x[~f], g_is=g[~f], x_fwd=x[f], g_fwd=g[f]))
    return ideas


def _ronda(paneles, cal, pi, mundo, f_fwd, rng, k_por_fam: int = IDEAS_POR_FAMILIA):
    """Una ronda: devuelve lista de ideas con su muestra (diaria y por operación) y su forward (por operación, con día global)."""
    D = len(cal["fechas"]); es_fwd = cal["es_fwd"]
    sg = rng.choice(np.array([-1.0, 1.0]), D)
    ideas = []
    for P in paneles:
        s = sg[P._g][P.dia_ev][:, None]
        Y = P.r * s - P.fr if mundo == "realista" else (P.r - P.fr) * s
        celdas = rng.choice(P._plant, k_por_fam, replace=False)
        reales = rng.random(k_por_fam) < pi
        deltas = rng.choice(np.array(EFECTOS), k_por_fam)
        for c, real, d in zip(celdas, reales, deltas):
            if real:
                j = int(P.celdas.j.iat[c]); idx = P.A[c]
                g = P._g[P.dia_ev[idx]]
                ef = np.where(es_fwd[g], d * f_fwd, d)
                Y[idx, j] += ef + (P.fr[idx, j] if mundo == "realista" else 0.0)
        for c, real, d in zip(celdas, reales, deltas):
            j = int(P.celdas.j.iat[c]); idx = np.asarray(P.A[c])
            g = P._g[P.dia_ev[idx]]
            o = np.argsort(g, kind="stable"); idx, g = idx[o], g[o]
            x = np.nan_to_num(Y[idx, j])
            f = es_fwd[g]
            ideas.append(dict(familia=P.familia, celda=int(c), real=bool(real), delta=float(d) if real else 0.0,
                              fric=float(P.celdas.fric_r.iat[c]), x_is=x[~f], g_is=g[~f], x_fwd=x[f], g_fwd=g[f]))
    return ideas


def _bloques_pos(x, g, k=5):
    dias, inv = np.unique(g, return_inverse=True)
    sd = np.bincount(inv, weights=x)
    return sum(b.sum() > 0 for b in np.array_split(sd, min(k, len(sd))) if len(b))


def _decidir(ideas, cal, rng, pi_mundo: float | None = None):
    from edgelab.discovery import banco_plantado as BP
    from edgelab.generador_prior import cartera_debil as C
    D = len(cal["fechas"]); dias_is = np.flatnonzero(~cal["es_fwd"])
    S = np.zeros((len(ideas), len(dias_is))); N = np.zeros_like(S)
    pos = np.full(D, -1); pos[dias_is] = np.arange(len(dias_is))
    for i, it in enumerate(ideas):
        if len(it["x_is"]):
            S[i] = np.bincount(pos[it["g_is"]], weights=it["x_is"], minlength=len(dias_is))
            N[i] = np.bincount(pos[it["g_is"]], minlength=len(dias_is))
    m, se, n = C.media_y_error(S, N)
    fric = np.array([it["fric"] for it in ideas])
    s2 = np.array([it["x_is"].var(ddof=1) if len(it["x_is"]) > 1 else 1.0 for it in ideas])
    W = {}
    dec = C.decision(m, se, n, fric, PI_REGLA, s2, S)
    W["BAYES"] = W["BAYES_SIN_FRENO"] = dec["pesos"]
    W["BAYES_IGUAL"] = C.decision(m, se, n, fric, PI_REGLA, s2, S, igual=True)["pesos"]
    W["BAYES_PI04"] = C.decision(m, se, n, fric, PI_REGLA_REGLA, s2, S)["pesos"]
    if pi_mundo is not None:      # no consume el generador aleatorio: AZAR sigue igual que sin esta regla
        W["BAYES_PI_VERDAD"] = C.decision(m, se, n, fric, pi_mundo, s2, S)["pesos"]
    # AZAR: el mismo número de celdas y los mismos pesos de BAYES, en celdas sorteadas entre las 20 ideas
    w = dec["pesos"]; k = int((w > 0).sum()); wa = np.zeros(len(ideas))
    if k:
        wa[rng.choice(len(ideas), k, replace=False)] = rng.permutation(w[w > 0])
    W["AZAR"] = wa
    # CONFIRMA: prueba única por idea prefijada en toda la muestra (más dato que la REP sola: generoso con la confirmación),
    # p unilateral normal de t = m/se, BH q 0,10 sobre las 20, ≥ 4/5 bloques, media > 0, ≥ 30 sesiones; tamaño = mismo Kelly con π = 1
    t = np.where(np.isfinite(se) & (se > 0), m / np.where(se > 0, se, 1), 0.0)
    ps = np.array([1 - NORMAL.cdf(v) for v in t])
    nom = BP._bh(ps, Q_BH)
    ses = (N > 0).sum(1)
    conf = np.array([bool(nom[i] and ses[i] >= N_MIN and m[i] > 0 and _bloques_pos(it["x_is"], it["g_is"]) >= 4)
                     for i, it in enumerate(ideas)])
    post1 = C.posterior_mezcla(m, se, fric, 1.0)
    raw = np.where(conf & (post1["media"] > 0), post1["media"] / (s2 + post1["var"]), 0.0)
    W["CONFIRMA"] = C.escalar(raw)
    # CONFIRMA_REP (descriptivo): la misma prueba sólo con los meses pseudo-REP, como la cadena vigente confirma en REP
    en_rep = cal["rep"][dias_is]
    mr, ser, nr = C.media_y_error(S[:, en_rep], N[:, en_rep])
    tr = np.where(np.isfinite(ser) & (ser > 0), mr / np.where(ser > 0, ser, 1), 0.0)
    nomr = BP._bh(np.array([1 - NORMAL.cdf(v) for v in tr]), Q_BH)
    sesr = (N[:, en_rep] > 0).sum(1)
    confr = np.array([bool(nomr[i] and sesr[i] >= N_MIN and mr[i] > 0) for i in range(len(ideas))])
    W["CONFIRMA_REP"] = C.escalar(np.where(confr & (post1["media"] > 0), post1["media"] / (s2 + post1["var"]), 0.0))
    W["TODAS"] = np.full(len(ideas), 1.0 / len(ideas))
    Z = S - S.mean(1, keepdims=True); nz = np.sqrt((Z ** 2).sum(1)); nz[nz == 0] = np.inf; Z = Z / nz[:, None]
    Rc = Z @ Z.T; iu = np.triu_indices(len(ideas), 1)
    return W, dict(m=m, se=se, n=n, p_real=dec["post"]["p_real"], confirma=conf, S=S, s2=s2, fric=fric, rho_medio=float(Rc[iu].mean()),
                   rho_abs=float(np.abs(Rc[iu]).mean()))


def _forward(ideas, w, cal, freno: bool):
    from edgelab.generador_prior import cartera_debil as C
    nm = cal["n_meses_fwd"]; dias_fwd = np.flatnonzero(cal["es_fwd"])
    pos = np.full(len(cal["fechas"]), -1); pos[dias_fwd] = np.arange(len(dias_fwd))
    diario = np.zeros(len(dias_fwd)); cortes = 0
    for i, it in enumerate(ideas):
        if w[i] <= 0 or not len(it["x_fwd"]):
            continue
        x, g = it["x_fwd"], it["g_fwd"]
        if freno:
            lo, hi = C.cotas(it["x_is"])
            k, motivo = C.corte_freno(x, lo, hi)
            cortes += motivo is not None
            x, g = x[:k], g[:k]
        diario += w[i] * np.bincount(pos[g], weights=x, minlength=len(dias_fwd))
    mensual = np.bincount(cal["mes_fwd"][dias_fwd], weights=diario, minlength=nm)
    eq = np.cumsum(diario)
    dd = float((np.maximum.accumulate(np.maximum(eq, 0)) - eq).max()) if len(eq) else 0.0
    return mensual, dd, cortes


def correr(rondas: int, escenarios=None, log=print, semilla: int = SEMILLA, reglas=REGLAS):
    paneles, cal = cargar()
    filas = []
    todos = {**ESCENARIOS, **ESCENARIOS_R3}
    for e_i, nombre in enumerate(escenarios or ESCENARIOS):
        pi, mundo, f_fwd = todos[nombre]
        t0 = time.time()
        for r in range(rondas):
            rng = np.random.default_rng([semilla, e_i, r])
            ideas = _ronda(paneles, cal, pi, mundo, f_fwd, rng)
            W, info = _decidir(ideas, cal, rng, pi if "BAYES_PI_VERDAD" in reglas else None)
            reales = np.array([it["real"] for it in ideas])
            for regla in reglas:
                w = W[regla]
                mens, dd, cortes = _forward(ideas, w, cal, freno=regla not in ("BAYES_SIN_FRENO", "TODAS"))
                op = w > 0
                filas.append(dict(escenario=nombre, ronda=r, regla=regla, r_mes=float(mens.mean()),
                                  sd_mes=float(mens.std(ddof=1)), total=float(mens.sum()), dd=dd, exposicion=float(w.sum()),
                                  n_opera=int(op.sum()), n_reales_opera=int((op & reales).sum()), n_reales=int(reales.sum()),
                                  cortes=int(cortes)))
        log(f"{nombre}: {rondas} rondas en {time.time() - t0:.0f} s")
    return pd.DataFrame(filas), cal


def _correr_r4(args):
    """Un escenario de la ronda 4 (para repartir entre procesos)."""
    nombre, e_i, rondas, semilla = args
    paneles, cal = cargar()
    pi, mundo, f_fwd, k, ruido = ESCENARIOS_R4[nombre]
    kf = k // len(paneles)
    filas = []; t0 = time.time()
    for r in range(rondas):
        rng = np.random.default_rng([semilla, e_i, r])
        ideas = (_ronda_indep(paneles, cal, pi, f_fwd, rng, kf) if ruido == "INDEP"
                 else _ronda(paneles, cal, pi, mundo, f_fwd, rng, kf))
        W, info = _decidir(ideas, cal, rng)
        reales = np.array([it["real"] for it in ideas])
        for regla in REGLAS_R4:
            w = W[regla]
            mens, dd, cortes = _forward(ideas, w, cal, freno=regla not in ("BAYES_SIN_FRENO", "TODAS"))
            op = w > 0
            filas.append(dict(escenario=nombre, ronda=r, regla=regla, r_mes=float(mens.mean()),
                              sd_mes=float(mens.std(ddof=1)), total=float(mens.sum()), dd=dd, exposicion=float(w.sum()),
                              n_opera=int(op.sum()), n_reales_opera=int((op & reales).sum()), n_reales=int(reales.sum()),
                              cortes=int(cortes), rho_medio=info["rho_medio"], rho_abs=info["rho_abs"]))
    print(f"{nombre}: {rondas} rondas en {time.time() - t0:.0f} s", flush=True)
    return filas


def _factor_comun(ideas, cal, rng, s=FACTOR_S):
    """Ronda 5: suma a cada operación un factor diario común f_d ~ N(0, 1) escalado para explicar la fracción `s` de su varianza
    (√(s/(1−s)) × el desvío de la idea en muestra). Media cero: no crea ventaja, sólo correlación entre ideas que operan el mismo día."""
    f = rng.standard_normal(len(cal["fechas"]))
    k = np.sqrt(s / (1 - s))
    for it in ideas:
        sd = float(it["x_is"].std()) if len(it["x_is"]) > 1 else 1.0
        it["x_is"] = it["x_is"] + k * sd * f[it["g_is"]]
        it["x_fwd"] = it["x_fwd"] + k * sd * f[it["g_fwd"]]
    return ideas


def _pesos_r5(W, info, ideas):
    """Ronda 5: regla combinada y prior aprendido sobre la decisión de `_decidir` (no consumen el generador aleatorio)."""
    from edgelab.generador_prior import cartera_debil as C
    m, se, n, s2, S, fric, conf = (info[k] for k in ("m", "se", "n", "s2", "S", "fric", "confirma"))
    post1 = C.posterior_mezcla(m, se, fric, 1.0)
    raw1 = np.where(conf & (post1["media"] > 0), post1["media"] / (s2 + post1["var"]), 0.0)
    pi_hat = C.pi_aprendido(m, se, fric, n)
    W["BAYES_APRENDIDO"] = C.decision(m, se, n, fric, pi_hat, s2, S)["pesos"]
    W["BAYES_Y_CONFIRMA"] = C.escalar(np.where(W["BAYES"] > 0, raw1, 0.0))        # lo que BAYES elige Y confirma, tamaño de CONFIRMA
    W["APRENDIDO_Y_CONFIRMA"] = C.escalar(np.where(W["BAYES_APRENDIDO"] > 0, raw1, 0.0))
    return W, pi_hat


def _correr_r5(args):
    nombre, e_i, rondas, semilla = args
    paneles, cal = cargar()
    pi, k, ruido = ESCENARIOS_R5[nombre]
    kf = k // len(paneles)
    filas = []; t0 = time.time()
    for r in range(rondas):
        rng = np.random.default_rng([semilla, e_i, r])
        ideas = _ronda(paneles, cal, pi, "realista", 1.0, rng, kf)
        if ruido == "FACTOR":
            ideas = _factor_comun(ideas, cal, rng)
        W, info = _decidir(ideas, cal, rng)
        W, pi_hat = _pesos_r5(W, info, ideas)
        reales = np.array([it["real"] for it in ideas])
        for regla in REGLAS_R5:
            w = W[regla]
            mens, dd, cortes = _forward(ideas, w, cal, freno=True)
            op = w > 0
            filas.append(dict(escenario=nombre, ronda=r, regla=regla, r_mes=float(mens.mean()),
                              sd_mes=float(mens.std(ddof=1)), total=float(mens.sum()), dd=dd, exposicion=float(w.sum()),
                              n_opera=int(op.sum()), n_reales_opera=int((op & reales).sum()), n_reales=int(reales.sum()),
                              cortes=int(cortes), rho_medio=info["rho_medio"], rho_abs=info["rho_abs"], pi_hat=pi_hat))
    print(f"{nombre}: {rondas} rondas en {time.time() - t0:.0f} s", flush=True)
    return filas


def correr_r5(rondas: int, semilla: int = SEMILLA_R5, procesos: int = 1, escenarios=None):
    nombres = list(escenarios or ESCENARIOS_R5)
    tareas = [(n, list(ESCENARIOS_R5).index(n), rondas, semilla) for n in nombres]
    tareas.sort(key=lambda t: -ESCENARIOS_R5[t[0]][1])
    if procesos > 1:
        import multiprocessing as mp
        with mp.get_context("fork").Pool(procesos) as pool:
            partes = pool.map(_correr_r5, tareas, chunksize=1)
    else:
        partes = [_correr_r5(t) for t in tareas]
    _, cal = cargar()
    return pd.DataFrame([f for p in partes for f in p]), cal


def _pesos_r6(W, info, ideas, k_tanda, cal, k_dd):
    """Ronda 6: la regla final del generador (`cartera_debil.regla_por_tanda`) sin y con el tope de riesgo total."""
    from edgelab.generador_prior import cartera_debil as C
    W, pi_hat = _pesos_r5(W, info, ideas)
    w0 = W[C.regla_por_tanda(k_tanda)]
    W["FINAL_SIN_TOPE"] = w0
    esc = {}
    if k_dd is None:
        W["FINAL"], esc["FINAL"] = w0, 1.0
    else:
        kw = dict(horizonte=int(cal["es_fwd"].sum()), tanda=k_tanda, k_dd=None if k_dd == "tanda" else k_dd)
        W["FINAL"], esc["FINAL"] = C.tope_riesgo(w0, info["S"], holgura=1.0, **kw)
        W["FINAL_HOLGURA"], esc["FINAL_HOLGURA"] = C.tope_riesgo(w0, info["S"], holgura=HOLGURA_R7, **kw)
    return W, pi_hat, esc


def _correr_r6(args):
    nombre, e_i, rondas, semilla, k_dd, reglas = args
    from edgelab.generador_prior import cartera_debil as C
    paneles, cal = cargar()
    pi, k, ruido = ESCENARIOS_R5[nombre]
    kf = k // len(paneles); T = int(cal["es_fwd"].sum())
    filas = []; t0 = time.time()
    for r in range(rondas):
        rng = np.random.default_rng([semilla, e_i, r])
        ideas = _ronda(paneles, cal, pi, "realista", 1.0, rng, kf)
        if ruido == "FACTOR":
            ideas = _factor_comun(ideas, cal, rng)
        W, info = _decidir(ideas, cal, rng)
        W, pi_hat, esc = _pesos_r6(W, info, ideas, k, cal, k_dd)
        reales = np.array([it["real"] for it in ideas])
        for regla in reglas:
            w = W[regla]
            mens, dd, cortes = _forward(ideas, w, cal, freno=True)
            op = w > 0; sd = C.sd_diaria(w, info["S"])
            filas.append(dict(escenario=nombre, ronda=r, regla=regla, r_mes=float(mens.mean()), sd_mes=float(mens.std(ddof=1)),
                              total=float(mens.sum()), dd=dd, exposicion=float(w.sum()), n_opera=int(op.sum()),
                              n_reales_opera=int((op & reales).sum()), n_reales=int(reales.sum()), cortes=int(cortes),
                              rho_medio=info["rho_medio"], rho_abs=info["rho_abs"], pi_hat=pi_hat,
                              escala=esc.get(regla, 1.0), sd_dia=sd,
                              razon_dd=dd / (sd * np.sqrt(T)) if sd > 0 else np.nan, supera=bool(dd > C.DD_MAX_R)))
    print(f"{nombre}: {rondas} rondas en {time.time() - t0:.0f} s", flush=True)
    return filas


def correr_r6(rondas: int, semilla: int = SEMILLA_R6, procesos: int = 1, escenarios=None, k_dd=None, reglas=REGLAS_R6):
    nombres = list(escenarios or ESCENARIOS_R5)
    tareas = [(n, list(ESCENARIOS_R5).index(n), rondas, semilla, k_dd, tuple(reglas)) for n in nombres]
    tareas.sort(key=lambda t: -ESCENARIOS_R5[t[0]][1])
    if procesos > 1:
        import multiprocessing as mp
        with mp.get_context("fork").Pool(procesos) as pool:
            partes = pool.map(_correr_r6, tareas, chunksize=1)
    else:
        partes = [_correr_r6(t) for t in tareas]
    _, cal = cargar()
    return pd.DataFrame([f for p in partes for f in p]), cal


def calibrar_r6(rondas: int = 1000, procesos: int = 1) -> dict:
    """Calibración del tope (PREREGISTRO_R6.md): en el mundo FACTOR, para la regla final sin tope, el percentil 95 de
    caída del forward / (σ diaria en muestra · √sesiones del forward) por tanda (→ `cartera_debil.K_DD_TANDA`)."""
    D, _ = correr_r6(rondas, semilla=SEMILLA_CAL_R6, procesos=procesos, escenarios=[e for e in ESCENARIOS_R5 if e.endswith("FACTOR")])
    d = D[(D.regla == "FINAL_SIN_TOPE") & D.razon_dd.notna()]
    p95 = {e: float(g.razon_dd.quantile(0.95)) for e, g in d.groupby("escenario")}
    return dict(rondas=rondas, semilla=SEMILLA_CAL_R6, p95_por_tanda=p95)


def _prop(D, esc, regla):
    x = D[(D.escenario == esc) & (D.regla == regla)].supera.astype(float).to_numpy()
    p = x.mean(); h = 1.96 * np.sqrt(p * (1 - p) / len(x))
    return dict(media=float(p), lo=float(p - h), hi=float(p + h), n=int(len(x)))


def pruebas_r6(D: pd.DataFrame) -> dict:
    """T13: K=20 FACTOR, FINAL_SIN_TOPE − BAYES (pareada) con límite inferior > −0,01 (no inferioridad del prior aprendido). T14: K=160 FACTOR, P(caída > 8 R) de
    FINAL con límite superior < 0,075. T15: K=160 FACTOR, P(caída > 8 R) de FINAL_SIN_TOPE − de FINAL (pareada) con límite inferior > 0."""
    T13 = _ic_pareado(D, "P025_K20_FACTOR", "FINAL_SIN_TOPE", "BAYES")
    T14 = _prop(D, "P025_K160_FACTOR", "FINAL")
    a = D[(D.escenario == "P025_K160_FACTOR") & (D.regla == "FINAL_SIN_TOPE")].sort_values("ronda").supera.astype(float).to_numpy()
    b = D[(D.escenario == "P025_K160_FACTOR") & (D.regla == "FINAL")].sort_values("ronda").supera.astype(float).to_numpy()
    d = a - b; h = 1.96 * d.std(ddof=1) / np.sqrt(len(d))
    T15 = dict(media=float(d.mean()), lo=float(d.mean() - h), hi=float(d.mean() + h), n=int(len(d)))
    desc = {e: dict(prop_supera={r: _prop(D, e, r) for r in REGLAS_R6},
                    final_menos_sin_tope=_ic_pareado(D, e, "FINAL", "FINAL_SIN_TOPE"),
                    final_menos_bayes=_ic_pareado(D, e, "FINAL", "BAYES"),
                    final_menos_confirma=_ic_pareado(D, e, "FINAL", "CONFIRMA"),
                    dd_p95={r: float(D[(D.escenario == e) & (D.regla == r)].dd.quantile(0.95)) for r in REGLAS_R6},
                    escala_media=float(D[(D.escenario == e) & (D.regla == "FINAL")].escala.mean()))
            for e in ESCENARIOS_R5}
    return dict(T13=dict(T13, pasa=T13["lo"] > -0.01), T14=dict(T14, pasa=T14["hi"] < 0.075), T15=dict(T15, pasa=T15["lo"] > 0),
                descriptivo=desc)


def elegir_holgura_r7(filas_r6: str, escenario: str = "P025_K160_FACTOR", objetivo: float = 0.05) -> dict:
    """Elección de la holgura del tope (PREREGISTRO_R7.md), con las filas de la ronda 6 (no se reusan para medir): la caída del forward es
    lineal en la escala de los pesos, así que con la caída y la σ de la muestra de FINAL_SIN_TOPE se recalcula la caída con cualquier
    holgura. Devuelve la mayor holgura (a 0,01) con P(caída > 8 R) ≤ objetivo."""
    from edgelab.generador_prior import cartera_debil as C
    D = pd.read_csv(filas_r6)
    P = D[(D.escenario == escenario) & (D.regla == "FINAL_SIN_TOPE")].sort_values("ronda")
    k = C.k_dd_tanda(ESCENARIOS_R5[escenario][1]); T = C.HORIZONTE_SESIONES
    pred = k * P.sd_dia.to_numpy() * np.sqrt(T); dd = P.dd.to_numpy(); r = P.r_mes.to_numpy()

    def con(h):
        e = np.where(pred > C.DD_MAX_R * h, C.DD_MAX_R * h / np.where(pred > 0, pred, 1.0), 1.0)
        return float((dd * e > C.DD_MAX_R).mean()), float((r * e).mean())
    hs = np.round(np.arange(1.0, 3.001, 0.01), 2)
    ok = [h for h in hs if con(h)[0] <= objetivo]
    h = float(max(ok))
    return dict(escenario=escenario, objetivo=objetivo, holgura=h, p_supera=con(h)[0], r_mes=con(h)[1], p_supera_1=con(1.0)[0],
                r_mes_1=con(1.0)[1], rondas=int(len(P)), fuente="rondas_r6.csv.gz (semilla 20261220)")


def pruebas_r7(D: pd.DataFrame) -> dict:
    """T16: K=160 FACTOR, P(caída > 8 R) de FINAL_HOLGURA con IC dentro de (0,025; 0,075). T17: K=160 FACTOR, R/mes FINAL_HOLGURA − FINAL
    (pareada) con límite inferior > 0. Se adopta la holgura si pasan las dos."""
    T16 = _prop(D, "P025_K160_FACTOR", "FINAL_HOLGURA")
    T17 = _ic_pareado(D, "P025_K160_FACTOR", "FINAL_HOLGURA", "FINAL")
    desc = {e: dict(prop_supera={r: _prop(D, e, r) for r in REGLAS_R7},
                    holgura_menos_final=_ic_pareado(D, e, "FINAL_HOLGURA", "FINAL"),
                    holgura_menos_sin_tope=_ic_pareado(D, e, "FINAL_HOLGURA", "FINAL_SIN_TOPE"),
                    dd_p95={r: float(D[(D.escenario == e) & (D.regla == r)].dd.quantile(0.95)) for r in REGLAS_R7},
                    escala_media={r: float(D[(D.escenario == e) & (D.regla == r)].escala.mean()) for r in ("FINAL", "FINAL_HOLGURA")})
            for e in ESCENARIOS_R5}
    t16 = T16["lo"] > 0.025 and T16["hi"] < 0.075; t17 = T17["lo"] > 0
    return dict(T16=dict(T16, pasa=t16), T17=dict(T17, pasa=t17), holgura=HOLGURA_R7,
                veredicto="ADOPTAR_HOLGURA" if t16 and t17 else "QUEDA_TOPE_ACTUAL", descriptivo=desc)


def _eleccion(D, esc):
    """Regla de elección pre-registrada (PREREGISTRO_R5.md): la candidata de mayor media; empatan con ella las que tienen IC pareado de
    (líder − candidata) que toca 0; entre las empatadas gana la de menor exposición media."""
    medias = {r: float(D[(D.escenario == esc) & (D.regla == r)].r_mes.mean()) for r in CANDIDATAS_R5}
    lider = max(medias, key=medias.get)
    empate = [r for r in CANDIDATAS_R5 if r == lider or _ic_pareado(D, esc, lider, r)["lo"] <= 0]
    expo = {r: float(D[(D.escenario == esc) & (D.regla == r)].exposicion.mean()) for r in empate}
    return dict(lider=lider, empatadas=empate, elegida=min(empate, key=expo.get), medias=medias)


def pruebas_r5(D: pd.DataFrame) -> dict:
    """T10: K=160 CATALOGO, BAYES_Y_CONFIRMA − CONFIRMA > 0 (pareada). T11: K=160 CATALOGO, BAYES_APRENDIDO − BAYES > 0 (pareada).
    T12: K=80, BAYES CATALOGO − BAYES FACTOR > 0 (no pareada). Límite inferior del IC 95 %. Veredicto por tanda: `_eleccion` en el
    mundo FACTOR (si difiere de CATALOGO se informa)."""
    T10 = _ic_pareado(D, "P025_K160_CATALOGO", "BAYES_Y_CONFIRMA", "CONFIRMA")
    T11 = _ic_pareado(D, "P025_K160_CATALOGO", "BAYES_APRENDIDO", "BAYES")
    T12 = _ic_dif(D, "P025_K80_CATALOGO", "P025_K80_FACTOR")
    veredicto = {}
    for k in (20, 40, 80, 160):
        ec, ef = _eleccion(D, f"P025_K{k}_CATALOGO"), _eleccion(D, f"P025_K{k}_FACTOR")
        veredicto[k] = dict(regla=ef["elegida"], catalogo=ec, factor=ef, coinciden=ec["elegida"] == ef["elegida"])
    desc = {e: {f"{a}_menos_{b}": _ic_pareado(D, e, a, b) for a in CANDIDATAS_R5 for b in CANDIDATAS_R5 if a < b}
            for e in ESCENARIOS_R5}
    return dict(T10=dict(T10, pasa=T10["lo"] > 0), T11=dict(T11, pasa=T11["lo"] > 0), T12=dict(T12, pasa=T12["lo"] > 0),
                veredicto_por_tanda=veredicto, descriptivo=desc)


def correr_r4(rondas: int, semilla: int = SEMILLA_R4, procesos: int = 1, escenarios=None):
    nombres = list(escenarios or ESCENARIOS_R4)
    tareas = [(n, list(ESCENARIOS_R4).index(n), rondas, semilla) for n in nombres]
    tareas.sort(key=lambda t: -ESCENARIOS_R4[t[0]][3])        # las tandas grandes primero
    if procesos > 1:
        import multiprocessing as mp
        with mp.get_context("fork").Pool(procesos) as pool:
            partes = pool.map(_correr_r4, tareas, chunksize=1)
    else:
        partes = [_correr_r4(t) for t in tareas]
    _, cal = cargar()
    return pd.DataFrame([f for p in partes for f in p]), cal


def _ic_dif(D, esc_a, esc_b, regla="BAYES"):
    """Diferencia de medias entre dos escenarios (rondas independientes, no pareadas)."""
    x = D[(D.escenario == esc_a) & (D.regla == regla)].r_mes.to_numpy()
    y = D[(D.escenario == esc_b) & (D.regla == regla)].r_mes.to_numpy()
    se = np.sqrt(x.var(ddof=1) / len(x) + y.var(ddof=1) / len(y))
    d = x.mean() - y.mean()
    return dict(media=float(d), lo=float(d - 1.96 * se), hi=float(d + 1.96 * se), n=int(min(len(x), len(y))))


def cifra_objetivo(D: pd.DataFrame, ruido: str, ref: float) -> dict:
    """Ideas por tanda con 1 de 40 reales para igualar `ref` (BAYES con 1 de 10 y 20 ideas): interpolación lineal en log2(K) entre
    los puntos medidos; si la curva no llega a `ref` en K = 160, se informa «> 160» con lo que falta."""
    ks = np.array(TANDAS_R4, float)
    ys = np.array([D[(D.escenario == f"P025_K{k}_{ruido}") & (D.regla == "BAYES")].r_mes.mean() for k in TANDAS_R4])
    for i in range(len(ks) - 1):
        if ys[i] < ref <= ys[i + 1]:
            t = (ref - ys[i]) / (ys[i + 1] - ys[i])
            return dict(k=float(2 ** (np.log2(ks[i]) + t * (np.log2(ks[i + 1]) - np.log2(ks[i])))), curva=ys.tolist(), ref=ref)
    if ys[0] >= ref:
        return dict(k=float(ks[0]), curva=ys.tolist(), ref=ref)
    return dict(k=None, mas_de=160, falta=float(ref - ys[-1]), curva=ys.tolist(), ref=ref)


def pruebas_r4(D: pd.DataFrame) -> dict:
    """Ronda 4 (PREREGISTRO_R4.md). T7: CATALOGO, BAYES(K=80) − BAYES(K=20) > 0. T8: CATALOGO K=160, BAYES − AZAR > 0 (pareada).
    T9: K=80, BAYES INDEP − BAYES CATALOGO > 0. Límite inferior del IC 95 %."""
    T7 = _ic_dif(D, "P025_K80_CATALOGO", "P025_K20_CATALOGO")
    T8 = _ic_pareado(D, "P025_K160_CATALOGO", "BAYES", "AZAR")
    T9 = _ic_dif(D, "P025_K80_INDEP", "P025_K80_CATALOGO")
    ref = float(D[(D.escenario == "P10_K20_CATALOGO") & (D.regla == "BAYES")].r_mes.mean())
    obj = {m: cifra_objetivo(D, m, ref) for m in ("CATALOGO", "INDEP")}
    desc = {e: {f"BAYES_menos_{b}": _ic_pareado(D, e, "BAYES", b) for b in ("AZAR", "CONFIRMA", "BAYES_SIN_FRENO")}
            | {"BAYES": _ic_media(D, e, "BAYES")} for e in ESCENARIOS_R4}
    p = dict(T7=T7["lo"] > 0, T8=T8["lo"] > 0, T9=T9["lo"] > 0)
    return dict(T7=dict(T7, pasa=p["T7"]), T8=dict(T8, pasa=p["T8"]), T9=dict(T9, pasa=p["T9"]), cifra_objetivo=obj,
                descriptivo=desc)


def _ic_pareado(D, esc, a, b):
    x = D[(D.escenario == esc) & (D.regla == a)].sort_values("ronda").r_mes.to_numpy()
    y = D[(D.escenario == esc) & (D.regla == b)].sort_values("ronda").r_mes.to_numpy()
    d = x - y
    se = d.std(ddof=1) / np.sqrt(len(d))
    return dict(media=float(d.mean()), lo=float(d.mean() - 1.96 * se), hi=float(d.mean() + 1.96 * se), n=int(len(d)))


def _ic_media(D, esc, a):
    x = D[(D.escenario == esc) & (D.regla == a)].r_mes.to_numpy()
    se = x.std(ddof=1) / np.sqrt(len(x))
    return dict(media=float(x.mean()), lo=float(x.mean() - 1.96 * se), hi=float(x.mean() + 1.96 * se), n=int(len(x)))


def resumen(D: pd.DataFrame) -> pd.DataFrame:
    g = D.assign(sharpe=np.where(D.sd_mes > 0, D.r_mes / D.sd_mes.where(D.sd_mes > 0, 1) * np.sqrt(12), 0.0),
                 pierde=D.total < 0, opera=D.n_opera > 0).groupby(["escenario", "regla"])
    return g.agg(r_mes=("r_mes", "mean"), p_pierde=("pierde", "mean"), p_opera=("opera", "mean"), dd_mediana=("dd", "median"),
                 dd_p95=("dd", lambda s: float(np.percentile(s, 95))), sharpe_medio=("sharpe", "mean"),
                 n_opera=("n_opera", "mean"), reales_opera=("n_reales_opera", "mean"), reales=("n_reales", "mean"),
                 exposicion=("exposicion", "mean"), cortes=("cortes", "mean"),
                 **({"rho_medio": ("rho_medio", "mean"), "rho_abs": ("rho_abs", "mean")} if "rho_medio" in D else {}),
                 **({"pi_hat": ("pi_hat", "mean")} if "pi_hat" in D else {}),
                 **({"p_supera_dd": ("supera", "mean"), "escala": ("escala", "mean")} if "supera" in D else {})).reset_index()


def pruebas_r3(D: pd.DataFrame) -> dict:
    """Ronda 3 (PREREGISTRO_R3.md): T4 P05 BAYES > 0; T5 P025 BAYES > 0; T6 P025 BAYES − AZAR > 0 (límite inferior del IC 95 %)."""
    T4, T5, T6 = _ic_media(D, "P05", "BAYES"), _ic_media(D, "P025", "BAYES"), _ic_pareado(D, "P025", "BAYES", "AZAR")
    desc = {e: {f"BAYES_menos_{b}": _ic_pareado(D, e, "BAYES", b) for b in ("AZAR", "CONFIRMA", "BAYES_PI_VERDAD", "BAYES_SIN_FRENO")}
            for e in ESCENARIOS_R3}
    p = dict(T4=T4["lo"] > 0, T5=T5["lo"] > 0, T6=T6["lo"] > 0)
    lectura = "SE_SOSTIENE" if all(p.values()) else ("SOLO_HASTA_1_DE_20" if p["T4"] else "NO_SE_SOSTIENE")
    return dict(T4=dict(T4, pasa=p["T4"]), T5=dict(T5, pasa=p["T5"]), T6=dict(T6, pasa=p["T6"]), descriptivo=desc, lectura=lectura)


def pruebas(D: pd.DataFrame, ronda: int = 1) -> dict:
    T1 = _ic_pareado(D, "P10", "BAYES", "AZAR")
    T2 = _ic_pareado(D, "P10", "BAYES", "CONFIRMA")
    T3 = _ic_media(D, "P04", "BAYES")
    b10 = _ic_media(D, "P10", "BAYES")
    nulos = {e: dict(bayes=_ic_media(D, e, "BAYES"), azar=_ic_media(D, e, "AZAR")) for e in ("NULO_REALISTA", "NULO_NETO_CERO")}
    if ronda == 1:   # tal como se pre-registró (planteada mal: en NULO_NETO_CERO es una moneda al aire, ver RESULTADO.md)
        cota = all(v["bayes"]["media"] >= v["azar"]["media"] and v["bayes"]["media"] >= -0.10 for v in nulos.values())
    else:            # ronda 2: no inferioridad con margen e IC, pareada por ronda
        for e, v in nulos.items():
            v["bayes_menos_azar"] = _ic_pareado(D, e, "BAYES", "AZAR")
        cota = all(v["bayes_menos_azar"]["lo"] > -MARGEN_NULO_R2 and v["bayes"]["media"] >= -0.10 for v in nulos.values())
    t1 = T1["lo"] > 0 and b10["media"] > 0
    t2 = T2["lo"] > 0
    t3 = T3["lo"] > 0
    veredicto = "INTEGRAR" if (t1 and t2 and cota) else ("DIAGNOSTICO" if t1 and cota else "NO_INTEGRAR")
    return dict(T1=dict(T1, bayes_p10=b10, pasa=t1), T2=dict(T2, pasa=t2), T3=dict(T3, pasa=t3), nulos=nulos, cota_nulo=cota,
                veredicto=veredicto)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("modo", choices=["medir", "humo", "calibrar", "elegir_holgura"])
    ap.add_argument("--rondas", type=int, default=5000)
    ap.add_argument("--salida", default=str(REPO / "docs/research/cartera_debil_20261212"))
    ap.add_argument("--ronda", type=int, choices=[1, 2, 3, 4, 5, 6, 7], default=1)
    ap.add_argument("--procesos", type=int, default=1)
    a = ap.parse_args()
    if a.modo == "calibrar":      # ronda 6: calibración del tope de riesgo (no es una prueba; semilla propia)
        res = calibrar_r6(a.rondas, a.procesos); print(json.dumps(res, indent=1))
        (Path(a.salida) / "calibracion_r6.json").write_text(json.dumps(res, indent=1)); return
    if a.modo == "elegir_holgura":  # ronda 7: elección con las filas de la ronda 6 (no es una prueba)
        res = elegir_holgura_r7(str(Path(a.salida) / "rondas_r6.csv.gz")); print(json.dumps(res, indent=1))
        (Path(a.salida) / "eleccion_r7.json").write_text(json.dumps(res, indent=1)); return
    if a.modo == "humo":
        D, cal = correr(20, semilla=SEMILLA_HUMO)
        print(resumen(D).to_string()); print(json.dumps(pruebas(D), indent=1)); return
    from registro_global import exigir_contada
    sufijo = {1: "", 2: "_r2", 3: "_r3", 4: "_r4", 5: "_r5", 6: "_r6", 7: "_r7"}[a.ronda]
    semilla = {1: SEMILLA, 2: SEMILLA_R2, 3: SEMILLA_R3, 4: SEMILLA_R4, 5: SEMILLA_R5, 6: SEMILLA_R6, 7: SEMILLA_R7}[a.ronda]
    exigir_contada(f"docs/research/cartera_debil_20261212/PREREGISTRO{sufijo.upper()}.md")
    if a.ronda == 7:
        D, cal = correr_r6(a.rondas, semilla=semilla, procesos=a.procesos, k_dd="tanda", reglas=REGLAS_R7)
    elif a.ronda == 6:
        D, cal = correr_r6(a.rondas, semilla=semilla, procesos=a.procesos, k_dd="tanda")
    elif a.ronda == 5:
        D, cal = correr_r5(a.rondas, semilla=semilla, procesos=a.procesos)
    elif a.ronda == 4:
        D, cal = correr_r4(a.rondas, semilla=semilla, procesos=a.procesos)
    elif a.ronda == 3:
        D, cal = correr(a.rondas, escenarios=list(ESCENARIOS_R3), semilla=semilla, reglas=REGLAS_R3)
    else:
        D, cal = correr(a.rondas, semilla=semilla)
    out = Path(a.salida); out.mkdir(parents=True, exist_ok=True)
    D.to_csv(out / f"rondas{sufijo}.csv.gz", index=False)     # no se versiona (5,9 MB): ver RESULTADO.md
    R = resumen(D); R.to_csv(out / f"resumen{sufijo}.csv", index=False)
    res = dict(pruebas=pruebas_r7(D) if a.ronda == 7 else pruebas_r6(D) if a.ronda == 6 else pruebas_r5(D) if a.ronda == 5 else pruebas_r4(D) if a.ronda == 4 else pruebas_r3(D) if a.ronda == 3 else pruebas(D, a.ronda), calendario=dict(corte_fwd=cal["corte"], meses_fwd=cal["n_meses_fwd"]), rondas=a.rondas,
               semilla=semilla, pi_regla=PI_REGLA, ronda=a.ronda)
    (out / f"resultado{sufijo}.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    print(R.to_string()); print(json.dumps(res["pruebas"], indent=1))


if __name__ == "__main__":
    main()
