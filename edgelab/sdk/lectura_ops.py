"""Cómo leer el resultado de una corrida, siempre igual y en una página: cuánto gana, de dónde sale, cuánto puede ser azar y qué esperar afuera.

Existe para que un resultado no quede en «dio +0,08, t 1,9»: casi siempre la pregunta útil es otra (¿es un solo mercado?, ¿son diez días?,
¿el control gana lo mismo?, ¿con esta cantidad se podía ver algo?).
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
EPOCAS = ((0, "hasta 2015"), (20160101, "2016-2019"), (20200101, "2020-2021"), (20220101, "desde 2022"))


def _mes(x: pd.Series) -> tuple[float, float, int, float]:
    """Media por día, error sumando por mes, días y t."""
    s = x.groupby(np.asarray(x.index) // 100).sum(); e = float(np.sqrt((s ** 2).sum())) / max(len(x), 1); m = float(x.mean()) if len(x) else np.nan; return m, e, len(x), m / e if e else np.nan


def esperado_afuera(neto: float, raiz: Path | None = None) -> str:
    """Qué dieron en REP y HOLDOUT las reglas ya leídas que en DESC ganaban parecido (tabla de `vecinas_y_lo_que_aguanta_20261230`)."""
    raiz = raiz or ROOT
    p = raiz / "docs/research/vecinas_y_lo_que_aguanta_20261230/REGLAS.csv"
    if not p.exists(): return ""
    t = pd.read_csv(p).dropna(subset=["afuera"]); t = t[(t.neto >= .15) == (neto >= .15)]; return f"las {len(t)} reglas ya leídas con neto {'de 0,15 o más' if neto >= .15 else 'menor que 0,15'} dieron afuera {t.afuera.mean():+.3f} de promedio, {int((t.afuera > 0).sum())} a favor"


def ganado_por_dia(d: pd.DataFrame, col: str) -> pd.Series:
    """Lo ganado por fecha: dos operaciones del mismo mercado en un día se SUMAN (se ganan o se pierden las dos) y después se promedian los mercados, que son una sola apuesta.
    Hasta el 2026-12-30 se promediaba todo y un día con dos stops contaba como uno."""
    return (d.groupby(["fecha", "mercado"])[col].sum(min_count=1).groupby("fecha").mean() if "mercado" in d else d.groupby("fecha")[col].sum(min_count=1)).sort_index()


def de_estrategia(o: pd.DataFrame) -> pd.DataFrame:
    """Las operaciones auditadas (`docs/estrategias/ID.csv.gz`) con los nombres que usa `leer`. El costo se lee, no se calcula: reconstruirlo desde U daba 0,007 donde la auditoría tiene 0,048 (K82)."""
    if falta := {"sesion", "R_bruto", "costo", "R_puntos"} - set(o): raise ValueError(f"lista de operaciones vieja, le falta {sorted(falta)}: rehacerla con python -m edgelab estrategias ID --write")
    return o.assign(fecha=o.sesion, bruto=o.R_bruto, R=o.R_bruto - o.costo)


def leer(o: pd.DataFrame, col: str = "R") -> dict[str, Any]:
    """`o`: una fila por operación con `fecha` (AAAAMMDD) y `col` neto; si están, usa `bruto`, `costo`, `clase` (EVENTO y NADA), `mercado` y `lado`.
    Todo va primero por día (`ganado_por_dia`): cuatro índices el mismo día son una apuesta, no cuatro."""
    if o.duplicated(["fecha"] + (["clase"] if "clase" in o else [])).any() and "mercado" not in o and "lado" not in o: raise ValueError("hay varias operaciones por fecha: hace falta la columna mercado (o lado) para no contarlas como días distintos")
    a = o[o.clase == "EVENTO"] if "clase" in o else o; a = a[a[col].notna()]
    if a.empty: raise ValueError("sin operaciones")
    dia = lambda d, c=col: ganado_por_dia(d, c); x = dia(a); m, e, n, t = _mes(x); meses = max(len(np.unique(np.asarray(x.index) // 100)), 1); r = dict(neto=m, error=e, dias=n, ops=len(a), t=t, dias_mes=n / meses, minimo_visible=2.5 * e, sin_diez=float(x.sort_values().iloc[:-10].mean()) if n > 30 else np.nan)
    if {"bruto", "costo"} <= set(a): r["bruto_sobre_costo"] = float(a.bruto.mean() / a.costo.mean()) if a.costo.mean() else np.inf
    r["partes"] = {"época": {k: _mes(x[(x.index >= d) & (x.index < h)]) for (d, k), h in zip(EPOCAS, [v[0] for v in EPOCAS[1:]] + [99999999])}} | {c: {str(k): _mes(dia(g)) for k, g in a.groupby(c)} for c in ("mercado", "lado") if c in a and a[c].nunique() > 1}
    if "clase" in o and (o.clase == "NADA").any(): cm, ce, cn, _ = _mes(dia(o[(o.clase == "NADA") & o[col].notna()])); r |= dict(control=cm, contra_control=(m - cm) / np.hypot(e, ce))
    r["lectura"] = _lectura(r); return r


def _lectura(r: dict[str, Any]) -> list[str]:
    q = []
    if r.get("bruto_sobre_costo", 9) < 1: q.append("el bruto no cubre el costo: se corta acá, no se le buscan filtros")
    elif r["t"] >= 2: q.append("gana neto y no parece ruido, si es la única variante que se miró; si salió de una grilla, comparar contra la mejor al azar")
    elif r["neto"] > 0: q.append(f"gana, pero con esta cantidad sólo se distingue del azar algo de {r['minimo_visible']:.3f} o más: no es ni un sí ni un no")
    else: q.append(f"no gana; con esta cantidad se habría visto una ventaja de {r['minimo_visible']:.3f} o más")
    if "control" in r and r["neto"] > 0 and r["contra_control"] < 1: q.append("el control gana casi lo mismo: lo que paga es estar adentro a esa hora, no la señal")
    if np.isfinite(r["sin_diez"]) and r["neto"] > 0 > r["sin_diez"]: q.append("sin sus diez mejores días pierde: depende de encontrarlos")
    for c, p in r["partes"].items():
        p = {k: v for k, v in p.items() if v[2] >= 20}; gana = [k for k, v in p.items() if v[0] > 0]
        if r["neto"] > 0 and len(p) > 1 and len(gana) == 1: q.append(f"sale de un solo lugar ({c}: {gana[0]}); decir por qué ahí antes de seguir")
    u = r["partes"]["época"]["desde 2022"]
    if r["neto"] > 0 and u[2] >= 20 and u[0] <= 0: q.append("desde 2022 no gana")
    return q


def texto(r: dict[str, Any], raiz: Path | None = None) -> str:
    raiz = raiz or ROOT
    f = lambda v: f"{v[0]:+.3f} ({v[2]} días, t {v[3]:+.1f})" if v[2] else "sin días"; md = [f"Neto {r['neto']:+.3f} por día con operación ± {r['error']:.3f}, t por mes {r['t']:+.1f}; {r['dias']} días, {r['ops']} operaciones, {r['dias_mes']:.1f} días por mes activo; sin los 10 mejores {r['sin_diez']:+.3f}"]
    if "bruto_sobre_costo" in r: md.append(f"Bruto sobre costo {r['bruto_sobre_costo']:.1f}")
    if "control" in r: md.append(f"Control {r['control']:+.3f}; la señal lo supera por {r['contra_control']:+.1f} errores")
    md += [f"Por {c}: " + "; ".join(f"{k} {f(v)}" for k, v in p.items()) for c, p in r["partes"].items()]; md += ["Lectura:"] + [f"  - {x}" for x in r["lectura"]]
    return "\n".join(md + ([f"  - afuera: {s}"] if r["neto"] > 0 and (s := esperado_afuera(r["neto"], raiz)) else []) + ["Al escribir EXPLORACION.md: Pregunta 1 (¿gana neto?), Pregunta 2 (¿de dónde sale?), cuántas variantes y qué cambia en el próximo planteo."])
