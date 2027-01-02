"""Motor de fichas: una campaña intradía es una ficha (señal, mercados, ventana, entrada, stop), no un script.

Ficha: {"id", "senal", "parametros"?, "mercados"?, "ventana": ["18:05", "03:00"], "entrada"?: {"limite_atr": 0.25} | {"disparador": "barrida", "parametros"?,
"disparos"?: 1, "hasta"?: "15:00"}, "stop_atr"?: 1.5 | "estructura", "objetivo_r"?: 2,
"condicion"?: {"ventana": ["18:05", "03:00"], "signo": -1}, "unidad"?: "atr20" | "iv" | "sd120", "salida"?: "apertura" | "cierre", "tolerancia"?: 15,
"relleno"?: "conservador" | "historico", "empalme"?: "excluye" | "incluye"}. Entra en la apertura de la primera vela de la ventana y sale en la
apertura de la vela del final. `conservador`: el stop con hueco sale en la apertura y el límite exige que el precio lo atraviese.
Con disparador (`edgelab.sdk.disparadores`) entra en la vela siguiente a la condición, hasta `disparos` veces por sesión y de a una; las del mismo
día se suman en una fila y el día sin disparo no opera (comparar por R al mes, no por operación). 1 R es la distancia al stop; sin stop, la unidad.
Piezas que se agregan sólo si hacen falta:
- disparador de dos lados (`disparadores.DOS_LADOS`): el lado lo elige el disparo; la señal sólo elige el día, salvo que traiga `lados` (contexto por lado).
- "salida_dias": {"ibs": 0.5, "tope": 10, "rango": "sesion" | "dia"}: cruza días. Entra a la primera hora de la ventana (la sesión siguiente si la señal todavía no se
  conoce) y sale a la segunda, el primer día con IBS mayor o al llegar al tope. No abre otra mientras está adentro ni cruza un empalme.
- "costo": "hora" usa el spread medido a cada hora (config/costos/spread_por_hora.json); "contrato": "mini" o {"SI": "SIL"}; "zona": la hora de entrada se lee en ese huso.
- "filtro": {"senal": "MIEDO", "parametros"?: {}, "no"?: true}: sólo se opera si esa otra señal está activa (o, con "no", si no lo está). Prende o apaga el día;
  el lado lo sigue dando la señal. Los días que el filtro saca quedan como NADA; si el filtro no tiene dato, el día no se mide.
- "invertir": true opera al revés del lado que da la señal.
- "noticias": "evitar" no opera los días en que la hora prevista de entrar o salir cae de un minuto antes a cinco después de un dato de EE. UU.; "afuera", los días con un dato mientras
  estaría abierta (`edgelab.sdk.noticias_en_regla`).
- "espera": minutos de demora al entrar. Es una prueba de robustez, no un parámetro para elegir.

EXPLORAR (`explorar`): sólo DESC, muchas fichas por corrida, sin pre-registro. CONFIRMAR (`confirmar`): las mismas fichas por `regla_fija.correr`.
Cada ficha medida deja su huella en docs/research/FICHAS_MEDIDAS.jsonl: así se sabe qué se miró y no se vuelve a medir."""
# K68: excluye — la sesión con empalme y la siguiente quedan afuera, salvo `empalme: incluye` (sólo ventanas dentro de una sesión).
# K61: la señal declara desde qué minuto se conoce y una ventana que empiece antes es un error; la unidad usa sesiones previas.
from __future__ import annotations

import gc
import hashlib
import json
import os
import re
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from itertools import product
from pathlib import Path
from typing import Any, Iterable

import numpy as np
import pandas as pd

from edgelab import costos
from edgelab.sdk import disparadores as DI
from edgelab.sdk import noticias_en_regla as NE
from edgelab.sdk import regla_fija as RF
from edgelab.sdk.senales import M0, MICRO, SENALES, Mercado, ancho_sesion, cargar_con_pasado, ibs_al, media_previa, minuto, minuto_en_zona, movimiento_implicito
from edgelab.sdk.stats import bh_fdr, bootstrap_p_mensual, sharpe_ic90_bloques

ROOT = Path(__file__).resolve().parents[2]
CAMPOS = {"id", "senal", "parametros", "mercados", "ventana", "entrada", "stop_atr", "objetivo_r", "condicion", "unidad", "salida", "tolerancia", "relleno", "empalme",
          "salida_dias", "costo", "contrato", "zona", "espera", "invertir", "filtro", "noticias", "motivo"}          # `motivo`: quién está obligado a operar; no cambia lo que se mide
DEFECTO = dict(parametros={}, entrada=None, stop_atr=None, objetivo_r=None, condicion=None, unidad="atr20", salida="apertura", tolerancia=15, relleno="conservador", empalme="excluye")
NUEVOS = dict(salida_dias=None, costo="fijo", contrato="micro", zona=None, espera=0, invertir=False, filtro=None, noticias=None)          # si valen esto no entran en la huella: las viejas no cambian
UNIDADES = ("atr20", "iv", "sd120", "tr20", "sesion20")


