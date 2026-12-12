"""Lectores de operaciones del forward para las celdas de la cartera débil del lote 7 (ideas baratas T1, 2026-12-12).

`cartera_debil_uso.congelar` exige, por celda, `funcion(F, desde, hasta)` que devuelva las operaciones netas del forward en R, en orden y
en la misma unidad que la muestra con la que se armó la cartera (`docs/research/ideas_baratas_20261212/RESULTADO_LOTE7_REP.md`).
Las reglas son las de `tools/kaggle_ideas_baratas_desc_20261212.py` sin cambios (un test compara este módulo contra ese texto):

- IBS (ES, RTY): compra a las 15:55 NY si IBS 09:30-15:55 < 0,10; vende a las 15:55 del primer día con IBS > 0,5, tope 10 sesiones.
- TEMPORADA_RESULTADOS (RTY): semana de lunes (apertura CME) a viernes (16:00 NY) comprada si el lunes cae 10 a 45 días corridos
  después del cierre de trimestre.
- R = movimiento / ATR20 conocido al abrir la sesión de entrada; fricción canónica de `edgelab.costos` (estimados declarados K33).
- K68: no se opera ninguna ventana con un cambio de contrato en alguna de sus sesiones.

Fuente: `F.m1_futuro(simbolo)` → velas M1 con marca de cierre en hora de NY (índice sin zona), columnas o, h, l, c y `contrato`.
El empalme sale del cambio de contrato entre sesiones (salto = apertura nueva − cierre previo), no de la heurística de `roll_nt8`,
porque el diario del forward trae el contrato de cada tick. Si `F` no tiene esa fuente, la función lo dice y el forward anota la celda
como ERROR_DATOS sin tocar al resto. Las primeras ~15 sesiones del forward no operan: el ATR20 se calienta con sus propias sesiones.

Una operación cuenta cuando ya cerró al día `hasta`: una IBS abierta sin salida todavía corta la lista ahí (las que vendrían después
dependen de cuándo cierre), y la semana en curso de TEMPORADA entra recién cuando terminó. Así una fila publicada no cambia después.
"""
from __future__ import annotations

import datetime as dt

import numpy as np
import pandas as pd

from edgelab.research import catalogo_condiciones as CC

IBS_TOPE = 10
UMBRAL_ENTRA, UMBRAL_SALE = 0.10, 0.5
PREREGISTRO = "docs/research/ideas_baratas_20261212/PREREGISTRO.md"
CELDAS = {"IBS__ES": ("IBS", "ES"), "IBS__RTY": ("IBS", "RTY"), "TEMPORADA_RESULTADOS__RTY": ("TEMPORADA_RESULTADOS", "RTY")}


def friccion(simbolo: str) -> dict:
    """Fricción por viaje en puntos, base y adversa, la misma que usó el lote 6/7."""
    from edgelab import costos
    from edgelab.generador_prior import ideas_baratas_t1
    with costos.estimados_permitidos(ideas_baratas_t1.MOTIVO_K33):
        return {"base": round(costos.friccion_rt_puntos(simbolo), 8), "adverso": round(costos.friccion_rt_puntos(simbolo, "adverso"), 8)}


def saltos_por_contrato(M: pd.DataFrame) -> dict:
    """{fecha operativa: salto} en cada sesión cuyo contrato difiere del de la sesión previa (apertura nueva − cierre previo)."""
    f = CC.fecha_operativa(pd.DatetimeIndex(M.index))
    D = pd.DataFrame(dict(f=f, o=M["o"].to_numpy(float), c=M["c"].to_numpy(float), k=M["contrato"].astype(str).to_numpy()))
    g = D.groupby("f", sort=True).agg(o=("o", "first"), c=("c", "last"), k=("k", "last"), k0=("k", "first"))
    if (g["k"] != g["k0"]).any():
        raise ValueError("una sesión mezcla contratos: el diario del forward trae uno por sesión")
    cambio = g["k"].to_numpy()[1:] != g["k"].to_numpy()[:-1]
    fe, o, c = g.index.to_numpy(), g["o"].to_numpy(float), g["c"].to_numpy(float)
    return {int(fe[i + 1]): float(o[i + 1] - c[i]) for i in np.flatnonzero(cambio)}


