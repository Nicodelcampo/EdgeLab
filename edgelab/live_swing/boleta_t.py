"""Boleta de T en NQ: si hay entrada hoy, de qué lado, con qué stop y con uno o dos micros según las diez causas (docs/research/t_siete_causas_20261228/).

Regla congelada: dos micros con siete causas o más, uno el resto. El módulo no se copia acá: se llama al del repo, sin cambios. Para no correr quince años en cada
consulta, las filas del modelo trimestral se arman una vez (`filas_del_modelo`) y después alcanza con los últimos `DIAS_MOTOR` días. Funciones puras: reciben velas de
un minuto (o, h, l, c, v, con la hora de apertura en NY) y no calculan resultados; los precios de hoy entran sólo por `vivo.py`.
K68: excluye — ni la sesión del cambio de contrato ni la siguiente dan entrada."""
from __future__ import annotations

import contextlib
import datetime as dt
from typing import Any, Iterator

import numpy as np
import pandas as pd

from edgelab.research.fundedsyncstack import build_multi_series, correr_modulo, load_m1_data, modulos_r_z_e_q as MR, modulos_w_n_t as MT

CORTE, MICROS, USD_PUNTO = 7, (1, 2), 2.0
STOP_RZ = .4                         # seguro de R y Z, en rangos medios de 20 sesiones (docs/research/optimizar_intradia_20261228/); la regla original no tiene stop
DIAS_RZ = 45                         # R y Z miran días, no meses
DIAS_MOTOR = 330                     # días corridos: el módulo mira 120 aperturas y 21 cierres hacia atrás
CAUSAS = {"ida_y_vuelta": "ayer fue de ida y vuelta", "vix_alto": "VIX alto para el último año", "tendencia": "20 días a favor", "cierre_ayer": "última media hora de ayer a favor", "proteccion": "cambio del seguro (VIX futuro) a favor",
          "abrio_a_favor": "abrió a favor", "acompanan": "ES, RTY y YM acompañan", "ultimos_45": "últimos 45 minutos a favor", "volumen": "más volumen que lo normal", "recorrido": "todavía queda recorrido"}
ANTES = ("ida_y_vuelta", "vix_alto", "tendencia", "cierre_ayer", "proteccion")          # se conocen antes de la apertura


def dia_de_cambio(anio: int, mes: int) -> dt.date:
    """Lunes de la semana en que vence el contrato (tercer viernes): el día en que las velas de NT8 pasan al siguiente."""
    p = dt.date(anio, mes, 1); return p + dt.timedelta(days=(4 - p.weekday()) % 7 + 14 - 4)


def contrato(dia: dt.date) -> str:
    """Contrato vigente en la sesión de `dia`, por ejemplo H27."""
    for a in (dia.year, dia.year + 1):
        for m, x in zip((3, 6, 9, 12), "HMUZ"):
            if dia < dia_de_cambio(a, m): return f"{x}{a % 100}"
    raise AssertionError(dia)


def sesiones(t: pd.DatetimeIndex) -> np.ndarray:
    """Sesión CME de cada vela: la noche es del día siguiente."""
    n = t + pd.Timedelta(hours=6); return (n.year * 10000 + n.month * 100 + n.day).to_numpy(np.int64)


def _serie(V: pd.DataFrame) -> Any:
    u = V.index.tz_localize("America/New_York", ambiguous="NaT", nonexistent="NaT"); k = ~u.isna(); r = pd.DataFrame({"ts_ns": u[k].tz_convert("UTC").tz_localize(None).astype("datetime64[ns]").asi8, **{a: V[b].to_numpy(float)[k] for a, b in zip(("open", "high", "low", "close", "volume"), "ohlcv")}})
    return build_multi_series(load_m1_data(r, tz_input="UTC", allow_sellado=False), tz_input="UTC", allow_sellado=False)


@contextlib.contextmanager
def _modelo(filas: list[Any], juntar: list[Any], planes: dict[int, tuple], omitir: frozenset[int] = frozenset()) -> Iterator[None]:
    """Mientras dura, el modelo trimestral usa `filas` más las nuevas que vaya sumando la corrida, y se anota el plan de salida de cada lado."""
    ajuste, fila, plan = MT._ftm_fit_quarter_model, MT._DirectionTrainingRow, MT._ftm_select_management_plan; fin = max((f.session_key for f in filas), default=0)
    def nueva(**k): juntar.append(fila(**k)); return juntar[-1]
    def salida(side, **k): planes[side] = plan(side=side, **k); return planes[side]
    MT._DirectionTrainingRow, MT._ftm_select_management_plan = nueva, salida; MT._ftm_fit_quarter_model = lambda rows, corte, cfg: ajuste(filas + [r for r in rows if r.session_key > fin and r.session_key not in omitir], corte, cfg)
    try: yield
    finally: MT._ftm_fit_quarter_model, MT._DirectionTrainingRow, MT._ftm_select_management_plan = ajuste, fila, plan