def completar(f: dict[str, Any]) -> dict[str, Any]:
    if set(f) - CAMPOS: raise ValueError(f"{f.get('id')}: campos desconocidos {sorted(set(f) - CAMPOS)}")
    s = SENALES[f["senal"]]; x = {**DEFECTO, **NUEVOS, "mercados": list(s.mercados), **f}; a, b = (minuto(h) for h in x["ventana"])
    if x["unidad"] not in UNIDADES: raise ValueError(f"{x['id']}: unidad desconocida {x['unidad']}")
    if x["costo"] not in ("fijo", "hora") or not (x["contrato"] in ("micro", "mini") or isinstance(x["contrato"], dict)) or int(x["espera"]) < 0: raise ValueError(f"{x['id']}: costo, contrato o espera desconocidos")
    if x["noticias"] not in NE.MODOS or (x["noticias"] and (x["salida_dias"] or x["zona"])): raise ValueError(f"{x['id']}: noticias es evitar o afuera, y no va con salida_dias ni zona")
    if x["filtro"]:
        if not isinstance(x["filtro"], dict) or set(x["filtro"]) - {"senal", "parametros", "no"} or x["filtro"].get("senal") not in SENALES: raise ValueError(f"{x['id']}: filtro lleva senal (que exista), parametros y no")
        fs = SENALES[x["filtro"]["senal"]]; tope_f = s.minuto_conocida(x["parametros"]) if x["salida_dias"] or x["zona"] else a          # cruzando días o en otro huso, tiene que saberse no más tarde que la señal
        if fs.hasta is not None or fs.hora_zona: raise ValueError(f"{x['id']}: {x['filtro']['senal']} no sirve de filtro: su salida o su hora dependen del día")
        if fs.minuto_conocida(x["filtro"].get("parametros")) > tope_f: raise ValueError(f"{x['id']}: el filtro {x['filtro']['senal']} se conoce después de la entrada")
    if x["salida_dias"]:
        if set(x["salida_dias"]) - {"ibs", "tope", "rango"} or int(x["salida_dias"].get("tope", 0)) < 1: raise ValueError(f"{x['id']}: salida_dias lleva ibs, tope y rango")
        if any(x[k] for k in ("entrada", "stop_atr", "objetivo_r", "condicion", "zona")) or x["unidad"] == "sd120": raise ValueError(f"{x['id']}: salida_dias va sola, sin disparador, stop, objetivo ni condición")
        return x
    sabe = s.minuto_conocida(x["parametros"])          # con `zona`, estas dos cuentas se hacen en `operar`, ya en hora de Nueva York
    if not x["zona"] and not a < b: raise ValueError(f"{x['id']}: ventana vacía")
    if not x["zona"] and a < sabe: raise ValueError(f"{x['id']}: la señal {f['senal']} recién se conoce en el minuto {sabe}")
    if x["condicion"] and (x["zona"] or minuto(x["condicion"]["ventana"][1]) > a): raise ValueError(f"{x['id']}: la condición termina después de la entrada")
    en = x["entrada"] or {}
    lim_ok = "limite_atr" in en and set(en) <= {"limite_atr", "desde", "respaldo", "peso_inicial", "peso_respaldo", "costo_limite"}
    disp_ok = "disparador" in en and set(en) <= {"disparador", "parametros", "disparos", "hasta", "enfriamiento"} and en["disparador"] in {**DI.DISPARADORES, **DI.DOS_LADOS}
    if en and not (lim_ok or disp_ok): raise ValueError(f"{x['id']}: entrada desconocida {en}")
    if lim_ok:
        if float(en["limite_atr"]) <= 0: raise ValueError(f"{x['id']}: limite_atr debe ser > 0")
        if "desde" in en and not (a <= minuto(en["desde"]) < b): raise ValueError(f"{x['id']}: `desde` fuera de la ventana")
        if "respaldo" in en and not (a < minuto(en["respaldo"]) < b): raise ValueError(f"{x['id']}: `respaldo` fuera de la ventana")
        if "desde" in en and "respaldo" in en and not (minuto(en["desde"]) < minuto(en["respaldo"])): raise ValueError(f"{x['id']}: `desde` debe ser anterior a `respaldo`")
        if not (0.0 <= float(en.get("peso_inicial", 0.0)) < 1.0): raise ValueError(f"{x['id']}: peso_inicial debe estar en [0, 1)")
        if not (0.0 <= float(en.get("peso_respaldo", 1.0)) <= 1.0): raise ValueError(f"{x['id']}: peso_respaldo debe estar en [0, 1]")
        if en.get("costo_limite", "base") not in ("base", "comision"): raise ValueError(f"{x['id']}: costo_limite desconocido")
    if disp_ok and int(en.get("enfriamiento", 0)) < 0: raise ValueError(f"{x['id']}: enfriamiento debe ser >= 0")
    if "disparador" not in en and (x["stop_atr"] == "estructura" or x["objetivo_r"]): raise ValueError(f"{x['id']}: stop de estructura y objetivo sólo van con disparador")
    if "disparador" in en and (x["unidad"] == "sd120" or x["relleno"] != "conservador" or x["salida"] != "apertura"): raise ValueError(f"{x['id']}: el disparador va con salida en apertura, relleno conservador y unidad en puntos")
    if en.get("disparador") in DI.DOS_LADOS and (x["stop_atr"] == "estructura" or en.get("enfriamiento") or x["condicion"] or x["zona"]): raise ValueError(f"{x['id']}: un disparador de dos lados no lleva stop de estructura, enfriamiento, condición ni zona")
    if x["zona"] and en: raise ValueError(f"{x['id']}: zona va con entrada a mercado")
    if x["invertir"] and en.get("disparador") in DI.DOS_LADOS: raise ValueError(f"{x['id']}: invertir no va con un disparador que elige el lado")
    if x["espera"] and en and en.get("disparador") not in DI.DOS_LADOS: raise ValueError(f"{x['id']}: espera va con entrada a mercado o disparador de dos lados")
    return x


def huella(f: dict[str, Any]) -> str:
    """Identidad de lo que se mide, sin el nombre: dos fichas iguales dan la misma huella."""
    return hashlib.sha256(json.dumps({k: v for k, v in completar(f).items() if k not in ("id", "motivo") and not (k == "objetivo_r" and v is None) and not (k in NUEVOS and v == NUEVOS[k])}, sort_keys=True).encode()).hexdigest()[:12]


def expandir(lote: dict[str, Any]) -> list[dict[str, Any]]:
    """`fichas` tal cual, más el producto `senales` × `ventanas` × `variantes` sobre `base`; saltea combinaciones que la señal no admite.
    Una señal es su nombre o {"id", "senal", "parametros"?, "mercados"?}."""
    out = [dict(f) for f in lote.get("fichas", [])]
    senales = [(s, {"senal": s}) if isinstance(s, str) else (s["id"], {k: v for k, v in s.items() if k != "id"}) for s in lote.get("senales", [])]
    for (ns, s), (nv, v), (nx, x) in product(senales, lote.get("ventanas", {}).items(), lote.get("variantes", {"": {}}).items()):
        f = {**lote.get("base", {}), **x, **s, "ventana": v, "id": "__".join(k for k in (ns, nv, nx) if k)}
        try: completar(f)
        except ValueError: continue
        out.append(f)
    return out


@lru_cache(maxsize=1)
def _spread_por_hora() -> dict[str, list[list[float | None]]]:
    return json.loads((ROOT / "config" / "costos" / "spread_por_hora.json").read_text(encoding="utf-8"))["tramos"]


def costo_puntos(inst: str, escenario: str, entra: Any = None, sale: Any = None) -> Any:
    """Fricción de ida y vuelta en puntos. Con los minutos de entrada y salida (hora de la sesión, 18:00 = -360) cambia el spread fijo por el medido a esas horas."""
    base = costos.friccion_rt_puntos(inst, escenario)
    if entra is None: return base
    T = _spread_por_hora(); par = inst if inst in T else next((k for k in [*(a for a, b in MICRO.items() if b == inst), MICRO.get(inst)] if k in T), None)
    if par is None: raise ValueError(f"{inst}: no hay spread medido por hora")
    fijo = costos.spread_ticks(inst); t = T[par]; v = np.array([fijo if x is None else x * (fijo / costos.spread_ticks(par) if par != inst else 1.0) for _, x in t])
    s = lambda m: v[np.clip(np.searchsorted([a for a, _ in t], np.asarray(m, float) - M0, side="right") - 1, 0, len(v) - 1)]
    return base + ((s(entra) + s(sale)) / 2 - fijo) * costos.tick_size(inst)


def _contrato(sym: str, f: dict[str, Any]) -> str:
    """Contrato con el que se cobra el costo: el micro si está en `MICRO`, el mini, o el que diga la ficha para ese mercado."""
    c = f["contrato"]; return c.get(sym, MICRO.get(sym, sym)) if isinstance(c, dict) else sym if c == "mini" else MICRO.get(sym, sym)


def _unidad(M: Mercado, f: dict[str, Any], unidad: np.ndarray | None) -> np.ndarray:
    if unidad is not None: return np.asarray(unidad, float)
    if f["unidad"] == "iv": return movimiento_implicito(M)
    if f["unidad"] == "tr20": return M.S.atr.to_numpy(float)                      # rango verdadero de la sesión completa, el de la cartera y la boleta
    if f["unidad"] == "sesion20": return ancho_sesion(M)
    h, l = M.rango(570, 956); return media_previa(np.where(h > l, h - l, np.nan), M.contigua)


