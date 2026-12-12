"""Uso de la cartera débil en el generador y en el forward (integración de `cartera_debil`, 2026-12-12).

Veredicto INTEGRAR de `docs/research/cartera_debil_20261212/RESULTADO_R2.md` (familia CARTERA_DEBIL, 6 pruebas): en el banco plantado,
decidir por valor esperado neto con el prior del asignador le gana a operar al azar con la misma exposición y a confirmar, y el freno es
obligatorio porque en un mundo de ideas que no pagan fricción la regla expone la mitad del capital con valor esperado 0.

Generador
  `elegibles`       qué candidatas del asignador (`presupuesto.ordenar`) pueden ir a la cartera débil: todas menos COSTO_ALTO. SUBIR_N
                    y BAJA_PRIOR ya no se descartan: se miden igual (pre-registradas y contadas como cualquier campaña) y el prior decide.
  `armar_cartera`   con las operaciones netas de cada candidata medida en su muestra de desarrollo (DESC+REP de una idea prefijada; nunca
                    HOLDOUT, EMBARGO ni TERMINAL), π = `presupuesto.prior(c)` por candidata y la regla medida (`cartera_debil.decision`):
                    P(real), E[μ], peso y las cotas del freno, congeladas antes del forward.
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


def armar_cartera(medidas: list[Medida], deflactor: float | None = None, n_min: int = 30) -> list[dict]:
    """La regla medida en el banco, con π por candidata. Devuelve una fila por medida, en el mismo orden."""
    if not medidas:
        return []
    S, N = _matrices(medidas)
    m, se, n = C.media_y_error(S, N)
    fric = np.array([abs(float(md.fric)) for md in medidas])
    pi = np.array([P.prior(md.candidata, deflactor) for md in medidas])
    s2 = np.array([np.var(md.x, ddof=1) if len(md.x) > 1 else 1.0 for md in medidas])
    dec = C.decision(m, se, n, fric, pi, s2, S, n_min=n_min)
    filas = []
    for i, md in enumerate(medidas):
        piso, techo = C.cotas(md.x)
        filas.append(dict(id=md.candidata.id, tipo=md.candidata.tipo, pi=round(float(pi[i]), 4), n=int(n[i]),
                          media_muestra=float(m[i]), p_real=float(dec["post"]["p_real"][i]), media_post=float(dec["post"]["media"][i]),
                          peso=float(dec["pesos"][i]), opera=bool(dec["opera"][i]), piso=piso, techo=techo))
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


def congelar(filas: list[dict], celdas: dict[str, dict], path: Path = CARTERA_FWD, creada: str = "") -> dict:
    """Congela la cartera para el forward. `celdas[id]` = dict(preregistro=..., modulo=..., funcion=...): `funcion(F, desde, hasta)`
    devuelve las operaciones netas del forward de la celda, en orden, en R (misma unidad que la muestra de `armar_cartera`).
    Sólo entran las filas que operan; cada una necesita su entrada en `celdas`. No reescribe un archivo existente."""
    path = Path(path)
    if path.exists():
        raise FileExistsError(f"{path} ya existe: la cartera débil se congela una vez antes del forward")
    sel = [f for f in filas if f["opera"]]
    falta = [f["id"] for f in sel if not {"preregistro", "modulo", "funcion"} <= set(celdas.get(f["id"], {}))]
    if falta:
        raise ValueError(f"celdas sin preregistro, modulo o funcion: {falta}")
    out = dict(creada=creada, regla="edgelab/generador_prior/cartera_debil.py (RESULTADO_R2: INTEGRAR)",
               celdas=[dict(id=f["id"], peso=f["peso"], piso=f["piso"], techo=f["techo"], p_real=f["p_real"], pi=f["pi"],
                            **{k: celdas[f["id"]][k] for k in ("preregistro", "modulo", "funcion")}) for f in sel])
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    return out