def filas_del_modelo(V: pd.DataFrame) -> pd.DataFrame:
    """Lo que el modelo trimestral aprende de toda la historia de `V`; se guarda y no se vuelve a calcular."""
    F: list[Any] = []
    with _modelo([], F, {}): correr_modulo("T", _serie(V))
    return pd.DataFrame([dict(sesion=f.session_key, gira=f.flip_wins, orden=f.sequence, **{f"x{i}": x for i, x in enumerate(f.features)}) for f in F])


def _filas(F: pd.DataFrame) -> list[Any]:
    x = F[[f"x{i}" for i in range(14)]].to_numpy(float); return [MT._DirectionTrainingRow(session_key=int(s), features=v, flip_wins=bool(g), sequence=int(n)) for s, g, n, v in zip(F.sesion, F.gira, F.orden, x)]


def entrada(V: pd.DataFrame, F: pd.DataFrame, omitir: frozenset[int] = frozenset()) -> dict[str, Any] | None:
    """La entrada de T en la última sesión de `V`, cuya última vela ya cerró. El resto del día se completa quieto en el último precio (sin eso el módulo no abre la sesión)
    y lo que nazca de ese relleno se descarta. `omitir`: sesiones armadas con velas gruesas, que no enseñan al modelo. `terminada` si ya tocó el stop o el objetivo, o si venció."""
    u = V.index[-1]; V = V[V.index >= u.normalize() - pd.Timedelta(days=DIAS_MOTOR)]; planes: dict[int, tuple] = {}
    with _modelo(_filas(F), [], planes, omitir): d = correr_modulo("T", _serie(_con_relleno(V, DIAS_MOTOR)))
    if d.empty: return None
    ny = lambda ns: pd.to_datetime(ns, unit="ns", utc=True).tz_convert("America/New_York").tz_localize(None) - pd.Timedelta(minutes=1); x = d.iloc[-1]; t = ny(x.entry_time_utc)          # el módulo marca el final de la vela
    if t.date() != u.date() or t > u + pd.Timedelta(minutes=1): return None
    L = int(x.side); obj, gatillo, traba, _ = planes[L]; p = float(x.entry_price); q = float(x.target_price); riesgo = abs(q - p) / obj; hecho = V[(V.index >= t) & (V.index < u.normalize() + pd.Timedelta(hours=15, minutes=45))]
    m = hecho.index.hour * 60 + hecho.index.minute + 1; arriba = bool(((m % 15 == 0) & (L * (hecho.c - p) >= gatillo * riesgo)).any()); s = _tic(p + L * riesgo * traba) if arriba else _tic(p - L * riesgo)
    return dict(hora=t, minuto=t.hour * 60 + t.minute, lado=L, precio=p, stop=s, stop_movido=arriba, objetivo=q, avisar_en=_tic(p + L * gatillo * riesgo), mover_a=_tic(p + L * riesgo * traba), riesgo_puntos=round(riesgo, 2), un_riesgo=_tic(p + L * riesgo), terminada=bool(ny(x.exit_time_utc) <= u))


def _con_relleno(V: pd.DataFrame, dias: int) -> pd.DataFrame:
    """Los últimos `dias` de `V` y el resto de la rueda quieto en el último precio: los módulos anotan una operación recién cuando cierra."""
    u = V.index[-1]; c = float(V.c.iloc[-1]); r = pd.date_range(u + pd.Timedelta(minutes=1), u.normalize() + pd.Timedelta(hours=16, minutes=1), freq="min"); return pd.concat([V[V.index >= u.normalize() - pd.Timedelta(days=dias)], pd.DataFrame(dict(o=c, h=c, l=c, c=c, v=1.0), index=r)])


@contextlib.contextmanager
def _objetivos(L: list[list[float]]) -> Iterator[None]:
    """Anota, por operación, el objetivo con el que entra y cada uno de los que siguen."""
    C = MR._ModuleExecTracker; entra, mueve = C.request_entry, C.update_target
    def e(self: Any, *a: Any, **k: Any) -> None: L.append([k.get("target_price", np.nan)]); entra(self, *a, **k)
    def m(self: Any, x: float) -> None: L[-1].append(x); mueve(self, x)
    C.request_entry, C.update_target = e, m
    try: yield
    finally: C.request_entry, C.update_target = entra, mueve


