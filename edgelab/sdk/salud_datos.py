"""¿Están sanos los datos? Velas, reloj y cambios de contrato de los futuros; fechas y huecos de las series diarias. `python -m edgelab datos --revisar` corre todo y anota la fecha.

El cambio de contrato se busca de dos maneras: el que cae en la apertura de la sesión (K68: se marca y se excluye) y el que se esconde ADENTRO de la sesión, que ningún control veía hasta que
apareció en 6J y NKD: un salto de un minuto que en las semanas de cambio cae siempre a la misma hora y en las demás no."""
# K68: excluye — éste es el control.
from __future__ import annotations

import datetime as dt
import gc
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any, Callable

import numpy as np
import pandas as pd

from edgelab.metasimu.roll_nt8 import CALENDARIO
from edgelab.sdk import noticias_en_regla as NE
from edgelab.sdk import senales as Q

ROOT = Path(__file__).resolve().parents[2]
RUTA = ROOT / "config" / "salud_datos.json"
APERTURA = 15          # minutos desde las 18:00 en que el libro recién se arma: ahí el salto más grande cae siempre, haya cambio o no


CONOCIDAS = {("ZB", 20131223): "una vela a las 02:36 con un precio suelto", ("6J", 20160624): "noche del voto del Brexit: el salto fue real"}          # vistas a mano, sin efecto
RELOJES_DE_DATOS = (510, 600, 840)


def hora(m: int) -> str: return f"{m % 1440 // 60:02d}:{m % 60:02d}"


def cambio_escondido(M: Q.Mercado, junta: int = 2) -> dict[str, Any]:
    """La hora a la que más se repite el salto más grande de cada semana de cambio, qué parte de los cambios cae ahí y qué parte de los otros meses. `escondido` si es más del 12 % y el triple."""
    meses, (d0, d1) = CALENDARIO[M.sym]; C = pd.DataFrame(M.C).ffill(axis=1).to_numpy(); g = np.abs(M.O[:, 1 + APERTURA:] - C[:, APERTURA:-1]); at = np.nanmedian(np.where(M.H > M.L, M.H - M.L, np.nan), axis=1)[:, None]; g = np.where(np.isfinite(g), g / at, 0.)
    for m in RELOJES_DE_DATOS: g[NE.fino(M.ses, m), m - Q.M0 - 1 - APERTURA:m - Q.M0 + 1 - APERTURA] = 0.          # el salto por una noticia no es un cambio de contrato
    f = pd.to_datetime(M.ses.astype(str)); v = np.asarray(f.month.isin(meses) & (f.day >= d0) & (f.day <= d1)); mes = np.asarray(f.year * 100 + f.month); P: dict[bool, np.ndarray] = {}
    for k in (True, False): P[k] = np.array([int(g[(v == k) & (mes == c)].max(0).argmax()) + 1 + APERTURA + Q.M0 for c in np.unique(mes[v == k])], int)
    if len(P[True]) < 8: return dict(cambios=len(P[True]), hora="", parte=0., otras=0., escondido=False)
    parte = lambda x, m: float((np.abs(x - m) <= junta).mean()) if len(x) else 0.; m = max(np.unique(P[True]), key=lambda z: parte(P[True], z) - parte(P[False], z)); a, b = parte(P[True], m), parte(P[False], m)
    return dict(cambios=len(P[True]), hora=hora(int(m)), parte=round(a, 2), otras=round(b, 2), escondido=bool(a > .12 and a > 3 * b))


def cambios_sin_marca(M: Q.Mercado) -> int:
    """Semanas de cambio enteras en los datos en que no se marcó ningún salto: o el contrato nuevo abrió casi al mismo precio o falta la marca. Se informa con el salto más grande que pudo pasar."""
    meses, (d0, d1) = CALENDARIO[M.sym]; f = pd.to_datetime(M.ses.astype(str)); v = np.asarray(f.month.isin(meses) & (f.day >= d0) & (f.day <= d1)); mes = np.asarray(f.year * 100 + f.month); return int(sum(not M.empalme[v & (mes == c)].any() for c in np.unique(mes[v])))


