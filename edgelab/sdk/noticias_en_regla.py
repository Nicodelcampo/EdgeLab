"""¿Cuándo pisa una noticia esta regla, y cuánto más caro sale ese minuto?

Medido con ticks de ES y NQ y la punta de cada minuto en otros siete futuros (`docs/research/motivos_datos_y_noticias_20261230`): el libro se afina un minuto antes del dato y vuelve a lo normal
unos cinco minutos después. El costo de siempre no lo cubre. Se usa de tres formas: `pisa` lo informa en cada tanda, y en la ficha `"noticias": "evitar"` saltea los días en que la hora prevista de
entrar o salir cae en esos minutos, y `"noticias": "afuera"` los días con un dato mientras estaría abierta (lo que pide Lucid fondeada). Todo se sabe de antemano: el calendario se publica antes."""
# K68: excluye — no lee precios.
# K61: sólo la hora prevista, nunca la hora en que saltó un stop.
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

import numpy as np

from edgelab import costos, noticias

ROOT = Path(__file__).resolve().parents[2]
MODOS = (None, "evitar", "afuera")
ANTES, DESPUES = 1, 5          # minutos en que el libro está fino
REGLA = 2                      # minutos alrededor del dato en que una cuenta puede exigir no estar abierto


@lru_cache(maxsize=2)
def minutos(impactos: tuple[str, ...] = ("tier1",)) -> dict[int, tuple[int, ...]]:
    """Sesión → minutos (hora de Nueva York desde la medianoche; las 18:00 de la víspera son −360) en que sale un dato."""
    t = noticias.cargar(); t = t[t.impacto.isin(impactos)].ts_utc.dt.tz_convert("America/New_York").drop_duplicates(); D: dict[int, list[int]] = {}
    for x in t:
        m = x.hour * 60 + x.minute; d = x + np.timedelta64(1, "D") if m >= 1080 else x; D.setdefault(int(d.strftime("%Y%m%d")), []).append(m - 1440 if m >= 1080 else m)
    return {k: tuple(sorted(v)) for k, v in D.items()}


def cubre(ses: Any) -> np.ndarray:
    """Sesiones en que hay calendario: antes de 2008 no se sabe si hubo dato."""
    a, b = (int(x.strftime("%Y%m%d")) for x in (noticias.COBERTURA_DESDE, noticias.COBERTURA_HASTA)); s = np.asarray(ses); return (s >= a) & (s < b)


def _toca(ses: Any, a: int, b: int) -> np.ndarray:
    """¿Sale un dato entre los minutos `a` y `b`, incluidos?"""
    D = minutos(); return np.array([any(a <= m <= b for m in D.get(int(s), ())) for s in np.asarray(ses)], bool)


def previstas(f: dict[str, Any]) -> tuple[int | None, int, int]:
    """(minuto de entrada si se conoce, comienzo y final de la ventana). Con disparador o límite la entrada la decide el mercado."""
    from edgelab.sdk.senales import minuto
    a, b = map(minuto, f["ventana"]); return (None if f.get("entrada") else a + int(f.get("espera") or 0)), a, b


def fino(ses: Any, m: int | None) -> np.ndarray:
    """¿Operar en el minuto `m` cae entre uno antes y cinco después de un dato?"""
    return np.zeros(len(np.asarray(ses)), bool) if m is None else _toca(ses, m - DESPUES, m + ANTES)


def saltea(f: dict[str, Any], ses: Any) -> np.ndarray:
    """Sesiones que la ficha no opera por su opción `noticias`. Sin calendario (antes de 2008) no se saltea."""
    e, a, b = previstas(f)
    return np.zeros(len(np.asarray(ses)), bool) if not f.get("noticias") else _toca(ses, a - REGLA, b + REGLA) if f["noticias"] == "afuera" else fino(ses, e) | fino(ses, b)


@lru_cache(maxsize=1)
def _tabla() -> dict[str, dict[str, float]]: return json.loads((ROOT / "config" / "costos" / "spread_en_noticias.json").read_text(encoding="utf-8"))["veces"]


def recargo_usd(contrato: str, d: int) -> float | None:
    """Dólares de más por contrato y por punta al operar `d` minutos después del dato (−1 a 5): medio spread por lo que se ensancha. None si ese mercado no se midió.
    No incluye el deslizamiento, que en el minuto del dato triplica al normal y va para cualquiera de los dos lados."""
    from edgelab.sdk.senales import MICRO
    T = _tabla(); grande = next((k for k in T if MICRO.get(k) == contrato), contrato); t = T.get(grande)
    if t is None: return None
    v = t.get("-1" if d < 0 else "0" if d == 0 else "1 a 2" if d <= 2 else "3 a 5", 1.) if -ANTES <= d <= DESPUES else 1.
    return max(0., v - 1) * costos.spread_ticks(contrato) / 2 * costos.tick_value_usd(contrato)


def pisa(f: dict[str, Any], ses: Any, contratos: tuple[str, ...] = ()) -> dict[str, Any]:
    """De las sesiones operadas: en qué parte se entra o sale con el libro fino, en qué parte sale un dato con la posición abierta y cuántos dólares de más cuesta, en promedio por operación."""
    s = np.asarray(ses); s = s[cubre(s)]
    if not len(s) or f.get("salida_dias") or f.get("zona"): return {}
    e, a, b = previstas(f); D = minutos(); extra = []
    for c in contratos:
        v = [recargo_usd(c, d) for d in range(-ANTES, DESPUES + 1)]
        if v[0] is not None: extra.append(float(np.mean([max((v[m - x + ANTES] for x in D.get(int(k), ()) if -ANTES <= m - x <= DESPUES), default=0.) for k in s for m in (e, b) if m is not None]) * (2 if e is not None else 1)))
    return dict(libro_fino=round(float((fino(s, e) | fino(s, b)).mean()), 3), abierta_en_dato=round(float(_toca(s, a - REGLA, b + REGLA).mean()), 3), recargo_usd=round(float(np.mean(extra)), 2) if extra else None)


def frase(x: dict[str, Any]) -> str:
    """Lo que hay que saber en una línea, o nada."""
    if not x: return ""
    r = [f"entra o sale con el libro fino por una noticia el {x['libro_fino']:.0%} de los días" + (f" (cuesta {x['recargo_usd']:.2f} USD más por operación, en promedio)" if x["recargo_usd"] else "")] if x["libro_fino"] >= .02 else []
    return "; ".join(r + ([f"está abierta cuando sale un dato el {x['abierta_en_dato']:.0%} de los días: no va así en cuentas que obligan a estar afuera"] if x["abierta_en_dato"] >= .02 else []))
