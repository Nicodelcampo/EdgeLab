"""Lectura en dos preguntas (enmienda propuesta LECTURA-A1, 2026-12-08; `docs/incidents/AMENDMENT_LECTURA-A1_2026-12-08.md`).

Pedido de Nico (2026-12-08): «un mecanismo real puede ser peor que el mejor placebo; hay que construir métodos para encontrar mecanismos y
estrategias que realmente ganan, incluso cuando no le ganan al mejor placebo».

Los placebos responden DE DÓNDE sale la ganancia (acierto contra exposición), no SI se gana. Una prima de riesgo cobra por estar expuesta y un
placebo que conserva el lado y el tiempo en el mercado cobra la misma prima: la regla no le gana aunque gane plata. Hasta ahora una sola
lectura mezclaba las dos preguntas y un «pierde contra el placebo» se leía como «no gana».

- Pregunta 1, ¿GANA? Neto contra cero (o contra caja, K66) en meses que NO se usaron para elegir. Es la única que decide si se opera.
  `GANA` si pasa BH en su familia; `NO_GANA` sólo con potencia (el extremo superior del IC 90 % queda debajo del Sharpe útil, K65);
  si no, `NO_CONCLUYENTE`. Con datos ya usados para elegir la respuesta es `TRIAJE` (ordena qué medir, nunca promueve).
- Pregunta 2, ¿DE DÓNDE? Contra los placebos (dirección, momento con el mismo lado) y contra la exposición equivalente más simple. No mata:
  clasifica la fuente en `ACIERTO` (le gana al momento al azar con el mismo lado), `LADO` (le gana a la dirección al azar pero no al momento:
  el lado elegido cobra, el momento no agrega) o `EXPOSICION` (no le gana a ninguno: es la prima de estar expuesto).
- Decisión: `OPERAR_REGLA` (gana y hay acierto), `OPERAR_LO_MAS_SIMPLE` (gana por exposición o lado: se opera la forma más simple que la
  captura, si rinde igual o mejor por mes que la regla), `FORWARD_REGLA` / `FORWARD_LO_MAS_SIMPLE` (no concluyente con prior económico: la
  ruta con potencia es el forward secuencial, no gastar la apertura única; se sigue la regla sólo si hay acierto, si no su forma más simple), `DESCARTAR` (no gana con potencia, o no concluyente sin prior), `TRIAJE`.
"""
from __future__ import annotations

from statistics import NormalDist

import numpy as np

SHARPE_UTIL = 0.30        # Sharpe anual mínimo que vale la pena operar (debajo, la fricción operativa y el riesgo de modelo se lo comen)
Q_FUENTE = 0.10           # nivel de la pregunta 2 (clasifica, no mata)
POTENCIA = 0.80
_N = NormalDist()


def sharpe_anual(r) -> float:
    r = np.asarray(r, float); r = r[np.isfinite(r)]; sd = r.std(ddof=1) if len(r) > 1 else 0.0
    return float(r.mean() / sd * np.sqrt(12)) if sd > 0 else float("nan")


def _ic90_sharpe(r: np.ndarray, reps: int = 2000, b: float = 3.0, semilla: int = 20261208) -> tuple[float, float]:
    """IC 90 % del Sharpe anual por bootstrap estacionario de meses (formulación de Bernoulli con wrap circular)."""
    n = len(r); rng = np.random.default_rng(semilla); pos = np.arange(n)
    ini = rng.integers(0, n, size=(reps, n)); nuevo = rng.random((reps, n)) < 1.0 / b; nuevo[:, 0] = True
    arr = np.maximum.accumulate(np.where(nuevo, pos[None, :], 0), axis=1)
    S = r[(np.take_along_axis(ini, arr, axis=1) + pos[None, :] - arr) % n]
    sd = S.std(1, ddof=1); s = np.where(sd > 0, S.mean(1) / np.where(sd > 0, sd, 1) * np.sqrt(12), np.nan)
    return float(np.nanpercentile(s, 5)), float(np.nanpercentile(s, 95))


def mde_sharpe(meses: int, alfa: float, potencia: float | None = None) -> float:
    """Sharpe anual mínimo detectable con `meses` meses a nivel unilateral `alfa` (K42: al nivel de la corrección, no a 0,05)."""
    potencia = POTENCIA if potencia is None else potencia
    return float((_N.inv_cdf(1 - alfa) + _N.inv_cdf(potencia)) / np.sqrt(meses / 12.0))


def meses_por_bloque(desde: str, hasta: str) -> dict:
    """Meses de cada bloque A5 entre `desde` y `hasta` (AAAA-MM, inclusive). Sólo el calendario: no lee datos."""
    from edgelab.holdout import HOLDOUT_PRIMERA_SESION_INT, a5_meses
    a, m = map(int, desde.split("-")); b, n = map(int, hasta.split("-")); out = {}
    while (a, m) <= (b, n):
        k = "TERMINAL" if a * 10000 + m * 100 + 1 >= HOLDOUT_PRIMERA_SESION_INT // 100 * 100 else a5_meses(a)[m]
        out[k] = out.get(k, 0) + 1; a, m = (a + 1, 1) if m == 12 else (a, m + 1)
    return out


