"""Motor de FILTROS_MASIVOS (2026-12-12): aplica filtros por sesión u hora a series de operaciones DESC sin sesgos.

Estado: experimental. Propuesta: docs/research/filtros_masivos_20261212/PROPUESTA.md. Este módulo no lee datos de mercado ni
resultados por su cuenta: recibe la tabla de operaciones de cada estrategia (ya en DESC) y las condiciones por sesión.

Contrato de una tabla de operaciones (`validar_operaciones`):
  mercado   str     símbolo del que se toman las condiciones (ES, NQ, DEUIDXEUR, BTCUSDT…)
  sesion    int     fecha operativa YYYYMMDD de la ENTRADA (sesión CME = fecha de t + 6 h; otros mercados, fecha NY)
  ts_entrada datetime  hora NY sin zona de la entrada (la decisión se toma con información anterior a esta marca)
  r_neto    float   resultado neto de costos de `edgelab/costos.py`, en R o en desvíos (una sola unidad por estrategia)
  sesion_salida int (opcional)  fecha operativa de la salida
Toda fila tiene que estar en DESC de A5 (entrada y salida): una sola fila REP/HOLDOUT/EMBARGO/TERMINAL aborta.

Momento de cada filtro (cuándo se conoce) y regla de causalidad:
  calendario     se conoce de antemano: vale para cualquier entrada.
  cierre_previo  usa sólo sesiones anteriores a la de entrada: vale para cualquier entrada de la sesión.
  apertura_ny    usa la sesión hasta la vela de las 09:30 NY: vale sólo si la entrada es >= 09:31 del día calendario de la sesión.
                 Si no, la operación queda SIN DEFINIR para ese filtro (no cae ni en «con» ni en «sin»).
  entrada        depende de la hora de la propia entrada (filtros horarios).

Controles (todos antes de mirar r_neto, salvo la medición):
  1. causalidad por momento (arriba);
  2. degeneración: cobertura del filtro entre las operaciones definidas en [COB_MIN, 1 − COB_MIN], y el filtro no puede dejar sin
     definir más de MAX_SIN_DEFINIR de las operaciones;
  3. mínimo de operaciones (Nico: no probar con pocas): cada lado medido conserva >= MIN_OPS y opera en >= MIN_FRAC_MESES de los
     meses DESC de la estrategia;
  4. nulo de igual cobertura y estructura: la condición por sesión se corre en bloques de mes (rotación circular de meses), así el
     placebo conserva la frecuencia y la autocorrelación del filtro y rompe sólo su alineación con las operaciones.
"""
from __future__ import annotations

import datetime as _dt
import math

import numpy as np
import pandas as pd

from edgelab.holdout import a5_bloque

VERSION = "filtros_masivos_v1_20261212"
COB_MIN = 0.05
MAX_SIN_DEFINIR = 0.20
MIN_OPS = 100
MIN_FRAC_MESES = 0.40
N_PLACEBO = 300
MOMENTOS = ("calendario", "cierre_previo", "apertura_ny", "rango_inicial", "entrada")   # rango_inicial: velas <= 10:30 NY (2026-12-12)


# ----------------------------------------------------------------------------------------------------------- operaciones
def validar_operaciones(ops: pd.DataFrame, bloque: str = "DESC") -> pd.DataFrame:
    """bloque: DESC (descubrimiento) o REP (sólo para la réplica pre-registrada de un nominado). Nunca HOLDOUT/TERMINAL."""
    if bloque not in ("DESC", "REP"): raise ValueError(f"bloque no permitido: {bloque}")
    falt = {"mercado", "sesion", "ts_entrada", "r_neto"} - set(ops.columns)
    if falt: raise ValueError(f"faltan columnas {sorted(falt)}")
    o = ops.copy()
    o["sesion"] = o["sesion"].astype("int64")
    o["ts_entrada"] = pd.to_datetime(o["ts_entrada"])
    if getattr(o["ts_entrada"].dt, "tz", None) is not None: raise ValueError("ts_entrada tiene que ser hora NY sin zona")
    if not np.isfinite(o["r_neto"].to_numpy(float)).all(): raise ValueError("r_neto con valores no finitos")
    for col in ("sesion", "sesion_salida"):
        if col in o.columns:
            malos = sorted({int(s) for s in o[col].unique() if a5_bloque(int(s)) != bloque})
            if malos: raise ValueError(f"{col} fuera de {bloque} (A5): {malos[:5]}… — la medición es sólo {bloque}")
    o["mes"] = o["sesion"] // 100
    return o.reset_index(drop=True)


