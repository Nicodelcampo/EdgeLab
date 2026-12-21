"""Generador de estrategias con punto de partida VÁLIDO (2026-12-01).

Pedido de Nico: «un motor o generador que permita generar estrategias a probar de manera estandarizada y sistemática, que el punto de
partida sea válido (que el riesgo de que haya sido en vano por costos, fricciones, n, potencia, etc. sea mínimo). Referente: mayor
volumen de ideas distintas → mayor probabilidad de estrategias rentables y aplicables, sobre todo (no únicamente) en prop firms».

Dónde encaja: ANTES de la cadena estándar (tablas → a5_campana → Kaggle → DESC → REP). Lo que ya existía resolvía cómo MEDIR una idea;
esto resuelve cuáles vale la pena medir. Cada compuerta es un error que EdgeLab ya pagó, convertido en código que corre sin retornos
con signo (no gasta ni contamina datos):

  G0 causalidad ........ decisión en la primera M1 de una ventana de 5 min y salida por reloj aritmético (preflight de `tablas`)
  G1 fricción/riesgo ... mediana ≤ 0,08 R con el contrato mini Y con el micro (EXTERNAS-28: 110/114 muertas por stops de M1)
  G2 ventaja requerida . fricción / media |Δprecio de la tenencia| ≤ 0,07 (ventaja máxima creíble por operación). Con la v1 (≥ 3×) se
                         admitían reglas que necesitaban acertar un tercio del movimiento sólo para cubrir el costo (ORO-A5: neto
                         −0,02…−0,08 «por construcción»)
  G3 N ................. ≥ 30 en DESC y ≥ 30 esperadas en REP y en HOLDOUT A5 (V1; EXPZ, LuxImb, ORB, GEX quedaron sin potencia)
  G4 potencia .......... efecto mínimo detectable de UNA lectura REP+HOLDOUT al nivel LORD++ ≤ la ventaja creíble (0,07 × media |R|,
                         la misma vara que G2: si existe la ventaja máxima creíble, la lectura la ve; K27/K42/K49);
                         el desvío del R por operación sale del movimiento SIN signo (raíz de la media de R²), no del resultado
  G5 prop .............. plana antes de las 16:45 ET dentro de una sesión CME (Lucid y similares), y riesgo por operación con 1 micro
                         ≤ fracción declarada de la pérdida diaria / máxima del plan de referencia (`config/propfirms`)
  G6 novedad ........... el mecanismo no está en NO_REPETIR (`FACTORES`) y la regla no repite los días/lados de otra ya elegida
                         (Jaccard de (sesión, lado) > 0,6 = la misma apuesta: «N diluye sólo con mecanismos distintos»)
  G7 presupuesto ....... se eligen por información por mes (N_lectura / sd², ∝ 1/MDE²) con topes por mecanismo e instrumento; todo lo
                         generado se cuenta como prueba (también lo descartado), así el volumen de ideas no se paga con falsos positivos

Una REGLA es un dict (JSON) con un vocabulario fijo:
  id, mecanismo, inst, reloj ("NY" | "LD" | "TK"), lado ("cont" | "rev" | 1 | -1),
  cond: {"tipo": "mov", "t0": T|"apertura", "t1": T, "u": x}          |Δ precio t0→t1| > u·ATR20; signo = el del movimiento
        {"tipo": "quiebre", "t0", "t1", "t2"}                          primer cierre fuera del rango [t0,t1) entre t1 y t2
        {"tipo": "falso_quiebre", "t0", "t1", "t2"}                    rompe el rango y cierra adentro entre t1 y t2 (signo = lado roto)
        {"tipo": "compresion", "u": x}                                 ATR5 < u·ATR20 (sesiones cerradas); signo +1
        {"tipo": "iv_z", "serie": "vix"|"vxn"|"gvz"|"rvx", "u": z}     z6 del cierre previo < u (CBOE, conocido antes de la sesión); +1
        {"tipo": "dia", "dias": [0..4]}                                día de la semana NY de la sesión; signo +1
        {"tipo": "vispera"}                                            la sesión siguiente del calendario de mercado no es la próxima
                                                                       hábil (feriado); calendario publicado de antemano; signo +1
        {"tipo": "siempre"}                                            control de exposición
  entrada: T (o "apertura" = primera M1 de la sesión CME), salida: T (misma sesión), stop_atr: m, (opcional) filtro: otra cond (AND)
  justificacion, refutacion, fuente
T = "HH:MM" en el reloj de la regla (NY/Londres/Tokio con su zona horaria real, K58). La sesión CME va de 18:00 a 17:00 NY.
"""
from __future__ import annotations

