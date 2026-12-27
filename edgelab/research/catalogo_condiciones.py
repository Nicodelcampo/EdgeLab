"""Catálogo de condiciones baratas para la ronda 2 del generador (2026-12-12).

Estado: experimental. Calibración descriptiva del PROCESO: construye condiciones y filtros por sesión (calendario, evento macro,
régimen de volatilidad, posición del precio, apertura de Nueva York) y mide cuántas veces se activan por mes y cuánto se mueven
juntas entre mercados. No usa retornos futuros ni desenlaces y no prueba ninguna ventaja: no va al contador global (igual que el
banco de señales plantadas, PR 210, y el mapa de potencia de la ronda 2, PR 211). Plan escrito antes de correr:
docs/research/catalogo_condiciones_20261212/PLAN.md.

Contrato de cada condición (BANCO_DE_EVENTOS.md, «Rasgos y generadores propios»): mecanismo, justificación económica y cómo se
refutaría declarados en `CONDICIONES`; construcción sin retornos hacia adelante; parámetros fijos por regla mecánica (ventanas
cortas para no perder los meses sueltos de A5, umbrales por percentil de la propia historia previa); prueba de causalidad por
prefijo y casos borde en tests/research/test_catalogo_condiciones.py; versión congelada en `VERSION`.

Momento de decisión de cada condición (columna `momento`):
  calendario     se conoce de antemano (programado);
  cierre_previo  usa sólo sesiones anteriores a d (disponible a las 18:00 NY del día previo, al abrir la sesión d);
  apertura_ny    usa además las velas de la sesión d con marca <= 09:30 NY (disponible al cierre de la vela de las 09:30).

Convenciones: velas M1 con marca al CIERRE de la vela, en hora de Nueva York sin zona; sesión CME = fecha de (t + 6 h). Los
precios se ajustan por empalme (suma) a nivel sesión antes de comparar niveles; la volatilidad normalizada usa el cierre crudo.
Las ventanas corren sobre la secuencia de sesiones disponibles; las de nivel de precio exigen sesiones contiguas (huecos <= 5 días
corridos) para no comparar precios de meses distintos.
"""
from __future__ import annotations

import datetime as _dt

import numpy as np
import pandas as pd

VERSION = "catalogo_condiciones_v1_20261212"

HUECO_MAX_DIAS = 5            # dos sesiones son contiguas si las separan <= 5 días corridos (fin de semana largo con feriado)
VENTANA_ATR = 20
VENTANA_NIVEL = 10            # ventanas de nivel cortas: muchos meses de desarrollo vienen sueltos
VENTANA_PCTL = 250            # umbrales por percentil sobre las sesiones previas disponibles
MIN_PCTL = 120
MIN_SESIONES_MES = 15         # un mes cuenta para la frecuencia si tiene >= 15 sesiones con la condición definida

CLASE = {**{s: "Equity_US" for s in ("ES", "NQ", "YM", "RTY", "EMD")}, **{s: "Rates" for s in ("ZN", "ZB")},
         **{s: "FX" for s in ("6E", "6B")}, **{s: "Metals" for s in ("GC", "SI", "HG")}, **{s: "Energy" for s in ("CL", "NG")}}


def _c(categoria, momento, mecanismo, justificacion, como_refutar, **parametros):
    return dict(categoria=categoria, momento=momento, mecanismo=mecanismo, justificacion_economica=justificacion,
                como_refutar=como_refutar, parametros=parametros)


_REF_FREC = "si su frecuencia real queda bajo 1 evento/mes por mercado o su correlación entre mercados la deja sin información independiente"

