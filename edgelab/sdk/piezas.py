"""Las piezas con que se arma una estrategia, a la vista, y su revisión automática: nada mira el futuro, los datos están sanos y las cuentas cierran.

`listar` dice qué hay, desde qué hora se conoce y si los datos están en esta máquina. `revisar_senal`, `revisar_disparador` y `revisar_datos` devuelven la lista
de fallas (vacía = sana). `verificar` rehace cada operación desde las velas crudas, sin usar el motor. Todo corre con `python -m edgelab revisar`."""
# K61: la prueba de futuro ensucia todo lo posterior al minuto en que la señal dice conocerse, y también las series diarias. K68: no aplica, no mide resultados.
from __future__ import annotations

from dataclasses import replace
import inspect
from typing import Any

import numpy as np
import pandas as pd

from edgelab import costos
from edgelab.sdk import disparadores as DI
from edgelab.sdk import senales as Q

CIERRE_VIX = 975                                        # 16:15 de Nueva York: antes de esa hora el VIX del día no se conoce
SERIES = ("_cboe", "_curva_vix", "_opciones_diarias")
FALTA = (FileNotFoundError, OSError)
EJEMPLOS: dict[str, dict[str, Any]] = {"COMBINADA": {"de": ["IBS10", "ESTRES_VIX"]}}


def _parametros(f: Any, saltear: int = 1) -> dict[str, Any]:
    return {k: ("obligatorio" if v.default is inspect.Parameter.empty else v.default) for k, v in list(inspect.signature(f).parameters.items())[saltear:]}


def _primera_frase(f: Any) -> str: return " ".join((f.__doc__ or "").split()) or "(sin descripción)"


def listar(texto: str = "") -> list[dict[str, Any]]:
    """Señales y disparadores con sus parámetros de fábrica."""
    L = [dict(tipo="senal", nombre=k, que_es=_primera_frase(s.funcion), parametros={**_parametros(s.funcion), **(s.parametros or {})}, mercados=list(s.mercados), desde=s.minuto_conocida(), origen=s.origen) for k, s in Q.SENALES.items()]
    L += [dict(tipo=t, nombre=k, que_es=_primera_frase(f), parametros=_parametros(f), mercados=[], desde=None, origen="") for t, R in (("disparador", DI.DISPARADORES), ("dos_lados", DI.DOS_LADOS)) for k, f in R.items()]
    p = texto.lower().split(); return [x for x in L if all(w in f"{x['tipo']} {x['nombre']} {x['que_es']} {x['origen']}".lower() for w in p)]


