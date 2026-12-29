"""Traslado estándar de una regla de un mercado a otro: la misma idea, con todo lo que depende del mercado llevado a lo del destino.

Qué se adapta, siempre igual y sin mirar resultados:
- **Reloj** (`reloj_propio`): si la razón de la regla es la sesión del propio mercado (su apertura, su cierre), la apertura y el cierre del destino se llevan a las 09:30 y las
  16:00, y las 18:00 y las 16:59 quedan fijas. La señal, la ventana y el disparador se leen sin tocarlos. Si la razón es de EE. UU. (Fed, VIX, calendario), manda Nueva York.
- **Tamaño**: stop, objetivo, límite y golpes ya van en rangos medios; la unidad sale del destino, medida en su propia sesión.
- **Umbrales** (`TRASLADADA`): los cortes fijos (0,3 ATR, IBS 0,10) se corren hasta que la señal avise tan seguido como en el origen, contando sólo las sesiones anteriores.
- **Lado**: una regla que compra riesgo por miedo o calendario vende el refugio (bonos y yen).
- **Volatilidad implícita**: la del destino si existe; si la regla la necesita y no existe, no se traslada.
- **Contrato y costo**: el chico del destino, con su costo medido.
Lo que no tiene sentido en el destino devuelve el motivo en vez de una medida."""
# K68: excluye — sólo reordena minutos dentro de cada sesión; empalmes y huecos siguen marcados igual.
from __future__ import annotations

import json
from dataclasses import replace
from typing import Any

import numpy as np

from edgelab.sdk import fichas as F
from edgelab.sdk.en_cuenta import CHICO
from edgelab.sdk.senales import COLUMNAS_MIN, FUTUROS_16, INDICES, IV, M0, SENALES, Mercado, cargar_con_pasado, minuto

# Apertura y cierre (liquidación) de la sesión principal, hora de Nueva York. Los que no están usan 09:30 a 16:00. NKD: su sesión de contado cae de noche, no se puede alinear y queda en Nueva York.
SESION = {"GC": ("08:20", "13:30"), "SI": ("08:25", "13:25"), "HG": ("08:10", "13:00"), "CL": ("09:00", "14:30"), "NG": ("09:00", "14:30"), "ZN": ("08:20", "15:00"), "ZB": ("08:20", "15:00"),
          "6E": ("08:20", "15:00"), "6B": ("08:20", "15:00"), "6J": ("08:20", "15:00")}
REFUGIO = ("ZN", "ZB", "6J")
PROPIAS = {"IBS10": ("tope",), "IBS10_HOY": ("tope",), "IBS_CIERRE": ("tope",), "IBS_CON_MIEDO": ("tope",), "DEVUELVE": ("umbral",), "REVERSION_DE_DIA": ("umbral",), "POSCIERRE": ("caida",), "NOCHE_ARRIBA": ("noche", "dia"),
           "NOCHE_ARRIBA_CON_MIEDO": ("noche", "dia"), "CONTEXTO_RUPTURA": ("noche",), "GAP_DOMINGO": ("umbral",), "RUPTURA_24H_NY": (), "DIA_EXTREMO": (), "PANICO": (), "CAIDA_FUERTE": (), "AYER_AL_REVES": (), "SIEMPRE": (), "INDICE_DEBIL": (), "VOLATILIDAD_PROPIA": ()}
RIESGO = ("C2_VZ", "ESTRES_VIX", "MIEDO", "DESCOMPRESION_VIX9D", "IV_NASDAQ", "VOL_SURFACE", "OPCIONES", "CAMBIO_DE_MES", "CALENDARIO_FLUJO", "TERCER_VIERNES", "PREDATO", "PRE_FOMC", "JAPON_COMPUESTO", "REZAGO_FIN_MES")
CON_IV = ("PRIMA_IV", "SORPRESA_DE_MIEDO")          # comparan la volatilidad implícita del mercado con su propio movimiento


class NoAplica(ValueError):
    """La regla no tiene sentido o no tiene datos en ese mercado; el texto dice por qué."""