CONDICIONES = {
    # --- calendario y eventos macro (comunes a todos los mercados) ---
    "cal_fomc": _c("evento_macro", "calendario", "día de decisión de tasas de la Fed",
                   "la tasa de referencia reprecia a la vez bonos, dólar, metales y acciones; concentra flujo y volatilidad en la tarde",
                   "si la volatilidad intradía de esos días no difiere de la de días sin evento en ningún mercado (diagnóstico de ronda 2)"),
    "cal_pre_fomc": _c("evento_macro", "calendario", "sesión hábil anterior a la decisión de la Fed",
                       "posicionamiento previo y menor oferta de liquidez antes del anuncio (deriva previa documentada en la literatura)",
                       "si no hay diferencia de volatilidad ni de volumen respecto de días comunes"),
    "cal_cpi": _c("evento_macro", "calendario", "día de publicación del IPC de EE.UU.",
                  "dato que mueve expectativas de tasa; reprecia la curva y arrastra al resto", _REF_FREC),
    "cal_nfp": _c("evento_macro", "calendario", "día del informe de empleo (NFP)",
                  "dato de empleo con sorpresa grande y reacción inmediata a las 08:30", _REF_FREC),
    "cal_tier1": _c("evento_macro", "calendario", "día con cualquier dato de primer nivel del calendario canónico",
                    "días con información programada: más volumen y saltos en horarios conocidos", _REF_FREC),
    "cal_tier1_0830": _c("evento_macro", "calendario", "día con dato de primer nivel a las 08:30 NY",
                         "el salto ocurre antes de la apertura de acciones: cambia el gap y la primera hora", _REF_FREC),
    "cal_opex": _c("calendario", "calendario", "tercer viernes del mes (vencimiento mensual de opciones)",
                   "cobertura de opciones (gamma) que vence: flujo de cierre de posiciones y anclaje a precios de ejercicio",
                   "si la distribución del rango de esos días no difiere de la de otros viernes"),
    "cal_semana_opex": _c("calendario", "calendario", "lunes a viernes de la semana del vencimiento mensual",
                          "la cobertura de opciones pesa más en la semana del vencimiento", _REF_FREC),
    "cal_vto_trimestral": _c("calendario", "calendario", "semana del vencimiento trimestral (mar, jun, sep, dic)",
                             "vencimiento de futuros y opciones trimestrales, empalmes y rebalanceo de índices", _REF_FREC),
    "cal_fin_mes": _c("calendario", "calendario", "últimos 2 días hábiles del mes",
                      "rebalanceo de fondos y flujo de fin de mes (efecto cambio de mes)", _REF_FREC),
    "cal_inicio_mes": _c("calendario", "calendario", "primeros 2 días hábiles del mes",
                         "entrada de aportes y reinversión al comienzo del mes", _REF_FREC),
    "cal_lunes": _c("calendario", "calendario", "lunes", "acumula la información del fin de semana", _REF_FREC),
    "cal_viernes": _c("calendario", "calendario", "viernes", "cierre de posiciones antes del fin de semana", _REF_FREC),
    # --- régimen de volatilidad (cierre previo) ---
    "vol_alta": _c("regimen_vol", "cierre_previo", "ATR20/precio sobre el percentil 80 de las 250 sesiones previas",
                   "la volatilidad se agrupa: régimen de rangos amplios y más ruido por operación",
                   "si la condición no persiste (su autocorrelación diaria es baja) o no anticipa rango mayor el día d",
                   ventana=VENTANA_ATR, pctl=80, historia=VENTANA_PCTL, minimo=MIN_PCTL),
    "vol_baja": _c("regimen_vol", "cierre_previo", "ATR20/precio bajo el percentil 20 de las 250 sesiones previas",
                   "régimen calmo: rangos chicos, la ruptura es más rara", "igual que vol_alta",
                   ventana=VENTANA_ATR, pctl=20, historia=VENTANA_PCTL, minimo=MIN_PCTL),
    "vol_sube": _c("regimen_vol", "cierre_previo", "ATR5/ATR20 > 1,3",
                   "volatilidad que se acelera: transición de régimen", "si no anticipa un rango mayor el día d",
                   corta=5, larga=VENTANA_ATR, umbral=1.3),
    "compresion_nr7": _c("regimen_vol", "cierre_previo", "rango de d-1 es el menor de las últimas 7 sesiones contiguas",
                         "compresión de rango antes de expansión (NR7 clásico)", "si el rango de d no supera al de días comunes",
                         ventana=7),
    "expansion_rango": _c("regimen_vol", "cierre_previo", "rango de d-1 > 2 × ATR20 previo",
                          "día de shock: información nueva o liquidación", "si no cambia el rango ni la dirección del día siguiente",
                          multiplo=2.0),
    # --- posición del precio (cierre previo, niveles ajustados por empalme) ---
    "max_10": _c("posicion", "cierre_previo", "cierre de d-1 en máximo de 10 sesiones contiguas",
                 "precio en extremo reciente: zona de continuación o de toma de ganancias", _REF_FREC, ventana=VENTANA_NIVEL),
    "min_10": _c("posicion", "cierre_previo", "cierre de d-1 en mínimo de 10 sesiones contiguas",
                 "simétrico a max_10", _REF_FREC, ventana=VENTANA_NIVEL),
    "racha_3": _c("posicion", "cierre_previo", "tres cierres seguidos en la misma dirección (d-3..d-1)",
                  "flujo persistente de un lado; candidato a agotamiento o continuación", _REF_FREC),
    "lejos_media": _c("posicion", "cierre_previo", "|cierre d-1 − media de 10| > 1,5 × ATR20",
                      "precio estirado respecto de su nivel reciente", _REF_FREC, ventana=VENTANA_NIVEL, multiplo=1.5),
    "cierre_extremo": _c("posicion", "cierre_previo", "cierre de d-1 en el 10 % superior o inferior de su rango",
                         "cierre con presión de un lado que puede arrastrarse a la apertura", _REF_FREC, banda=0.10),
    # --- apertura de Nueva York (sesión d hasta 09:30) ---
    "gap_grande": _c("apertura_ny", "apertura_ny", "|precio 09:30 − cierre 16:00 previo| > 0,5 × ATR20",
                     "la noche trajo información; el hueco se llena o se extiende en la primera hora",
                     "si la distribución de la primera hora no difiere de la de días sin hueco", multiplo=0.5),
    "abre_fuera_rango": _c("apertura_ny", "apertura_ny", "precio 09:30 fuera del rango completo de d-1",
                           "aceptación de precios nuevos fuera del área de valor previa", _REF_FREC),
    "noche_estrecha": _c("apertura_ny", "apertura_ny", "rango nocturno (18:00–09:30)/ATR20 bajo el percentil 20 de 120 previas",
                         "noche sin información: la apertura decide la dirección", _REF_FREC, pctl=20, historia=120, minimo=60),
    # --- VIX (común; sólo días de desarrollo) ---
    "vix_alto": _c("regimen_vol", "cierre_previo", "VIX del cierre previo sobre el percentil 80 de los 252 días previos",
                   "aversión al riesgo general: correlaciones suben entre clases", _REF_FREC, pctl=80, historia=252, minimo=120),
    "vix_invertido": _c("regimen_vol", "cierre_previo", "VIX9D > VIX en el cierre previo (curva invertida en el tramo corto)",
                        "estrés de corto plazo: demanda de cobertura inmediata", _REF_FREC),
}

