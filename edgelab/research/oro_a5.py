"""ORO-A5 (2026-12-01): 20 reglas intradía de alta frecuencia en oro (GC, M1 real de futuros de NT8 2008+), partición A5.

Pedido de Nico: «EdgeLab le dio poca importancia al oro: 20 estrategias con muchas operaciones para el oro». Pre-registro:
docs/research/oro_a5_20261201/PREREGISTRO.md. Contrato de `edgelab/research/tablas.py` (corre en Kaggle con `M1NT8:GC`) y de
`tools/a5_campana.py` (fase 0, calibración contra ticks, DESC, REP).

Diseño común (lo que EdgeLab aprendió):
  - Una decisión por día y regla: N ≈ 60–250 por año (F-CONFIRMABILIDAD-EFECTO-POR-OP: la confirmación la fija efecto × frecuencia).
  - Decide en el CIERRE de una M1 completa (k) y entra en la apertura de la siguiente (motor único, K40); toda variable usa velas ≤ k
    y sesiones D1 YA cerradas (ATR20 de las 20 sesiones previas; GVZ del cierre previo, conocido a las 16:15 del día anterior: K48).
  - Horas de Londres y de NY con su zona horaria real (zoneinfo, K58): los fixings de Londres no quedan corridos en las semanas en que
    los cambios de hora de EE. UU. y Europa no coinciden.
  - Stop único 0,75·ATR20 (F-STOP-CORTO-ES-FRICCION: con 0,25·ATR la fricción del oro sería > 0,1 R en 2013–2019) y salida por hora.
    Además del ≤ 0,08 R de fricción/riesgo, la fase 0 exige que el movimiento SIN SIGNO de la tenencia sea ≥ 3 × la fricción (V2 de la
    ADENDA_V3): con salida por hora, el costo se compara con lo que se mueve el precio, no con el stop.
  - Toda la operación dentro de una sesión CME (18:00–17:00 NY): el motor corta en el fin del tramo continuo.
  - Eventos SÓLO en sesiones DESC y REP de A5: el HOLDOUT y el EMBARGO no se calculan (ni en Kaggle).
  - Las reglas que podrían ser «beta» del oro (sesgo comprador) se miden contra su control de exposición (CONTROL).
"""
from __future__ import annotations

import glob
import os
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

NOMBRE = "ORO-A5"
EJECUCIONES = [("PRECIOS", "obj", "stop", "fin_t")]          # salida por HORA (2026-12-01: «k + minutos» salía tarde con minutos faltantes)
STOP_ATR = 0.75
DEFINICIONES = [
    "FIXPM_PRE", "FIXPM_POST_FADE", "FIXAM_PRE", "FIXAM_POST_FADE",
    "ON_REV_025", "ON_REV_050", "ON_CONT_025",
    "MOM_30", "MOM_30_PREV",
    "LUNCH_FADE", "LUNCH_BREAK",
    "SPIKE0830_FADE", "SPIKE0830_CONT",
    "HORA_REV",
    "GVZ_COMP", "RV_COMP",
    "ASIA_REV", "LDN_CONT", "LDN_REV",
    "VIERNES_REV",
    # reemplazos (2026-12-01, tras la fase 0 SIN SIGNO): las cinco de 30 min no mueven 3 × la fricción; el mismo mecanismo con tenencia larga
    "FIXPM_SESION", "FIXAM_SESION", "MOM_60", "MOM_ON_TARDE", "POST_COMEX_REV",
]
# controles de exposición (mismas entradas y salidas, lado fijo): sólo para las de lado fijo, que podrían ser beta del oro o del corto
CONTROL = {"GVZ_COMP": "CTRL_GVZ_COMP", "RV_COMP": "CTRL_RV_COMP", "FIXPM_PRE": "CTRL_FIXPM_PRE", "FIXAM_PRE": "CTRL_FIXAM_PRE",
           "FIXPM_SESION": "CTRL_FIXPM_SESION", "FIXAM_SESION": "CTRL_FIXAM_SESION"}
FUENTE_COSTO = {"M1NT8:GC": "GC", "GC": "GC"}