def acompanante(k: str, V: pd.DataFrame) -> dict[str, Any] | None:
    """R o Z en la última sesión de `V`: la última entrada ya dada, y si sigue abierta. Lleva el stop de seguridad `STOP_RZ` contado desde el precio de la regla; si una vela lo tocó antes de la salida de la regla, la operación terminó ahí. En Z el objetivo es la media de 20 velas de 15 minutos y se mueve con cada una."""
    u = V.index[-1]; A: list[list[float]] = []
    with _objetivos(A): d = correr_modulo(k, _serie(_con_relleno(V, DIAS_RZ)))
    if d.empty: return None
    ny = lambda x: pd.to_datetime(x, unit="ns", utc=True).dt.tz_convert("America/New_York").dt.tz_localize(None) - pd.Timedelta(minutes=1); d = d.assign(t=ny(d.entry_time_utc), y=ny(d.exit_time_utc)); d = d[(d.t.dt.date == u.date()) & (d.t <= u + pd.Timedelta(minutes=1))]          # lo que nace del relleno se descarta
    if d.empty: return None
    x = d.iloc[-1]; r = dict(hora=f"{x.t:%H:%M}", minuto=x.t.hour * 60 + x.t.minute, lado=int(x.side), precio=float(x.entry_price), terminada=bool(x.y <= u), salio=f"{x.y:%H:%M}" if x.y <= u else None, por_stop=False); L = r["lado"]; r["stop"] = _tic(r["precio"] - L * STOP_RZ * ancho_medio(V, int(sesiones(V.index[-1:])[0]))); h = V[(V.index >= x.t) & (V.index < x.y)]; q = h.index[(h.l <= r["stop"]) if L > 0 else (h.h >= r["stop"])]
    if len(q): r |= dict(terminada=True, salio=f"{q[0]:%H:%M}", por_stop=True)
    if k == "Z" and not r["terminada"]: r["objetivo"] = A[-1][min((u.hour * 60 + u.minute + 1 - 570) // 15, len(A[-1]) - 1)]          # el de la entrada y uno más por cada vela de 15 minutos cerrada
    return r


def z_armada(V: pd.DataFrame) -> float | None:
    """Antes de la apertura: la media contra la que Z entraría hoy, o vacío si ayer no fue un día de tendencia que nunca la tocó. Prueba dos aperturas inventadas, una lejos de cada lado."""
    u = V.index[-1].normalize(); c = float(V.c.iloc[-1]); hoy = V.index[-1].hour < 18; dia = u if hoy else u + pd.Timedelta(days=1); A: list[list[float]] = []; W = V[(V.index < dia + pd.Timedelta(hours=9, minutes=30)) & (V.index >= dia - pd.Timedelta(days=DIAS_RZ))]; r = pd.date_range(dia + pd.Timedelta(hours=9, minutes=30), dia + pd.Timedelta(hours=16, minutes=1), freq="min")
    with _objetivos(A): d = correr_modulo("Z", _serie(pd.concat([W, pd.DataFrame(dict(o=c * 1.1, h=c * 1.1, l=c * 1.1, c=c * 1.1, v=1.0), index=r)])))
    if d.empty or (pd.to_datetime(d.entry_time_utc.iloc[-1], unit="ns", utc=True).tz_convert("America/New_York").date() != dia.date()): return None
    return A[-1][0]


def ancho_medio(V: pd.DataFrame, dia: int) -> float:
    """Máximo menos mínimo de las 20 sesiones previas a `dia`, de 18:00 a 16:59, en promedio: la misma unidad con la que se midió."""
    m = V.index.hour * 60 + V.index.minute; d = sesiones(V.index); q = V[((m < 1020) | (m >= 1080)) & (d < dia) & (V.index + pd.Timedelta(hours=6)).dayofweek.isin(range(5))]; g = q.groupby(sesiones(q.index)); return float((g.h.max() - g.l.min()).tail(20).mean())


def _tic(p: float) -> float: return round(round(p * 4) / 4, 2)


def _cierre(g: pd.DataFrame, m: int) -> float:
    a = g.c[g.m < m]; return float(a.iloc[-1]) if len(a) else np.nan


def causas(X: dict[str, pd.DataFrame], vix: pd.Series, seguro: pd.Series, dia: int, minuto: int, lado: int, cambios: set[int]) -> dict[str, bool | None]:
    """Las diez causas para entrar en `minuto` del lado `lado`, con lo que se sabe antes de ese minuto; None si falta el dato. `cambios`: sesiones con cambio de contrato.
    Antes de la apertura sólo tienen sentido las de `ANTES`."""
    q = X["NQ"].assign(d=sesiones(X["NQ"].index), m=X["NQ"].index.hour * 60 + X["NQ"].index.minute); q["m"] = np.where(q.m >= 1080, q.m - 1440, q.m); q = q[(q.m < 1020) & (q.index + pd.Timedelta(hours=6)).dayofweek.isin(range(5))]; q = q[(q.d < dia) | ((q.d == dia) & (q.m < minuto))]
    ant = q[q.d < dia]; g = ant.groupby("d"); h = q[q.d == dia]; ayer = g.get_group(ant.d.iloc[-1]); ancho = float((g.h.max() - g.l.min()).tail(20).mean()); ru = ant[(ant.m >= 570) & (ant.m < 960)].groupby("d"); ab = ant[(ant.m >= 570) & (ant.m <= 575)].groupby("d").o.first(); ci = ant[ant.m < 960].groupby("d").c.last()
    cuerpo = ((ci - ab).abs() / (ru.h.max() - ru.l.min()).clip(lower=1e-9)).reindex(ci.index); pasos = ci.diff(); pasos[pasos.index.isin(cambios)] = 0.0; f = pd.Timestamp(str(dia)); L = lado; b = lambda c, v: bool(c) if np.isfinite(v) else None
    vp = _vispera(vix.dropna().rolling(250, min_periods=120).rank(pct=True), f); sg = _vispera(seguro.dropna().diff(), f); med = float(cuerpo.tail(250).median()); tend = float(pasos.fillna(0).tail(20).sum()); uh = _cierre(ayer, 960) - _cierre(ayer, 930)
    R: dict[str, bool | None] = dict(ida_y_vuelta=b(cuerpo.iloc[-1] < med, cuerpo.iloc[-1]), vix_alto=b(vp > .5, vp), tendencia=b(L * tend > 0, tend), cierre_ayer=b(L * uh > 0, uh), proteccion=b(L * sg > 0, sg))
    a = h.o[(h.m >= 570) & (h.m <= 575)]
    if a.empty or minuto <= 575: return R
    px = float(h.c.iloc[-1]); J = []
    for s in ("ES", "RTY", "YM"):
        x = X[s]; x = x[x.index.normalize() == f]; m = x.index.hour * 60 + x.index.minute; o = x.o[(m >= 570) & (m <= 575)]; c = x.c[m < minuto]
        if len(o) and len(c): J.append(L * (float(c.iloc[-1]) - float(o.iloc[0])))
    corte = (minuto + 359) // 15 * 15 - 360; suma = lambda z: z.v[z.m <= corte].groupby(z.d).sum(); vn = suma(ant[ant.d.isin(list(g.groups)[-20:])]).mean(); vh = float(h.v[h.m <= corte].sum()); hace = _cierre(h, minuto - 45); rec = float(h.h.max() - h.l.min()) / ancho
    return R | dict(abrio_a_favor=b(L * (float(a.iloc[0]) - _cierre(ayer, 960)) > 0, _cierre(ayer, 960)), acompanan=min(J) > 0 if len(J) >= 2 else None, ultimos_45=b(L * (px - hace) > 0, hace), volumen=b(vh > vn, vn), recorrido=b(rec < .8, rec))


def _vispera(x: pd.Series, f: pd.Timestamp, dias: int = 4) -> float:
    x = x.dropna(); x = x[x.index < f]; return float(x.iloc[-1]) if len(x) and (f - x.index[-1]).days <= dias else np.nan


def sesiones_que_faltan(hay: np.ndarray, desde: pd.Timestamp, hasta: pd.Timestamp) -> list[int]:
    """Días hábiles sin velas, sin contar Navidad ni Año Nuevo, cuando el CME no abre (2026-12-28: avisaba que faltaba el 25). Viernes Santo sí se avisa: algunos años abre."""
    return sorted({int(x.strftime("%Y%m%d")) for x in pd.bdate_range(desde, hasta) if (x.month, x.day) not in ((12, 25), (1, 1))} - {int(x) for x in hay})


def puntaje(R: dict[str, bool | None]) -> float:
    """Causas a favor sobre diez; si faltan hasta tres datos, la proporción cumplida. Vacío si faltan más."""
    v = [x for x in R.values() if x is not None]; return round(sum(v) / len(v) * 10, 2) if len(v) >= 7 else np.nan


def micros(p: float) -> int: return MICROS[int(np.isfinite(p) and p >= CORTE)]


def texto(r: dict[str, Any]) -> str:
    """La boleta en palabras. Nunca manda órdenes."""
    cab = f"T en {r['contrato']} · {r['fecha']} {r['hora_ny']} NY · {r['estado']}"; lista = lambda c: "\n".join(f"  {'sí' if v else '? ' if v is None else 'no'}  {CAUSAS[k]}" for k, v in c.items())
    if r.get("sesiones_sin_velas"): cab += f"\nOjo: faltan velas de {len(r['sesiones_sin_velas'])} sesiones recientes; la señal puede cambiar."
    if r["estado"] == "ANTES":
        n = {k: sum(v is True for v in c.values()) for k, c in r["causas"].items()}; return cab + f"\nCausas ya conocidas (faltan cinco, que salen con la rueda abierta):\n compra {n['compra']} de 5 · venta {n['venta']} de 5\n" + "\n".join(f" {k}:\n{lista(c)}" for k, c in r["causas"].items())
    if "lado" not in r: return cab + f"\n{r.get('motivo', '')}"
    L, m = r["lado"], r["micros"]; dato = f"\nEntrada de la regla: {'COMPRA' if L > 0 else 'VENTA'} a las {r['hora']} en {r['precio']:.2f} · causas {r['puntaje']:g} de 10 → {m} micro{'s' if m > 1 else ''}" + (" (uno solo si en la misma cuenta de 50K corren R y Z)" if m > 1 else " (canasta: siempre uno)" if "R" in r else "")
    if r["estado"] == "TERMINADA": return cab + dato + "\nEsa operación ya se cerró: no entrar."
    if r["estado"] == "TARDE": return cab + dato + f"\nPasaron {r['tarde_min']:.0f} minutos: no entrar. Si ya estás adentro, stop {r['stop']:.2f}{' (ya movido)' if r['stop_movido'] else ''} y objetivo {r['objetivo']:.2f}."
    return cab + dato + f"\nÚltimo precio visto {r['ultimo']:.2f}, con {r['demora_min']:.0f} minutos de demora." \
        f"\nStop {r['stop']:.2f}{' (ya movido)' if r['stop_movido'] else ''} · objetivo {r['objetivo']:.2f} · riesgo inicial {r['riesgo_puntos'] * USD_PUNTO * m:.0f} USD desde el precio de la regla" \
        f"\nSi una vela de 15 minutos cierra en {r['avisar_en']:.2f} o mejor, mover el stop a {r['mover_a']:.2f}." \
        f"\nA las 15:30 cerrar si va perdiendo o si pasó {r['un_riesgo']:.2f}. Si no, cerrar a las 16:00.\nCausas:\n{lista(r['causas'])}"


def texto_canasta(r: dict[str, Any]) -> str:
    """T más R y Z en palabras."""
    s = texto(r)
    for k in ("R", "Z"):
        x = r.get(k)
        if not x: continue
        e = x["estado"]; s += f"\n\n{k} · {e}"
        if e == "ARMADA": s += f"\nAyer fue día de tendencia. A las 09:31: si el primer minuto quedó entero por encima de {x['media']:.2f}, VENTA de un micro; si quedó entero por debajo, COMPRA. Si la tocó, nada. Objetivo {x['media']:.2f}. Stop a {x['stop_puntos']:.2f} puntos de la entrada ({x['stop_puntos'] * USD_PUNTO:.0f} USD)."; continue
        if "lado" not in x: s += {"ANTES": "\nPuede entrar entre 09:40 y 11:00.", "ESPERA": "\nSin entrada todavía; busca hasta las 11:00."}.get(e, "\nHoy no opera."); continue
        s += f"\n{'COMPRA' if x['lado'] > 0 else 'VENTA'} a las {x['hora']} en {x['precio']:.2f} · un micro"
        if e == "TERMINADA" and x["por_stop"]: s += f"\nTocó el stop de {x['stop']:.2f} a las {x['salio']}: no entrar. Si no tenías la orden puesta, cerrar ya."; continue
        if e == "TERMINADA": s += f"\nLa regla salió a las {x['salio']}. Si estás adentro, cerrar ya. Si no, no entrar."; continue
        if e == "TARDE": s += f"\nPasaron {x['tarde_min']:.0f} minutos: no entrar."
        s += f"\nStop {x['stop']:.2f}, fijo · riesgo {abs(x['precio'] - x['stop']) * USD_PUNTO:.0f} USD desde el precio de la regla. Dejar la orden puesta al entrar."
        s += (f"\nObjetivo {x['objetivo']:.2f}: se mueve cada 15 minutos." if k == "Z" else "\nSale si la señal se da vuelta (la boleta avisa).") + " Si no, cerrar a las 16:00."
    return s