COMUNES = tuple(k for k, v in CONDICIONES.items() if v["momento"] == "calendario" or k.startswith("vix_"))
POR_MERCADO = tuple(k for k in CONDICIONES if k not in COMUNES)


# ----------------------------------------------------------------------------------------------------------- sesiones
def fecha_operativa(idx) -> np.ndarray:
    t = pd.DatetimeIndex(idx) + pd.Timedelta(hours=6)
    if len(t) < 5000 or t.tz is not None or t.hasnans: return (t.year * 10000 + t.month * 100 + t.day).to_numpy()
    d = t.to_numpy().astype("datetime64[D]").astype(np.int64); a = int(d.min()); u = pd.DatetimeIndex(np.arange(a, int(d.max()) + 1).astype("datetime64[D]"))   # la fecha se calcula una vez por día, no por vela
    return (u.year * 10000 + u.month * 100 + u.day).to_numpy()[d - a]


def minuto_del_dia(idx) -> np.ndarray:
    """Hora × 60 + minuto de cada marca sin zona, con cuentas enteras (sobre millones de velas es varias veces más rápido que `.hour` y `.minute`)."""
    t = pd.DatetimeIndex(idx).to_numpy(); return (t - t.astype("datetime64[D]")).astype("timedelta64[m]").astype(np.int32)