def _ensuciar(M: Q.Mercado, k: int, minuto: int, r: np.random.Generator) -> Q.Mercado:
    """Copia del mercado con todo lo posterior al `minuto` de la sesión `k` cambiado por otra cosa."""
    j = max(minuto - Q.M0, 0); X = {}; n, w = len(M.ses) - k, M.C.shape[1]
    ruido = r.uniform(.7, 1.4, (n, 1)) * np.repeat(r.uniform(.93, 1.07, (n, w // 15 + 1)), 15, 1)[:, :w]          # cambia cada 15 minutos: escalar todo el día igual no da vuelta un signo ni un IBS
    for c in "OHLCV":
        A = getattr(M, c)
        if A is None: X[c] = None; continue
        A = A.copy(); A[k, j:] *= ruido[0, j:]; A[k + 1:] *= ruido[1:]; X[c] = A
    S = M.S.copy(); num = [c for c in S.columns if S[c].dtype.kind == "f"]; solo_ayer = [c for c in num if c == "atr"]; hoy = [c for c in num if c not in solo_ayer]
    if hoy: S.iloc[k:, [S.columns.get_loc(c) for c in hoy]] *= r.uniform(.7, 1.4)
    if solo_ayer: S.iloc[k + 1:, [S.columns.get_loc(c) for c in solo_ayer]] *= r.uniform(.7, 1.4)
    return replace(M, S=S, **X)


def revisar_senal(M: Q.Mercado, nombre: str, parametros: dict[str, Any] | None = None, cortes: int = 3, semilla: int = 7) -> list[str]:
    """Fallas de una señal en un mercado: forma de la respuesta, que dos llamadas den lo mismo y que ensuciar el futuro no cambie nada de lo ya decidido."""
    s = Q.SENALES[nombre]; par = {**(s.parametros or {}), **EJEMPLOS.get(nombre, {}), **(parametros or {})}; n = len(M.ses); q = s.funcion(M, **par); mal = []
    if set(q) - {"activa", "valida", "lado", "lados"} or any(len(q[k]) != n for k in q): return [f"{nombre}: respuesta mal formada {sorted(q)}"]
    if q["activa"].dtype != bool or q["valida"].dtype != bool: mal.append(f"{nombre}: activa y valida tienen que ser booleanos")
    if not np.isin(q["lado"][q["valida"]], (-1.0, 1.0)).all(): mal.append(f"{nombre}: lado distinto de 1 y -1")
    if not (q["activa"] & q["valida"]).any(): mal.append(f"{nombre}: nunca se activa en {M.sym}")
    otra = s.funcion(M, **par)
    if any(not np.array_equal(q[k], otra[k], equal_nan=q[k].dtype.kind == "f") for k in q): mal.append(f"{nombre}: dos llamadas iguales dan distinto")
    corrida = s.funcion(replace(M, S=M.S.assign(**{k: M.S[k] + 10 * float(np.nanmax(np.abs(M.C))) for k in ("o", "h", "l", "c", "p930", "noche_h", "noche_l", "c16") if k in M.S})), **par)
    if any(not np.array_equal(q[k], corrida[k], equal_nan=q[k].dtype.kind == "f") for k in q): mal.append(f"{nombre}: cambia con el ajuste por cambio de contrato: usa un cierre corrido como si fuera un precio (`cierre16_previo` o `retorno16`)")
    r = np.random.default_rng(semilla); act = np.flatnonzero(q["activa"] & q["valida"]); act = act[(act > n // 4) & (act < n - 1)]; sabe = s.minutos_conocida(M, par); orig = {k: getattr(Q, k) for k in SERIES}
    for k in (r.choice(act, min(cortes, len(act)), replace=False) if len(act) else ()):
        m = int(sabe[k]); dia = pd.Timestamp(str(M.ses[k])); lim = dia if m < CIERRE_VIX else dia + pd.Timedelta(days=1); fac = r.uniform(.6, 1.6)
        def sucia(f: Any) -> Any:
            def g() -> pd.DataFrame:
                d = f().astype(float).copy(); d.loc[d.index >= lim] *= fac * r.uniform(.6, 1.6, (int((d.index >= lim).sum()), 1)); return d
            return g
        try:
            for z, f in orig.items(): setattr(Q, z, sucia(f))
            b = s.funcion(_ensuciar(M, int(k), m, r), **par)
        finally:
            for z, f in orig.items(): setattr(Q, z, f)
        for c in q:
            if not np.array_equal(q[c][:k + 1], b[c][:k + 1], equal_nan=q[c].dtype.kind == "f"): mal.append(f"{nombre}: mira el futuro ({c} de la sesión {M.ses[k]} cambia con datos posteriores al minuto {m})"); break
    return mal


def _sesiones_inventadas(n: int = 40, w: int = 700, semilla: int = 5) -> DI.Sesion:
    r = np.random.default_rng(semilla); C = 5000 + r.normal(0, 1.2, (n, w)).cumsum(1); O = np.c_[C[:, :1], C[:, :-1]]; H, L = np.maximum(O, C) + r.uniform(0, .8, C.shape), np.minimum(O, C) - r.uniform(0, .8, C.shape)
    V = r.lognormal(5, 1, C.shape); hueco = r.random(C.shape) < .02
    for A in (O, H, L, C): A[hueco] = np.nan
    return DI.Sesion(O, H, L, C, V, 60, np.full(n, 20.0))


def revisar_disparador(nombre: str) -> list[str]:
    """Con velas inventadas: ensuciar todo lo posterior a la vela j no puede cambiar lo que el disparador decidió hasta j."""
    dos = nombre in DI.DOS_LADOS; f = (DI.DOS_LADOS if dos else DI.DISPARADORES)[nombre]; s = _sesiones_inventadas(); A = f(s); mal = []; r = np.random.default_rng(11)
    if A[0].shape != s.C.shape or A[1].shape != s.C.shape: return [f"{nombre}: matrices de otro tamaño"]
    if not np.any(A[0]): mal.append(f"{nombre}: no dispara nunca con velas inventadas")
    for j in (90, 164, 300, 455):
        X = {c: getattr(s, c).copy() for c in "OHLCV"}
        for v in X.values(): v[:, j + 1:] *= r.uniform(.9, 1.1)
        B = f(replace(s, **X))
        if not (np.array_equal(A[0][:, :j + 1], B[0][:, :j + 1]) and np.array_equal(np.nan_to_num(A[1][:, :j + 1], nan=-9), np.nan_to_num(B[1][:, :j + 1], nan=-9))): mal.append(f"{nombre}: lo decidido hasta la vela {j} cambia con velas posteriores"); break
    return mal


def revisar_datos(M: Q.Mercado) -> dict[str, Any]:
    """Salud de las velas de un mercado: reloj, máximos y mínimos, precios en el tick, saltos y sesiones cortas. `fallas` vacío = sano."""
    ok = np.isfinite(M.C); mal = []; T = costos.tick_size(M.sym); O, H, L, C = M.O[ok], M.H[ok], M.L[ok], M.C[ok]
    roto = int(((H < np.maximum(O, C) - 1e-9) | (L > np.minimum(O, C) + 1e-9)).sum()); fuera = float(np.mean(np.abs(C / T - np.round(C / T)) > 1e-3)); neg = int((L <= 0).sum()); por = ok.sum(1)
    if roto: mal.append(f"{roto} velas con máximo o mínimo mal")
    if fuera > .001: mal.append(f"{fuera:.1%} de los cierres fuera del tick {T}")
    if neg: mal.append(f"{neg} velas con precio cero o negativo")
    if (np.diff(M.ses) <= 0).any(): mal.append("sesiones repetidas o desordenadas")
    reloj = None
    if M.V is not None and M.sym in Q.INDICES:                  # el contado abre 09:30: con la etiqueta en el inicio del minuto el volumen salta ahí
        v = [float(np.nanmean(M.V[:, M.col(m)])) for m in (569, 570)]; reloj = round(v[1] / v[0], 1)
        if reloj < 2: mal.append(f"reloj dudoso: el volumen de 09:30 es sólo {reloj} veces el de 09:29")
    f = pd.DataFrame(M.C).ffill(axis=1).to_numpy(); d = np.abs(np.diff(f, axis=1)); h, l = M.rango(Q.M0, 1019); u = np.nanmedian(np.where(h > l, h - l, np.nan)); g = np.diff(f, axis=1); s = np.where(np.isfinite(d), d, 0) > 3 * u
    vuelve = np.zeros_like(s); vuelve[:, :-3] = s[:, :-3] & (np.abs(g[:, :-3] + g[:, 1:-2] + g[:, 2:-1] + g[:, 3:]) < .2 * d[:, :-3])          # un precio malo rebota enseguida; una noticia no
    if vuelve.any(): mal.append(f"{int(vuelve.sum())} precios sueltos que saltan y vuelven: {[int(x) for x in M.ses[np.flatnonzero(vuelve.any(1))][:4]]}")
    return dict(mercado=M.sym, sesiones=len(M.ses), desde=int(M.ses[0]), hasta=int(M.ses[-1]), tramos=int((~M.contigua).sum()), empalmes=int(M.empalme.sum()), sesiones_cortas=int((por < 900).sum()), reloj_0930=reloj, saltos=[int(x) for x in M.ses[np.flatnonzero((s & ~vuelve).any(1))]], fallas=mal)


def verificar(M: Q.Mercado, D: pd.DataFrame, f: dict[str, Any], tope: int = 5) -> list[str]:
    """Rehace cada operación de `D` (con detalle) desde las velas: precio de entrada y de salida, stop, resultado y que no cruce un empalme. No usa el motor."""
    pos = {int(x): i for i, x in enumerate(M.ses)}; mal = []; limite = "limite_atr" in (f.get("entrada") or {}); T = costos.tick_size(M.sym); varios = "fecha_sal" in D; sabe = Q.SENALES[f["senal"]].minutos_conocida(M, f.get("parametros"))
    if f.get("filtro"): sabe = np.maximum(sabe, Q.SENALES[f["filtro"]["senal"]].minutos_conocida(M, f["filtro"].get("parametros")))
    for r in D.itertuples():
        i, j0, j1 = pos[int(r.fecha)], int(r.m_ent) - Q.M0, int(r.m_sal) - Q.M0; k = pos[int(r.fecha_sal)] if varios else i; g = r.lado; e = []; o = lambda s, j: next((M.O[s, q] for q in range(j, min(j + 16, M.O.shape[1])) if np.isfinite(M.O[s, q])), np.nan)
        if not limite and abs(o(i, j0) - r.p_ent) > 1e-6: e.append("precio de entrada")
        if limite and not (np.nan_to_num(M.L[i, j0], nan=1e9) <= r.p_ent <= np.nan_to_num(M.H[i, j0], nan=-1e9) + 0.0 or g * (r.p_ent - M.O[i, j0]) > 0): e.append("límite sin operar en ese precio")
        if not varios:
            if int(r.m_ent) < sabe[i]: e.append("entra antes de conocer la señal")
            sp = r.p_ent - g * r.riesgo_pts; W = (M.L if g > 0 else M.H)[i, j0:j1]; toco = np.flatnonzero(g * (np.where(np.isfinite(W), W, g * 1e12) - sp) <= 1e-9) if f.get("stop_atr") else np.zeros(0)
            if len(toco): e.append("pasó el stop y siguió")
            if r.stop:
                b = (M.L if g > 0 else M.H)[i, j1]
                if g * (b - sp) > 1e-9: e.append("stop sin tocar")
                if abs(r.p_sal - sp) > 1e-6 and abs(r.p_sal - M.O[i, j1]) > 1e-6: e.append("precio del stop")
            elif abs(o(i, j1) - r.p_sal) > 1e-6 and not f.get("objetivo_r"): e.append("precio de salida")
            if M.empalme[i] and j1 > j0: e.append("sesión con empalme")
        else:
            if abs(o(k, j1) - r.p_sal) > 1e-6: e.append("precio de salida")
            if M.empalme[i:k + 1].any() or not M.contigua[i + 1:k + 1].all(): e.append("cruza un empalme o un hueco")
        if abs(g * (r.p_sal - r.p_ent) / r.riesgo_pts - r.bruto) > 1e-6: e.append("resultado")
        if r.costo <= 0 or r.costo * r.riesgo_pts < T: e.append("costo menor que un tick")
        if e: mal.append(f"{M.sym} {int(r.fecha)}: {', '.join(e)}")
        if len(mal) >= tope: return mal + ["…"]
    return mal
