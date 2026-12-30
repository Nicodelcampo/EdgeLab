"""Las vecinas de una regla: la misma idea con un solo número cambiado. ¿Cuánto prueban? Casi siempre menos de lo que parece: comparten los mismos días.

`armar` saca las vecinas de una ficha (entrada más tarde, salida antes, stop y cada número de la señal, del filtro y del disparador, 20 % para abajo y 25 % para arriba); nunca adelanta la entrada, porque podría caer antes de que se conozca la señal, ni la corre si hay disparador, porque el rango se cuenta desde ella y ya sería otra regla.
`juzgar` recibe una tabla de resultado neto, un día por fila y una variante por columna. El azar da vuelta el signo de meses enteros en todas las columnas a la vez: así conserva el parecido entre ellas, que es justo lo que engaña."""
# K68: no aplica — recibe fichas y operaciones; el empalme lo cuida `fichas`.
from __future__ import annotations

import copy
import inspect
from typing import Any

import numpy as np
import pandas as pd

from edgelab.sdk import causa as K
from edgelab.sdk import disparadores as DI
from edgelab.sdk import fichas as F
from edgelab.sdk.senales import SENALES, minuto

FIJOS = {"lado", "semilla", "vela", "salida_vwap", "antes", "espera_apertura", "rangos"}          # no son umbrales: cambiarlos es otra regla


def _numeros(funcion: Any, puestos: dict[str, Any] | None) -> dict[str, float]:
    d = {k: p.default for k, p in inspect.signature(funcion).parameters.items() if p.default is not inspect.Parameter.empty}; d |= puestos or {}
    return {k: v for k, v in d.items() if isinstance(v, (int, float)) and not isinstance(v, bool) and v and not (isinstance(v, int) and (v == 1 or k == "dia")) and k not in FIJOS}          # un 1 entero no tiene medio paso: 0,8 y 1,25 redondean a 1; un `dia` entero es del calendario, no un umbral


def _corre(v: float, veces: float) -> float: return max(1, round(v * veces)) if isinstance(v, int) else round(v * veces, 6)


def _hhmm(m: int) -> str: return f"{m % 1440 // 60:02d}:{m % 60:02d}"


def armar(ficha: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """{nombre: ficha}, con «la regla» primero. Lo que la ficha no admite se saltea."""
    f = {k: v for k, v in ficha.items() if k != "id"}; V: dict[str, dict[str, Any]] = {"la regla": f}; a, b = f["ventana"]; dias = f.get("salida_dias")
    def suma(nombre: str, **cambios: Any) -> None: V[nombre] = {**copy.deepcopy(f), **cambios}
    if not f.get("zona") and not dias:
        A, Z = minuto(a), minuto(b)
        for k in (15, 30, 60):
            if A + k < Z and "disparador" not in (f.get("entrada") or {}): suma(f"entra {k} min después", ventana=[_hhmm(A + k), b])
            if A < Z - k: suma(f"sale {k} min antes", ventana=[a, _hhmm(Z - k)])
    if isinstance(f.get("stop_atr"), (int, float)): [suma(f"stop {x} veces", stop_atr=round(f["stop_atr"] * x, 4)) for x in (.7, 1.4)]
    elif not dias and not f.get("entrada"): [suma(f"con stop de {x}", stop_atr=x) for x in (1., 1.5)]
    if dias:
        for x in (-1, 1):
            if dias.get("tope", 0) + x >= 1: suma(f"tope de días {x:+d}", salida_dias={**dias, "tope": dias["tope"] + x})
        if "ibs" in dias: [suma(f"sale con ibs {x:+.1f}", salida_dias={**dias, "ibs": round(dias["ibs"] + x, 2)}) for x in (-.1, .1)]
    s = SENALES[f["senal"]]; en = f.get("entrada") or {}; fi = f.get("filtro") or {}
    for v in (.8, 1.25):
        for k, x in _numeros(s.funcion, {**(s.parametros or {}), **(f.get("parametros") or {})}).items(): suma(f"{k} por {v}", parametros={**(f.get("parametros") or {}), k: _corre(x, v)})
        if fi: [suma(f"filtro {k} por {v}", filtro={**fi, "parametros": {**(fi.get("parametros") or {}), k: _corre(x, v)}}) for k, x in _numeros(SENALES[fi["senal"]].funcion, fi.get("parametros")).items()]
        if "disparador" in en: [suma(f"disparador {k} por {v}", entrada={**en, "parametros": {**(en.get("parametros") or {}), k: _corre(x, v)}}) for k, x in _numeros({**DI.DISPARADORES, **DI.DOS_LADOS}[en["disparador"]], en.get("parametros")).items()]
    out = {}; vistas = set()
    for n, x in V.items():
        x = {**x, "id": n}
        try: h = F.huella(x)
        except ValueError: continue
        if h not in vistas: vistas.add(h); out[n] = x
    return out


def tabla(ops: dict[str, pd.DataFrame], desde: int = 0) -> pd.DataFrame:
    """Neto por día (promedio de los mercados que operaron) y variante; vacío donde no operó."""
    return pd.DataFrame({n: (x := d[(d.clase == "EVENTO") & (d.fecha >= desde)]).groupby("fecha").R.mean() for n, d in ops.items()}).sort_index()


def juzgar(R: pd.DataFrame, az: np.random.Generator, n: int = 2000) -> dict[str, Any]:
    """Qué dicen las vecinas de `R` (la primera columna es la regla): cuántas ganan, a cuántas pruebas distintas equivalen y qué tan seguido el azar, con ese mismo parecido, da algo igual."""
    x = R.to_numpy(float); hay = np.isfinite(x); x = np.where(hay, x, 0.); c = hay.sum(0); sirve = c >= 20
    if not sirve[0] or sirve.sum() < 3: raise ValueError("la regla tiene menos de 20 días, o menos de dos vecinas con 20")
    x, c = x[:, sirve], c[sirve]; mes = np.unique(np.asarray(R.index) // 100, return_inverse=True)[1]; S = np.stack([np.bincount(mes, x[:, j]) for j in range(x.shape[1])], 1)
    ee = np.sqrt((S ** 2).sum(0)); t = S.sum(0) / ee; g = az.choice([-1., 1.], (n, len(S))); T = g @ S / ee; prom = x.sum(0) / c; p = lambda v, real: float((1 + (v >= real - 1e-12).sum()) / (n + 1))
    return dict(dias=int(c[0]), neto=float(prom[0]), vecinas=int(len(c) - 1), promedio_vecinas=float(prom[1:].mean()), ganan=float((prom[1:] > 0).mean()), pruebas_distintas=K.pruebas_distintas(R.loc[:, sirve]),
                azar_todas_ganan=float((T[:, 1:] > 0).all(1).mean()), p_regla=p(T[:, 0], t[0]), p_familia=p(T.mean(1), t.mean()), p_mejor=p(T.max(1), t.max()))


def medir(ficha: dict[str, Any], desde: int = 0, procesos: int = 1) -> tuple[dict[str, Any], pd.DataFrame]:
    """Arma, corre en DESC y juzga. Devuelve también la tabla por variante."""
    V = armar(ficha); T = tabla(F.operaciones(list(V.values()), procesos=procesos), desde)[list(V)]; return juzgar(T, np.random.default_rng(30)), pd.DataFrame(dict(dias=T.count(), neto=T.mean()))