def _retorno(M: Mercado, a: int, b: int, tol: int) -> np.ndarray: return M.primera(M.O, b, tol) - M.primera(M.O, a, tol)


def _filtrar(M: Mercado, q: dict[str, np.ndarray], filtro: dict[str, Any] | None) -> dict[str, np.ndarray]:
    """La señal `q` sólo los días que el filtro permite."""
    if not filtro: return q
    s = SENALES[filtro["senal"]]; z = s.funcion(M, **{**(s.parametros or {}), **(filtro.get("parametros") or {})}); pasa = z["valida"] & (z["activa"] != bool(filtro.get("no")))
    q = dict(q, activa=q["activa"] & pasa, valida=q["valida"] & z["valida"]); return dict(q, lados=np.asarray(q["lados"], bool) & pasa[:, None]) if "lados" in q else q


def operar(M: Mercado, f: dict[str, Any], unidad: np.ndarray | None = None, detalle: bool = False) -> pd.DataFrame:
    """Operaciones de una ficha (ver `_operar`). Si `M` trae otros bloques como pasado, devuelve sólo las de los bloques pedidos; la que cruza días tiene que
    entrar, conocer su señal y salir en el mismo bloque."""
    f = completar(f)
    if f["noticias"]: D = operar(M, {**f, "noticias": None}, unidad, detalle); return D[~NE.saltea(f, D.fecha)].reset_index(drop=True)
    if M.pide is None: return _operar(M, f, unidad, detalle)
    varios = bool(f["salida_dias"]); D = _operar(M, f, unidad, detalle or varios); b = pd.Series(M.bloque, index=M.ses); q = D.bloque.isin(M.pide).to_numpy() & (b.reindex(D.fecha).to_numpy() == D.bloque.to_numpy())
    if varios: q &= b.reindex(D.fecha_sal).to_numpy() == D.bloque.to_numpy()
    D = D[q].reset_index(drop=True); return D if detalle or not varios else D.iloc[:, :12]


def _operar(M: Mercado, f: dict[str, Any], unidad: np.ndarray | None = None, detalle: bool = False) -> pd.DataFrame:
    """Operaciones de una ficha en un mercado: EVENTO con la señal, NADA la misma operación sin ella. `unidad` (puntos por sesión) reemplaza al ATR.
    `detalle` agrega minuto y precio de entrada y salida (para comparar contra otra plataforma)."""
    f = completar(f); s = SENALES[f["senal"]]; a, b = (minuto(h) for h in f["ventana"]); tol = int(f["tolerancia"]); n = len(M.ses); fila = np.arange(n)
    q = _filtrar(M, s.funcion(M, **{**(s.parametros or {}), **f["parametros"]}), f["filtro"]); val, act, lado = q["valida"].copy(), q["activa"], q["lado"]
    if f["invertir"]: lado = -lado; q = dict(q, lado=lado)
    if s.hasta is not None: val &= ~act | np.isin(M.ses, list(s.hasta(b)))
    limpia = M.contigua & ~M.empalme & ~np.r_[False, M.empalme[:-1]] if f["empalme"] == "excluye" else np.ones(n, bool)
    if f["salida_dias"]: return _varios_dias(M, f, q, _unidad(M, f, unidad), detalle)
    val &= limpia; a0 = np.full(n, a)
    if f["zona"]: a0 = minuto_en_zona(M, f["ventana"][0], f["zona"]); a = int(a0.min())
    if a0.max() >= b: raise ValueError(f"{f['id']}: la entrada en {f['zona']} cae después de la salida")
    if (a0 < s.minutos_conocida(M, f["parametros"])).any(): raise ValueError(f"{f['id']}: la entrada en {f['zona']} cae antes de que se conozca la señal")
    a0 = a0 + int(f["espera"]) * ("disparador" not in (f["entrada"] or {}))
    i0, i1 = M.col(a), M.col(b); abre = np.isfinite(M.O[:, i0:min(M.col(int(a0.max())) + tol, i1) + 1]); jj = np.arange(abre.shape[1])[None, :] - (a0 - a)[:, None]; abre &= (jj >= 0) & (jj <= tol); e = abre.argmax(1); hay = abre.any(1)
    if f["salida"] == "apertura":
        W = np.isfinite(M.O[:, i1:i1 + tol + 1]); hay &= W.any(1); fin = i1 - i0 + W.argmax(1); px = M.O[fila, i0 + fin]      # la vela de salida no se recorre
    else:
        W = np.isfinite(M.C[:, i0:i1 + 1]); fin = W.shape[1] - W[:, ::-1].argmax(1); hay &= W.any(1) & (fin - 1 >= W.shape[1] - 1 - tol); px = M.C[fila, i0 + fin - 1]
    ancho = int(fin.max()); s1 = slice(i0, i0 + ancho); g = lado[:, None]; ab, lo = g * M.O[:, s1], np.where(g > 0, M.L[:, s1], -M.H[:, s1])
    pe, salida, cr = lado * M.O[fila, i0 + e], lado * px, np.abs(M.O[fila, i0 + e])
    inst = _contrato(M.sym, f); horas = (a, b) if f["costo"] == "hora" else (None, None)
    c1, c2 = (float(costo_puntos(inst, k, *horas)) for k in ("base", "adverso")); k1 = k2 = 1.0
    if f["unidad"] == "sd120":                       # retornos en logaritmo, unidad = desvío de las 120 sesiones previas en la misma ventana
        if f["stop_atr"] or f["entrada"]: raise ValueError("sd120 no lleva stop ni límite")
        r = lado * np.log(px / M.O[fila, i0 + e]); x = pd.Series(np.where(hay, r, np.nan))[limpia]      # la sesión sin velas ocupa su lugar
        u = np.full(n, np.nan); u[limpia] = x.rolling(120, min_periods=60).std().shift(1).to_numpy(); pe, salida, k1, k2 = np.zeros(n), r, 1 / cr, 1 / cr
    else: u = _unidad(M, f, unidad)
    val &= hay & np.isfinite(u) & (u > 0); j = np.arange(ancho)[None, :]; dentro = (j >= e[:, None]) & (j < fin[:, None]); cons = f["relleno"] == "conservador"
    if f["condicion"]:
        ca, cb = (minuto(h) for h in f["condicion"]["ventana"]); r0 = _retorno(M, ca, cb, tol); val &= np.isfinite(r0) & (np.sign(r0) == f["condicion"]["signo"])
    if f["entrada"] and f["entrada"].get("disparador") in DI.DOS_LADOS: return _dos_lados(M, f, q, val, u, i0, i0 + fin, px, inst, detalle)
    if f["entrada"] and "disparador" in f["entrada"]: return _con_disparador(M, f, lado, act, val, u, i0, i0 + fin, px, c1, c2)
    riesgo = u * (f["stop_atr"] or 1.0)                        # 1e-9 R de margen: el redondeo no puede decidir si el precio tocó
    def _pata(el: np.ndarray, pe_l: np.ndarray, c1_l: float, c2_l: float, act_l: np.ndarray):
        dl = (j >= el[:, None]) & (j < fin[:, None]) & act_l[:, None]
        pl = np.where(dl & np.isfinite(lo), lo, np.inf).min(1) if f["unidad"] != "sd120" else np.zeros(n)
        pl = np.where(act_l & np.isfinite(pl), pl, pe_l)
        sl_ = salida.copy(); tl = np.zeros(n, bool)
        if f["stop_atr"]:
            sp = pe_l - riesgo; Ts = dl & (lo <= (sp + 1e-9 * riesgo)[:, None]); tl = Ts.any(1); t = Ts.argmax(1)
            hueco = np.where(t > el, ab[fila, t], np.inf) if cons else np.inf
            sl_ = np.where(tl, np.minimum(sp, hueco), sl_)
        return (np.where(act_l, (sl_ - pe_l) / riesgo, 0.0), np.where(act_l, c1_l * k1 / riesgo, 0.0),
                np.where(act_l, c2_l * k2 / riesgo, 0.0), tl, np.where(act_l, np.maximum(0.0, (pe_l - pl) / riesgo), 0.0))
    if f["entrada"]:
        en = f["entrada"]; w0 = float(en.get("peso_inicial", 0.0)); w_rem = 1.0 - w0
        com_l = (costos.comision_rt_usd(inst, "max") / costos.tick_value_usd(inst)) * costos.tick_size(inst)
        c1_lim, c2_lim = (com_l, com_l + 0.5 * costos.spread_ticks(inst) * costos.tick_size(inst) + costos.tick_size(inst)) if en.get("costo_limite", "base") == "comision" else (c1, c2)
        d_off = M.col(minuto(en["desde"])) - i0 if "desde" in en else 0
        r_off = M.col(minuto(en["respaldo"])) - i0 if "respaldo" in en else ancho
        lim = pe - float(en["limite_atr"]) * u
        j_lim = dentro & (j >= np.maximum(e[:, None], d_off)) & (j < np.minimum(fin[:, None], r_off))
        T = j_lim & ((lo < (lim - 1e-9 * u)[:, None]) if cons else (lo <= (lim + 1e-9 * u)[:, None])); lleno = T.any(1); el_lim = T.argmax(1)
        b0, co1_0, co2_0, t0, m0 = _pata(e, pe, c1, c2, np.full(n, w0 > 0, bool))
        b1, co1_1, co2_1, t1, m1 = _pata(el_lim, lim, c1_lim, c2_lim, lleno)
        hay_r = np.zeros(n, bool); w_fb = 0.0; b2 = co1_2 = co2_2 = m2 = np.zeros(n); t2 = np.zeros(n, bool)
        if "respaldo" in en and float(en.get("peso_respaldo", 1.0)) > 0 and r_off < ancho:
            w_fb = w_rem * float(en.get("peso_respaldo", 1.0)); rs = slice(r_off, min(r_off + tol + 1, ancho))
            Wr = np.isfinite(M.O[:, i0 + rs.start:i0 + rs.stop]) & (np.arange(rs.start, rs.stop)[None, :] < fin[:, None])
            hay_r = (~lleno) & Wr.any(1); er = np.where(hay_r, rs.start + Wr.argmax(1), 0)
            pe_r = np.where(hay_r, lado * M.O[fila, np.minimum(i0 + er, M.O.shape[1] - 1)], pe)
            b2, co1_2, co2_2, t2, m2 = _pata(er, pe_r, c1, c2, hay_r)
        if w0 == 0.0: val &= lleno | hay_r
        w_lim_v = np.where(lleno, w_rem, 0.0); w_fb_v = np.where(hay_r, w_fb, 0.0)
        bruto = w0 * b0 + w_lim_v * b1 + w_fb_v * b2; c_b = w0 * co1_0 + w_lim_v * co1_1 + w_fb_v * co1_2
        c_a = w0 * co2_0 + w_lim_v * co2_1 + w_fb_v * co2_2; mae = w0 * m0 + w_lim_v * m1 + w_fb_v * m2
        toca = (t0 & (w0 > 0)) | (t1 & (w_lim_v > 0)) | (t2 & (w_fb_v > 0))
    else:
        bruto, c_b, c_a, toca, mae = _pata(e, pe, c1, c2, np.ones(n, bool))
    D = pd.DataFrame(dict(fecha=M.ses, bloque=M.bloque, mercado=M.sym, clase=np.where(act, "EVENTO", "NADA"), lado=lado, unidad=u, bruto=bruto, costo=c_b,
                          R=bruto - c_b, R_adv=bruto - c_a, stop=toca, mae=mae))
    if detalle:
        if f["unidad"] == "sd120" or f["salida"] == "cierre" or (f["entrada"] and set(f["entrada"]) != {"limite_atr"}): raise ValueError(f"{f['id']}: el detalle va con entrada a mercado o límite simple")
        el, ent = (el_lim, lado * lim) if f["entrada"] else (e, lado * pe); sp = lado * ent - riesgo; T = (j >= el[:, None]) & (j < fin[:, None]) & (lo <= (sp + 1e-9 * riesgo)[:, None])
        D = D.assign(riesgo_pts=riesgo, m_ent=a + el, p_ent=ent, m_sal=a + np.where(toca, T.argmax(1), fin), p_sal=ent + lado * bruto * riesgo)
    return D[val].reset_index(drop=True)