def futuro(sym: str, M: Q.Mercado | None = None) -> dict[str, Any]:
    from edgelab.sdk.piezas import revisar_datos
    M = M or Q.cargar(sym); r = revisar_datos(M); c = cambio_escondido(M); mal = [x for x in r["fallas"] if not any(M.sym == a and str(b) in x for a, b in CONOCIDAS)]
    if c["escondido"]: mal.append(f"cambio de contrato escondido a las {c['hora']}: ahí cae el {c['parte']:.0%} de los saltos de las semanas de cambio y el {c['otras']:.0%} de las otras")
    if (n := int((pd.to_datetime(M.ses.astype(str)).dayofweek >= 5).sum())): mal.append(f"{n} sesiones de sábado o domingo (K84)")
    if M.ses.max() >= 20261001: mal.append("trae sesiones selladas")
    k = dict(que=sym, sesiones=r["sesiones"], desde=r["desde"], hasta=r["hasta"], cambios_marcados=r["empalmes"], semanas_de_cambio=c["cambios"], sin_marca=cambios_sin_marca(M), cortas=r["sesiones_cortas"], fallas=mal); del M; gc.collect(); return k


def serie(nombre: str, leer: Callable[[], pd.DataFrame | pd.Series], hueco: int) -> dict[str, Any]:
    """Una serie diaria: fechas en orden, sin repetir, sin huecos de más de `hueco` días y sin nada sellado."""
    try: d = leer()
    except (FileNotFoundError, OSError) as x: return dict(que=nombre, falta=str(getattr(x, "filename", None) or x)[-80:], fallas=[])
    i = pd.DatetimeIndex(pd.to_datetime(d.index.astype(str) if d.index.dtype.kind in "iu" else d.index)).tz_localize(None); mal = []
    if not i.is_monotonic_increasing: mal.append("fechas desordenadas")
    if i.has_duplicates: mal.append(f"{int(i.duplicated().sum())} fechas repetidas")
    if len(i) and i.max() >= pd.Timestamp("2026-10-01"): mal.append(f"llega al {i.max().date()}: hay datos sellados")
    s = np.diff(i.sort_values().to_numpy()).astype("timedelta64[D]").astype(int); g = int(s.max()) if len(s) else 0
    if g > hueco: mal.append(f"hueco de {g} días desde el {i.sort_values()[int(s.argmax())].date()}")
    return dict(que=nombre, sesiones=len(i), desde=int(i.min().strftime("%Y%m%d")), hasta=int(i.max().strftime("%Y%m%d")), fallas=mal)


def series() -> list[tuple[str, Callable[[], pd.DataFrame | pd.Series], int]]:
    """Las series diarias que usan las piezas, con el hueco más largo que es normal en cada una."""
    return [("cboe_vol_11_diario", Q._cboe, 6), ("curva del VIX", Q._curva_vix, 21)          # marzo de 2006
            , ("opciones_qqq_publico", Q._opciones_diarias, 6)]


def revisar(procesos: int = 2, mercados: tuple[str, ...] = Q.FUTUROS_16) -> dict[str, Any]:
    with ProcessPoolExecutor(procesos) as ex: F = list(ex.map(futuro, mercados))
    return dict(fecha=dt.date.today().isoformat(), futuros=F, series=[serie(*x) for x in series()])


def texto(R: dict[str, Any]) -> str:
    L = [f"Último control: {R['fecha']} (`python -m edgelab datos --revisar`). Sesiones de DESC."]
    for x in R["futuros"]: L.append(f"  {x['que']:<4} {x['sesiones']} sesiones {x['desde']}–{x['hasta']}; {x['cambios_marcados']} sesiones marcadas por cambio de contrato en {x['semanas_de_cambio']} cambios ({x['sin_marca']} sin marca); " + ("; ".join(x["fallas"]) or "sin fallas"))
    for x in R["series"]: L.append(f"  {x['que']}: " + (f"no está en esta máquina ({x['falta']})" if "falta" in x else f"{x['sesiones']} días {x['desde']}–{x['hasta']}; " + ("; ".join(x["fallas"]) or "sin fallas")))
    return "\n".join(L)


def resumen(R: dict[str, Any]) -> str:
    """Una línea para el panorama."""
    m = [x for x in R["futuros"] + R["series"] if x["fallas"]]; return f"Sanidad ({R['fecha']}): {len(R['futuros'])} futuros revisados (velas, reloj, cambio de contrato marcado y escondido). " + ("Con falla: " + "; ".join(f"{x['que']}: {', '.join(x['fallas'])}" for x in m) + "." if m else "Sin fallas.")


def guardar(R: dict[str, Any], ruta: Path | None = None) -> None: (ruta or RUTA).write_text(json.dumps(R, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