def sesiones(M: pd.DataFrame, saltos: dict | None = None) -> tuple[pd.DataFrame, pd.DataFrame]:
    """(S, T): resumen por sesión de `catalogo_condiciones` y, para IBS, precio de las 15:55 y rango 09:31-15:55, con el mismo ajuste."""
    S = CC.resumen_sesiones(M, saltos)
    idx = pd.DatetimeIndex(M.index); mi = idx.hour * 60 + idx.minute
    D = pd.DataFrame(dict(f=CC.fecha_operativa(idx), h=M["h"].to_numpy(float), l=M["l"].to_numpy(float), c=M["c"].to_numpy(float),
                          m=np.asarray(mi)))
    D = D[(D["m"] > 9 * 60 + 30) & (D["m"] <= 15 * 60 + 55)]
    g = D.groupby("f")
    T = pd.DataFrame(dict(p1555=g["c"].last(), rh=g["h"].max(), rl=g["l"].min())).reindex(S.index)
    off = (S["c"] - S["c_crudo"]).to_numpy(float)
    for k in T.columns:
        T[k] = T[k].to_numpy(float) + off
    return S, T


def atr_previo(S: pd.DataFrame) -> np.ndarray:
    h, l, c = (S[k].to_numpy(float) for k in ("h", "l", "c"))
    cp = CC._previo(c); ok = S["contigua"].to_numpy(bool) & np.isfinite(cp)
    tr = np.where(ok, np.maximum(h, cp) - np.minimum(l, cp), h - l)
    return CC._previo(pd.Series(tr).rolling(CC.VENTANA_ATR, min_periods=15).mean().to_numpy())


class _Ventana:
    def __init__(self, S: pd.DataFrame, atr: np.ndarray):
        self.b, self.emp, self.atr, self.n = CC._bloques(S), S["empalme"].to_numpy(bool), atr, len(S)

    def ok(self, ent, sal, d, e) -> bool:
        if e >= self.n or d < 0 or self.b[e] != self.b[d] or self.emp[d:e + 1].any():
            return False
        return bool(np.isfinite(ent[d]) and np.isfinite(sal[e]) and np.isfinite(self.atr[d]) and self.atr[d] > 0)


def _oper(fric: dict, dia, lado: int, x_bruto: float, atr: float) -> dict:
    fb, fa = fric["base"] / atr, fric["adverso"] / atr
    return dict(dia=int(dia), lado=int(lado), bruto=float(x_bruto), x=float(x_bruto - fb), xa=float(x_bruto - fa), fric=float(fb))


def ops_ibs(S: pd.DataFrame, T: pd.DataFrame, fric: dict, forward: bool = False) -> list[dict]:
    """Operaciones IBS. Con `forward`, una señal cuya salida todavía no llegó corta la lista (no se saltea, como en desarrollo)."""
    atr = atr_previo(S); W = _Ventana(S, atr)
    p = T["p1555"].to_numpy(float); rg = (T["rh"] - T["rl"]).to_numpy(float)
    v = np.where(rg > 0, (p - T["rl"].to_numpy(float)) / np.where(rg > 0, rg, 1.0), np.nan)
    out, d, fe = [], 0, S.index.to_numpy()
    while d < len(S):
        if not (np.isfinite(v[d]) and v[d] < UMBRAL_ENTRA):
            d += 1; continue
        e = next((j for j in range(d + 1, min(d + IBS_TOPE, len(S) - 1) + 1) if np.isfinite(v[j]) and v[j] > UMBRAL_SALE), d + IBS_TOPE)
        if forward and e >= len(S) and W.b[-1] == W.b[d]:
            break                                    # posición abierta al día de corte: lo que sigue depende de su salida
        if W.ok(p, p, d, e):
            out.append(_oper(fric, fe[d], 1, (p[e] - p[d]) / atr[d], atr[d])); d = e + 1
        else:
            d += 1
    return out