import glob
import json
import math
import os
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
ZONAS = {"NY": "America/New_York", "LD": "Europe/London", "TK": "Asia/Tokyo"}
FIN_ANALISIS = 20250731                                                 # ventana DESC/REP de A5 (la de calibración arranca 2025-08-05)
FIN_CALIBRACION = 20260331
EJECUCIONES = [("PRECIOS", "obj", "stop", "fin_t")]          # salida por HORA (motor único, 2026-12-01)
# 2026-12-01 (revisión de Nico tras ORO-A5: «el rango tan acotado puede venir de cómo se generó»): con |mov|/fricción ≥ 3 la regla
# necesitaba acertar la dirección con una ventaja de 1/3 del movimiento típico sólo para cubrir el costo: implausible (las reglas de
# EdgeLab con ventaja real andan en 0,05–0,10 del movimiento por operación). ORO-A5 tenía mediana 5,6; gen_indices1 v1, 7,4.
# Ahora: ventaja REQUERIDA = fricción / E|mov| ≤ EDGE_MAX_CREIBLE, y el MDE se compara con la fricción (misma unidad), no con 0,10 R.
UMBRALES = dict(friccion_R=0.08, edge_max_creible=0.07, n_min=30, potencia=0.80, prop_riesgo_frac=0.25,
                jaccard_max=0.6, flat_prop_ny="16:45")
MICRO = {"NQ": "MNQ", "ES": "MES", "YM": "MYM", "RTY": "M2K", "GC": "MGC", "CL": "MCL",
         "6E": "M6E", "6B": "M6B", "6J": "MJY", "HG": "MHG", "SI": "SIL"}
VALOR_PUNTO = {
    "NQ": 20, "ES": 50, "YM": 5, "RTY": 50, "GC": 100, "CL": 1000,
    "6E": 125_000, "6B": 62_500, "6J": 12_500_000, "ZB": 1000, "ZN": 1000, "HG": 25_000, "SI": 5000,
    "MNQ": 2, "MES": 5, "MYM": 0.5, "M2K": 5, "MGC": 10, "MCL": 100,
    "M6E": 12_500, "M6B": 6_250, "MJY": 1_250_000, "MHG": 2500, "SIL": 1000,
}


# ------------------------------------------------------------------------------------------------- relojes y sesiones
def _min(T: str) -> int:
    h, m = map(int,T.split(":"))
    if not (0 <= h < 24 and 0 <= m < 60):
        raise ValueError(f"hora inválida: {T}")
    return h * 60 + m


APERTURA_SESION = {"NY": 18 * 60, "LD": 22 * 60, "TK": 7 * 60}            # desde esa hora local, el minuto pertenece a la sesión CME siguiente


def _min_r(T: str, reloj: str = "NY") -> int:
    """Hora local → minuto «de sesión» del reloj (negativo si es antes de la medianoche local pero ya dentro de la sesión CME).
    Las plantillas no usan horas en la franja ambigua del cambio de hora (Londres 22:00–23:00)."""
    m = _min(T); return m - 1440 if m >= APERTURA_SESION[reloj] else m