def _tramo(X: np.ndarray, n: int, junta: Any) -> np.ndarray:
    """Un tramo de minutos llevado a `n` columnas sin mover sus dos puntas: si sobra lugar queda un hueco en el medio; si falta, los minutos del medio se juntan en una vela."""
    m = X.shape[1]; Y = np.full((len(X), n), np.nan)
    if m <= n: k = m // 2; Y[:, :k] = X[:, :k]; Y[:, n - (m - k):] = X[:, k:]
    else: k = n // 2; r = n - k - 1; Y[:, :k] = X[:, :k]; Y[:, k] = junta(X[:, k:m - r]); Y[:, k + 1:] = X[:, m - r:]
    return Y


def _primero(X: np.ndarray) -> np.ndarray: ok = np.isfinite(X); return np.where(ok.any(1), X[np.arange(len(X)), ok.argmax(1)], np.nan)
def _extremo(X: np.ndarray, g: int) -> np.ndarray: y = np.where(np.isfinite(X), g * X, -np.inf).max(1); return np.where(np.isfinite(y), g * y, np.nan)


JUNTA = dict(O=_primero, C=lambda X: _primero(X[:, ::-1]), H=lambda X: _extremo(X, 1), L=lambda X: _extremo(X, -1), V=lambda X: np.where(np.isfinite(X).any(1), np.nansum(X, 1), np.nan))


def cortes(sym: str) -> tuple[int, int]:
    """Columnas de la apertura y del cierre propios."""
    a, b = SESION.get(sym, ("09:30", "16:00")); return minuto(a) - M0, minuto(b) - M0


def reloj_propio(M: Mercado) -> Mercado:
    """El mismo mercado con su apertura en 09:30 y su cierre en 16:00."""
    a, b = cortes(M.sym); A, B = 570 - M0, 960 - M0
    if (a, b) == (A, B): return M
    X = {k: None if getattr(M, k) is None else np.concatenate([_tramo(getattr(M, k)[:, p:q], n, j) for p, q, n in ((0, a, A), (a, b, B - A), (b, COLUMNAS_MIN, COLUMNAS_MIN - B))], 1) for k, j in JUNTA.items()}
    R = replace(M, **X); S = M.S.copy(); S["c16"] = S.c16.to_numpy(float) + R.ultimo(960) - M.ultimo(960); return replace(R, S=S)          # c16 trae el ajuste de empalme: se le suma sólo el cambio de hora


