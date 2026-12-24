"""Motor de fichas: una campaña intradía es una ficha (señal, mercados, ventana, entrada, stop), no un script.

Ficha: {"id", "senal", "parametros"?, "mercados"?, "ventana": ["18:05", "03:00"], "entrada"?: {"limite_atr": 0.25} | {"disparador": "barrida", "parametros"?,
"disparos"?: 1, "hasta"?: "15:00"}, "stop_atr"?: 1.5 | "estructura", "objetivo_r"?: 2,
"condicion"?: {"ventana": ["18:05", "03:00"], "signo": -1}, "unidad"?: "atr20" | "iv" | "sd120", "salida"?: "apertura" | "cierre", "tolerancia"?: 15,
"relleno"?: "conservador" | "historico", "empalme"?: "excluye" | "incluye"}. Entra en la apertura de la primera vela de la ventana y sale en la
apertura de la vela del final. `conservador`: el stop con hueco sale en la apertura y el límite exige que el precio lo atraviese.
Con disparador (`edgelab.sdk.disparadores`) entra en la vela siguiente a la condición, hasta `disparos` veces por sesión y de a una; las del mismo
día se suman en una fila y el día sin disparo no opera (comparar por R al mes, no por operación). 1 R es la distancia al stop; sin stop, la unidad.

EXPLORAR (`explorar`): sólo DESC, muchas fichas por corrida, sin pre-registro. CONFIRMAR (`confirmar`): las mismas fichas por `regla_fija.correr`.
Cada ficha medida deja su huella en docs/research/FICHAS_MEDIDAS.jsonl: así se sabe qué se miró y no se vuelve a medir."""
# K68: excluye — la sesión con empalme y la siguiente quedan afuera, salvo `empalme: incluye` (sólo ventanas dentro de una sesión).
# K61: la señal declara desde qué minuto se conoce y una ventana que empiece antes es un error; la unidad usa sesiones previas.
from __future__ import annotations

import gc
import hashlib
import json
import re
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from pathlib import Path
from typing import Any, Iterable

import numpy as np
import pandas as pd

from edgelab import costos
from edgelab.sdk import disparadores as DI
from edgelab.sdk import regla_fija as RF
from edgelab.sdk.senales import MICRO, SENALES, Mercado, cargar, minuto, movimiento_implicito
from edgelab.sdk.stats import bh_fdr, bootstrap_p_mensual, sharpe_ic90_bloques

ROOT = Path(__file__).resolve().parents[2]
CAMPOS = {"id", "senal", "parametros", "mercados", "ventana", "entrada", "stop_atr", "objetivo_r", "condicion", "unidad", "salida", "tolerancia", "relleno", "empalme"}
DEFECTO = dict(parametros={}, entrada=None, stop_atr=None, objetivo_r=None, condicion=None, unidad="atr20", salida="apertura", tolerancia=15, relleno="conservador", empalme="excluye")


def completar(f: dict[str, Any]) -> dict[str, Any]:
    if set(f) - CAMPOS: raise ValueError(f"{f.get('id')}: campos desconocidos {sorted(set(f) - CAMPOS)}")
    s = SENALES[f["senal"]]; x = {**DEFECTO, "mercados": list(s.mercados), **f}; a, b = (minuto(h) for h in x["ventana"])
    if not a < b: raise ValueError(f"{x['id']}: ventana vacía")
    if a < s.desde: raise ValueError(f"{x['id']}: la señal {f['senal']} recién se conoce en el minuto {s.desde}")
    if x["condicion"] and minuto(x["condicion"]["ventana"][1]) > a: raise ValueError(f"{x['id']}: la condición termina después de la entrada")
    en = x["entrada"] or {}
    lim_ok = "limite_atr" in en and set(en) <= {"limite_atr", "desde", "respaldo", "peso_inicial", "peso_respaldo", "costo_limite"}
    disp_ok = "disparador" in en and set(en) <= {"disparador", "parametros", "disparos", "hasta", "enfriamiento"} and en["disparador"] in DI.DISPARADORES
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
    return x


def huella(f: dict[str, Any]) -> str:
    """Identidad de lo que se mide, sin el nombre: dos fichas iguales dan la misma huella."""
    return hashlib.sha256(json.dumps({k: v for k, v in completar(f).items() if k != "id" and not (k == "objetivo_r" and v is None)}, sort_keys=True).encode()).hexdigest()[:12]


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


def _retorno(M: Mercado, a: int, b: int, tol: int) -> np.ndarray: return M.primera(M.O, b, tol) - M.primera(M.O, a, tol)