def relojes(t) -> dict:
    """Minuto de APERTURA de cada M1 en cada reloj, «de sesión» (la sesión CME arranca 18:00 NY: los minutos anteriores a la apertura
    de la sesión en ese reloj quedan negativos para que el orden dentro de la sesión sea creciente)."""
    t0 = np.asarray(t, np.int64) - 60
    hora = t0 // 3600 * 3600
    uh, inv = np.unique(hora, return_inverse=True)
    idx = pd.to_datetime(uh, unit="s", utc=True); resto = (t0 - hora) // 60
    out = {}
    ny = idx.tz_convert(ZONAS["NY"])
    for k, z in ZONAS.items():
        loc = idx.tz_convert(z)
        m = (loc.hour.to_numpy() * 60)[inv] + resto
        # minuto de la apertura de la sesión CME (18:00 NY) en este reloj, para esa hora
        corr = ((loc.hour.to_numpy() - ny.hour.to_numpy()) % 24)[inv]
        ap = (18 * 60 + corr * 60) % 1440
        out[k] = np.where(m >= ap, m - 1440, m).astype(np.int64)
    out["dow"] = ny.dayofweek.to_numpy()[inv]
    return out


def _en(mins, a, b, T, ancho=5):
    m = mins[a:b]; w = np.flatnonzero((m >= T - 1) & (m < T - 1 + ancho))
    return a + int(w[0]) if len(w) else -1


def _sesiones(ses, h, l, c):
    u, ini = np.unique(ses, return_index=True); fin = np.r_[ini[1:], len(ses)]
    H = np.array([h[a:b].max() for a, b in zip(ini, fin)]); L = np.array([l[a:b].min() for a, b in zip(ini, fin)]); C = c[fin - 1]
    pc = np.r_[np.nan, C[:-1]]
    tr = np.maximum(H - L, np.maximum(np.abs(H - pc), np.abs(L - pc))); tr[0] = H[0] - L[0]
    s = pd.Series(tr)
    return u, ini, fin, s.rolling(20).mean().shift(1).to_numpy(), s.rolling(5).mean().shift(1).to_numpy()


@lru_cache(maxsize=1)
def _cboe() -> pd.DataFrame:
    roots = [Path(os.environ["EDGELAB_M1NT8_DIR"])] if os.environ.get("EDGELAB_M1NT8_DIR") else []
    roots += [ROOT / "data" / "m1nt8", Path("E:/EdgeLab-fundedsync/data/m1nt8")]
    roots += [Path(p).parent for p in glob.glob("/kaggle/input/**/cboe_volatility_daily.parquet", recursive=True)]
    for d in roots:
        if (d / "cboe_volatility_daily.parquet").exists():
            v = pd.read_parquet(d / "cboe_volatility_daily.parquet")
            v.index = pd.to_datetime(v.index).strftime("%Y%m%d").astype(int)
            cal = d / "us_market_events_calendar_2006_2026.parquet"
            v.attrs["habiles"] = sorted(pd.to_datetime(pd.read_parquet(cal).index).strftime("%Y%m%d").astype(int)) if cal.exists() else []
            return v
    return pd.DataFrame()


@lru_cache(maxsize=8)
def _ivz(serie: str) -> dict:
    v = _cboe()
    col = f"{serie}_prev_close"
    if v.empty or col not in v: return {}
    s = v[col].dropna(); z = (s - s.rolling(6).mean()) / s.rolling(6).std()
    return {int(k): float(x) for k, x in z.items() if np.isfinite(x)}


@lru_cache(maxsize=1)
def _visperas() -> set:
    """Sesiones cuya siguiente fecha hábil del calendario de mercado (publicado de antemano) salta un día hábil de semana: víspera de
    feriado. Sin calendario → vacío (la regla no dispara)."""
    hab = _cboe().attrs.get("habiles", []) if not _cboe().empty else []
    out = set()
    for a, b in zip(hab[:-1], hab[1:]):
        da, db = pd.Timestamp(str(a)), pd.Timestamp(str(b))
        if len(pd.bdate_range(da, db)) > 2: out.add(int(a))
    return out