def potencia_siguiente(t_desc: float, meses_desc: int, meses_siguiente: int, alfa: float = 0.10, encoger: float = 0.5) -> dict:
    """Antes de gastar una lectura (REP u HOLDOUT): con el t medido en DESC, qué t se espera en `meses_siguiente` meses y con qué
    probabilidad pasa a nivel unilateral `alfa`. Con el efecto entero y con el efecto achicado por `encoger` (lo medido en DESC
    está inflado por la elección). Supone ruido mensual parecido entre bloques."""
    s = t_desc / np.sqrt(meses_desc / 12.0); raiz = np.sqrt(meses_siguiente / 12.0); z = _N.inv_cdf(1 - alfa)
    pot = lambda sh: round(1 - _N.cdf(z - sh * raiz), 3)
    return dict(sharpe_desc=round(s, 3), t_esperado=round(s * raiz, 2), potencia=pot(s), potencia_encogida=pot(s * encoger),
                mde=round(mde_sharpe(meses_siguiente, alfa), 3), meses=meses_siguiente)


def pregunta_gana(r_mensual, *, no_usados_para_elegir: bool, alfa: float = 0.10) -> dict:
    """Estadísticos de la pregunta 1 para UNA serie mensual neta (en exceso de caja si es un ETF, K66). El estado final lo pone
    `leer_familia` con BH; acá queda el p unilateral contra cero, el IC 90 %, el MDE y si el IC excluye lo útil."""
    r = np.asarray(r_mensual, float); r = r[np.isfinite(r)]; n = len(r)
    if n < 12: return dict(meses=n, estado="SIN_DATOS")
    s = sharpe_anual(r); t = s * np.sqrt(n / 12.0); p = 1 - _N.cdf(t) if np.isfinite(t) else 1.0
    lo, hi = _ic90_sharpe(r)
    return dict(meses=n, sharpe=round(s, 3), t=round(float(t), 2), p=round(float(p), 5), ic90=[round(lo, 3), round(hi, 3)],
                mde=round(mde_sharpe(n, alfa), 3), debajo_de_lo_util=bool(hi < SHARPE_UTIL), no_usados_para_elegir=bool(no_usados_para_elegir))


def leer_familia(series: dict, *, no_usados_para_elegir: bool, q: float = 0.10) -> dict:
    """Pregunta 1 para una familia de series (BH q sobre todas, la multiplicidad es de la familia entera)."""
    from edgelab.audit import benjamini_hochberg
    est = {k: pregunta_gana(v, no_usados_para_elegir=no_usados_para_elegir, alfa=q) for k, v in series.items()}
    ks = [k for k, e in est.items() if e.get("estado") != "SIN_DATOS"]
    pasa = dict(zip(ks, benjamini_hochberg([est[k]["p"] for k in ks], q))) if ks else {}
    for k, e in est.items():
        if e.get("estado") == "SIN_DATOS": continue
        if not no_usados_para_elegir: e["estado"] = "TRIAJE"
        elif pasa[k]: e["estado"] = "GANA"
        elif e["debajo_de_lo_util"]: e["estado"] = "NO_GANA"
        else: e["estado"] = "NO_CONCLUYENTE"
        e["pasa_bh"] = bool(pasa[k])
    return est


def pregunta_fuente(real: float, placebos_direccion=None, placebos_momento=None, exposicion_equivalente: float | None = None) -> dict:
    """Pregunta 2: de dónde sale lo que gana. `real` y los placebos en la misma métrica (Sharpe fuera de muestra). No mata nada."""
    def p_de(pl):
        if pl is None: return None
        pl = np.asarray(pl, float); pl = pl[np.isfinite(pl)]
        return round((1 + int((pl >= real).sum())) / (len(pl) + 1), 4) if len(pl) else None
    pd_, pm = p_de(placebos_direccion), p_de(placebos_momento)
    if pm is not None and pm <= Q_FUENTE: fuente = "ACIERTO"
    elif pd_ is not None and pd_ <= Q_FUENTE: fuente = "LADO"
    elif pd_ is None and pm is None: fuente = "SIN_PLACEBO"
    else: fuente = "EXPOSICION"
    out = dict(p_direccion=pd_, p_momento=pm, fuente=fuente)
    if exposicion_equivalente is not None and np.isfinite(exposicion_equivalente):
        out["exposicion_equivalente"] = round(float(exposicion_equivalente), 3)
        out["lo_simple_rinde_igual_o_mas"] = bool(exposicion_equivalente >= real)
    return out


def decidir(gana: dict, fuente: dict, *, prior_economico: bool) -> str:
    """Decisión operativa de la lectura en dos preguntas (ver docstring del módulo)."""
    e = gana.get("estado")
    if e is None:                                   # 2026-12-08: una salida cruda de pregunta_gana no tiene estado y caía en OPERAR
        raise ValueError("decidir necesita el estado de la pregunta 1: pasá la salida de leer_familia, no la de pregunta_gana")
    if e in ("TRIAJE", "SIN_DATOS") or gana.get("no_usados_para_elegir") is False: return "TRIAJE"
    if e == "NO_GANA": return "DESCARTAR"
    if e == "NO_CONCLUYENTE":
        if not prior_economico: return "DESCARTAR"
        return "FORWARD_REGLA" if fuente.get("fuente") == "ACIERTO" else "FORWARD_LO_MAS_SIMPLE"
    if fuente.get("fuente") == "ACIERTO" and not fuente.get("lo_simple_rinde_igual_o_mas", False): return "OPERAR_REGLA"
    return "OPERAR_LO_MAS_SIMPLE"