def _dos_lados(M: Mercado, f: dict[str, Any], q: dict[str, np.ndarray], val, u, i0: int, fin, px, inst: str, detalle: bool) -> pd.DataFrame:
    """El disparador elige el lado. EVENTO: disparos que el contexto permite; NADA: los demás, operados aparte. Si un día tiene de los dos, queda el EVENTO."""
    en = f["entrada"]; n = len(M.ses); w = int(fin.max()) + 1; O, H, L, C = (X[:, :w] for X in (M.O, M.H, M.L, M.C)); V = M.V[:, :w] if M.V is not None else np.full(O.shape, np.nan)
    D, X = DI.DOS_LADOS[en["disparador"]](DI.Sesion(O, H, L, C, V, i0, u), **en.get("parametros", {})); hasta = M.col(minuto(en["hasta"])) if en.get("hasta") else w; hora = f["costo"] == "hora"
    lados = np.asarray(q["lados"] if "lados" in q else np.c_[q["activa"], q["activa"]], bool); out = []
    for clase, K in (("EVENTO", lados), ("NADA", ~lados)):
        Y = np.where(((D > 0) & K[:, :1]) | ((D < 0) & K[:, 1:]), D, 0).astype(np.int8)
        x = DI.ejecutar_dos_lados(Y, X, np.ascontiguousarray(O), np.ascontiguousarray(H), np.ascontiguousarray(L), u, i0, hasta, fin.astype(np.int64), px, val, float(f["stop_atr"] or 0), float(f["objetivo_r"] or 0), int(en.get("disparos", 1)), int(f["espera"]))
        i = x[:, 0].astype(int); r, me, ms = x[:, 6], x[:, 1].astype(int) + M0, x[:, 2].astype(int) + M0; c1, c2 = (costo_puntos(inst, k, *((me, ms) if hora else (None, None))) for k in ("base", "adverso"))
        out.append(pd.DataFrame(dict(i=i, clase=clase, lado=x[:, 3], bruto=x[:, 3] * (x[:, 5] - x[:, 4]) / r, costo=c1 / r, adv=c2 / r, stop=x[:, 7], mae=np.maximum(0.0, x[:, 3] * (x[:, 4] - x[:, 8]) / r), riesgo_pts=r, m_ent=me, p_ent=x[:, 4], m_sal=ms, p_sal=x[:, 5])))
    T = pd.concat(out, ignore_index=True); T = T.assign(fecha=M.ses[T.i], bloque=M.bloque[T.i], mercado=M.sym, unidad=u[T.i], R=T.bruto - T.costo, R_adv=T.bruto - T.adv); cols = ["fecha", "bloque", "mercado", "clase", "lado", "unidad", "bruto", "costo", "R", "R_adv", "stop", "mae"]
    if detalle: return T[cols + ["riesgo_pts", "m_ent", "p_ent", "m_sal", "p_sal"]].sort_values(["clase", "fecha", "m_ent"], ignore_index=True)
    T = T[(T.clase == "EVENTO") | ~T.i.isin(T.i[T.clase == "EVENTO"])]; g = T.groupby(["i", "clase"], as_index=False); S = g.agg(fecha=("fecha", "first"), bloque=("bloque", "first"), mercado=("mercado", "first"), lado=("lado", "first"), unidad=("unidad", "first"), bruto=("bruto", "sum"), costo=("costo", "sum"),
                                                         R=("R", "sum"), R_adv=("R_adv", "sum"), stop=("stop", "mean"), mae=("mae", "max"), disparos=("R", "size"), riesgo=("riesgo_pts", "mean")); return S.assign(riesgo_atr=S.riesgo / S.unidad)[cols + ["disparos", "riesgo_atr"]]