# ------------------------------------------------------------------------------------------------- motor de eventos
def _cond(cd, R, s_, i, a, b, A, atr5, c, o, h, l):
    """(dispara, signo, k_decision_min) de una condición en la sesión. Todo con velas ≤ la decisión y sesiones cerradas."""
    tipo = cd["tipo"]
    if tipo == "siempre": return True, 1
    if tipo == "compresion": return bool(np.isfinite(atr5) and atr5 < cd["u"] * A), 1
    if tipo == "iv_z":
        z = _ivz(cd["serie"]).get(int(s_)); return bool(z is not None and z < cd["u"]), 1
    if tipo == "dia": return bool(R["wd"][i] in cd["dias"]), 1
    if tipo == "vispera": return int(s_) in _visperas(), 1
    mins = R["mins"]; rj = R["reloj"]
    if tipo == "mov":
        k0 = a if cd["t0"] == "apertura" else _en(mins, a, b, _min_r(cd["t0"], rj)); k1 = _en(mins, a, b, _min_r(cd["t1"], rj))
        if k0 < 0 or k1 <= k0: return False, 0
        R["conocida"] = k1
        ref = o[a] if cd["t0"] == "apertura" else c[k0]; mv = c[k1] - ref
        return bool(abs(mv) > cd["u"] * A and mv != 0), int(np.sign(mv))
    if tipo in ("quiebre", "falso_quiebre"):
        k0, k1 = _en(mins, a, b, _min_r(cd["t0"], rj)), _en(mins, a, b, _min_r(cd["t1"], rj))
        if k0 < 0 or k1 <= k0: return False, 0
        Hr, Lr = h[k0 + 1:k1 + 1].max(), l[k0 + 1:k1 + 1].min()
        sel = a + np.flatnonzero((mins[a:b] >= _min_r(cd["t1"], rj)) & (mins[a:b] < _min_r(cd["t2"], rj)))
        fuera = 0
        for q in sel:
            if q <= k1: continue
            if tipo == "quiebre":
                if c[q] > Hr: R["k_cond"] = q; return True, 1
                if c[q] < Lr: R["k_cond"] = q; return True, -1
            else:
                if fuera == 0:
                    if h[q] > Hr:
                        fuera = 1
                        if not cd.get("misma_vela", False):
                            continue
                    elif l[q] < Lr:
                        fuera = -1
                        if not cd.get("misma_vela", False):
                            continue
                if fuera and Lr < c[q] < Hr: R["k_cond"] = q; return True, fuera
        return False, 0
    raise ValueError(f"condición desconocida: {tipo}")


def _bloques_motor(u):
    from edgelab.holdout import a5_bloque
    if len(u) and (u.min() < 19000101 or np.any(u != u.astype(int))):
        raise ValueError("se requieren sesiones YYYYMMDD")
    return np.array([a5_bloque(int(f)) for f in u], dtype=str)


def _historia_por_bloque(ses, h, l, c, permitidos):
    """Calcular estado sólo en tramos autorizados y devolver índices del contexto original."""
    from edgelab.sdk.stats import bloques_contiguos
    u, ini = np.unique(ses, return_index=True)
    bloques = _bloques_motor(u)
    if not len(u):
        return
    bid = bloques_contiguos(u, bloques)
    for j in np.flatnonzero(np.r_[True, np.diff(bid) != 0]):
        if bloques[j] not in permitidos:
            continue
        fin = np.searchsorted(bid, bid[j], side="right")
        a, b = ini[j], ini[fin] if fin < len(u) else len(ses)
        f, i, k, atr, atr5 = _sesiones(ses[a:b],h[a:b],l[a:b],c[a:b])
        yield from zip(f, a+i, a+k, atr, atr5)