def operar(M: Mercado, f: dict[str, Any], unidad: np.ndarray | None = None) -> pd.DataFrame:
    """Operaciones de una ficha en un mercado: EVENTO con la señal, NADA la misma operación sin ella. `unidad` (puntos por sesión) reemplaza al ATR."""
    f = completar(f); s = SENALES[f["senal"]]; a, b = (minuto(h) for h in f["ventana"]); tol = int(f["tolerancia"]); n = len(M.ses); fila = np.arange(n)
    q = s.funcion(M, **{**(s.parametros or {}), **f["parametros"]}); val, act, lado = q["valida"].copy(), q["activa"], q["lado"]
    if s.hasta is not None: val &= ~act | np.isin(M.ses, list(s.hasta(b)))
    limpia = M.contigua & ~M.empalme & ~np.r_[False, M.empalme[:-1]] if f["empalme"] == "excluye" else np.ones(n, bool); val &= limpia
    i0, i1 = M.col(a), M.col(b); abre = np.isfinite(M.O[:, i0:min(i0 + tol, i1) + 1]); e = abre.argmax(1); hay = abre.any(1)
    if f["salida"] == "apertura":
        W = np.isfinite(M.O[:, i1:i1 + tol + 1]); hay &= W.any(1); fin = i1 - i0 + W.argmax(1); px = M.O[fila, i0 + fin]      # la vela de salida no se recorre
    else:
        W = np.isfinite(M.C[:, i0:i1 + 1]); fin = W.shape[1] - W[:, ::-1].argmax(1); hay &= W.any(1) & (fin - 1 >= W.shape[1] - 1 - tol); px = M.C[fila, i0 + fin - 1]
    ancho = int(fin.max()); s1 = slice(i0, i0 + ancho); g = lado[:, None]; ab, lo = g * M.O[:, s1], np.where(g > 0, M.L[:, s1], -M.H[:, s1])
    pe, salida, cr = lado * M.O[fila, i0 + e], lado * px, np.abs(M.O[fila, i0 + e])
    c1, c2 = (costos.friccion_rt_puntos(MICRO.get(M.sym, M.sym), k) for k in ("base", "adverso")); k1 = k2 = 1.0
    if f["unidad"] == "sd120":                       # retornos en logaritmo, unidad = desvío de las 120 sesiones previas en la misma ventana
        if f["stop_atr"] or f["entrada"]: raise ValueError("sd120 no lleva stop ni límite")
        r = lado * np.log(px / M.O[fila, i0 + e]); x = pd.Series(np.where(hay, r, np.nan))[limpia]      # la sesión sin velas ocupa su lugar
        u = np.full(n, np.nan); u[limpia] = x.rolling(120, min_periods=60).std().shift(1).to_numpy(); pe, salida, k1, k2 = np.zeros(n), r, 1 / cr, 1 / cr
    elif unidad is not None: u = np.asarray(unidad, float)
    elif f["unidad"] == "iv": u = movimiento_implicito(M)
    else:
        h, l = M.rango(570, 956); u = pd.Series(np.where(h > l, h - l, np.nan)).rolling(20, min_periods=10).mean().shift(1).to_numpy()
    val &= hay & np.isfinite(u) & (u > 0); j = np.arange(ancho)[None, :]; dentro = (j >= e[:, None]) & (j < fin[:, None]); cons = f["relleno"] == "conservador"
    if f["condicion"]:
        ca, cb = (minuto(h) for h in f["condicion"]["ventana"]); r0 = _retorno(M, ca, cb, tol); val &= np.isfinite(r0) & (np.sign(r0) == f["condicion"]["signo"])
    if f["entrada"] and "disparador" in f["entrada"]: return _con_disparador(M, f, lado, act, val, u, i0, i0 + fin, px, c1, c2)
    riesgo = u * (f["stop_atr"] or 1.0)
    def _pata(el: np.ndarray, pe_l: np.ndarray, c1_l: float, c2_l: float, act_l: np.ndarray):
        dl = (j >= el[:, None]) & (j < fin[:, None]) & act_l[:, None]
        pl = np.where(dl & np.isfinite(lo), lo, np.inf).min(1) if f["unidad"] != "sd120" else np.zeros(n)
        pl = np.where(act_l & np.isfinite(pl), pl, pe_l)
        sl_ = salida.copy(); tl = np.zeros(n, bool)
        if f["stop_atr"]:
            sp = pe_l - riesgo; Ts = dl & (lo <= sp[:, None]); tl = Ts.any(1); t = Ts.argmax(1)
            hueco = np.where(t > el, ab[fila, t], np.inf) if cons else np.inf
            sl_ = np.where(tl, np.minimum(sp, hueco), sl_)
        return (np.where(act_l, (sl_ - pe_l) / riesgo, 0.0), np.where(act_l, c1_l * k1 / riesgo, 0.0),
                np.where(act_l, c2_l * k2 / riesgo, 0.0), tl, np.where(act_l, np.maximum(0.0, (pe_l - pl) / riesgo), 0.0))
    if f["entrada"]:
        en = f["entrada"]; inst = MICRO.get(M.sym, M.sym); w0 = float(en.get("peso_inicial", 0.0)); w_rem = 1.0 - w0
        com_l = (costos.comision_rt_usd(inst, "max") / costos.tick_value_usd(inst)) * costos.tick_size(inst)
        c1_lim, c2_lim = (com_l, com_l + 0.5 * costos.spread_ticks(inst) * costos.tick_size(inst) + costos.tick_size(inst)) if en.get("costo_limite", "base") == "comision" else (c1, c2)
        d_off = M.col(minuto(en["desde"])) - i0 if "desde" in en else 0
        r_off = M.col(minuto(en["respaldo"])) - i0 if "respaldo" in en else ancho
        lim = pe - float(en["limite_atr"]) * u
        j_lim = dentro & (j >= np.maximum(e[:, None], d_off)) & (j < np.minimum(fin[:, None], r_off))
        T = j_lim & ((lo < lim[:, None]) if cons else (lo <= lim[:, None])); lleno = T.any(1); el_lim = T.argmax(1)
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
    return pd.DataFrame(dict(fecha=M.ses, bloque=M.bloque, mercado=M.sym, clase=np.where(act, "EVENTO", "NADA"), lado=lado, unidad=u, bruto=bruto, costo=c_b,
                             R=bruto - c_b, R_adv=bruto - c_a, stop=toca, mae=mae))[val].reset_index(drop=True)