def _varios_dias(M: Mercado, f: dict[str, Any], q: dict[str, np.ndarray], u: np.ndarray, detalle: bool) -> pd.DataFrame:
    """Entra y sale en días distintos. Una fila por sesión de señal: EVENTO si abrió, NADA la misma operación hecha cualquier otro día."""
    a, b = (minuto(h) for h in f["ventana"]); sd, n = f["salida_dias"], len(M.ses); sig = a < SENALES[f["senal"]].minuto_conocida(f["parametros"]); esp = int(f["espera"]); act, val, lado = q["activa"], q["valida"], q["lado"]
    ent, sal = M.primera(M.O, a + esp, 3), M.primera(M.O, b, 3); x = ibs_al(M, b, sd.get("rango", "sesion")) if sd.get("ibs") is not None else np.full(n, -np.inf); lim = float(sd.get("ibs") if sd.get("ibs") is not None else np.inf); tope = int(sd["tope"])
    h, l = M.rango(M0, 1019); inst = _contrato(M.sym, f); hs = (a, b) if f["costo"] == "hora" else (None, None); c1, c2 = (float(costo_puntos(inst, k, *hs)) for k in ("base", "adverso")); out, libre = [], 0
    # Se decide el día de la señal y con el calendario, no con cuándo salió: descartar sólo la que llega al cambio de contrato o al fin del bloque deja las que salieron rápido, que son las ganadoras.
    corta = np.cumsum(~M.contigua | M.empalme); fin = np.arange(n) + tope; cabe = fin < n; e = np.minimum(fin, n - 1); cabe &= corta[e] == corta; otro = np.cumsum(np.r_[False, M.bloque[1:] != M.bloque[:-1]]); mismo = otro[e] == otro if M.pide is not None else np.ones(n, bool)
    for d in range(n - 1):
        k = d + 1 if sig else d
        if not (cabe[d] and val[d] and np.isfinite(u[d]) and u[d] > 0 and np.isfinite(ent[k])): continue
        s = None
        for m in range(d + 1, min(d + 2 * tope, n - 1) + 1):
            if not M.contigua[m] or M.empalme[m]: break                                     # hueco o cambio de contrato: la operación no existe
            if np.isfinite(sal[m]) and (x[m] > lim or m >= d + tope) and (m > k or b > a): s = m; break
        if s is None or M.empalme[d]: continue
        ev = bool(act[d] and d >= libre)
        if ev: libre = s + 1
        if not mismo[d]: continue
        peor = (np.nanmin(l[k:s + 1]) if lado[d] > 0 else np.nanmax(h[k:s + 1])) if s > k else ent[k]; g = lado[d] * (sal[s] - ent[k]) / u[d]
        out.append((M.ses[k], M.bloque[d], M.sym, "EVENTO" if ev else "NADA", lado[d], u[d], g, c1 / u[d], g - c1 / u[d], g - c2 / u[d], False, max(0.0, lado[d] * (ent[k] - peor) / u[d]), u[d], a + esp, ent[k], b, sal[s], M.ses[s], s - k))
    T = pd.DataFrame(out, columns=["fecha", "bloque", "mercado", "clase", "lado", "unidad", "bruto", "costo", "R", "R_adv", "stop", "mae", "riesgo_pts", "m_ent", "p_ent", "m_sal", "p_sal", "fecha_sal", "sesiones"]); return T if detalle else T.iloc[:, :12]


def _con_disparador(M: Mercado, f: dict[str, Any], lado, act, val, u, i0: int, fin, px, c1: float, c2: float) -> pd.DataFrame:
    en = f["entrada"]; g = lado[:, None]; w = int(fin.max()) + 1; O, C = g * M.O[:, :w], g * M.C[:, :w]; H, L = np.where(g > 0, M.H[:, :w], -M.L[:, :w]), np.where(g > 0, M.L[:, :w], -M.H[:, :w])
    V = M.V[:, :w] if M.V is not None else np.full(O.shape, np.nan); D, S = DI.DISPARADORES[en["disparador"]](DI.Sesion(O, H, L, C, V, i0, u), **en.get("parametros", {}))
    hasta = M.col(minuto(en["hasta"])) if en.get("hasta") else w; est = f["stop_atr"] == "estructura"
    x = DI.ejecutar(np.ascontiguousarray(D), np.ascontiguousarray(S), O, L, H, u, i0, hasta, fin.astype(np.int64), lado * px, val, 0.0 if est else float(f["stop_atr"] or 0), est, float(f["objetivo_r"] or 0), int(en.get("disparos", 1)), 0.05, 1.5, int(en.get("enfriamiento", 0)))
    i = x[:, 0].astype(int); r = x[:, 5]; T = pd.DataFrame(dict(i=i, bruto=(x[:, 4] - x[:, 3]) / r, costo=c1 / r, adv=c2 / r, stop=x[:, 6], mae=(x[:, 3] - x[:, 7]) / r, riesgo=r)); T = T.groupby("i").agg(bruto=("bruto", "sum"), costo=("costo", "sum"), adv=("adv", "sum"), stop=("stop", "mean"), mae=("mae", "max"), riesgo=("riesgo", "mean"), disparos=("bruto", "size")); i = T.index.to_numpy()
    return pd.DataFrame(dict(fecha=M.ses[i], bloque=M.bloque[i], mercado=M.sym, clase=np.where(act[i], "EVENTO", "NADA"), lado=lado[i], unidad=u[i], bruto=T.bruto.to_numpy(), costo=T.costo.to_numpy(), R=(T.bruto - T.costo).to_numpy(),
                             R_adv=(T.bruto - T.adv).to_numpy(), stop=T.stop.to_numpy(), mae=T.mae.to_numpy(), disparos=T.disparos.to_numpy(), riesgo_atr=(T.riesgo.to_numpy() / u[i])))