@lru_cache(maxsize=1)
def _gvz() -> dict:
    """{YYYYMMDD: gvz_prev_close} — el cierre del GVZ del día hábil anterior, conocido antes de la sesión regular del día."""
    roots = [Path(os.environ["EDGELAB_M1NT8_DIR"])] if os.environ.get("EDGELAB_M1NT8_DIR") else []
    roots += [Path(__file__).resolve().parents[2] / "data" / "m1nt8", Path("E:/EdgeLab-fundedsync/data/m1nt8")]
    roots += [Path(p).parent for p in glob.glob("/kaggle/input/**/cboe_volatility_daily.parquet", recursive=True)]
    for d in roots:
        f = d / "cboe_volatility_daily.parquet"
        if f.exists():
            v = pd.read_parquet(f, columns=["gvz_prev_close"])
            v.index = pd.to_datetime(v.index).strftime("%Y%m%d").astype(int)
            return {int(k): float(x) for k, x in v.gvz_prev_close.items() if np.isfinite(x)}
    return {}


def _relojes(t):
    """Minuto de APERTURA de cada M1 en NY y en Londres (minutos desde medianoche) y día de la semana en NY (lunes=0)."""
    t0 = (np.asarray(t, np.int64) - 60)
    hora = t0 // 3600 * 3600
    uh, inv = np.unique(hora, return_inverse=True)
    idx = pd.to_datetime(uh, unit="s", utc=True)
    ny = idx.tz_convert("America/New_York"); ld = idx.tz_convert("Europe/London")
    resto = (t0 - hora) // 60
    m_ny = (ny.hour.to_numpy() * 60)[inv] + resto
    m_ld = (ld.hour.to_numpy() * 60)[inv] + resto
    dow = ny.dayofweek.to_numpy()[inv]
    return m_ny.astype(np.int64), m_ld.astype(np.int64), dow


def _atr20(ses, h, l, c):
    """ATR20 por sesión con las 20 sesiones PREVIAS (TR con el cierre de la sesión anterior); NaN con menos de 20."""
    u, ini = np.unique(ses, return_index=True)
    fin = np.r_[ini[1:], len(ses)]
    H = np.array([h[a:b].max() for a, b in zip(ini, fin)]); L = np.array([l[a:b].min() for a, b in zip(ini, fin)]); C = c[fin - 1]
    tr = np.maximum(H - L, np.maximum(np.abs(H - np.r_[np.nan, C[:-1]]), np.abs(L - np.r_[np.nan, C[:-1]])))
    tr[0] = H[0] - L[0]
    atr = pd.Series(tr).rolling(20).mean().shift(1).to_numpy()       # sólo sesiones cerradas antes de la actual
    atr5 = pd.Series(tr).rolling(5).mean().shift(1).to_numpy()
    return u, ini, fin, atr, atr5


def _en(mins, a, b, T, ancho=5):
    """Primera M1 de [a, b) cuya apertura está en [T−1, T−1+ancho): la vela que CIERRA en T (o hasta ancho−1 minutos después si
    faltan minutos). Causal: se sabe al cerrar esa vela, sin mirar si hay velas después (2026-12-01: «la última vela antes de T» usaba
    el futuro — el preflight lo cazó)."""
    m = mins[a:b]
    w = np.flatnonzero((m >= T - 1) & (m < T - 1 + ancho))
    return a + int(w[0]) if len(w) else -1