def _con_disparador(M: Mercado, f: dict[str, Any], lado, act, val, u, i0: int, fin, px, c1: float, c2: float) -> pd.DataFrame:
    en = f["entrada"]; g = lado[:, None]; w = int(fin.max()) + 1; O, C = g * M.O[:, :w], g * M.C[:, :w]; H, L = np.where(g > 0, M.H[:, :w], -M.L[:, :w]), np.where(g > 0, M.L[:, :w], -M.H[:, :w])
    V = M.V[:, :w] if M.V is not None else np.full(O.shape, np.nan); D, S = DI.DISPARADORES[en["disparador"]](DI.Sesion(O, H, L, C, V, i0, u), **en.get("parametros", {}))
    hasta = M.col(minuto(en["hasta"])) if en.get("hasta") else w; est = f["stop_atr"] == "estructura"
    x = DI.ejecutar(np.ascontiguousarray(D), np.ascontiguousarray(S), O, L, H, u, i0, hasta, fin.astype(np.int64), lado * px, val, 0.0 if est else float(f["stop_atr"] or 0), est, float(f["objetivo_r"] or 0), int(en.get("disparos", 1)), 0.05, 1.5, int(en.get("enfriamiento", 0)))
    i = x[:, 0].astype(int); r = x[:, 5]; T = pd.DataFrame(dict(i=i, bruto=(x[:, 4] - x[:, 3]) / r, costo=c1 / r, adv=c2 / r, stop=x[:, 6], mae=(x[:, 3] - x[:, 7]) / r, riesgo=r)); T = T.groupby("i").agg(bruto=("bruto", "sum"), costo=("costo", "sum"), adv=("adv", "sum"), stop=("stop", "mean"), mae=("mae", "max"), riesgo=("riesgo", "mean"), disparos=("bruto", "size")); i = T.index.to_numpy()
    return pd.DataFrame(dict(fecha=M.ses[i], bloque=M.bloque[i], mercado=M.sym, clase=np.where(act[i], "EVENTO", "NADA"), lado=lado[i], unidad=u[i], bruto=T.bruto.to_numpy(), costo=T.costo.to_numpy(), R=(T.bruto - T.costo).to_numpy(),
                             R_adv=(T.bruto - T.adv).to_numpy(), stop=T.stop.to_numpy(), mae=T.mae.to_numpy(), disparos=T.disparos.to_numpy(), riesgo_atr=(T.riesgo.to_numpy() / u[i])))


def _un_mercado(sym: str, F: list[dict[str, Any]], bloques: tuple[str, ...]) -> list[tuple[str, pd.DataFrame]]:
    M = cargar(sym, bloques); r = [(f["id"], operar(M, f)) for f in F if sym in f["mercados"]]; del M; gc.collect(); return r