def sin_hueco(M: Mercado) -> Mercado:
    """Llena con velas planas, al último cierre y sin volumen, los minutos que el reloj propio deja vacíos entre las 09:30 y las 16:00. Hace falta para el código que exige una
    sesión completa: Franklin pide 380 velas y los módulos Z y T cuentan minutos, así que en el oro quedaban mudos sin avisar. Las fichas no lo necesitan."""
    a, b = 570 - M0, 960 - M0; ap, ci = cortes(M.sym)
    if ci - ap >= b - a: return M
    d = ci - ap; h = slice(a + d // 2, b - (d - d // 2)); C = M.C[:, :h.stop]; k = np.where(np.isfinite(C), np.arange(C.shape[1]), 0).max(1); u = C[np.arange(len(C)), k]; hay = np.isfinite(M.C[:, h.stop:b]).any(1) & (k >= a); X = {}
    for n in "OHLCV":
        if getattr(M, n) is not None: Y = getattr(M, n).copy(); Y[hay, h] = 0.0 if n == "V" else u[hay, None]; X[n] = Y
    return replace(M, **X)


def minuto_real(sym: str, m: int) -> int:
    """El minuto de Nueva York que quedó en la columna `m` del reloj propio (en un hueco, el siguiente que existe)."""
    a, b = cortes(sym); A, B = 570 - M0, 960 - M0; c = m - M0
    for p, q, P, Q in ((0, a, 0, A), (a, b, A, B), (b, COLUMNAS_MIN, B, COLUMNAS_MIN)):
        if P <= c < Q or (c == Q == COLUMNAS_MIN): n, t = q - p, Q - P; d = c - P; k = min(n, t) // 2; return p + M0 + (d if d < k else k if n <= t and d < t - (n - k) else n - (t - d))
    raise ValueError(f"minuto {m} fuera de la sesión")


def fuera_del_hueco(sym: str, m: int) -> int:
    """La hora de la ventana; si cae en el hueco del medio, la primera que existe."""
    a, b = cortes(sym); A, B = 570 - M0, 960 - M0; c = m - M0
    for n, P, Q in ((a, 0, A), (b - a, A, B), (COLUMNAS_MIN - b, B, COLUMNAS_MIN)):
        if n < Q - P and P + n // 2 <= c < Q - (n - n // 2): return Q - (n - n // 2) + M0
    return m


def _hhmm(m: int) -> str: m %= 1440; return f"{m // 60:02d}:{m % 60:02d}"


def _nombres(senal: str, p: dict[str, Any]) -> list[str]:
    if senal != "COMBINADA": return [senal]
    return [x if isinstance(x, str) else x["senal"] for x in [*p["de"], *(p.get("sin") or [])]]


def clase(f: dict[str, Any]) -> str:
    """`propia`: la razón está en la sesión del mercado; `riesgo`: en EE. UU."""
    n = _nombres(f["senal"], f.get("parametros") or {}); en = (f.get("entrada") or {}).get("disparador"); return "propia" if en in ("ruptura_rango", "golpe_contra_apertura") or any(x in PROPIAS for x in n) else "riesgo"


def _senal(s: str, p: dict[str, Any], sym: str, frec: dict[str, float], notas: list[str]) -> tuple[str, dict[str, Any]]:
    """Una señal suelta con sus datos y sus umbrales en el destino."""
    p = dict(p)
    if s in CON_IV and sym not in IV: raise NoAplica(f"{s} necesita la volatilidad implícita de {sym}, que no está")
    if s == "REBALANCEO_60_40" and sym not in (*INDICES, "ZN", "ZB"): raise NoAplica("REBALANCEO_60_40 es el reparto entre acciones y bonos")
    if s not in PROPIAS and s not in RIESGO and s not in CON_IV and sym not in SENALES[s].mercados: raise NoAplica(f"{s} no existe para {sym}")
    if s == "C2_VZ" and sym not in IV: notas.append("VIX en lugar de la implícita propia")
    if s == "CAIDA_FUERTE" and sym not in INDICES and not p.get("propia"): p["propia"] = True; notas.append("la caída es la del destino")
    e = PROPIAS.get(s, ()); k = json.dumps([s, p], sort_keys=True)
    if e and sym != "NQ":
        if k not in frec: raise ValueError(f"falta la frecuencia de {k} en el origen (frecuencias)")
        notas.append(f"umbral para avisar {frec[k]:.1%} de los días"); return "TRASLADADA", dict(senal=s, parametros=p, frecuencia=round(frec[k], 5), escala=list(e))
    return s, p


def frecuencias(M: Mercado, fichas: list[dict[str, Any]]) -> dict[str, float]:
    """Cuán seguido avisa en el origen cada señal que lleva umbral fijo, en los bloques pedidos."""
    out: dict[str, float] = {}
    for f in fichas:
        p = f.get("parametros") or {}; L = [(f["senal"], p)] if f["senal"] != "COMBINADA" else [(x, {}) if isinstance(x, str) else (x["senal"], x.get("parametros") or {}) for x in [*p["de"], *(p.get("sin") or [])]]
        for s, q in L:
            k = json.dumps([s, q], sort_keys=True)
            if PROPIAS.get(s) and k not in out: z = SENALES[s].funcion(M, **{**(SENALES[s].parametros or {}), **q}); v = z["valida"] & M.pedidas(); out[k] = float((z["activa"] & v).sum() / max(v.sum(), 1))
    return out


def trasladar(f: dict[str, Any], sym: str, frec: dict[str, float]) -> tuple[dict[str, Any], str, list[str]]:
    """(ficha para `sym`, reloj `propio` o `NY`, qué se cambió). `NoAplica` si no tiene sentido ahí. Hacia el mercado de origen devuelve la misma regla."""
    if sym not in FUTUROS_16: raise NoAplica(f"{sym} no está en los datos")
    g = {k: v for k, v in f.items() if k != "motivo"}; p = f.get("parametros") or {}; notas: list[str] = []; n = _nombres(f["senal"], p); c = clase(f)
    if f["senal"] == "COMBINADA":
        una = lambda x: dict(zip(("senal", "parametros"), _senal(*((x, {}) if isinstance(x, str) else (x["senal"], x.get("parametros") or {})), sym, frec, notas))); g["parametros"] = {**p, "de": [una(x) for x in p["de"]], **({"sin": [una(x) for x in p["sin"]]} if p.get("sin") else {})}
    else: g["senal"], g["parametros"] = _senal(f["senal"], p, sym, frec, notas)
    if f.get("filtro"):
        s, q = _senal(f["filtro"]["senal"], f["filtro"].get("parametros") or {}, sym, frec, notas); g["filtro"] = {**f["filtro"], "senal": s, "parametros": q}
    if f.get("unidad") == "iv" and sym not in IV: g["unidad"] = "atr20"; notas.append("rango medio en lugar del movimiento implícito")
    if c == "riesgo" and sym in REFUGIO and "REBALANCEO_60_40" not in n and not f.get("invertir"): g["invertir"] = True; notas.append("refugio: lado contrario")
    propio = c == "propia" and sym in SESION and not f.get("zona")
    if propio:
        v = [_hhmm(fuera_del_hueco(sym, minuto(h))) for h in f["ventana"]]; notas.append(f"reloj propio {SESION[sym][0]} a {SESION[sym][1]}")
        if v != list(f["ventana"]): notas.append(f"ventana {v[0]} a {v[1]}")
        g["ventana"] = v
    g |= dict(mercados=[sym], contrato={sym: CHICO.get(sym, sym)}, costo="fijo", id=f"{f['id']}@{sym}"); F.completar(g); return g, "propio" if propio else "NY", notas


def medir(fichas: list[dict[str, Any]], mercados: list[str], origen: str = "NQ") -> list[dict[str, Any]]:
    """Cada ficha en el origen y en cada mercado, ya trasladada, sólo en DESC: qué se cambió, cuán seguido avisa contra el origen (si no se parece, el traslado está mal) y cuánto deja."""
    N = cargar_con_pasado(origen, ("DESC",)); fr = frecuencias(N, fichas); out: list[dict[str, Any]] = []; base: dict[str, float] = {}
    for sym in [origen, *[m for m in mercados if m != origen]]:
        M = N if sym == origen else cargar_con_pasado(sym, ("DESC",)); P = reloj_propio(M)
        for f in fichas:
            try: g, reloj, notas = trasladar(f, sym, fr)
            except NoAplica as e: out.append(dict(id=f["id"], mercado=sym, nota=str(e))); continue
            o = F.operar(P if reloj == "propio" else M, g); x = o[o.clase == "EVENTO"]; n = len(x); q = n / max(o.fecha.nunique(), 1); base.setdefault(f["id"], q)
            r = dict(id=f["id"], mercado=sym, ops=n, frecuencia=round(q / base[f["id"]], 2) if base[f["id"]] else None, bruto=round(float(x.bruto.mean()), 4), neto=round(float(x.R.mean()), 4), t=round(float(x.R.mean() / x.R.std() * n ** .5), 2) if n > 20 else None, nota="; ".join(dict.fromkeys(notas)))
            if n and not .5 <= (r["frecuencia"] or 1) <= 2: r["nota"] = "REVISAR: avisa muy distinto que en el origen; " + r["nota"]
            if not n: r["nota"] = "REVISAR: no opera nunca; " + r["nota"]
            out.append(r)
    return out