def eventos_de(reglas: list, ctx: dict, solo_bloques=("DESC", "REP"), calibracion: bool = False) -> pd.DataFrame:
    """Contrato de `tablas`/`ejecucion`: una fila por (regla, sesión) que dispara; columnas k, lado, ref, ext, rg, obj, stop, fin y una
    booleana por regla. Sólo sesiones DESC/REP de A5 (el HOLDOUT, el EMBARGO y TERMINAL nunca se calculan en análisis).

    La calibración no autoriza reclasificar una fecha A5. No inferir autorización del rango del contexto.
    """
    if not set(solo_bloques) <= {"DESC","REP"}:
        raise ValueError("bloques no permitidos")
    if len({r["id"] for r in reglas}) != len(reglas):
        raise ValueError("id de regla repetido")
    t = np.asarray(ctx["t"], np.int64); o, h, l, c = (np.asarray(ctx[x], float) for x in "ohlc")
    ses = np.asarray(ctx["ses"], np.int64)
    if any(x.shape != t.shape for x in (ses,o,h,l,c)) or (np.diff(t)<=0).any() or (np.diff(ses)<0).any():
        raise ValueError("series M1 desalineadas o no ordenadas")
    rl = relojes(t)
    filas = []
    for s_, a, b, A, a5 in _historia_por_bloque(ses,h,l,c,solo_bloques):
        if not (np.isfinite(A) and A > 0): continue
        wd = [pd.Timestamp(str(s_)).dayofweek]
        for rg in reglas:
            rj = rg.get("reloj", "NY"); mins = rl[rj]
            R = dict(mins=mins, wd=wd, reloj=rj)
            ok, sg = _cond(rg["cond"], R, s_, 0, a, b, A, a5, c, o, h, l)
            if not ok: continue
            F = dict(mins=mins, wd=wd, reloj=rj)
            if rg.get("filtro"):
                ok2, _ = _cond(rg["filtro"], F, s_, 0, a, b, A, a5, c, o, h, l)
                if not ok2: continue
            if rg["entrada"] == "apertura": k = a if rl["NY"][a] < -300 else -1           # primera M1 de la sesión, abierta 18:00–18:59 NY
            elif rg["entrada"] == "cond": k = R.get("k_cond", -1)
            else: k = _en(mins, a, b, _min_r(rg["entrada"], rj))
            if k < 0: continue
            if any(max(z.get("conocida",-1), z.get("k_cond",-1)) > k for z in (R,F)):
                raise ValueError(f"{rg['id']}: condición o filtro posterior a la decisión")
            lado = sg if rg["lado"] == "cont" else (-sg if rg["lado"] == "rev" else int(rg["lado"]))
            dmin = _min_r(rg["salida"], rj) - int(mins[k]) - 1             # minutos entre el cierre de k y el cierre de la última vela
            if dmin <= 0 or lado == 0: continue
            kf = float(t[k] + dmin * 60)                                    # hora de salida (aritmética: no mira velas futuras)
            r = rg["stop_atr"] * A; st = c[k] - lado * r
            ob = c[k] + lado * 100 * r if rg.get("objetivo") is None else c[k] + lado * rg["objetivo"] * r
            filas.append(dict(k=k, lado=lado, ref=ob, ext=st, rg=r, obj=ob, stop=st, fin_t=kf, regla=rg["id"]))
    cols = ["k", "lado", "ref", "ext", "rg", "obj", "stop", "fin_t"]
    ids = [r["id"] for r in reglas]
    if not filas: return pd.DataFrame(columns=cols + ids)
    E = pd.DataFrame(filas)
    for x in ids: E[x] = E.regla == x
    return E[cols + ids].astype({"k": np.int64, "lado": np.int64}).sort_values(["k", "lado"], kind="mergesort").reset_index(drop=True)


# ------------------------------------------------------------------------------------------------- compuertas
def _friccion(inst, ref_px: float | None = None):
    from edgelab import costos as C
    from edgelab.research.embudo_runners import friccion
    with C.estimados_permitidos("generador_viable: spread estimado declarado en cada pre-registro generado"):
        val = float(friccion(inst)[0])
    # CME 6J/MJY cotiza en USD/JPY (~0.0085): si la serie viene en USDJPY (JPY/USD ~ 115), convertir fricción a puntos JPY
    if inst in ("6J", "MJY") and ref_px is not None and ref_px > 1.0:
        val = val * (float(ref_px) ** 2)
    return val


def _no_repetir() -> set:
    f = ROOT / "config/generador/no_repetir.json"
    return set(json.loads(f.read_text(encoding="utf-8"))) if f.exists() else set()


def _plan_prop():
    f = ROOT / "config/propfirms/catalogo_20261122_multiprop.json"
    planes = json.loads(f.read_text(encoding="utf-8")) if f.exists() else []
    lucid = [p for p in planes if p.get("firm") == "Lucid"] or planes
    return lucid[0] if lucid else dict(daily_loss_limit=1200.0, max_loss=2000.0)


