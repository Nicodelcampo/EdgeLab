"""Uso de la cartera débil en el generador y en el forward (integración de `cartera_debil`, 2026-12-12).

Veredicto INTEGRAR de `docs/research/cartera_debil_20261212/RESULTADO_R2.md` (familia CARTERA_DEBIL, 6 pruebas): en el banco plantado,
decidir por valor esperado neto con el prior del asignador le gana a operar al azar con la misma exposición y a confirmar, y el freno es
obligatorio porque en un mundo de ideas que no pagan fricción la regla expone la mitad del capital con valor esperado 0.

Generador
  `elegibles`       qué candidatas del asignador (`presupuesto.ordenar`) pueden ir a la cartera débil: todas menos COSTO_ALTO. SUBIR_N
                    y BAJA_PRIOR ya no se descartan: se miden igual (pre-registradas y contadas como cualquier campaña) y el prior decide.
  `armar_cartera`   con las operaciones netas de cada candidata medida en su muestra de desarrollo (DESC+REP de una idea prefijada; nunca
                    HOLDOUT, EMBARGO ni TERMINAL), la regla por tamaño de tanda (`cartera_debil.regla_por_tanda`, RESULTADO_R5/R6):
                    con menos de 40 ideas, BAYES con el prior aprendido de la tanda; con 40 o más, confirmar con toda la muestra (BH q
                    0,10 sobre la tanda, ≥ 4/5 bloques, ≥ 30 sesiones, Kelly con π = 1). Después, el tope de riesgo total
                    (`cartera_debil.tope_riesgo`): achica toda la cartera para que la caída prevista con 95 % no pase de `dd_max_r` de
                    `config/cartera/cartera.json`. Devuelve P(real), E[μ], peso, escala del tope y las cotas del freno, congeladas
                    antes del forward.
  `congelar`        escribe las celdas que operan (peso, cotas, pre-registro y la función que produce sus operaciones del forward) en
                    `docs/research/forward_eproceso_20261211/CARTERA_DEBIL.json`; se niega a reescribirlo (se congela antes del forward).
Forward
  `vigilar_celda`   el freno medido (`cartera_debil.corte_freno`) sobre las operaciones netas del forward de una celda, con las cotas
                    congeladas: OPERA o SUSPENDER_FUTILIDAD / SUSPENDER_DRAWDOWN / LIMITE_VIOLADO y desde qué operación.

Lo que NO cambia: la cartera débil es una categoría de operación aparte. No promueve nada a «soportado estadísticamente», no reemplaza la
confirmación de la cadena (que queda como información) y no relaja el tope por celda ni Σ pesos ≤ 1. Sólo numpy.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from edgelab.generador_prior import cartera_debil as C
from edgelab.generador_prior import presupuesto as P

NO_ELEGIBLE = ("COSTO_ALTO",)
CARTERA_FWD = Path(__file__).resolve().parents[2] / "docs/research/forward_eproceso_20261211/CARTERA_DEBIL.json"
CONFIG_CARTERA = Path(__file__).resolve().parents[2] / "config/cartera/cartera.json"


def dd_max_config(path: Path | None = None) -> float:
    """Límite de caída de la cartera en R (`reglas.dd_max_r`, decisión humana); `cartera_debil.DD_MAX_R` si no está."""
    path = CONFIG_CARTERA if path is None else path
    try:
        return float(json.loads(Path(path).read_text(encoding="utf-8"))["reglas"]["dd_max_r"])
    except (OSError, KeyError, ValueError, TypeError):
        return C.DD_MAX_R


def _sesiones(medidas: list["Medida"]) -> int:
    """Sesiones hábiles de la muestra (del primer al último día con operaciones de la tanda), contando las que nadie operó."""
    dias = np.concatenate([np.asarray(m.dia, np.int64) for m in medidas]) if medidas else np.zeros(0, np.int64)
    if not len(dias):
        return 1
    f = lambda d: np.datetime64(f"{d // 10000:04d}-{d // 100 % 100:02d}-{d % 100:02d}", "D")
    try:
        hab = int(np.busday_count(f(int(dias.min())), f(int(dias.max())) + np.timedelta64(1, "D")))
    except ValueError:            # días que no son fechas AAAAMMDD válidas: sólo las sesiones con operaciones
        hab = 0
    return max(hab, len(np.unique(dias)))


@dataclass
class Medida:
    candidata: P.Candidata
    x: np.ndarray            # R neto por operación (fricción ya descontada), en orden, en la muestra de desarrollo
    dia: np.ndarray          # día de cada operación (AAAAMMDD, int): agrupa el error y alinea la correlación entre celdas
    fric: float              # fricción ida y vuelta por operación, en R (lo que rinde una idea sin ventaja)


def elegibles(cands: list[P.Candidata], deflactor: float | None = None) -> list[P.Candidata]:
    """Candidatas que pueden medirse para la cartera débil: todas las del asignador salvo NO_ELEGIBLE (bruto < 2 × costo)."""
    for c in cands:
        if not c.calc:
            P.evaluar(c, deflactor)
    return [c for c in cands if c.calc["decision"] not in NO_ELEGIBLE]


def _matrices(medidas: list[Medida]):
    dias = np.unique(np.concatenate([np.asarray(m.dia, np.int64) for m in medidas])) if medidas else np.zeros(0, np.int64)
    S = np.zeros((len(medidas), len(dias))); N = np.zeros_like(S)
    for i, m in enumerate(medidas):
        x = np.asarray(m.x, float); d = np.asarray(m.dia, np.int64)
        if len(x) != len(d):
            raise ValueError(f"{m.candidata.id}: x y dia de distinto largo")
        if len(x):
            k = np.searchsorted(dias, d)
            S[i] = np.bincount(k, weights=x, minlength=len(dias)); N[i] = np.bincount(k, minlength=len(dias))
    return S, N


def armar_cartera(medidas: list[Medida], deflactor: float | None = None, n_min: int = 30, dd_max: float | None = None,
                  horizonte: int = C.HORIZONTE_SESIONES) -> list[dict]:
    """La regla final medida en el banco (RESULTADO_R6 y R7): regla por tamaño de tanda y tope de riesgo total con holgura. Una fila
    por medida, en el mismo orden. `pi_tipo` (el prior del asignador por tipo) queda como información: la decisión usa el π aprendido de la tanda.
    `deflactor` sólo afecta a `pi_tipo`. `horizonte`: sesiones del forward para las que vale el tope (por defecto, las del banco)."""
    if not medidas:
        return []
    S, N = _matrices(medidas)
    m, se, n = C.media_y_error(S, N)
    fric = np.array([abs(float(md.fric)) for md in medidas])
    s2 = np.array([np.var(md.x, ddof=1) if len(md.x) > 1 else 1.0 for md in medidas])
    k = len(medidas)
    regla = C.regla_por_tanda(k)
    pi = C.pi_aprendido(m, se, fric, n, n_min)
    dec = C.decision(m, se, n, fric, pi, s2, S, n_min=n_min)
    conf = C.confirma(m, se, S, N, n_min=n_min)
    w0 = dec["pesos"] if regla == "BAYES_APRENDIDO" else C.pesos_confirma(m, se, fric, s2, S, N)
    w, esc = C.tope_riesgo(w0, S, sesiones=_sesiones(medidas), dd_max=dd_max_config() if dd_max is None else dd_max,
                           horizonte=horizonte, tanda=k)
    filas = []
    for i, md in enumerate(medidas):
        piso, techo = C.cotas(md.x)
        filas.append(dict(id=md.candidata.id, tipo=md.candidata.tipo, regla=regla, pi=round(float(pi), 4),
                          pi_tipo=round(float(P.prior(md.candidata, deflactor)), 4), n=int(n[i]), media_muestra=float(m[i]),
                          p_real=float(dec["post"]["p_real"][i]), media_post=float(dec["post"]["media"][i]), confirma=bool(conf[i]),
                          peso_sin_tope=float(w0[i]), escala_tope=esc, peso=float(w[i]), opera=bool(w[i] > 0), piso=piso, techo=techo))
    return filas


def vigilar_celda(x_forward: np.ndarray, piso: float, techo: float) -> dict:
    """Freno de una celda sobre sus operaciones netas del forward, en orden. `piso` y `techo` son los de `armar_cartera` (congelados).
    No publica el valor que rompió una cota (es un retorno del forward)."""
    x = np.asarray(x_forward, float)
    k, motivo = C.corte_freno(x, piso, techo)
    xs = x[:k]
    e = C.e_futilidad(np.clip(xs, piso, techo), piso, techo) if len(xs) else np.zeros(0)
    eq = np.cumsum(xs)
    dd = float((np.maximum.accumulate(np.maximum(eq, 0)) - eq).max()) if len(eq) else 0.0
    return dict(n=int(len(x)), operadas=int(k), estado=motivo or "OPERA", e_futilidad=float(e[-1]) if len(e) else 1.0,
                drawdown=dd, R_total=float(xs.sum()))


def congelar(filas: list[dict], celdas: dict[str, dict], path: Path | None = None, creada: str = "") -> dict:
    """Congela la cartera para el forward. `celdas[id]` = dict(preregistro=..., modulo=..., funcion=...): `funcion(F, desde, hasta)`
    devuelve las operaciones netas del forward de la celda, en orden, en R (misma unidad que la muestra de `armar_cartera`).
    Sólo entran las filas que operan; cada una necesita su entrada en `celdas`. No reescribe un archivo existente."""
    path = CARTERA_FWD if path is None else path
    path = Path(path)
    if path.exists():
        raise FileExistsError(f"{path} ya existe: la cartera débil se congela una vez antes del forward")
    sel = [f for f in filas if f["opera"]]
    falta = [f["id"] for f in sel if not {"preregistro", "modulo", "funcion"} <= set(celdas.get(f["id"], {}))]
    if falta:
        raise ValueError(f"celdas sin preregistro, modulo o funcion: {falta}")
    reglas = sorted({f.get("regla", "BAYES") for f in sel})
    out = dict(creada=creada, regla="edgelab/generador_prior/cartera_debil.py (RESULTADO_R6 y R7: regla por tanda con tope de riesgo, holgura 1,44)",
               regla_tanda=reglas[0] if len(reglas) == 1 else reglas,
               celdas=[dict(id=f["id"], peso=f["peso"], piso=f["piso"], techo=f["techo"], p_real=f["p_real"], pi=f["pi"],
                            **{k: celdas[f["id"]][k] for k in ("preregistro", "modulo", "funcion")}) for f in sel])
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    return out