def _un_mercado(sym: str, F: list[dict[str, Any]], bloques: tuple[str, ...], saltear: bool = False) -> list[tuple[str, pd.DataFrame | str]]:
    """Las operaciones de cada ficha en un mercado; con `saltear`, la que necesita un archivo que no está devuelve el motivo en vez de frenar a las demás."""
    from edgelab.sdk.en_cuenta import en_dolares
    M = cargar_con_pasado(sym, bloques); r: list[tuple[str, pd.DataFrame | str]] = []
    for f in F:
        if sym not in f["mercados"]: continue
        try: r.append((f["id"], en_dolares(M, f, operar(M, f))))
        except FileNotFoundError as x:
            if not saltear: raise
            r.append((f["id"], str(x)[-160:]))
    del M; gc.collect(); return r


def procesos_posibles(gigas: float = 1.5) -> int:
    """Cuántos mercados se pueden medir a la vez sin ahogar la máquina: deja un núcleo libre y pide `gigas` libres por proceso. Donde no se puede saber la memoria, dos."""
    try: libre = next(int(x.split()[1]) for x in open("/proc/meminfo", encoding="ascii") if x.startswith("MemAvailable")) / 2 ** 20
    except (OSError, StopIteration, ValueError): return 2
    return int(max(1, min((os.cpu_count() or 2) - 1, libre // gigas, 6)))


def operaciones(fichas: list[dict[str, Any]], bloques: tuple[str, ...] = ("DESC",), procesos: int = 1, faltan: dict[str, str] | None = None) -> dict[str, pd.DataFrame]:
    """Todas las fichas, cargando cada mercado una sola vez; con `procesos`, varios mercados a la vez, hasta donde dé la memoria (`procesos_posibles`).
    Con `faltan`, la ficha a la que le falta un archivo en algún mercado sale entera y queda anotada ahí con su motivo; sin él (al confirmar) frena todo."""
    F = [completar(f) for f in fichas]; ids = [f["id"] for f in F]; out: dict[str, list[pd.DataFrame]] = {i: [] for i in ids}
    if len(set(ids)) < len(ids): raise ValueError("hay id repetidos")
    S = list(dict.fromkeys(m for f in F for m in f["mercados"]))
    if procesos > 1 and len(S) > 1:
        with ProcessPoolExecutor(min(procesos, procesos_posibles(), len(S))) as ex: partes = list(ex.map(_un_mercado, S, [F] * len(S), [bloques] * len(S), [faltan is not None] * len(S)))
    else: partes = [_un_mercado(s, F, bloques, faltan is not None) for s in S]
    for k, d in (x for p in partes for x in p):
        if isinstance(d, str): faltan[k] = d
        else: out[k].append(d)
    out = {k: v for k, v in out.items() if k not in (faltan or {})}
    return {k: pd.concat(v, ignore_index=True).sort_values(["fecha", "mercado"], ignore_index=True) for k, v in out.items()}


def avisos(O: dict[str, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    """Lo que devuelve `operaciones`, sólo con las veces que la regla avisó. Las filas NADA son la misma operación hecha sin aviso y sirven de comparación: promediarlas juntas diluye la regla (K86)."""
    return {k: v[v.clase == "EVENTO"].reset_index(drop=True) for k, v in O.items()}


def medir_canasta(O: pd.DataFrame, semilla: int = 20261221, reps: int = 400) -> dict[str, Any]:
    """1 R por día repartido entre los mercados. Placebo: corre el calendario de la señal, con su lado (mismo agrupamiento de días y mercados,
    otras fechas). Con señales de dos lados y stop o límite, el lado cambiado usa el resultado espejo: es aproximado."""
    R = O.pivot(index="fecha", columns="mercado", values="R"); E = (O.assign(e=O.clase == "EVENTO").pivot(index="fecha", columns="mercado", values="e") == True).to_numpy()  # noqa: E712
    x, z = O[O.clase == "EVENTO"], O[O.clase == "NADA"]; V, hay = R.fillna(0.0).to_numpy(), R.notna().to_numpy(); C, D, G = (O.assign(g=O.lado * O.bruto).pivot(index="fecha", columns="mercado", values=k).fillna(0.0).to_numpy() for k in ("costo", "lado", "g")); n = R.shape[1]; me = R.index.to_numpy() // 100; meses = np.unique(me)
    if len(x) < 20: return dict(ops=len(x), dias=int(E.any(1).sum()), lectura="POCAS")
    m = pd.Series((V * E).sum(1) / n).groupby(me).sum().reindex(meses).to_numpy(float); sh, ic = sharpe_ic90_bloques(m, seed=semilla); rng = np.random.default_rng(semilla); obs = float(x.R.mean()); pl = []
    for k in rng.integers(10, len(E) - 10, reps): w = np.roll(E, int(k), 0) & hay; pl.append(((G * np.roll(D, int(k), 0) - C) * w).sum() / max(int(w.sum()), 1))
    r = lambda v, d=4: round(float(v), d); por = x.groupby("mercado").R.mean(); ep = RF.por_epoca(x); anio = pd.Series((V * E).sum(1) / n).groupby(R.index.to_numpy() // 10000).sum()
    mas = dict(disparos=r(x.disparos.mean(), 2), riesgo_atr=r(x.riesgo_atr.mean(), 2)) if "disparos" in x else {}
    return dict(ops=len(x), **mas, dias=int(E.any(1).sum()), dias_mes=r(E.any(1).sum() / len(meses), 2), bruto=r(x.bruto.mean()), costo=r(x.costo.mean()), neto=r(obs), neto_adverso=r(x.R_adv.mean()),
                sin_senal=r(z.R.mean()) if len(z) else None, compras=r((x.lado > 0).mean(), 2), R_mes=r(m.mean()), sharpe=r(sh, 2), ic90=[r(v, 2) for v in ic], p=r(bootstrap_p_mensual(m, seed=semilla)),
                p_placebo=r((1 + (np.array(pl) >= obs).sum()) / (reps + 1)), stops=r(x.stop.mean(), 3), mercados_pos=f"{int((por > 0).sum())}/{n}", por_mercado={k: r(v) for k, v in por.items()},
                anios_pos=f"{int((anio > 0).sum())}/{len(anio)}", por_epoca={k: v["neto"] for k, v in ep.items()})


def medidas(ruta: Path | None = None) -> dict[str, dict[str, Any]]:
    p = Path(ruta or ROOT / "docs" / "research" / "FICHAS_MEDIDAS.jsonl")
    return {x["huella"]: x for x in map(json.loads, p.read_text(encoding="utf-8").splitlines())} if p.exists() else {}


def ya_medidas(idea: str, ruta: Path | None = None, tope: int = 12) -> list[str]:
    """Fichas del índice que comparten palabras con la idea, las más parecidas primero."""
    P = {w for w in re.findall(r"[a-z0-9]+", idea.lower()) if len(w) > 2}; q = []
    for x in medidas(ruta).values():
        n = len(P & set(re.findall(r"[a-z0-9]+", f"{x['id']} {x['senal']} {x['lote']}".lower())))
        if n and x.get("p") is not None: q.append((-n, x["p"], f"- {x['id']} ({x['lote']}): {x['ops']} ops, neto {x['neto']:+.3f} R, Sharpe {x['sharpe']:.2f}, p {x['p']:.3f}, p placebo {x['p_placebo']:.3f}"))
    return [t for *_, t in sorted(q)[:tope]]


def _en_la_cuenta(c: dict[str, dict[str, Any]]) -> str:
    """Los mercados donde sirve; si en ninguno, lo que da con todos juntos. `edgelab/sdk/en_cuenta.py`."""
    v = [f"{m} {r['veredicto']} ({r['neto_usd']:+.0f} USD/día, {r['dias_mes']:.0f} días/mes)" for m, r in c.items() if r["veredicto"] != "NO"]; t = c.get("todos")
    return "; ".join(v[:3]) if v else f"NO ({t['neto_usd']:+.0f} USD/día)" if t else "—"


def _tabla(filas: Iterable[tuple[str, dict[str, Any]]]) -> str:
    L = ["| Ficha | Días/mes | Bruto | Costo | Bruto/costo | Neto | Sin señal | R/mes | Sharpe | p | q | p placebo | Mercados + | Últimos años | En la cuenta, hoy |", "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
    for k, x in filas:
        if "p" not in x: L.append(f"| {k} | — | pocas operaciones ({x['ops']}) | | | | | | | | | | | | |"); continue
        L.append(f"| {k} | {x['dias_mes']} | {x['bruto']:+.3f} | {x['costo']:.3f} | {x['bruto'] / max(x['costo'], 1e-9):.1f} | {x['neto']:+.3f} | {'—' if x['sin_senal'] is None else format(x['sin_senal'], '+.3f')} | {x['R_mes']:+.3f} | {x['sharpe']:.2f} | {x['p']:.3f} | {x['q']:.3f} | {x['p_placebo']:.3f} | {x['mercados_pos']} | {list(x['por_epoca'].values())[-1]:+.3f} | {_en_la_cuenta(x.get('cuenta') or {})} |")
    return "\n".join(L)


def guardar_operaciones(O: dict[str, pd.DataFrame], destino: Path, tope: int = 200_000) -> int:
    """Las operaciones de cada ficha, también las que pierden, para la matriz, la cuenta y las canastas. Un lote más grande que `tope` no se guarda
    (pesaría en el repo): devuelve cuántas filas quedaron escritas."""
    X = pd.concat([v.loc[v.clase == "EVENTO", ["fecha", "bloque", "mercado", "lado", "bruto", "costo", "R", "R_adv", "stop", *(k for k in ("mae", "usd", "costo_usd") if k in v)]].assign(ficha=k) for k, v in O.items()], ignore_index=True)
    if len(X) > tope: destino.unlink(missing_ok=True); return 0
    X.round(4).to_csv(destino, index=False, compression={"method": "gzip", "mtime": 0}); return len(X)


def cobertura(o: pd.DataFrame, minimo: int = 30) -> float:
    """Cuántas veces cubre el bruto al costo, sólo en años pares y en la clase de mercado donde mejor le va. Vacío si ninguna clase junta `minimo` operaciones."""
    from edgelab.sinapsis.memoria import CLASE
    x = o[(o.clase == "EVENTO") & (pd.to_numeric(o.fecha.astype(str).str[:4]) % 2 == 0)]; g = x.groupby(x.mercado.map(lambda m: CLASE.get(m, m)))[["bruto", "costo"]].agg(["mean", "size"]); g = g[g[("bruto", "size")] >= minimo]
    return float((g[("bruto", "mean")] / g[("costo", "mean")].clip(lower=1e-9)).max()) if len(g) else float("nan")


def grupo(f: dict[str, Any]) -> str:
    """Qué es la misma idea para el tanteo: la señal y su filtro. En COMBINADA la idea son las señales que junta."""
    return "|".join([f["senal"], *(json.dumps(f[k], sort_keys=True, default=str) for k in ("filtro", *(("parametros",) if f["senal"] == "COMBINADA" else ())) if f.get(k))])


def tantear(F: list[dict[str, Any]], procesos: int = 1, piso: float = 1.0) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Mide primero UNA ficha por señal, ventana y motivo (con otro motivo es otra idea y no paga por la primera). Si en años pares su bruto no cubre el costo, no corre las demás de ese grupo: (fichas que siguen, grupos con su nota).
    Medido el 2026-12-26 sobre 446 reglas: corre el 35 % de las variantes, conserva el 78 % de las que sobreviven en los otros años y duplica la tasa de acierto (`tasa_de_descubrimiento_20261226`)."""
    G: dict[tuple[str, str, str], list[dict[str, Any]]] = {}
    for f in F: G.setdefault((grupo(f), str(f.get("ventana")), str(f.get("motivo") or "").strip()), []).append(f)
    if all(len(v) < 2 for v in G.values()): return F, []
    O = operaciones([v[0] for v in G.values()], ("DESC",), procesos, falta := {}); sigue, nota = [], []
    for (s, w, _), v in G.items():
        if v[0]["id"] in falta: sigue += v; continue          # no se pudo medir la base: decide `explorar`, que la nombra
        c = cobertura(O[v[0]["id"]]); pasa = not c <= piso; sigue += v if pasa else v[:1]          # sin casos suficientes no se corta: no hay con qué
        nota.append(dict(senal=s, ventana=w, base=v[0]["id"], bruto_sobre_costo=None if np.isnan(c) else round(c, 2), sigue=pasa, variantes=len(v), sin_correr=0 if pasa else len(v) - 1))
    return sigue, nota


def explorar(carpeta: Path, fecha: str, indice: Path | None = None, procesos: int = 1, tanteo: bool = False) -> dict[str, Any]:
    """Mide en DESC todo el lote de `carpeta`/FICHAS.json (con `tanteo`, sólo lo que pasa `tantear`); escribe MEDIDAS.json, TABLA.md, OPS_DESC.csv.gz y las huellas. No lee REP ni decide nada."""
    from edgelab.sdk.en_cuenta import conservacion, familia, por_mercado
    from edgelab.sdk.ya_leidas import aviso, por_dia
    lote = json.loads((carpeta / "FICHAS.json").read_text(encoding="utf-8")); F, T = tantear(expandir(lote), procesos) if tanteo else (expandir(lote), []); ya = medidas(indice); O = operaciones(F, ("DESC",), procesos, faltan := {}); F = [f for f in F if f["id"] not in faltan]; X = {k: medir_canasta(v) for k, v in O.items()}; fa = {f["id"]: familia(completar(f)) for f in F}
    if faltan and (carpeta / "MEDIDAS.json").exists() and (ya_no := set(json.loads((carpeta / "MEDIDAS.json").read_text(encoding="utf-8"))["medidas"]) & set(faltan)): raise SystemExit(f"{carpeta.name} ya tiene medidas {len(ya_no)} fichas que acá no se pueden rehacer; no se pisa. {next(iter(faltan.values()))}")
    for k, v in O.items(): X[k]["cuenta"] = por_mercado(v, conservacion()[fa[k]]) if "usd" in v else {}
    con = [k for k in X if "p" in X[k]]
    q = bh_fdr([X[k]["p"] for k in con], 0.10)[1] if con else []
    for k, q in zip(con, q): X[k]["q"] = round(float(q), 4)
    for k, v in O.items():
        if len(v) and (t := aviso(por_dia(v, "bruto"))): X[k]["ya_leida"] = t
    for f in F:
        o = O[f["id"]]; o = o[o.clase == "EVENTO"]; X[f["id"]]["noticias"] = NE.pisa(completar(f), o.fecha.unique(), tuple(_contrato(m, completar(f)) for m in sorted(o.mercado.unique())))
    H = {f["id"]: huella(f) for f in F}; antes = {k: ya[h]["lote"] for k, h in H.items() if h in ya and ya[h]["lote"] != carpeta.name}
    R = dict(lote=carpeta.name, pregunta=lote.get("pregunta", ""), bloque="DESC", variantes=len(F), sin_datos=faltan, tanteo=T, ya_medidas=antes, operaciones_guardadas=guardar_operaciones(O, carpeta / "OPS_DESC.csv.gz"), fichas={f["id"]: {**f, "huella": H[f["id"]]} for f in F}, medidas=X)
    (carpeta / "MEDIDAS.json").write_text(json.dumps(R, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    (carpeta / "TABLA.md").write_text(f"Estado: GENERADO (python -m edgelab explorar {carpeta.name})\n\n{len(F)} variantes, sólo DESC, en R por operación; nada de esto está confirmado.\n\n" + "".join(f"- Cortada en el tanteo: {t['senal']} {t['ventana']}, el bruto cubre {t['bruto_sobre_costo']} veces el costo en años pares; {t['sin_correr']} variantes sin correr.\n" for t in T if t["sin_correr"]) + "".join(f"- Sin medir por falta de datos: {k} ({v}).\n" for k, v in faltan.items()) + "\n" + _tabla(X.items()) + "\n" + "".join(f"\n- `{k}`: {x['ya_leida']}." for k, x in X.items() if "ya_leida" in x) + "".join(f"\n- `{k}`: {t}." for k, x in X.items() if (t := NE.frase(x["noticias"]))) + "\n", encoding="utf-8", newline="\n")
    p = Path(indice or ROOT / "docs" / "research" / "FICHAS_MEDIDAS.jsonl"); L = [x for x in ya.values() if x["lote"] != carpeta.name]
    L += [dict(huella=H[f["id"]], lote=carpeta.name, fecha=fecha, rango="historial_completo", id=f["id"], senal=f["senal"], ventana=f["ventana"], **{k: X[f["id"]].get(k) for k in ("ops", "neto", "sharpe", "p", "p_placebo")}) for f in F if H[f["id"]] not in {x["huella"] for x in L}]
    p.write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in L), encoding="utf-8", newline="\n"); return R


def unir_patas(O: dict[str, pd.DataFrame], corridas: int = 25, semilla: int = 20261222) -> pd.DataFrame:
    """Varias fichas como una sola regla: una fila por día, 1 R repartido entre los mercados de cada pata y entre las patas activas ese día.
    El placebo (`NADA`) es la misma canasta con todos los calendarios corridos juntos `corridas` veces, dentro de cada bloque."""
    rng = np.random.default_rng(semilla); out = []
    for b in sorted(set().union(*(set(o.bloque) for o in O.values()))):
        dias = np.unique(np.concatenate([o.fecha[o.bloque == b].to_numpy() for o in O.values()])); X = []
        for o in O.values():
            x = o[o.bloque == b].assign(e=lambda d: (d.clase == "EVENTO") * 1.0, g=lambda d: d.lado * d.bruto, a=lambda d: d.bruto - d.R_adv, hay=1.0)
            X.append((o.mercado.nunique(), {k: x.pivot(index="fecha", columns="mercado", values=k).reindex(dias).fillna(0.0).to_numpy(float) for k in ("e", "g", "lado", "costo", "a", "stop", "mae", "hay")}))
        for c, k in enumerate([0, *rng.integers(10, len(dias) - 10, corridas)]):
            W = [np.roll(q["e"], int(k), 0) * q["hay"] / n for n, q in X]; con = np.array([w.any(1) for w in W]); peso = 1 / np.maximum(con.sum(0), 1)
            bru, cos, adv, mae = (sum((f(q, np.roll(q["lado"], int(k), 0)) * w).sum(1) for w, (_, q) in zip(W, X)) * peso for f in (lambda q, d: q["g"] * d, lambda q, d: q["costo"], lambda q, d: q["a"], lambda q, d: q["mae"]))
            toca = np.array([(q["stop"] * w > 0).any(1) for w, (_, q) in zip(W, X)]).any(0)
            out.append(pd.DataFrame(dict(fecha=dias, bloque=b, mercado="CANASTA", clase="NADA" if c else "EVENTO", bruto=bru, costo=cos, R=bru - cos, R_adv=bru - adv, stop=toca, mae=mae, patas=con.sum(0)))[con.any(0)])
    return pd.concat(out, ignore_index=True)


def confirmar(carpeta: Path, libro: Any = None, procesos: int = 1) -> dict[str, Any]:
    """Las fichas de una campaña ya pre-registrada y contada, por el embudo de siempre: DESC de todas, REP sólo de las nominadas y una sola vez.
    FICHAS.json trae `familia` y `primarias` (las que deciden). El nivel de LORD++ se reserva antes de leer y se resuelve con la p de REP de las primarias;
    una primaria sin nominar cuenta como p = 1. `canasta` {"id", "patas"} agrega la regla única que une esas fichas (`unir_patas`). `canasta_REP` (1 R por día entre mercados, placebo de calendario) es descriptiva."""
    from edgelab.funnel.libro_lord import LibroLord
    lote = json.loads((carpeta / "FICHAS.json").read_text(encoding="utf-8")); F = expandir(lote); pri = lote["primarias"]; fam = lote["familia"]; une = lote.get("canasta"); ids = {f["id"] for f in F}
    if une and (une["id"] in ids or set(une["patas"]) - ids): raise ValueError(f"canasta mal armada: {une}")
    if set(pri) - ids - ({une["id"]} if une else set()) or not pri: raise ValueError(f"primarias desconocidas: {pri}")
    if (carpeta / "RESULTADO.json").exists(): raise SystemExit(f"{carpeta.name} ya se leyó: la lectura de REP es una sola")
    if not RF._esta_en_registro_global(carpeta / "PREREGISTRO.md", ROOT): raise SystemExit(f"K51: {carpeta.name} no está contada (python -m edgelab bloquear …); no se corre")
    L = libro or LibroLord(); L.reservar(fam, carpeta.name); ops = operaciones(F, ("DESC", "REP"), procesos)
    if une: ops = {une["id"]: unir_patas({k: ops[k] for k in une["patas"]}), **ops}
    R = RF.correr(carpeta, lambda: ops, extra=dict(primarias=pri)); R["lord"] = L.resolver(fam, carpeta.name, [(k, R["REP"][k]["p"] if k in R["REP"] else 1.0) for k in pri])
    R["canasta_REP"] = {k: medir_canasta(ops[k][ops[k].bloque == "REP"]) for k in (ops if une and une["id"] in R["REP"] else R["REP"]) if not une or k != une["id"]}
    (carpeta / "RESULTADO.json").write_text(json.dumps(R, indent=1, ensure_ascii=False, default=float) + "\n", encoding="utf-8", newline="\n"); return R