def viabilidad(reglas: list, ctx: dict, inst: str, familia: str = "GENERADOR") -> pd.DataFrame:
    """Compuertas G1–G6 por regla, sin retornos con signo. G6 por días repetidos se aplica en `seleccionar`."""
    from edgelab.holdout import a5_bloque
    E = eventos_de(reglas, ctx, solo_bloques=("DESC",))
    c = np.asarray(ctx["c"], float); ses = np.asarray(ctx["ses"], np.int64)
    rl_ny = relojes(np.asarray(ctx["t"], np.int64))["NY"]
    u = np.unique(ses); blo = pd.Series([a5_bloque(int(x)) for x in u])
    n_ses = {b: int((blo == b).sum()) for b in ("DESC", "REP", "HOLDOUT")}
    ref_px = float(np.nanmedian(c)) if len(c) else None
    fr = _friccion(inst, ref_px=ref_px); frm = _friccion(MICRO[inst], ref_px=ref_px) if inst in MICRO else fr
    plan = _plan_prop(); dll = plan.get("daily_loss_limit") or plan.get("max_loss", 2000.0)
    try:
        from edgelab.funnel.libro_lord import LibroLord
        alfa = LibroLord().nivel(familia)
    except Exception:
        alfa = 0.01
    from statistics import NormalDist
    norm = NormalDist()                      # sin scipy (fuera del lock): inv_cdf == scipy.stats.norm.ppf
    z = norm.inv_cdf(1 - alfa) + norm.inv_cdf(UMBRALES["potencia"])
    nr = _no_repetir(); filas = []
    for rg in reglas:
        m = E[rg["id"]].to_numpy(bool) if rg["id"] in E else np.zeros(0, bool)
        k = E.k.to_numpy()[m]; r = E.rg.to_numpy()[m]
        kf = np.clip(np.searchsorted(np.asarray(ctx["t"], float), E.fin_t.to_numpy()[m], side="right") - 1, 0, len(c) - 1)
        n = int(m.sum())
        mov = np.abs(c[kf] - c[k]) if n else np.zeros(0)
        top_r = max(float(rg["objetivo"]), 1.0) if rg.get("objetivo") is not None else 5.0
        x = np.minimum(mov / r, top_r) if n else np.zeros(0)                     # |R| según TP declarado (sin cap artificial a 1 R en salida por hora)
        sd = float(np.sqrt(np.mean(x ** 2))) if n else float("nan")
        dias = len(np.unique(ses[k])) if n else 0
        tasa = dias / max(n_ses["DESC"], 1)
        n_lect = tasa * (n_ses["REP"] + n_ses["HOLDOUT"])
        mde = z * sd / math.sqrt(n_lect) if n_lect > 0 and np.isfinite(sd) else float("inf")
        flat = _min_r(UMBRALES["flat_prop_ny"], "NY")                      # 16:45 NY: Lucid y similares cierran todo
        prop = bool(n and int(rl_ny[kf].max()) < flat)                     # TODAS las salidas antes del cierre obligatorio
        riesgo_usd_micro = float(np.median(r)) * VALOR_PUNTO.get(MICRO.get(inst, inst), 1) if n else float("nan")
        g = dict(id=rg["id"], mecanismo=rg["mecanismo"], inst=inst, n_desc=n, por_anio=round(n / max(n_ses["DESC"], 1) * 252, 1),
                 n_rep_esp=round(tasa * n_ses["REP"], 1), n_hold_esp=round(tasa * n_ses["HOLDOUT"], 1),
                 friccion_R=round(float(np.median(fr / r)), 4) if n else None, friccion_R_micro=round(float(np.median(frm / r)), 4) if n else None,
                 mov_friccion=round(float(np.mean(mov) / fr), 2) if n else None,
                 edge_requerido=round(float(fr / np.mean(mov)), 4) if n and np.mean(mov) > 0 else None,
                 sd_R=round(sd, 3), media_abs_R=round(float(np.mean(x)), 4) if n else None, mde_R=round(mde, 4), alfa=alfa,
                 prop_intradia=prop, riesgo_usd_micro=round(riesgo_usd_micro, 1))
        g["G1"] = bool(n and g["friccion_R"] <= UMBRALES["friccion_R"] and g["friccion_R_micro"] <= UMBRALES["friccion_R"] * 1.5)
        g["G2"] = bool(n and g["edge_requerido"] is not None and g["edge_requerido"] <= UMBRALES["edge_max_creible"])
        g["G3"] = bool(n >= UMBRALES["n_min"] and g["n_rep_esp"] >= UMBRALES["n_min"] and g["n_hold_esp"] >= UMBRALES["n_min"])
        g["G4"] = bool(n and mde <= UMBRALES["edge_max_creible"] * g["media_abs_R"])   # detectar la ventaja creíble (misma vara que G2)
        g["G5"] = bool(prop and riesgo_usd_micro <= UMBRALES["prop_riesgo_frac"] * dll)
        g["G6"] = rg["mecanismo"] not in nr
        g["viable"] = g["G1"] and g["G2"] and g["G3"] and g["G4"] and g["G6"]          # G5 marca aptitud prop, no descarta
        filas.append(g)
    V = pd.DataFrame(filas)
    V.attrs["dias"] = {rg["id"]: set(zip(ses[E.k.to_numpy()[E[rg["id"]].to_numpy(bool)]].tolist(),
                                         E.lado.to_numpy()[E[rg["id"]].to_numpy(bool)].tolist())) if rg["id"] in E else set() for rg in reglas}
    return V


