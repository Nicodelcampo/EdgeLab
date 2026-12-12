"""¿Una cartera de muchas ventajas débiles, elegidas por valor esperado con prior y sin confirmación, gana neto en el forward?

Pre-registro: docs/research/cartera_debil_20261212/PREREGISTRO.md (familia CARTERA_DEBIL, 3 pruebas). Regla: `edgelab.generador_prior.
cartera_debil`. Base de ruido: el banco plantado (PR 210, `edgelab/discovery/banco_plantado.py`), tablas de eventos reales SÓLO de
sesiones DESC de A5, con el signo de cada fecha sorteado ±1 (UNO por fecha para las 4 familias a la vez: la correlación real entre
familias queda intacta). Meses: el último 25 % del calendario es el pseudo-forward; lo anterior es la muestra de la idea.

Ronda = 20 ideas prefijadas (5 celdas plantables por familia). Cada idea es real con probabilidad π del escenario y entonces su celda
rinde δ ~ U{0,05; 0,07; 0,10; 0,15} R neto por operación (δ/2 en el forward en P10_DECAE); si no, rinde lo del mundo nulo.

Uso:
  python tools/cartera_debil_banco.py medir [--ronda 1|2|3] [--rondas 5000] [--salida DIR]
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


def _ronda(paneles, cal, pi, mundo, f_fwd, rng):
    """Una ronda: devuelve lista de ideas con su muestra (diaria y por operación) y su forward (por operación, con día global)."""
    D = len(cal["fechas"]); es_fwd = cal["es_fwd"]
    sg = rng.choice(np.array([-1.0, 1.0]), D)
    ideas = []
    for P in paneles:
        s = sg[P._g][P.dia_ev][:, None]
        Y = P.r * s - P.fr if mundo == "realista" else (P.r - P.fr) * s
        celdas = rng.choice(P._plant, IDEAS_POR_FAMILIA, replace=False)
        reales = rng.random(IDEAS_POR_FAMILIA) < pi
        deltas = rng.choice(np.array(EFECTOS), IDEAS_POR_FAMILIA)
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
    return W, dict(m=m, se=se, n=n, p_real=dec["post"]["p_real"], confirma=conf)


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
                 exposicion=("exposicion", "mean"), cortes=("cortes", "mean")).reset_index()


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
    ap.add_argument("modo", choices=["medir", "humo"])
    ap.add_argument("--rondas", type=int, default=5000)
    ap.add_argument("--salida", default=str(REPO / "docs/research/cartera_debil_20261212"))
    ap.add_argument("--ronda", type=int, choices=[1, 2, 3], default=1)
    a = ap.parse_args()
    if a.modo == "humo":
        D, cal = correr(20, semilla=SEMILLA_HUMO)
        print(resumen(D).to_string()); print(json.dumps(pruebas(D), indent=1)); return
    from registro_global import exigir_contada
    sufijo = {1: "", 2: "_r2", 3: "_r3"}[a.ronda]
    semilla = {1: SEMILLA, 2: SEMILLA_R2, 3: SEMILLA_R3}[a.ronda]
    exigir_contada(f"docs/research/cartera_debil_20261212/PREREGISTRO{sufijo.upper()}.md")
    if a.ronda == 3:
        D, cal = correr(a.rondas, escenarios=list(ESCENARIOS_R3), semilla=semilla, reglas=REGLAS_R3)
    else:
        D, cal = correr(a.rondas, semilla=semilla)
    out = Path(a.salida); out.mkdir(parents=True, exist_ok=True)
    D.to_csv(out / f"rondas{sufijo}.csv.gz", index=False)     # no se versiona (5,9 MB): ver RESULTADO.md
    R = resumen(D); R.to_csv(out / f"resumen{sufijo}.csv", index=False)
    res = dict(pruebas=pruebas_r3(D) if a.ronda == 3 else pruebas(D, a.ronda), calendario=dict(corte_fwd=cal["corte"], meses_fwd=cal["n_meses_fwd"]), rondas=a.rondas,
               semilla=semilla, pi_regla=PI_REGLA, ronda=a.ronda)
    (out / f"resultado{sufijo}.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    print(R.to_string()); print(json.dumps(res["pruebas"], indent=1))


if __name__ == "__main__":
    main()