def eventos(ctx, activas=None):
    from edgelab.holdout import a5_bloque                                     # (a5.py no viaja en el kernel de Kaggle)
    def bloques(x): return np.array([a5_bloque(int(v)) for v in x])
    t = np.asarray(ctx["t"], np.int64); o = np.asarray(ctx["o"], float); h = np.asarray(ctx["h"], float)
    l = np.asarray(ctx["l"], float); c = np.asarray(ctx["c"], float); ses = np.asarray(ctx["ses"], np.int64)
    act = set(activas) if activas is not None else set(DEFINICIONES) | set(CONTROL.values())
    m_ny, m_ld, dow = _relojes(t)
    # minutos NY «de sesión»: 18:00 del día anterior = −360 … 16:59 = 1019 (la sesión CME arranca a las 18:00 NY)
    s_ny = np.where(m_ny >= 18 * 60, m_ny - 24 * 60, m_ny)
    s_ld = np.where(m_ld >= 23 * 60, m_ld - 24 * 60, m_ld)                     # 18:00 NY ≈ 23:00 Londres
    u, ini, fin, atr, atr5 = _atr20(ses, h, l, c)
    # sesiones con fecha real → bloque A5; el contexto sintético del preflight (sesiones 0, 1, 2…) cuenta como DESC
    blo = bloques(u) if len(u) and u.min() > 19000101 else np.array(["DESC"] * len(u))
    # 2026-12-01: el filtro A5 rige sólo en la ventana de análisis (≤ 2025-07-31). La ventana de calibración contra ticks (2025-08-05 →
    # 2026-03-31, ya mirada y fuera del análisis) va entera: filtrada, las reglas de baja frecuencia no juntaban 30 sesiones y no calibraban.
    blo = np.where(u > 20250731, "DESC", blo)
    filas = []
    wd = np.array([dow[a + (b - a) // 2] for a, b in zip(ini, fin)])        # día de la semana (NY) de cada sesión, por su vela central

    def add(d, k, lado, kfin, obj=None):
        if d not in act or k < 0 or kfin <= k: return                        # kfin = k + minutos hasta la salida (aritmética, no datos)
        rg = STOP_ATR * A
        ob = c[k] + lado * 100 * rg if obj is None else obj
        if (ob - c[k]) * lado <= 0: return
        st = c[k] - lado * rg
        filas.append(dict(k=k, lado=lado, ref=ob, ext=st, rg=rg, obj=ob, stop=st, fin_t=float(t[k] + (kfin - k) * 60), defi=d))

    def H(x): return x * 60

    for i, (s_, a, b) in enumerate(zip(u, ini, fin)):
        A = atr[i]
        if blo[i] not in ("DESC", "REP") or not np.isfinite(A) or A <= 0: continue
        mn = s_ny[a:b]
        def ny(T): return _en(s_ny, a, b, T)
        def ld(T): return _en(s_ld, a, b, T)
        def hasta(k, T_sal, reloj): return k + (T_sal - int(reloj[k]) - 1)     # salida por reloj: minutos desde el cierre de k

        # --- fixings de Londres (AM 10:30, PM 15:00 hora de Londres)
        for nom, fx in (("PM", H(15)), ("AM", H(10) + 30)):
            k_pre = ld(fx - 30)
            if k_pre >= 0: add(f"FIX{nom}_PRE", k_pre, -1, hasta(k_pre, fx, s_ld))
            kc = ld(fx - 90)                                                    # control: la misma venta de 30 min una hora antes
            if kc >= 0: add(f"CTRL_FIX{nom}_PRE", kc, -1, hasta(kc, fx - 60, s_ld))
            k5 = ld(fx + 5)
            if k_pre >= 0 and k5 > k_pre and c[k5] != c[k_pre]:
                add(f"FIX{nom}_POST_FADE", k5, -int(np.sign(c[k5] - c[k_pre])), hasta(k5, fx + 60, s_ld))

        # --- reemplazos con tenencia larga: venta durante la mañana de Londres hasta cada fixing; control = la misma venta 3 h antes
        for nom, d0, fx, c0, c1 in (("PM", H(12), H(15), H(9), H(12)), ("AM", H(8), H(10) + 30, H(5), H(7) + 30)):
            k0 = ld(d0)
            if k0 >= 0: add(f"FIX{nom}_SESION", k0, -1, hasta(k0, fx, s_ld))
            kc = ld(c0)
            if kc >= 0: add(f"CTRL_FIX{nom}_SESION", kc, -1, hasta(kc, c1, s_ld))

        # --- noche (18:00 → 08:20 NY) contra la sesión COMEX (08:20 → 13:30)
        k_0820 = ny(H(8) + 20)
        if k_0820 > a:
            mov = c[k_0820] - o[a]; f1330 = hasta(k_0820, H(13) + 30, s_ny)
            if abs(mov) > 0.25 * A:
                add("ON_REV_025", k_0820, -int(np.sign(mov)), f1330); add("ON_CONT_025", k_0820, int(np.sign(mov)), f1330)
            if abs(mov) > 0.50 * A: add("ON_REV_050", k_0820, -int(np.sign(mov)), f1330)

        # --- momentum intradía (primeros 30 min de COMEX → últimos 30 min)
        k_0850 = ny(H(8) + 50); k_1300 = ny(H(13))
        if k_0820 >= 0 and k_0850 > k_0820 and k_1300 > k_0850:
            m30 = c[k_0850] - c[k_0820]
            if m30 != 0: add("MOM_30", k_1300, int(np.sign(m30)), hasta(k_1300, H(13) + 30, s_ny))
            if i > 0:                                                          # contra el cierre COMEX (13:30) de la sesión anterior
                kp = _en(s_ny, ini[i - 1], fin[i - 1], H(13) + 30)
                if kp >= 0 and c[k_0850] != c[kp]: add("MOM_30_PREV", k_1300, int(np.sign(c[k_0850] - c[kp])), hasta(k_1300, H(13) + 30, s_ny))

        # --- reemplazos del momentum: primera hora de COMEX → última hora y 10 min; noche → tarde (11:30 → 13:30)
        k_0920 = ny(H(9) + 20); k_1220 = ny(H(12) + 20); k_1130m = ny(H(11) + 30)
        if k_0820 >= 0 and k_0920 > k_0820 and k_1220 > k_0920 and c[k_0920] != c[k_0820]:
            add("MOM_60", k_1220, int(np.sign(c[k_0920] - c[k_0820])), hasta(k_1220, H(13) + 30, s_ny))
        if k_0820 > a and k_1130m > k_0820 and c[k_0820] != o[a]:
            add("MOM_ON_TARDE", k_1130m, int(np.sign(c[k_0820] - o[a])), hasta(k_1130m, H(13) + 30, s_ny))
        # --- después del cierre de COMEX: sesión 08:20 → 13:30 > 0,5·ATR → revertir 13:31 → 16:55
        k_1330 = ny(H(13) + 30)
        if k_0820 >= 0 and k_1330 > k_0820 and abs(c[k_1330] - c[k_0820]) > 0.5 * A:
            add("POST_COMEX_REV", k_1330, -int(np.sign(c[k_1330] - c[k_0820])), hasta(k_1330, H(16) + 55, s_ny))

        # --- almuerzo: rango 08:20–11:30; falso quiebre y vuelta 11:30–13:00 (objetivo el medio); quiebre después del almuerzo 13:00–15:00
        k_1130 = ny(H(11) + 30)
        if k_0820 >= 0 and k_1130 > k_0820:
            Hm, Lm = h[k_0820 + 1:k_1130 + 1].max(), l[k_0820 + 1:k_1130 + 1].min(); mid = (Hm + Lm) / 2
            fuera = 0
            for q in a + np.flatnonzero((mn >= H(11) + 30) & (mn < H(13))):
                if fuera == 0 and h[q] > Hm: fuera = 1
                elif fuera == 0 and l[q] < Lm: fuera = -1
                if fuera != 0 and Lm < c[q] < Hm:
                    add("LUNCH_FADE", q, -fuera, hasta(q, H(13) + 30, s_ny), obj=mid); break
        k_1300b = ny(H(13))
        if k_0820 >= 0 and k_1300b > k_0820:
            Hr, Lr = h[k_0820 + 1:k_1300b + 1].max(), l[k_0820 + 1:k_1300b + 1].min()
            for q in a + np.flatnonzero((mn >= H(13)) & (mn < H(15))):
                if q <= k_1300b: continue
                if c[q] > Hr: add("LUNCH_BREAK", q, 1, hasta(q, H(16) + 55, s_ny)); break
                if c[q] < Lr: add("LUNCH_BREAK", q, -1, hasta(q, H(16) + 55, s_ny)); break

        # --- dato de las 08:30 NY (cualquier día: el salto se detecta en el precio, sin calendario)
        k_0830 = ny(H(8) + 30); k_0835 = ny(H(8) + 35)
        if k_0830 >= 0 and k_0835 > k_0830:
            sal = c[k_0835] - c[k_0830]
            if abs(sal) > 0.15 * A:
                f = hasta(k_0835, H(9) + 30, s_ny)
                add("SPIKE0830_FADE", k_0835, -int(np.sign(sal)), f); add("SPIKE0830_CONT", k_0835, int(np.sign(sal)), f)

        # --- hora grande en COMEX (cierre a las 09:20 … 12:20): la primera que se mueve > 0,4·ATR se revierte 60 min
        for hh in range(9, 13):
            k1 = ny(H(hh) + 20); k0 = ny(H(hh) - 40)
            if k1 > k0 >= 0 and abs(c[k1] - c[k0]) > 0.4 * A:
                add("HORA_REV", k1, -int(np.sign(c[k1] - c[k0])), hasta(k1, H(hh + 1) + 20, s_ny)); break

        # --- compresión de volatilidad: implícita (GVZ, cierre previo) y realizada (ATR5/ATR20); control = la misma compra siempre
        if k_0820 >= 0:
            f1330 = hasta(k_0820, H(13) + 30, s_ny)
            z = _gvz_z().get(int(s_))
            if z is not None and z < -1: add("GVZ_COMP", k_0820, 1, f1330)
            add("CTRL_GVZ_COMP", k_0820, 1, f1330)
        k_1800 = a if s_ny[a] < -300 else -1                                   # primera M1 de la sesión (abre 18:00–18:59 NY)
        if k_1800 >= 0:
            if np.isfinite(atr5[i]) and atr5[i] < 0.75 * A: add("RV_COMP", k_1800, 1, hasta(k_1800, H(13) + 30, s_ny))
            add("CTRL_RV_COMP", k_1800, 1, hasta(k_1800, H(13) + 30, s_ny))

        # --- Asia (18:00 → 01:00 NY) revertida hasta 03:00; Londres (03:00 → 08:00 NY) seguida o revertida en COMEX hasta 11:00
        k_0100 = ny(H(1))
        if k_0100 > a and abs(c[k_0100] - o[a]) > 0.3 * A: add("ASIA_REV", k_0100, -int(np.sign(c[k_0100] - o[a])), hasta(k_0100, H(3), s_ny))
        k_0300 = ny(H(3)); k_0800 = ny(H(8))
        if k_0300 >= 0 and k_0800 > k_0300 and k_0820 > k_0800 and abs(c[k_0800] - c[k_0300]) > 0.3 * A:
            sg = int(np.sign(c[k_0800] - c[k_0300])); f = hasta(k_0820, H(11), s_ny)
            add("LDN_CONT", k_0820, sg, f); add("LDN_REV", k_0820, -sg, f)

        # --- viernes: semana estirada (> 1·ATR desde la apertura del lunes) → revertir 11:00 → 13:30
        if wd[i] == 4:
            k_1100 = ny(H(11))
            sem = [j for j in range(max(0, i - 5), i) if wd[j] < 4 and t[ini[i]] - t[ini[j]] < 6 * 86400]
            if k_1100 >= 0 and sem:
                mov = c[k_1100] - o[ini[sem[0]]]
                if abs(mov) > 1.0 * A: add("VIERNES_REV", k_1100, -int(np.sign(mov)), hasta(k_1100, H(13) + 30, s_ny))

    cols = ["k", "lado", "ref", "ext", "rg", "obj", "stop", "fin_t"]
    if not filas: return pd.DataFrame(columns=cols + sorted(act))
    E = pd.DataFrame(filas)
    for d in sorted(act): E[d] = E.defi == d
    E = E.drop(columns="defi")
    return E[cols + sorted(act)].astype({"k": np.int64, "lado": np.int64}).sort_values(["k", "lado"], kind="mergesort").reset_index(drop=True)


@lru_cache(maxsize=1)
def _gvz_z() -> dict:
    """z de 6 sesiones del GVZ de cierre previo, por fecha (causal: usa sólo cierres ≤ el día anterior)."""
    g = _gvz()
    if not g: return {}
    s = pd.Series(g).sort_index()
    z = (s - s.rolling(6).mean()) / s.rolling(6).std()
    return {int(k): float(v) for k, v in z.items() if np.isfinite(v)}