def seleccionar(V: pd.DataFrame, presupuesto: int = 40, tope_mecanismo: int = 4, tope_inst: int = 12, preferir_prop: bool = True) -> pd.DataFrame:
    """G6 (días repetidos) y G7 (presupuesto): entre las viables, en orden de información (MDE ascendente; las aptas para prop primero si
    `preferir_prop`), salta las que repiten > 60 % de (sesión, lado) de una ya elegida del mismo instrumento y respeta los topes."""
    dias = V.attrs.get("dias", {})
    W = V[V.viable].copy()
    W["orden"] = W.mde_R - (0.02 if preferir_prop else 0) * W.G5
    W = W.sort_values("orden")
    elegidas, cm, ci, motivo = [], {}, {}, {}
    for _, r in W.iterrows():
        if len(elegidas) >= presupuesto: motivo[r.id] = "presupuesto"; continue
        if cm.get(r.mecanismo, 0) >= tope_mecanismo: motivo[r.id] = "tope de mecanismo"; continue
        if ci.get(r.inst, 0) >= tope_inst: motivo[r.id] = "tope de instrumento"; continue
        dup = None
        for e in elegidas:
            a, b = dias.get(r.id, set()), dias.get(e, set())
            if a and b and V.set_index("id").loc[e, "inst"] == r.inst and len(a & b) / len(a | b) > UMBRALES["jaccard_max"]: dup = e; break
        if dup: motivo[r.id] = f"repite a {dup}"; continue
        elegidas.append(r.id); cm[r.mecanismo] = cm.get(r.mecanismo, 0) + 1; ci[r.inst] = ci.get(r.inst, 0) + 1
    V = V.copy(); V["elegida"] = V.id.isin(elegidas); V["motivo"] = V.id.map(motivo).fillna("")
    V.loc[~V.viable, "motivo"] = V[~V.viable].apply(lambda r: "falla " + ",".join(g for g in ("G1", "G2", "G3", "G4", "G6") if not r[g]), axis=1)
    return V


# ------------------------------------------------------------------------------------------------- plantillas → reglas
def expandir(plantillas: list, instrumentos: list) -> list:
    """Cada plantilla declara sus variantes en `grilla` ({campo: [valores]}, campos con punto = anidados, p. ej. "cond.u"); se expande
    por instrumento (los de la plantilla ∩ los pedidos). El id lleva mecanismo, instrumento y celda."""
    import itertools, copy
    reglas = []
    for p in plantillas:
        insts = [i for i in p.get("instrumentos", instrumentos) if i in instrumentos]
        g = p.get("grilla", {}); claves = list(g)
        for valores in itertools.product(*[g[k] for k in claves]) if claves else [()]:
            for inst in insts:
                r = copy.deepcopy({k: v for k, v in p.items() if k not in ("grilla", "instrumentos")})
                tag = []
                for k, v in zip(claves, valores):
                    d = r; ps = k.split(".")
                    for q in ps[:-1]: d = d[q]
                    d[ps[-1]] = v; tag.append(f"{ps[-1]}{v}")
                r["id"] = f"{p['id']}_{inst}" + ("_" + "_".join(str(x).replace(':', '').replace('.', 'p') for x in tag) if tag else "")
                r["inst"] = inst
                reglas.append(r)
    return reglas