def operaciones(fichas: list[dict[str, Any]], bloques: tuple[str, ...] = ("DESC",), procesos: int = 1) -> dict[str, pd.DataFrame]:
    """Todas las fichas, cargando cada mercado una sola vez (hasta 1 GB por proceso: no más de 2)."""
    F = [completar(f) for f in fichas]; ids = [f["id"] for f in F]; out: dict[str, list[pd.DataFrame]] = {i: [] for i in ids}
    if len(set(ids)) < len(ids): raise ValueError("hay id repetidos")
    S = list(dict.fromkeys(m for f in F for m in f["mercados"]))
    if procesos > 1 and len(S) > 1:
        with ProcessPoolExecutor(min(procesos, 2)) as ex: partes = list(ex.map(_un_mercado, S, [F] * len(S), [bloques] * len(S)))
    else: partes = [_un_mercado(s, F, bloques) for s in S]
    for k, d in (x for p in partes for x in p): out[k].append(d)
    return {k: pd.concat(v, ignore_index=True).sort_values(["fecha", "mercado"], ignore_index=True) for k, v in out.items()}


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


def _tabla(filas: Iterable[tuple[str, dict[str, Any]]]) -> str:
    L = ["| Ficha | Días/mes | Bruto | Costo | Neto | Sin señal | R/mes | Sharpe | p | q | p placebo | Mercados + | Últimos años |", "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for k, x in filas:
        if "p" not in x: L.append(f"| {k} | — | pocas operaciones ({x['ops']}) | | | | | | | | | | |"); continue
        L.append(f"| {k} | {x['dias_mes']} | {x['bruto']:+.3f} | {x['costo']:.3f} | {x['neto']:+.3f} | {'—' if x['sin_senal'] is None else format(x['sin_senal'], '+.3f')} | {x['R_mes']:+.3f} | {x['sharpe']:.2f} | {x['p']:.3f} | {x['q']:.3f} | {x['p_placebo']:.3f} | {x['mercados_pos']} | {list(x['por_epoca'].values())[-1]:+.3f} |")
    return "\n".join(L)


def guardar_operaciones(O: dict[str, pd.DataFrame], destino: Path, tope: int = 200_000) -> int:
    """Las operaciones de cada ficha, también las que pierden, para la matriz, la cuenta y las canastas. Un lote más grande que `tope` no se guarda
    (pesaría en el repo): devuelve cuántas filas quedaron escritas."""
    X = pd.concat([v.loc[v.clase == "EVENTO", ["fecha", "bloque", "mercado", "lado", "bruto", "costo", "R", "R_adv", "stop", *(["mae"] if "mae" in v else [])]].assign(ficha=k) for k, v in O.items()], ignore_index=True)
    if len(X) > tope: destino.unlink(missing_ok=True); return 0
    X.round(4).to_csv(destino, index=False, compression={"method": "gzip", "mtime": 0}); return len(X)


def explorar(carpeta: Path, fecha: str, indice: Path | None = None, procesos: int = 1) -> dict[str, Any]:
    """Mide en DESC todo el lote de `carpeta`/FICHAS.json; escribe MEDIDAS.json, TABLA.md, OPS_DESC.csv.gz y las huellas. No lee REP ni decide nada."""
    lote = json.loads((carpeta / "FICHAS.json").read_text(encoding="utf-8")); F = expandir(lote); ya = medidas(indice); O = operaciones(F, ("DESC",), procesos); X = {k: medir_canasta(v) for k, v in O.items()}
    con = [k for k in X if "p" in X[k]]
    q = bh_fdr([X[k]["p"] for k in con], 0.10)[1] if con else []
    for k, q in zip(con, q): X[k]["q"] = round(float(q), 4)
    H = {f["id"]: huella(f) for f in F}; antes = {k: ya[h]["lote"] for k, h in H.items() if h in ya and ya[h]["lote"] != carpeta.name}
    R = dict(lote=carpeta.name, pregunta=lote.get("pregunta", ""), bloque="DESC", variantes=len(F), ya_medidas=antes, operaciones_guardadas=guardar_operaciones(O, carpeta / "OPS_DESC.csv.gz"), fichas={f["id"]: {**f, "huella": H[f["id"]]} for f in F}, medidas=X)
    (carpeta / "MEDIDAS.json").write_text(json.dumps(R, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    (carpeta / "TABLA.md").write_text(f"Estado: GENERADO (python -m edgelab explorar {carpeta.name})\n\n{len(F)} variantes, sólo DESC, en R por operación; nada de esto está confirmado.\n\n" + _tabla(X.items()) + "\n", encoding="utf-8", newline="\n")
    p = Path(indice or ROOT / "docs" / "research" / "FICHAS_MEDIDAS.jsonl"); L = [x for x in ya.values() if x["lote"] != carpeta.name]
    L += [dict(huella=H[f["id"]], lote=carpeta.name, fecha=fecha, id=f["id"], senal=f["senal"], ventana=f["ventana"], **{k: X[f["id"]].get(k) for k in ("ops", "neto", "sharpe", "p", "p_placebo")}) for f in F if H[f["id"]] not in {x["huella"] for x in L}]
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