def _fecha(f: int) -> _dt.date:
    return _dt.date(f // 10000, f // 100 % 100, f % 100)


def resumen_sesiones(M: pd.DataFrame, saltos_empalme: dict | None = None) -> pd.DataFrame:
    """Una fila por sesión (índice = fecha operativa YYYYMMDD) desde velas M1 [o, h, l, c] con marca de cierre en hora NY.

    o/h/l/c de la sesión completa; p930 = cierre de la última vela con marca <= 09:30; c16 = cierre de la última con marca <= 16:00;
    noche_h/noche_l = máximo y mínimo de las velas con marca <= 09:30. `saltos_empalme` {fecha: salto}: el empalme abre la sesión
    `fecha` (salto = apertura nueva − cierre previo); todas las sesiones anteriores se corrigen sumando el salto (back-adjust en
    puntos, como `roll_nt8.ajustar(modo="suma")`). Se guardan también `c_crudo` y `contigua` (la previa está a <= 5 días)."""
    if not len(M):
        return pd.DataFrame(columns=["o", "h", "l", "c", "p930", "c16", "noche_h", "noche_l", "c_crudo", "contigua", "empalme"])
    idx = pd.DatetimeIndex(M.index)
    f = fecha_operativa(idx)
    minuto = minuto_del_dia(idx)
    D = pd.DataFrame(dict(f=f, o=M["o"].to_numpy(float), h=M["h"].to_numpy(float), l=M["l"].to_numpy(float),
                          c=M["c"].to_numpy(float), m=np.asarray(minuto)))
    # marca de cierre: 18:01..23:59 son la noche anterior (minuto >= 18*60) y siempre previas a 09:30
    noche = (D["m"] >= 18 * 60) | (D["m"] <= 9 * 60 + 30)
    hasta16 = (D["m"] >= 18 * 60) | (D["m"] <= 16 * 60)
    g = D.groupby("f", sort=True)
    S = pd.DataFrame(dict(o=g["o"].first(), h=g["h"].max(), l=g["l"].min(), c=g["c"].last()))
    Dn = D[noche].groupby("f")
    S["p930"] = Dn["c"].last()
    S["noche_h"] = Dn["h"].max()
    S["noche_l"] = Dn["l"].min()
    S["c16"] = D[hasta16].groupby("f")["c"].last()
    # p930 sólo vale si la sesión tiene velas después de las 09:30 (si no, es una sesión corta o sin RTH)
    rth = D[(D["m"] > 9 * 60 + 30) & (D["m"] <= 16 * 60)].groupby("f").size()
    S.loc[~S.index.isin(rth.index), ["p930", "c16"]] = np.nan
    S["c_crudo"] = S["c"]
    S["empalme"] = False
    offs = np.zeros(len(S))
    if saltos_empalme:
        fechas = S.index.to_numpy()
        for fe, salto in saltos_empalme.items():
            j = np.searchsorted(fechas, int(fe))
            if j < len(fechas) and fechas[j] == int(fe):
                offs[:j] += float(salto)
                S.iloc[j, S.columns.get_loc("empalme")] = True
    for col in ("o", "h", "l", "c", "p930", "c16", "noche_h", "noche_l"):
        S[col] = S[col].to_numpy(float) + offs
    dias = np.array([(_fecha(b) - _fecha(a)).days for a, b in zip(S.index[:-1], S.index[1:])])
    S["contigua"] = np.r_[False, dias <= HUECO_MAX_DIAS]
    S.index.name = "fecha"
    return S


def saltos_por_empalme(M: pd.DataFrame, simbolo: str, R) -> dict:
    """Saltos de empalme {fecha operativa: salto} con el criterio conservador de K68 (`roll_nt8`): reaperturas anómalas o largas con
    salto >= K_MEDIANA × mediana dentro de la ventana de calendario del símbolo. Se ignoran pausas de >= 96 h (huecos entre meses de
    desarrollo: el salto ahí es movimiento real del mes no leído, no un empalme)."""
    meses, (d0, d1) = R.CALENDARIO[simbolo]
    r = R.reaperturas(M)
    r = r[r["horas"] < 96]
    larga = r["tipo"] == "larga"
    med = float(np.median(np.abs(r.loc[larga, "salto"]))) if larga.any() else 0.0
    v = r[r.index.month.isin(meses) & (r.index.day >= d0) & (r.index.day <= d1)]
    sosp = v[(v["tipo"] == "anomala") | ((v["tipo"] == "larga") & (v["salto"].abs() >= R.K_MEDIANA * (med or 1e-12)))]
    out = {}
    for t, s in zip(pd.DatetimeIndex(sosp.index), sosp["salto"].to_numpy(float)):
        fe = int(fecha_operativa(pd.DatetimeIndex([t]))[0])
        if abs(s) > abs(out.get(fe, 0.0)):
            out[fe] = s
    return out


# ------------------------------------------------------------------------------------------------- condiciones por mercado
def _pctl_previo(x: np.ndarray, ventana: int, minimo: int) -> np.ndarray:
    """Rango percentil (0–100) de x[k] contra x[k-ventana..k-1] (sin incluir k); NaN si hay menos de `minimo` previos válidos."""
    n = len(x); out = np.full(n, np.nan)
    for k in range(n):
        if not np.isfinite(x[k]): continue
        h = x[max(0, k - ventana):k]; h = h[np.isfinite(h)]
        if len(h) >= minimo: out[k] = 100.0 * (np.sum(h < x[k]) + 0.5 * np.sum(h == x[k])) / len(h)
    return out


def _bloques(S: pd.DataFrame) -> np.ndarray:
    return np.cumsum(~S["contigua"].to_numpy(bool))


def _ventana_contigua(x: np.ndarray, bloque: np.ndarray, w: int, func) -> np.ndarray:
    """func(x[k-w+1..k]) si las w sesiones son del mismo bloque contiguo; NaN si no."""
    n = len(x); out = np.full(n, np.nan)
    for k in range(w - 1, n):
        if bloque[k - w + 1] == bloque[k]:
            seg = x[k - w + 1:k + 1]
            if np.all(np.isfinite(seg)): out[k] = func(seg)
    return out


def _previo(x: np.ndarray) -> np.ndarray:
    return np.r_[np.nan, x[:-1]]


def _bool(cond, valido) -> np.ndarray:
    out = np.where(cond, 1.0, 0.0)
    out[~np.asarray(valido, bool)] = np.nan
    return out


def condiciones_mercado(S: pd.DataFrame) -> pd.DataFrame:
    """Condiciones por mercado para cada sesión de S (de `resumen_sesiones`): 1.0 activa, 0.0 inactiva, NaN no definida."""
    n = len(S)
    o, h, l, c = (S[k].to_numpy(float) for k in ("o", "h", "l", "c"))
    c_crudo = S["c_crudo"].to_numpy(float)
    contigua = S["contigua"].to_numpy(bool)
    bloque = _bloques(S)
    c_prev = _previo(c)
    rango = h - l
    # rango verdadero: con el cierre previo sólo si la previa es contigua (si no, h-l); precios ya ajustados por empalme
    tr = np.where(contigua & np.isfinite(c_prev), np.maximum(h, c_prev) - np.minimum(l, c_prev), rango)
    trs = pd.Series(tr)
    atr20_hasta = trs.rolling(VENTANA_ATR, min_periods=15).mean().to_numpy()      # incluye la sesión k
    atr5_hasta = trs.rolling(5, min_periods=5).mean().to_numpy()
    atr20 = _previo(atr20_hasta)                                                  # conocido al abrir d
    atr5 = _previo(atr5_hasta)
    voln = atr20 / _previo(c_crudo)
    pv = _pctl_previo(voln, VENTANA_PCTL, MIN_PCTL)
    X = {}
    X["vol_alta"] = _bool(pv > 80, np.isfinite(pv))
    X["vol_baja"] = _bool(pv < 20, np.isfinite(pv))
    r = atr5 / atr20
    X["vol_sube"] = _bool(r > 1.3, np.isfinite(r))
    nr7 = _ventana_contigua(rango, bloque, 7, lambda s: float(s[-1] <= s.min()))
    X["compresion_nr7"] = _bool(_previo(nr7) == 1.0, np.isfinite(_previo(nr7)))
    atr20_d2 = _previo(atr20)                                                    # ATR de d-21..d-2, para juzgar el rango de d-1
    rng_prev = _previo(rango)
    X["expansion_rango"] = _bool(rng_prev > 2.0 * atr20_d2, np.isfinite(rng_prev) & np.isfinite(atr20_d2))
    mx = _ventana_contigua(c, bloque, VENTANA_NIVEL, lambda s: float(s[-1] >= s.max()))
    mn = _ventana_contigua(c, bloque, VENTANA_NIVEL, lambda s: float(s[-1] <= s.min()))
    X["max_10"] = _bool(_previo(mx) == 1.0, np.isfinite(_previo(mx)))
    X["min_10"] = _bool(_previo(mn) == 1.0, np.isfinite(_previo(mn)))
    dif = np.r_[np.nan, np.diff(c)]
    dif[~contigua] = np.nan
    sg = np.sign(dif)
    rch = _ventana_contigua(sg, bloque, 3, lambda s: float(abs(s.sum()) == 3))
    X["racha_3"] = _bool(_previo(rch) == 1.0, np.isfinite(_previo(rch)))
    sma = _ventana_contigua(c, bloque, VENTANA_NIVEL, np.mean)
    lej = np.abs(c - sma) > 1.5 * atr20_hasta
    X["lejos_media"] = _bool(_previo(lej.astype(float)) == 1.0, _previo(np.isfinite(sma) & np.isfinite(atr20_hasta)) == 1.0)
    pos = np.where(rango > 0, (c - l) / np.where(rango > 0, rango, 1.0), np.nan)
    pp = _previo(pos)
    X["cierre_extremo"] = _bool((pp >= 0.9) | (pp <= 0.1), np.isfinite(pp))
    # apertura de NY: sesión d hasta 09:30; la previa tiene que ser contigua y la sesión d no puede abrir con empalme sin ajustar
    p930 = S["p930"].to_numpy(float)
    c16p = _previo(S["c16"].to_numpy(float))
    ok_gap = contigua & np.isfinite(p930) & np.isfinite(c16p) & np.isfinite(atr20)
    X["gap_grande"] = _bool(np.abs(p930 - c16p) > 0.5 * atr20, ok_gap)
    hp, lp = _previo(h), _previo(l)
    ok_fr = contigua & np.isfinite(p930) & np.isfinite(hp)
    X["abre_fuera_rango"] = _bool((p930 > hp) | (p930 < lp), ok_fr)
    noche = (S["noche_h"].to_numpy(float) - S["noche_l"].to_numpy(float)) / atr20
    noche[~np.isfinite(p930)] = np.nan
    pn = _pctl_previo(noche, 120, 60)
    X["noche_estrecha"] = _bool(pn < 20, np.isfinite(pn))
    return pd.DataFrame(X, index=S.index)


# --------------------------------------------------------------------------------------------------- condiciones comunes
def _tercer_viernes(y: int, m: int) -> _dt.date:
    d = _dt.date(y, m, 1)
    return d + _dt.timedelta(days=(4 - d.weekday()) % 7 + 14)


def _habiles_del_mes(y: int, m: int) -> list:
    d = _dt.date(y, m, 1); out = []
    while d.month == m:
        if d.weekday() < 5: out.append(d)
        d += _dt.timedelta(days=1)
    return out


def _fecha_ny(t_utc_s: int) -> int:
    """Fecha NY (YYYYMMDD) de un instante en segundos UTC: horario de verano de EE.UU. (regla desde 2007)."""
    t = _dt.datetime(1970, 1, 1) + _dt.timedelta(seconds=int(t_utc_s))
    y = t.year
    ini = _dt.datetime(y, 3, 8) + _dt.timedelta(days=(6 - _dt.date(y, 3, 8).weekday()) % 7, hours=7)     # 2.º domingo de marzo 2:00 EST
    fin = _dt.datetime(y, 11, 1) + _dt.timedelta(days=(6 - _dt.date(y, 11, 1).weekday()) % 7, hours=6)  # 1.er domingo de nov 2:00 EDT
    off = -4 if ini <= t < fin else -5
    tl = t + _dt.timedelta(hours=off)
    return tl.year * 10000 + tl.month * 100 + tl.day, tl.hour * 60 + tl.minute


FOMC, IPC, NFP, TIER1, TIER1_0830 = 1, 2, 4, 8, 16       # marcas por día de los eventos programados


def marcas_por_dia(eventos, tier1=()) -> dict:
    """{fecha NY YYYYMMDD: máscara de bits} desde [(t_utc_s, tipo, nivel)] (como `eventos_datos.EVENTOS`)."""
    out: dict = {}
    for t, k, _ in eventos:
        fe, mi = _fecha_ny(t)
        m = (FOMC if k == "FOMC_DECISION" else 0) | (IPC if k == "CPI" else 0) | (NFP if k == "NFP_EMPLOYMENT_SITUATION" else 0)
        if k in tier1: m |= TIER1 | (TIER1_0830 if mi == 8 * 60 + 30 else 0)
        if m: out[fe] = out.get(fe, 0) | m
    return out


def condiciones_calendario(fechas, eventos=(), tier1=(), marcas: dict | None = None) -> pd.DataFrame:
    """Condiciones de calendario para las fechas dadas (YYYYMMDD). `eventos` = [(t_utc_s, tipo, nivel)] (como `eventos_datos.EVENTOS`);
    `tier1` = tipos de primer nivel; o directamente `marcas` de `marcas_por_dia`. Todo se conoce de antemano: no depende de precios."""
    fechas = np.asarray(sorted(set(int(f) for f in fechas)), np.int64)
    if marcas is None: marcas = marcas_por_dia(eventos, tier1)
    pre_fomc = set()
    for fe in (f for f, m in marcas.items() if m & FOMC):
        d = _fecha(fe) - _dt.timedelta(days=1)
        while d.weekday() >= 5: d -= _dt.timedelta(days=1)
        pre_fomc.add(d.year * 10000 + d.month * 100 + d.day)
    X = {k: np.zeros(len(fechas)) for k in COMUNES if not k.startswith("vix_")}
    for i, fe in enumerate(fechas):
        d = _fecha(int(fe)); m = marcas.get(int(fe), 0)
        X["cal_fomc"][i] = bool(m & FOMC)
        X["cal_pre_fomc"][i] = fe in pre_fomc
        X["cal_cpi"][i] = bool(m & IPC)
        X["cal_nfp"][i] = bool(m & NFP)
        X["cal_tier1"][i] = bool(m & TIER1)
        X["cal_tier1_0830"][i] = bool(m & TIER1_0830)
        tv = _tercer_viernes(d.year, d.month)
        X["cal_opex"][i] = d == tv
        lunes = tv - _dt.timedelta(days=4)
        X["cal_semana_opex"][i] = lunes <= d <= tv
        X["cal_vto_trimestral"][i] = (lunes <= d <= tv) and d.month in (3, 6, 9, 12)
        hab = _habiles_del_mes(d.year, d.month)
        X["cal_fin_mes"][i] = d in hab[-2:]
        X["cal_inicio_mes"][i] = d in hab[:2]
        X["cal_lunes"][i] = d.weekday() == 0
        X["cal_viernes"][i] = d.weekday() == 4
    return pd.DataFrame(X, index=pd.Index(fechas, name="fecha"))


def condiciones_vix(V: pd.DataFrame) -> pd.DataFrame:
    """V: índice fecha YYYYMMDD (sólo días de desarrollo), columnas `vix_prev_close` y opcional `vix9d_prev_close` (valores del
    cierre ANTERIOR a la fecha: conocidos al abrir). El percentil compara contra los 252 días previos disponibles."""
    V = V.sort_index()
    v = V["vix_prev_close"].to_numpy(float)
    pv = _pctl_previo(v, 252, 120)
    X = {"vix_alto": _bool(pv > 80, np.isfinite(pv))}
    if "vix9d_prev_close" in V.columns:
        v9 = V["vix9d_prev_close"].to_numpy(float)
        X["vix_invertido"] = _bool(v9 > v, np.isfinite(v9) & np.isfinite(v))
    else:
        X["vix_invertido"] = np.full(len(V), np.nan)
    return pd.DataFrame(X, index=V.index)


# ------------------------------------------------------------------------------------------------------------ estadística
def frecuencia(x: pd.Series) -> dict:
    """Frecuencia de una condición (índice YYYYMMDD, valores 1/0/NaN). Por mes cuenta sólo meses con >= 15 sesiones definidas.
    Episodio = racha de días seguidos activa; un régimen persistente da muchos días y pocos episodios independientes."""
    x = x.dropna()
    if not len(x):
        return dict(n_sesiones=0, n_eventos=0, tasa_base=None, eventos_mes_media=None, eventos_mes_mediana=None,
                    meses_con_evento=None, n_meses=0, cv_anual=None, n_episodios=0, episodios_mes_media=None, persistencia=None)
    mes = x.index.to_numpy() // 100
    v = x.to_numpy(float)
    inicio = pd.Series((v == 1) & (np.r_[0.0, v[:-1]] != 1), index=x.index).astype(float)   # episodio = racha de días activos
    g = x.groupby(mes)
    cnt, tam = g.sum(), g.size()
    epi = inicio.groupby(mes).sum()[tam >= MIN_SESIONES_MES]
    cnt = cnt[tam >= MIN_SESIONES_MES]
    anual = x.groupby(x.index.to_numpy() // 10000).mean()
    anual = anual[x.groupby(x.index.to_numpy() // 10000).size() >= 60]
    cv = float(anual.std(ddof=1) / anual.mean()) if len(anual) >= 3 and anual.mean() > 0 else None
    return dict(n_sesiones=int(len(x)), n_eventos=int(x.sum()), tasa_base=float(x.mean()),
                eventos_mes_media=float(cnt.mean()) if len(cnt) else None,
                eventos_mes_mediana=float(cnt.median()) if len(cnt) else None,
                meses_con_evento=float((cnt > 0).mean()) if len(cnt) else None, n_meses=int(len(cnt)), cv_anual=cv,
                n_episodios=int(inicio.sum()), episodios_mes_media=float(epi.mean()) if len(epi) else None,
                persistencia=float(x.autocorr(1)) if len(x) > 30 and x.std() > 0 else None)


def phi(a: pd.Series, b: pd.Series, minimo: int = 250) -> float:
    """Correlación de Pearson entre dos indicadoras (phi) sobre las fechas en que ambas están definidas."""
    j = pd.concat([a, b], axis=1, join="inner").dropna()
    if len(j) < minimo: return float("nan")
    x, y = j.iloc[:, 0].to_numpy(float), j.iloc[:, 1].to_numpy(float)
    if x.std() == 0 or y.std() == 0: return float("nan")
    return float(np.corrcoef(x, y)[0, 1])


def n_efectivo(C) -> float:
    """N efectivo de una matriz de correlación: (Σλ)² / Σλ² (mismo cálculo que el mapa de potencia de la ronda 2)."""
    C = np.nan_to_num(np.asarray(C, float))
    if C.size == 1: return 1.0
    lam = np.clip(np.linalg.eigvalsh(C), 0, None)
    return float(lam.sum() ** 2 / (lam ** 2).sum()) if (lam ** 2).sum() > 0 else float("nan")


def matriz_phi(series: dict, minimo: int = 250) -> pd.DataFrame:
    ks = list(series); C = pd.DataFrame(np.eye(len(ks)), index=ks, columns=ks)
    for i, a in enumerate(ks):
        for b in ks[i + 1:]:
            C.loc[a, b] = C.loc[b, a] = phi(series[a], series[b], minimo)
    return C


def entre_mercados(series: dict) -> dict:
    """series {mercado: indicadora}: correlación media general, dentro y entre clases, N efectivo general y por clase."""
    C = matriz_phi(series)
    ks = list(series)
    dentro, entre = [], []
    for i, a in enumerate(ks):
        for b in ks[i + 1:]:
            v = C.loc[a, b]
            if np.isfinite(v): (dentro if CLASE.get(a) == CLASE.get(b) else entre).append(v)
    clases = {}
    for cl in sorted({CLASE.get(k, k) for k in ks}):
        m = [k for k in ks if CLASE.get(k, k) == cl]
        clases[cl] = dict(mercados=m, n_efectivo=n_efectivo(C.loc[m, m].to_numpy()))
    todos = list(C.to_numpy()[np.triu_indices(len(ks), 1)])
    return dict(rho_media=float(np.nanmean(todos)) if todos else None,
                rho_dentro_clase=float(np.mean(dentro)) if dentro else None,
                rho_entre_clases=float(np.mean(entre)) if entre else None,
                n_efectivo=n_efectivo(C.to_numpy()), clases=clases)


def apto(eventos_efectivos_mes) -> str:
    """Etiqueta según el mapa de potencia de la ronda 2 (1/mes ≈ 0,25; 4/mes ≈ 0,65; 20/mes ≈ 0,99). Se aplica a episodios efectivos
    por mes (lo conservador: días de un mismo episodio no son independientes)."""
    if eventos_efectivos_mes is None or not np.isfinite(eventos_efectivos_mes): return "sin_dato"
    if eventos_efectivos_mes >= 4: return "apto"
    if eventos_efectivos_mes >= 1: return "solo_canasta_amplia"
    return "raro"


# ----------------------------------------------------------------------------------- extensión volumen y perfil (#21/#25/#49)
CONDICIONES_PERFIL_RVOL = {
    "vm_dir_neg": _c("perfil_volumen", "cierre_previo", "sesión previa con 70% Value Area migrando abajo (vm_dir == -1)",
                     "liquidación previa de valor en RTH: mayor presión vendedora acumulada", _REF_FREC),
    "vm_dir_pos": _c("perfil_volumen", "cierre_previo", "sesión previa con 70% Value Area migrando arriba (vm_dir == +1)",
                     "aceptación previa de valor arriba: continuación o agotamiento de compra", _REF_FREC),
    "shape_b": _c("perfil_volumen", "cierre_previo", "perfil RTH previo en forma b (POC en 40% inferior, volumen concentrado abajo)",
                  "acumulación o liquidación en parte baja de la sesión previa", _REF_FREC),
    "shape_P": _c("perfil_volumen", "cierre_previo", "perfil RTH previo en forma P (POC en 40% superior, volumen concentrado arriba)",
                  "aceptación arriba o cobertura de cortos en sesión previa", _REF_FREC),
    "shape_I": _c("perfil_volumen", "cierre_previo", "perfil RTH previo delgado tipo I (VA <= 35% del rango y rango >= media 10d)",
                  "sesión previa direccional de baja consolidación", _REF_FREC),
    "tod_rvol_pico_prev": _c("volumen_horario", "cierre_previo", "sesión previa presentó barra M15 con RVOL estacional >= 2,0x su hora reloj",
                             "actividad anómala frente a la misma hora de los últimos 10 días (sin sesgo en U)", _REF_FREC),
}


def condiciones_perfil_y_rvol(
    M: pd.DataFrame,
    tick_size: float = 0.25,
    row_ticks: int = 4,
    saltos_empalme: dict | None = None,
) -> pd.DataFrame:
    """Calcula indicadoras causales (`cierre_previo`, lag 1 sesión) de #25 Value Migration, #49 Profile Shape y #21 ToD RVOL."""
    from edgelab.research.indicadores_agt_lite import calcular_tod_rvol, perfil_rth_diario

    cols = list(CONDICIONES_PERFIL_RVOL)
    if M.empty:
        return pd.DataFrame(columns=cols)
    idx = pd.DatetimeIndex(M.index)
    fe = fecha_operativa(idx)
    adj = M.copy()
    adj["fecha"] = fe
    if saltos_empalme:
        u_fe = np.unique(fe)
        offs = np.zeros(len(u_fe), dtype=float)
        for f_s, salto in saltos_empalme.items():
            j = np.searchsorted(u_fe, int(f_s))
            if j < len(u_fe) and u_fe[j] == int(f_s):
                offs[:j] += float(salto)
        fmap = dict(zip(u_fe.tolist(), offs.tolist()))
        arr_o = np.array([fmap[int(f)] for f in fe], dtype=float)
    else:
        arr_o = np.zeros(len(adj), dtype=float)
    for k in ("o", "h", "l", "c"):
        adj[f"{k}_adj"] = adj[k].to_numpy(float) + arr_o

    prof = perfil_rth_diario(
        adj,
        tick_size=float(tick_size),
        row_ticks=int(row_ticks),
        corte_min=959,
        col_precios=("o_adj", "h_adj", "l_adj", "c_adj"),
    )
    tod = calcular_tod_rvol(
        adj,
        tf_min=15,
        sesiones=10,
        min_muestras=5,
        high_x=2.0,
        col_precios=("o_adj", "h_adj", "l_adj", "c_adj"),
    )
    u_all = np.unique(fe)
    out = pd.DataFrame(np.nan, index=pd.Index(u_all, name="fecha"), columns=cols, dtype=float)
    if not prof.empty:
        p = prof.set_index("fecha").reindex(u_all)
        # Lag estricto 1 sesión (`shift(1)`) -> momento `cierre_previo`
        vm = p["vm_dir"].shift(1)
        sh = p["shape"].shift(1)
        ok_vm = vm.notna()
        ok_sh = sh.isin(["I", "P", "b", "D", "?"])
        out["vm_dir_neg"] = np.where(ok_vm, (vm == -1).astype(float), np.nan)
        out["vm_dir_pos"] = np.where(ok_vm, (vm == 1).astype(float), np.nan)
        out["shape_b"] = np.where(ok_sh, (sh == "b").astype(float), np.nan)
        out["shape_P"] = np.where(ok_sh, (sh == "P").astype(float), np.nan)
        out["shape_I"] = np.where(ok_sh, (sh == "I").astype(float), np.nan)
    if not tod.empty:
        rth_tod = tod[(tod["slot"] >= 570) & (tod["slot"] <= 955)]
        pico_d = rth_tod.groupby("fecha")["sig_high"].any().reindex(u_all).shift(1)
        out["tod_rvol_pico_prev"] = np.where(pico_d.notna(), pico_d.astype(bool).astype(float), np.nan)
    return out