def _semana(f: int) -> dt.date:
    d = dt.date(f // 10000, f // 100 % 100, f % 100); return d - dt.timedelta(days=d.weekday())


def _dias_desde_trimestre(lunes: dt.date) -> int:
    qm = (lunes.month - 1) // 3 * 3
    fin = dt.date(lunes.year - 1, 12, 31) if qm == 0 else dt.date(lunes.year, qm + 1, 1) - dt.timedelta(days=1)
    return (lunes - fin).days


def ops_temporada(S: pd.DataFrame, fric: dict, forward: bool = False) -> tuple[list[dict], list[dict]]:
    """(tratadas, control). Con `forward`, la semana del último día sólo entra si ese día es viernes (semana terminada)."""
    atr = atr_previo(S); W = _Ventana(S, atr)
    o = S["o"].to_numpy(float); sal = S["c16"].to_numpy(float); fe = S.index.to_numpy()
    grupos: dict = {}
    for i, f in enumerate(fe):
        grupos.setdefault(_semana(int(f)), []).append(i)
    ultimo = int(fe[-1]) if len(fe) else 0
    trat, ctrl = [], []
    for lunes, ii in sorted(grupos.items()):
        a, b = ii[0], ii[-1]
        da = dt.date(fe[a] // 10000, fe[a] // 100 % 100, fe[a] % 100)
        db = dt.date(fe[b] // 10000, fe[b] // 100 % 100, fe[b] % 100)
        if forward and int(fe[b]) == ultimo and db.weekday() < 4:
            continue
        if da.weekday() > 1 or db.weekday() < 3 or not W.ok(o, sal, a, b):
            continue
        r = _oper(fric, fe[a], 1, (sal[b] - o[a]) / atr[a], atr[a])
        (trat if 10 <= _dias_desde_trimestre(lunes) <= 45 else ctrl).append(r)
    return trat, ctrl


def operaciones(celda: str, M: pd.DataFrame, desde: int, hasta: int, fric: dict | None = None) -> list[dict]:
    """Operaciones cerradas de `celda` con entrada en [desde, hasta], sobre velas M1 hasta `hasta` inclusive."""
    regla, sym = CELDAS[celda]
    f = CC.fecha_operativa(pd.DatetimeIndex(M.index))
    M = M[f <= int(hasta)]
    S, T = sesiones(M, saltos_por_contrato(M))
    fric = friccion(sym) if fric is None else fric
    ops = ops_ibs(S, T, fric, forward=True) if regla == "IBS" else ops_temporada(S, fric, forward=True)[0]
    return [o for o in ops if int(desde) <= o["dia"] <= int(hasta)]


def _m1(F, sym: str) -> pd.DataFrame:
    leer = getattr(F, "m1_futuro", None)
    if leer is None:
        raise LookupError(f"FALTA_FUENTE_FUTUROS: las Fuentes del forward no traen M1 de {sym} (F.m1_futuro)")
    M = leer(sym)
    if M is None or not len(M):
        raise LookupError(f"SIN_DATOS_{sym}: el diario del forward no trae velas de {sym}")
    return M


def _x(celda: str, F, desde: int, hasta: int) -> np.ndarray:
    return np.array([o["x"] for o in operaciones(celda, _m1(F, CELDAS[celda][1]), desde, hasta)], float)


def ibs_es(F, desde: int, hasta: int) -> np.ndarray:
    return _x("IBS__ES", F, desde, hasta)


def ibs_rty(F, desde: int, hasta: int) -> np.ndarray:
    return _x("IBS__RTY", F, desde, hasta)


def temporada_rty(F, desde: int, hasta: int) -> np.ndarray:
    return _x("TEMPORADA_RESULTADOS__RTY", F, desde, hasta)


FUNCION = {"IBS__ES": "ibs_es", "IBS__RTY": "ibs_rty", "TEMPORADA_RESULTADOS__RTY": "temporada_rty"}


def celdas_congelar() -> dict:
    """El argumento `celdas` de `cartera_debil_uso.congelar` para las tres celdas del lote 7."""
    return {c: dict(preregistro=PREREGISTRO, modulo=__name__, funcion=fn) for c, fn in FUNCION.items()}