# ----------------------------------------------------------------------------------------------------------- causalidad
def disponible(momento: str, sesion: np.ndarray, ts_entrada: pd.Series) -> np.ndarray:
    """True si un filtro con ese momento ya se conoce cuando entra la operación."""
    if momento not in MOMENTOS: raise ValueError(f"momento desconocido: {momento}")
    n = len(sesion)
    if momento in ("calendario", "cierre_previo", "entrada"): return np.ones(n, bool)
    dia = pd.to_datetime(pd.Series(sesion).astype(str), format="%Y%m%d").to_numpy()
    limite = pd.to_datetime(dia) + (pd.Timedelta(hours=10, minutes=31) if momento == "rango_inicial" else pd.Timedelta(hours=9, minutes=31))
    return (pd.to_datetime(ts_entrada).to_numpy() >= limite.to_numpy())


def condicion_por_operacion(ops: pd.DataFrame, cond: pd.DataFrame | None, filtro: str, momento: str) -> np.ndarray:
    """1.0 / 0.0 / NaN por operación. `cond`: índice (mercado, fecha) o columnas mercado, fecha y el filtro. Filtros `entrada` se
    calculan de la hora de la propia operación con `filtro_horario`."""
    if momento == "entrada":
        x = filtro_horario(filtro, ops["ts_entrada"])
    else:
        C = cond.reset_index() if "fecha" not in getattr(cond, "columns", []) else cond
        m = ops[["mercado", "sesion"]].merge(C[["mercado", "fecha", filtro]], how="left",
                                             left_on=["mercado", "sesion"], right_on=["mercado", "fecha"])
        x = m[filtro].to_numpy(float)
    x = np.where(disponible(momento, ops["sesion"].to_numpy(), ops["ts_entrada"]), x, np.nan)
    return x


# --------------------------------------------------------------------------------------------------------- horarios
SESIONES_HORA = {"ses_asia": (18 * 60, 2 * 60 + 59), "ses_europa": (3 * 60, 9 * 60 + 29), "ses_ny_apertura": (9 * 60 + 30, 11 * 60 + 29),
                 "ses_ny_almuerzo": (11 * 60 + 30, 13 * 60 + 59), "ses_ny_cierre": (14 * 60, 16 * 60 + 59)}


def filtro_horario(filtro: str, ts: pd.Series) -> np.ndarray:
    t = pd.to_datetime(ts)
    m = (t.dt.hour * 60 + t.dt.minute).to_numpy()
    if filtro.startswith("hora_"):
        return (t.dt.hour.to_numpy() == int(filtro[5:])).astype(float)
    if filtro in SESIONES_HORA:
        a, b = SESIONES_HORA[filtro]
        return (((m >= a) | (m <= b)) if a > b else ((m >= a) & (m <= b))).astype(float)
    raise ValueError(f"filtro horario desconocido: {filtro}")


