"""Señales de calendario macro/Fed de esta carpeta (no toca edgelab/sdk/senales.py): se agregan a SENALES en memoria."""
# K68: excluye — lo hace el motor de fichas. K61: calendario conocido de antemano; las reacciones declaran `desde`.
import csv
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

from edgelab import noticias
from edgelab.calendario_fomc import anuncios
from edgelab.holdout import a5_bloque
from edgelab.sdk import senales as S

RAIZ = Path(__file__).resolve().parents[1]
ent = lambda d: d.year * 10000 + d.month * 100 + d.day
fec = lambda f: date(f // 10000, f // 100 % 100, f % 100)


def de_noticias(*ev):
    c = noticias.cargar(); c = c[c.evento.isin(ev)].ts_utc.dt.tz_convert("America/New_York")
    return set((c.dt.year * 10000 + c.dt.month * 100 + c.dt.day).tolist())


def beige():
    """Libro Beige: miércoles de dos semanas antes de la semana de la decisión, 14:00 NY (regla fija de la Fed)."""
    out = set()
    for f in anuncios():
        d = fec(f); out.add(ent(d - timedelta(days=d.weekday()) + timedelta(days=2) - timedelta(days=14)))
    return out


def subastas(plazos):
    p = RAIZ / "literatura_subasta_tesoro_20261211" / "SUBASTAS_TESORO_CUPON.csv"
    return {int(r["auction_date"].replace("-", "")) for r in csv.DictReader(p.open(encoding="utf-8")) if int(float(r["plazo_anios"])) in plazos}


def eia():
    """Miércoles 10:30 NY sin feriado el lunes o martes de esa semana."""
    from pandas.tseries.holiday import USFederalHolidayCalendar
    H = set(USFederalHolidayCalendar().holidays("2006-01-01", "2026-09-30").date); d = date(2006, 1, 4); out = set()
    while d < date(2026, 10, 1):
        if not {d, d - timedelta(1), d - timedelta(2)} & H: out.add(ent(d))
        d += timedelta(7)
    return out


GRUPOS = {
    "FOMC": lambda: set(anuncios()), "MINUTAS": lambda: de_noticias("FOMC_MINUTES"), "TESTIMONIO": lambda: de_noticias("FED_CHAIR_TESTIMONY"),
    "JACKSON": lambda: de_noticias("FED_CHAIR_JACKSON_HOLE"), "BEIGE": beige, "CPI": lambda: de_noticias("CPI"),
    "EMPLEO": lambda: de_noticias("NFP_EMPLOYMENT_SITUATION"), "PPI_VENTAS": lambda: de_noticias("PPI", "RETAIL_SALES"),
    "DATOS_1000": lambda: de_noticias("ISM_MANUFACTURING_PMI", "ISM_SERVICES_PMI", "JOLTS"),
    "SUB_LARGA": lambda: subastas({10, 20, 30, 9, 29, 19}), "SUB_CORTA": lambda: subastas({2, 3, 5, 7}), "EIA": eia,
}


def fechas(grupos, corrimiento=0):
    X = set().union(*(GRUPOS[g]() for g in grupos))
    return {ent(fec(f) + timedelta(days=corrimiento)) for f in X} if corrimiento else X


def evento(M, grupos=("BEIGE",), lado=1, corrimiento=0, sin=(), vispera=0, mismo_dia=False):
    """Largo/corto fijo en los días de evento. `vispera` −1/+1: sólo si la sesión anterior bajó/subió (16:00 a 16:00, contigua)."""
    X = fechas(grupos, corrimiento); no = fechas(sin) if sin else set(); val = ~np.isin(M.ses, list(no)) if no else np.ones(len(M.ses), bool)
    if mismo_dia:   # el placebo son sólo los miércoles
        val &= pd.to_datetime(M.ses.astype(str), format="%Y%m%d").dayofweek.to_numpy() == 2
    if vispera:
        c = M.S.c16.to_numpy(float).copy(); r = c / M.previo(c) - 1; r[M.empalme] = np.nan; v = M.previo(r); val &= np.isfinite(v) & (np.sign(v) == vispera)
    return S._r(np.isin(M.ses, list(X)), val, lado)


def ciclo(M, semanas=(0, 2, 4, 6), sin_dia_fomc=True):
    """Ciclo del FOMC (Cieslak, Morse y Vissing-Jorgensen): días hábiles lun-vie desde la decisión anterior; semana k = días 5k−1 … 5k+3."""
    F = np.array([np.datetime64(fec(f)) for f in sorted(anuncios())]); D = np.array([np.datetime64(fec(int(f))) for f in M.ses])
    sig = np.searchsorted(F, D, "left"); val = sig > 0; dia = np.full(len(D), -99); ant = np.searchsorted(F, D, "right") - 1
    ok = ant >= 0; dia[ok] = np.busday_count(F[ant[ok]], D[ok]); falta = np.full(len(D), 99); h = sig < len(F); falta[h] = np.busday_count(D[h], F[sig[h]])
    sem = np.where(falta == 1, 0, (dia + 1) // 5); val &= ok & (dia <= 45)
    if sin_dia_fomc: val &= falta != 0
    return S._r(np.isin(sem, list(semanas)), val)


def reaccion(M, grupos=("CPI",), a="08:25", b="09:35", sentido=1, minimo=0.0):
    """A favor (1) o en contra (−1) del movimiento a→b del día del dato; `minimo` en ATR de 20 sesiones previas. Placebo: el mismo movimiento sin dato."""
    r = M.primera(M.O, S.minuto(b), 5) - M.primera(M.O, S.minuto(a), 5); h, l = M.rango(570, 956)
    u = pd.Series(h - l).rolling(20, min_periods=10).mean().shift(1).to_numpy(); val = np.isfinite(r) & np.isfinite(u) & (r != 0) & (np.abs(r) >= minimo * np.where(np.isfinite(u), u, 1e9))
    return dict(activa=np.isin(M.ses, list(fechas(grupos))) & val, valida=val, lado=np.where(r > 0, 1.0, -1.0) * sentido)


def dia_despues(M, sentido=1):
    """Sesión siguiente a la decisión: a favor o en contra de la reacción 13:55→15:55 del día de la Fed."""
    r = M.previo(M.primera(M.O, 955, 5) - M.primera(M.O, 835, 5)); f = np.isin(M.ses, list(anuncios())); g = M.previo(f.astype(float)) == 1; val = np.isfinite(r) & (r != 0)
    return dict(activa=g & val, valida=val, lado=np.where(r > 0, 1.0, -1.0) * sentido)


T = S.FUTUROS_16
S.SENALES.update({
    "OP_EVENTO": S.Senal(evento, T, S.M0, "opus_fed_macro"), "OP_CICLO": S.Senal(ciclo, T, S.M0, "opus_fed_macro"), "OP_DESPUES": S.Senal(dia_despues, T, S.M0, "opus_fed_macro"),
    "OP_REAC_0936": S.Senal(reaccion, T, 576, "opus_fed_macro"), "OP_REAC_1016": S.Senal(reaccion, T, 616, "opus_fed_macro", parametros=dict(a="09:55", b="10:15")),
    "OP_REAC_1046": S.Senal(reaccion, T, 646, "opus_fed_macro", parametros=dict(a="10:25", b="10:45")), "OP_REAC_1446": S.Senal(reaccion, T, 886, "opus_fed_macro", parametros=dict(a="13:55", b="14:45")),
})


def verificar(O):
    b = {f: a5_bloque(int(f)) for f in O.fecha.unique()}; malos = [f for f, x in b.items() if x != "DESC" or f >= 20261001]
    if malos: raise SystemExit(f"días fuera de DESC: {len(malos)}")


def siguiente(M, grupos=("FOMC",), a="13:55", b="15:55", sentido=1, minimo=0.0, sin=()):
    """Sesión SIGUIENTE al evento, a favor (1) o en contra (−1) del movimiento a→b del día del evento. Placebo: lo mismo tras un día sin evento."""
    r0 = M.primera(M.O, S.minuto(b), 5) - M.primera(M.O, S.minuto(a), 5); h, l = M.rango(570, 956)
    u = M.previo(pd.Series(h - l).rolling(20, min_periods=10).mean().shift(1).to_numpy()); r = M.previo(r0)
    g = M.previo(np.isin(M.ses, list(fechas(grupos))).astype(float)) == 1; val = np.isfinite(r) & (r != 0) & np.isfinite(u) & (np.abs(r) >= minimo * np.where(np.isfinite(u), u, 1e9))
    if sin: val &= ~np.isin(M.ses, list(fechas(sin)))
    return dict(activa=g & val, valida=val, lado=np.where(r > 0, 1.0, -1.0) * sentido)


S.SENALES["OP_SIGUIENTE"] = S.Senal(siguiente, T, S.M0, "opus_fed_macro")
for _h in ("14:15", "14:30", "15:00", "15:15"):
    _m = S.minuto(_h); S.SENALES[f"OP_REAC_{_m}"] = S.Senal(reaccion, T, _m + 1, "opus_fed_macro", parametros=dict(a="13:55", b=_h))