# ------------------------------------------------------------------------------------------------- modo agrupado (2026-12-01)
def retornos_diarios(ctx) -> pd.Series:
    """Retorno de mercado por sesión (cierre a cierre), para la correlación entre instrumentos. Dato de mercado, no resultado de la regla."""
    c = np.asarray(ctx["c"], float); ses = np.asarray(ctx["ses"], np.int64)
    u, ini = np.unique(ses, return_index=True); fin = np.r_[ini[1:], len(ses)]
    C = pd.Series(c[fin - 1], index=u)
    return np.log(C).diff().dropna()


def agrupar(V: pd.DataFrame, rets: dict) -> pd.DataFrame:
    """G4 por MECANISMO: la misma regla (plantilla + celda) en todos sus instrumentos es UNA prueba. N efectivo de la lectura =
    Σ n_i / (1 + (m̄ − 1)·ρ̄), con m̄ = instrumentos que operan el mismo día (de los días de cada regla, sin signo) y ρ̄ = correlación media
    de los retornos diarios de mercado entre esos instrumentos. Pasa si G1, G2 y G3 valen en TODOS sus instrumentos y el MDE agrupado ≤ la
    ventaja creíble (0,07 × media |R|)."""
    from statistics import NormalDist
    norm = NormalDist()                      # sin scipy (fuera del lock): inv_cdf == scipy.stats.norm.ppf
    dias = V.attrs.get("dias", {})
    V = V.copy(); V["grupo"] = [i.replace(f"_{x}", "", 1) for i, x in zip(V.id, V.inst)]
    R = pd.DataFrame(rets).dropna(); rho = R.corr()
    filas = []
    for g, G in V.groupby("grupo"):
        insts = list(G.inst); nl = float((G.n_rep_esp + G.n_hold_esp).sum())
        sets = [{d for d, _ in dias.get(i, set())} for i in G.id]
        union = set().union(*sets) if sets else set()
        m = sum(len(x) for x in sets) / max(len(union), 1)
        par = [rho.loc[a, b] for k, a in enumerate(insts) for b in insts[k + 1:] if a in rho and b in rho]
        rb = float(np.mean(par)) if par else 0.0
        neff = nl / (1 + (max(m, 1) - 1) * max(rb, 0))
        alfa = float(G.alfa.iloc[0]); z = norm.inv_cdf(1 - alfa) + norm.inv_cdf(UMBRALES["potencia"])
        sd = float(np.sqrt(np.average(G.sd_R ** 2, weights=G.n_desc.clip(lower=1))))
        mar = float(np.average(G.media_abs_R, weights=G.n_desc.clip(lower=1)))
        mde = z * sd / np.sqrt(neff) if neff > 0 else float("inf")
        ok_ind = bool(G.G1.all() and G.G2.all() and G.G3.all() and G.G6.all())
        filas.append(dict(grupo=g, mecanismo=G.mecanismo.iloc[0], instrumentos=",".join(insts), n_lectura=round(nl), m_por_dia=round(m, 2),
                          rho=round(rb, 2), n_efectivo=round(neff), mde_R=round(mde, 4), ventaja_creible_R=round(UMBRALES["edge_max_creible"] * mar, 4),
                          edge_requerido_max=round(float(G.edge_requerido.max()), 4), G1_G2_G3_todos=ok_ind,
                          prop_todos=bool(G.G5.all()), control=bool(G.get("control", pd.Series(False, index=G.index)).any())))
    A = pd.DataFrame(filas)
    A["G4_agrupado"] = A.mde_R <= A.ventaja_creible_R
    A["viable"] = A.G1_G2_G3_todos & A.G4_agrupado & ~A.control
    return A