# ----------------------------------------------------------------------------------------- filtros nuevos por sesión
def _feriados_nyse(y: int) -> set:
    """Feriados de cierre completo de NYSE por regla (no por hueco en los datos: en A5 hay meses enteros ausentes)."""
    def obs(d):
        return d - _dt.timedelta(days=1) if d.weekday() == 5 else d + _dt.timedelta(days=1) if d.weekday() == 6 else d
    def nth(m, wd, k):
        d = _dt.date(y, m, 1); d += _dt.timedelta(days=(wd - d.weekday()) % 7); return d + _dt.timedelta(weeks=k - 1)
    def last(m, wd):
        d = _dt.date(y, m + 1, 1) - _dt.timedelta(days=1) if m < 12 else _dt.date(y, 12, 31)
        return d - _dt.timedelta(days=(d.weekday() - wd) % 7)
    a = y % 19; b, c = divmod(y, 100); d, e = divmod(b, 4); f = (b + 8) // 25; g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30; i, k = divmod(c, 4); l = (32 + 2 * e + 2 * i - h - k) % 7; mm = (a + 11 * h + 22 * l) // 451
    pascua = _dt.date(y, (h + l - 7 * mm + 114) // 31, (h + l - 7 * mm + 114) % 31 + 1)
    s = {obs(_dt.date(y, 1, 1)), nth(1, 0, 3), nth(2, 0, 3), pascua - _dt.timedelta(days=2), last(5, 0), obs(_dt.date(y, 7, 4)),
         nth(9, 0, 1), nth(11, 3, 4), obs(_dt.date(y, 12, 25))}
    if y >= 2022: s.add(obs(_dt.date(y, 6, 19)))
    return s


def _habil(d: _dt.date, fer: set) -> bool:
    return d.weekday() < 5 and d not in fer


def _habiles_mes(y: int, m: int) -> list:
    fer = _feriados_nyse(y); d = _dt.date(y, m, 1); out = []
    while d.month == m:
        if _habil(d, fer): out.append(d)
        d += _dt.timedelta(days=1)
    return out


def _luna_nueva_cerca(d: _dt.date, dias: int = 3) -> bool:
    ref = _dt.date(2000, 1, 6); per = 29.530588853
    fase = ((d - ref).days % per)
    return min(fase, per - fase) <= dias


ELECCIONES_US = {2000: (11, 7), 2004: (11, 2), 2008: (11, 4), 2012: (11, 6), 2016: (11, 8), 2020: (11, 3), 2024: (11, 5)}


def condiciones_calendario_extra(fechas) -> pd.DataFrame:
    """Filtros de literatura que sólo dependen de la fecha (se conocen de antemano). Mismo índice que el catálogo."""
    fechas = np.asarray(sorted({int(f) for f in fechas}), np.int64)
    cols = ("pre_feriado", "turn_of_month_4", "mitad_mes", "semana_post_opex", "enero", "sell_in_may", "fin_trimestre",
            "luna_nueva", "semana_eleccion_us")
    X = {k: np.zeros(len(fechas)) for k in cols}
    for i, fe in enumerate(fechas):
        d = _dt.date(int(fe) // 10000, int(fe) // 100 % 100, int(fe) % 100)
        fer = _feriados_nyse(d.year) | _feriados_nyse(d.year + 1)
        sig = d + _dt.timedelta(days=1)
        while sig.weekday() >= 5: sig += _dt.timedelta(days=1)
        X["pre_feriado"][i] = _habil(d, fer) and sig in fer
        hab = _habiles_mes(d.year, d.month)
        X["turn_of_month_4"][i] = d in hab[-1:] + hab[:3]
        X["mitad_mes"][i] = d in hab[9:15]
        d1 = _dt.date(d.year, d.month, 1); tv = d1 + _dt.timedelta(days=(4 - d1.weekday()) % 7 + 14)
        X["semana_post_opex"][i] = tv + _dt.timedelta(days=3) <= d <= tv + _dt.timedelta(days=7)
        X["enero"][i] = d.month == 1
        X["sell_in_may"][i] = 5 <= d.month <= 10
        X["fin_trimestre"][i] = d.month in (3, 6, 9, 12) and d in hab[-5:]
        X["luna_nueva"][i] = _luna_nueva_cerca(d)
        el = ELECCIONES_US.get(d.year)
        X["semana_eleccion_us"][i] = bool(el) and abs((d - _dt.date(d.year, *el)).days) <= 3
    return pd.DataFrame(X, index=pd.Index(fechas, name="fecha"))


def _previo(x):
    return np.r_[np.nan, np.asarray(x, float)[:-1]]


def condiciones_sesion_extra(S: pd.DataFrame) -> pd.DataFrame:
    """Filtros extraídos de estrategias de EdgeLab, desde `catalogo_condiciones.resumen_sesiones` (precios ajustados por empalme,
    columna `contigua`). Ventanas sólo sobre sesiones contiguas: bajo A5 los meses HOLDOUT faltan y una ventana que los salte
    compararía precios de meses distintos. Por eso SMA200, momentum de 12 meses y drawdown de 252 días NO se construyen aquí
    (quedan `no_definible_A5`); la tendencia se mide con SMA20 contigua y la suma de retornos de 20 sesiones contiguas."""
    o, h, l, c = (S[k].to_numpy(float) for k in ("o", "h", "l", "c"))
    cont = S["contigua"].to_numpy(bool)
    n = len(S)
    rng = h - l
    ibs = np.where(rng > 0, (c - l) / np.where(rng > 0, rng, 1), np.nan)
    ibs_p = _previo(ibs)
    # bloque contiguo: id que cambia cada vez que la sesión no es contigua a la previa
    blq = np.cumsum(~cont)
    def ventana(x, w, f):
        out = np.full(n, np.nan); s = pd.Series(x)
        for b in np.unique(blq):
            ix = np.where(blq == b)[0]
            if len(ix) >= w: out[ix] = s.iloc[ix].rolling(w, min_periods=w).apply(f, raw=True).to_numpy()
        return out
    sma20 = ventana(c, 20, np.mean)
    ret = np.r_[np.nan, np.diff(c)]; ret[~cont] = np.nan
    mom20 = ventana(np.nan_to_num(ret, nan=0.0), 20, np.sum); mom20[~np.isfinite(sma20)] = np.nan
    X = {"ibs_bajo": np.where(np.isfinite(ibs_p), (ibs_p < 0.2).astype(float), np.nan),
         "ibs_alto": np.where(np.isfinite(ibs_p), (ibs_p > 0.8).astype(float), np.nan)}
    sp, cp = _previo(sma20), _previo(c)
    X["sobre_sma20"] = np.where(np.isfinite(sp), (cp > sp).astype(float), np.nan)
    mp = _previo(mom20)
    X["mom20_pos"] = np.where(np.isfinite(mp), (mp > 0).astype(float), np.nan)
    # 2026-12-12: la ventana de 20 contiguas queda definida en ~50 % de las sesiones bajo A5; la de 10 (VENTANA_NIVEL del catálogo)
    # es la versión medible. Elegida por cobertura de definición, sin mirar resultados.
    sma10 = ventana(c, 10, np.mean); s10 = _previo(sma10)
    X["sobre_sma10"] = np.where(np.isfinite(s10), (cp > s10).astype(float), np.nan)
    mom10 = ventana(np.nan_to_num(ret, nan=0.0), 10, np.sum); mom10[~np.isfinite(sma10)] = np.nan; m10 = _previo(mom10)
    X["mom10_pos"] = np.where(np.isfinite(m10), (m10 > 0).astype(float), np.nan)
    p930 = S["p930"].to_numpy(float) if "p930" in S else np.full(n, np.nan)
    c16p = _previo(S["c16"].to_numpy(float)) if "c16" in S else np.full(n, np.nan)
    atr = _previo(pd.Series(rng).rolling(20, min_periods=15).mean().to_numpy())
    ok = cont & np.isfinite(p930) & np.isfinite(c16p) & np.isfinite(atr)
    X["gap_arriba"] = np.where(ok, (p930 > c16p + 0.25 * atr).astype(float), np.nan)
    X["gap_abajo"] = np.where(ok, (p930 < c16p - 0.25 * atr).astype(float), np.nan)
    X["noche_sube"] = np.where(ok, (p930 > c16p).astype(float), np.nan)
    return pd.DataFrame(X, index=S.index)


MOMENTO_EXTRA = {**{k: "calendario" for k in ("pre_feriado", "turn_of_month_4", "mitad_mes", "semana_post_opex", "enero",
                                               "sell_in_may", "fin_trimestre", "luna_nueva", "semana_eleccion_us")},
                 **{k: "cierre_previo" for k in ("ibs_bajo", "ibs_alto", "sobre_sma20", "mom20_pos", "sobre_sma10", "mom10_pos")},
                 **{k: "apertura_ny" for k in ("gap_arriba", "gap_abajo", "noche_sube")}}


# ---------------------------------------------------------------------------------------------------------- medición
def placebo_meses(cond_por_sesion: pd.Series, rng: np.random.Generator) -> pd.Series:
    """Rota los meses de la condición (orden circular por mes, desplazamiento >= 1): conserva frecuencia y estructura dentro del
    mes, rompe la alineación con las operaciones."""
    s = cond_por_sesion.sort_index()
    mes = (s.index.to_numpy() // 100)
    meses = np.unique(mes)
    if len(meses) < 3: raise ValueError("placebo necesita >= 3 meses")
    k = int(rng.integers(1, len(meses)))
    destino = {m: meses[(i + k) % len(meses)] for i, m in enumerate(meses)}
    # para cada mes, tomar la secuencia del mes destino (recortada/repetida al largo del mes propio)
    out = np.empty(len(s)); vals = s.to_numpy(float)
    por_mes = {m: vals[mes == m] for m in meses}
    for m in meses:
        ix = np.where(mes == m)[0]; v = por_mes[destino[m]]
        out[ix] = np.resize(v, len(ix)) if len(v) else np.nan
    return pd.Series(out, index=s.index)


def evaluar_celda(ops: pd.DataFrame, x: np.ndarray) -> dict:
    """Controles 2 y 3 y la medición de una celda (estrategia × filtro). `x` de `condicion_por_operacion`."""
    defin = np.isfinite(x)
    sin_def = 1 - defin.mean()
    r = ops["r_neto"].to_numpy(float); mes = ops["mes"].to_numpy()
    nmeses = len(np.unique(mes))
    res = dict(n=len(ops), sin_definir=round(float(sin_def), 3))
    if sin_def > MAX_SIN_DEFINIR: return {**res, "estado": "NO_CAUSAL_O_SIN_DATO"}
    con = defin & (x == 1); sin = defin & (x == 0)
    cob = con.sum() / max(defin.sum(), 1)
    res["cobertura"] = round(float(cob), 3)
    if not (COB_MIN <= cob <= 1 - COB_MIN): return {**res, "estado": "DEGENERADO"}
    lados = {}
    for lado, mk in (("con", con), ("sin", sin)):
        nm = len(np.unique(mes[mk]))
        lados[lado] = dict(n=int(mk.sum()), frac_meses=round(nm / nmeses, 3), media=float(r[mk].mean()) if mk.any() else math.nan,
                           r_mes=float(r[mk].sum() / nmeses))
    res["lados"] = lados
    res["madre"] = dict(media=float(r.mean()), r_mes=float(r.sum() / nmeses))
    medibles = [l for l, v in lados.items() if v["n"] >= MIN_OPS and v["frac_meses"] >= MIN_FRAC_MESES]
    res["medibles"] = medibles
    res["estado"] = "MEDIBLE" if medibles else "POCAS_OPERACIONES"
    return res


def estadistico(ops: pd.DataFrame, x: np.ndarray, lado: str) -> float:
    """Diferencia de media por operación del lado contra el otro lado (con − sin, o sin − con)."""
    r = ops["r_neto"].to_numpy(float); d = np.isfinite(x)
    a, b = (x == 1) & d, (x == 0) & d
    if lado == "sin": a, b = b, a
    if not a.any() or not b.any(): return math.nan
    return float(r[a].mean() - r[b].mean())


def p_placebo(ops: pd.DataFrame, cond_ses: pd.DataFrame, filtro: str, momento: str, lado: str, n: int | None = None,
              semilla: int = 0) -> tuple[float, float]:
    """p unilateral del estadístico contra placebos de igual cobertura (rotación de meses por mercado). Devuelve (obs, p)."""
    n = N_PLACEBO if n is None else n
    x = condicion_por_operacion(ops, cond_ses, filtro, momento)
    obs = estadistico(ops, x, lado)
    rng = np.random.default_rng(semilla)
    C = cond_ses.reset_index() if "fecha" not in cond_ses.columns else cond_ses
    nul = []
    for _ in range(n):
        partes = []
        for mk, g in C.groupby("mercado"):
            s = placebo_meses(g.set_index("fecha")[filtro], rng)
            partes.append(pd.DataFrame({"mercado": mk, "fecha": s.index, filtro: s.to_numpy()}))
        nul.append(estadistico(ops, condicion_por_operacion(ops, pd.concat(partes), filtro, momento), lado))
    nul = np.asarray([v for v in nul if np.isfinite(v)])
    p = (1 + (nul >= obs).sum()) / (1 + len(nul)) if np.isfinite(obs) else math.nan
    return obs, float(p)


def bh(pvals, q: float = 0.10) -> np.ndarray:
    p = np.asarray(pvals, float); m = np.isfinite(p).sum(); out = np.zeros(len(p), bool)
    if m == 0: return out
    orden = np.argsort(np.where(np.isfinite(p), p, np.inf)); k = 0
    for i, j in enumerate(orden[:m], 1):
        if p[j] <= q * i / m: k = i
    out[orden[:k]] = True
    return out


# ------------------------------------------------------------------------------------- placebo vectorizado (v2, 2026-12-12)
# Revisión del 2026-12-12: (a) `p_placebo` no servía para filtros horarios (no tienen tabla por sesión); (b) con miles de celdas era
# lento. `RotacionesMercado` sortea UNA vez por mercado las rotaciones de meses (mismas rotaciones para todos los filtros) y cada
# celda es un gather vectorizado. Para filtros `entrada` el nulo permuta la condición entre operaciones del mismo mes (conserva la
# cobertura mensual). La equivalencia con `p_placebo` (misma regla de rotación) está en el test.

def rotacion_indices(fechas: np.ndarray, k: int) -> np.ndarray:
    """Índice fuente para cada sesión cuando los meses se rotan k lugares (misma regla que `placebo_meses`)."""
    fechas = np.asarray(fechas); mes = fechas // 100; meses = np.unique(mes)
    pos = {m: np.where(mes == m)[0] for m in meses}
    out = np.empty(len(fechas), np.int64)
    for i, m in enumerate(meses):
        src = pos[meses[(i + k) % len(meses)]]; dst = pos[m]
        out[dst] = np.resize(src, len(dst))
    return out


class RotacionesMercado:
    def __init__(self, fechas_por_mercado: dict, n: int | None = None, semilla: int = 0):
        n = N_PLACEBO if n is None else n
        rng = np.random.default_rng(semilla); self.n = n; self.fechas = {}; self.rot = {}
        for mk in sorted(fechas_por_mercado):
            f = np.asarray(sorted(set(int(x) for x in fechas_por_mercado[mk])), np.int64); nm = len(np.unique(f // 100))
            if nm < 3: continue
            ks = rng.integers(1, nm, size=n)
            self.fechas[mk] = f; self.rot[mk] = np.stack([rotacion_indices(f, int(k)) for k in ks])


def _stats(r: np.ndarray, X: np.ndarray) -> np.ndarray:
    """con − sin por fila de X (filas = réplicas)."""
    d = np.isfinite(X); a = d & (X == 1); b = d & (X == 0)
    na, nb = a.sum(1), b.sum(1)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where((na > 0) & (nb > 0), (a * r).sum(1) / na - (b * r).sum(1) / nb, np.nan)


def p_placebo_rapido(ops: pd.DataFrame, x: np.ndarray, cond: pd.DataFrame | None, filtro: str, momento: str,
                     rot: RotacionesMercado | None, semilla: int = 0) -> dict:
    """p unilateral de los dos lados ({'con': (obs, p), 'sin': (obs, p)}) contra el nulo de igual cobertura."""
    r = ops["r_neto"].to_numpy(float); obs = float(_stats(r, x[None, :])[0])
    disp = disponible(momento, ops["sesion"].to_numpy(), ops["ts_entrada"]) if momento != "entrada" else np.ones(len(ops), bool)
    if momento == "entrada":
        rng = np.random.default_rng(semilla); mes = ops["mes"].to_numpy(); X = np.empty((N_PLACEBO, len(ops)))
        grupos = [np.where(mes == m)[0] for m in np.unique(mes)]
        for i in range(N_PLACEBO):
            xi = x.copy()
            for g in grupos: xi[g] = x[rng.permutation(g)]
            X[i] = xi
    else:
        X = np.full((rot.n, len(ops)), np.nan)
        C = cond.reset_index() if "fecha" not in cond.columns else cond
        for mk, g in C.groupby("mercado"):
            if mk not in rot.fechas: continue
            f = rot.fechas[mk]; s = g.set_index("fecha")[filtro].reindex(f).to_numpy(float)
            sel = np.where(ops["mercado"].to_numpy() == mk)[0]
            j = np.searchsorted(f, ops["sesion"].to_numpy()[sel]); ok = (j < len(f))
            ok[ok] = f[j[ok]] == ops["sesion"].to_numpy()[sel][ok]
            cols = sel[ok]; X[:, cols] = s[rot.rot[mk][:, j[ok]]]
        X[:, ~disp] = np.nan
    nul = _stats(r, X); nul = nul[np.isfinite(nul)]
    if not np.isfinite(obs) or not len(nul): return {"con": (obs, math.nan), "sin": (-obs if np.isfinite(obs) else obs, math.nan)}
    return {"con": (obs, float((1 + (nul >= obs).sum()) / (1 + len(nul)))),
            "sin": (-obs, float((1 + (nul <= obs).sum()) / (1 + len(nul))))}


# ------------------------------------------------------------------------------- estado target-free de una celda (v2)
MIN_DEFINIDAS = 0.30   # sin dato: el filtro tiene que estar definido en >= 30 % de las operaciones (DIX/VIX9D empiezan en 2011)


def estado_celda(ops: pd.DataFrame, x: np.ndarray, momento: str) -> dict:
    """Controles sin mirar R. Separa NO_CAUSAL (el filtro no se conoce a la hora de entrada en > 20 % de las operaciones) de
    SIN_DATO (el dato no existe: serie que empieza tarde o mercado sin M1). Las operaciones sin dato se excluyen de la celda y la
    madre de comparación es la misma estrategia en las operaciones definidas; los meses se cuentan sobre los meses definidos."""
    disp = disponible(momento, ops["sesion"].to_numpy(), ops["ts_entrada"]) if momento != "entrada" else np.ones(len(ops), bool)
    res = dict(n=len(ops), no_causal=round(float(1 - disp.mean()), 3))
    if 1 - disp.mean() > MAX_SIN_DEFINIR: return {**res, "estado": "NO_CAUSAL"}
    defin = np.isfinite(x); res["definidas"] = round(float(defin.mean()), 3)
    if defin.mean() < MIN_DEFINIDAS: return {**res, "estado": "SIN_DATO"}
    con = defin & (x == 1); sin = defin & (x == 0); cob = con.sum() / defin.sum(); res["cobertura"] = round(float(cob), 3)
    if not (COB_MIN <= cob <= 1 - COB_MIN): return {**res, "estado": "DEGENERADO"}
    mes = ops["mes"].to_numpy(); nm = len(np.unique(mes[defin])); med = []
    for lado, mk in (("con", con), ("sin", sin)):
        res[f"n_{lado}"] = int(mk.sum())
        if mk.sum() >= MIN_OPS and len(np.unique(mes[mk])) / nm >= MIN_FRAC_MESES: med.append(lado)
    res["medibles"] = med; res["estado"] = "MEDIBLE" if med else "POCAS_OPERACIONES"
    return res


# ---------------------------------------------------------------- nulo por permutación de bloques de meses (v3, 2026-12-12)
# Error encontrado al revisar la corrida 1 del lote 1: la rotación circular sólo tiene (meses − 1) placebos DISTINTOS (~150), así
# que el p mínimo es ~1/150 y BH sobre 1.364 lados no puede rechazar nunca. La corrida se descarta (GUIA_GRILLA_MASIVA). Nulo nuevo:
# se permutan bloques de BLOQUE_MESES meses consecutivos (conserva la persistencia dentro del bloque y la cobertura por mes);
# p en dos etapas: N_ETAPA1 réplicas para todos y N_ETAPA2 para los que quedan con p <= P_REFINAR (refinamiento de Monte Carlo del
# mismo p; no cambia la hipótesis). Calibración: corrida sobre ruido y corrida con filtros falsos (la condición real desplazada
# 6 meses + k años, que conserva la persistencia y la autocorrelación reales).
BLOQUE_MESES = 3
N_ETAPA1 = 2000
N_ETAPA2 = 50000
P_REFINAR = 0.01


def bloques_de_meses(fechas: np.ndarray, bloque: int | None = None):
    bloque = BLOQUE_MESES if bloque is None else bloque
    fechas = np.asarray(fechas); mes = fechas // 100; meses = np.unique(mes)
    pos = [np.where(mes == m)[0] for m in meses]
    return [pos[i:i + bloque] for i in range(0, len(pos), bloque)]


def permutacion_indices(B: list, rng: np.random.Generator, n_ses: int) -> np.ndarray:
    """Índice fuente por sesión cuando los bloques de meses se permutan al azar (cada mes toma el mes en la misma posición del
    bloque destino; si el destino es más corto, el último mes; largos distintos se ajustan con resize)."""
    out = np.empty(n_ses, np.int64); perm = rng.permutation(len(B))
    for i, j in enumerate(perm):
        src_b, dst_b = B[j], B[i]
        for k, dst in enumerate(dst_b):
            src = src_b[min(k, len(src_b) - 1)]
            out[dst] = np.resize(src, len(dst))
    return out


class PermutacionesMercado:
    def __init__(self, fechas_por_mercado: dict, n: int | None = None, semilla: int = 0, bloque: int | None = None):
        n = N_ETAPA1 if n is None else n
        bloque = BLOQUE_MESES if bloque is None else bloque
        self.n = n; self.semilla = semilla; self.fechas = {}; self.B = {}; self.rot = {}
        for i, mk in enumerate(sorted(fechas_por_mercado)):
            f = np.asarray(sorted(set(int(x) for x in fechas_por_mercado[mk])), np.int64)
            self.fechas[mk] = f; self.B[mk] = bloques_de_meses(f, bloque)
            rng = np.random.default_rng([semilla, i])
            self.rot[mk] = np.stack([permutacion_indices(self.B[mk], rng, len(f)) for _ in range(n)]).astype(np.int32)

    def matriz(self, mk: str, n: int, semilla: int) -> np.ndarray:
        rng = np.random.default_rng([semilla, 7, len(mk)])
        return np.stack([permutacion_indices(self.B[mk], rng, len(self.fechas[mk])) for _ in range(n)]).astype(np.int32)


def _nulo_x(ops, x, cond, filtro, momento, perm, n, semilla, etapa2=False):
    disp = disponible(momento, ops["sesion"].to_numpy(), ops["ts_entrada"]) if momento != "entrada" else np.ones(len(ops), bool)
    if momento == "entrada":
        rng = np.random.default_rng([semilla, 11 if etapa2 else 3]); mes = ops["mes"].to_numpy(); X = np.empty((n, len(ops)))
        grupos = [np.where(mes == m)[0] for m in np.unique(mes)]
        for i in range(n):
            xi = x.copy()
            for g in grupos: xi[g] = x[rng.permutation(g)]
            X[i] = xi
        return X
    X = np.full((n, len(ops)), np.nan)
    C = cond.reset_index() if "fecha" not in cond.columns else cond
    for mk, g in C.groupby("mercado"):
        sel = np.where(ops["mercado"].to_numpy() == mk)[0]
        if not len(sel) or mk not in perm.fechas: continue
        f = perm.fechas[mk]; s = g.set_index("fecha")[filtro].reindex(f).to_numpy(float)
        ses = ops["sesion"].to_numpy()[sel]; j = np.searchsorted(f, ses); ok = j < len(f); ok[ok] = f[j[ok]] == ses[ok]
        idx = perm.matriz(mk, n, semilla) if etapa2 else perm.rot[mk][:n]
        X[:, sel[ok]] = s[idx[:, j[ok]]]
    X[:, ~disp] = np.nan
    return X


def p_permutacion(ops, x, cond, filtro, momento, perm, semilla: int = 0) -> dict:
    """p unilateral de los dos lados con el nulo de bloques de meses, en dos etapas (ver arriba)."""
    r = ops["r_neto"].to_numpy(float); obs = float(_stats(r, x[None, :])[0])
    if not np.isfinite(obs): return {"con": (obs, math.nan, 0), "sin": (obs, math.nan, 0)}
    def p_de(nul):
        nul = nul[np.isfinite(nul)]
        return ((1 + (nul >= obs).sum()) / (1 + len(nul)), (1 + (nul <= obs).sum()) / (1 + len(nul)), len(nul))
    pc, ps, nn = p_de(_stats(r, _nulo_x(ops, x, cond, filtro, momento, perm, perm.n, semilla)))
    if min(pc, ps) <= P_REFINAR:
        nul = np.concatenate([_stats(r, _nulo_x(ops, x, cond, filtro, momento, perm, 5000, semilla + 1000 * k, etapa2=True))
                              for k in range(N_ETAPA2 // 5000)])
        pc, ps, nn = p_de(nul)
    return {"con": (obs, float(pc), nn), "sin": (-obs, float(ps), nn)}
