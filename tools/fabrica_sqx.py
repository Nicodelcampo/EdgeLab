"""FABRICA_SQX (2026-11-30): muchas estrategias simples generadas con grillas fijas (SQX o EdgeLab), elegidas con una regla simple sólo sobre
meses DESC de A5 y validadas como CANASTA (proceso), no una por una. Diseño: docs/research/fabrica_sqx_20261130/PLAN.md; pre-registro:
docs/research/fabrica_sqx_20261130/PREREGISTRO.md; catálogo: config/fabrica_sqx/ideas.json.

  python tools/fabrica_sqx.py plan                     # expande el catálogo: lista de corridas (familia × instrumento × celda) → PLAN_CORRIDAS.csv
  python tools/fabrica_sqx.py ingerir <carpeta>        # trades de SQX (sqx/fabrica/<corrida>/trades/*.csv) → OPS.csv.gz normalizado
  python tools/fabrica_sqx.py seleccionar              # ADENDA_V3, sólo DESC: viabilidad (V1 frecuencia, V2 movimiento/fricción), meseta,
                                                       # diversificación (V3), K por potencia (K49) y compuerta de placebo multisemilla (V4)
                                                       # → SELECCION_V3.json + VIABILIDAD.csv
  python tools/fabrica_sqx.py confirmar                # UNA lectura de la canasta congelada en REP + HOLDOUT A5 (sin forward; exige
                                                       # SELECCION_V3.json committeada, LISTA_PARA_LEER y la apertura registrada)
  (`rep` quedó anulado por ADENDA_V3: la lectura REP sola tenía potencia ≈ 0,3)

Unidad: P&L neto en puntos del instrumento = P&L bruto de SQX − fricción canónica del futuro equivalente (`edgelab.costos`), por operación,
asignado al mes de la salida. Todo se agrega por mes y se normaliza por el desvío mensual de DESC de cada estrategia (sin escala común).
Nunca usa meses REP (salvo `rep`), HOLDOUT, EMBARGO ni TERMINAL.
"""
from __future__ import annotations

import itertools
import json
import math
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from edgelab.holdout import a5_bloque  # noqa: E402

CAT = ROOT / "config/fabrica_sqx/ideas.json"
OUT = ROOT / "docs/research/fabrica_sqx_20261130"
OPS = OUT / "OPS.csv.gz"
K, TOPE_INST, TOPE_ARQ, MIN_OPS, MIN_MESES = 12, 2, 3, 30, 24
# ADENDA_V3 (2026-11-30, pedido de Nico: «que los controles sirvan para tener confianza ahora, sin forward»). Ver ADENDA_V3.md.
DESFASE_DATOS_H = 7                  # todos los símbolos de SQX que usa la fábrica están en NY + 7 h (EST+07 o clones *_EST7)
FAMILIA_LORD = "FABRICA_SQX"
FACTOR_EFECTO = 0.5                  # efecto esperado fuera de muestra = la mitad del de DESC (encogimiento por selección, K49)
POT_MIN = 0.8                        # potencia mínima de la lectura de confirmación (K27/K42/K49), al nivel LORD++ reservado
MIN_OPS_LECTURA = 30                 # K29: operaciones esperadas en REP y en HOLDOUT por estrategia
RATIO_MOV_FRICCION = 3.0             # |bruto| medio / fricción (sin signo: no usa la dirección del P&L), como embudo.DEFECTOS
CORR_MAX = 0.5                       # correlación diaria DESC máxima con lo ya elegido (diversificar = más Sharpe de canasta)
T_MIN_INDIVIDUAL = 0.5                 # t diario DESC mínimo individual para no diluir la canasta
K_MAX, TOPE_INST_V3, TOPE_ARQ_V3 = 24, 4, 5
SEMILLAS_MIN, PCTL_PLACEBO = 10, 0.90
INICIO, FIN = "2012-02-01", "2026-09-29"
# Símbolo de SQX (Dukascopy) → futuro de los costos canónicos. La sesión local completa lo que falte y lo committea.
SIMBOLO_A_FUTURO = {"NQ_M1_dukas": "NQ", "SP_M1_dukas": "ES", "DJ_M1_dukas": "YM", "USSC2000IDXUSD": "RTY", "XAUUSD_M1_dukas": "GC",
                    "LIGHTCMDUSD": "CL", "EURUSD_M1_dukas": "6E", "USDJPY_M1_dukas": "6J", "USTBONDTRUSD": "ZB",
                    "EURUSD": "6E", "USDJPY": "6J", "GBPUSD": "6B", "GBPUSD_M1_dukas": "6B",
                    "GASCMDUSD": "NG", "XAGUSD": "SI", "COPPERCMDUSD": "HG"}   # 2026-11-30: símbolos Dukascopy dados de alta en SQX local
ESTIMADOS = {"CL", "6J", "ZB", "ZN", "NG", "SI", "HG", "M2K"}   # NG: costo por Internet aprobado por Nico el 2026-11-30        # spread estimado en costos_canonicos.json (declarado en el pre-registro, K34)
# Columnas del CSV de `get_strategy_trades csv=true` (verificadas 2026-11-30: openTime,closeTime,type,size,symbol,openPrice,closePrice,pl,...; horas en la zona del símbolo)
# Columnas posibles del CSV de `get_strategy_trades` (la sesión local verifica con el primer export y ajusta acá si hace falta).
COLS = {"abre": ["openTime", "Open time", "OpenTime", "open_time", "entry_time", "Open Time"], "cierra": ["closeTime", "Close time", "CloseTime", "close_time", "exit_time", "Close Time"],
        "lado": ["Direction", "Type", "direction", "type", "side"], "p_abre": ["openPrice", "Open price", "OpenPrice", "open_price", "entry_price"],
        "p_cierra": ["closePrice", "Close price", "ClosePrice", "close_price", "exit_price"], "tam": ["Size", "Lots", "size", "volume", "Volume"],
        "pl_pts": ["plPips", "PL in pips", "Profit/Loss in pips", "pips", "pl_pips"]}


def catalogo() -> dict:
    return json.loads(CAT.read_text(encoding="utf-8"))


def celdas(f: dict) -> list[dict]:
    g = f.get("grilla") or {}
    if not g:
        return [{}]
    ks = list(g)
    return [dict(zip(ks, v)) for v in itertools.product(*[g[k] for k in ks])]


def sid(fam: str, inst: str, celda: dict) -> str:
    return f"{fam}__{inst}__" + "_".join(f"{k}{v}" for k, v in celda.items()) if celda else f"{fam}__{inst}"


def plan() -> pd.DataFrame:
    filas = []
    for f in catalogo()["familias"]:
        for inst in f["instrumentos"]:
            for c in celdas(f):
                filas.append(dict(estrategia=sid(f["id"], inst, c), familia=f["id"], instrumento=inst, motor=f["motor"], arquetipo=f["arquetipo"],
                                  timeframe=f["timeframe"], estado=f["estado"], celda=json.dumps(c, ensure_ascii=False)))
    df = pd.DataFrame(filas)
    OUT.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT / "PLAN_CORRIDAS.csv", index=False)
    print(df.groupby(["motor", "estado"]).size().to_string())
    return df


def _col(df: pd.DataFrame, clave: str) -> str | None:
    for c in COLS[clave]:
        if c in df.columns:
            return c
    return None


def _friccion_en_unidades_serie(fut: str, fr_pts: float, p_abre: pd.Series, p_cierra: pd.Series) -> np.ndarray:
    """Convierte la fricción canónica en puntos del futuro a puntos de la serie exportada por SQX.

    Para CME `6J` (cotizado en USD/JPY ~0.0085) cuando la serie SQX es `USDJPY` (JPY/USD ~100-155),
    la fricción exacta en JPY por USD es Δ(1/x) -> fr_usd * p_abre * p_cierra (~0.025-0.035 JPY).
    """
    pa = pd.to_numeric(p_abre, errors="coerce").to_numpy(dtype=float)
    pc = pd.to_numeric(p_cierra, errors="coerce").to_numpy(dtype=float)
    if fut == "6J" and len(pa) and float(np.nanmedian(pa)) > 1.0:
        return float(fr_pts) * np.abs(pa * pc)
    return np.full(len(pa), float(fr_pts), dtype=float)


def ingerir(carpeta: str) -> pd.DataFrame:
    """Lee `<carpeta>/<corrida>/trades/<estrategia>.csv` (export de SQX). El nombre de la estrategia en SQX debe ser el `estrategia` del plan
    (p. ej. F01__NQ__k0.5); el placebo lleva el prefijo NULO_. Fricción canónica por operación según el instrumento del plan."""
    from edgelab import costos
    p = pd.read_csv(OUT / "PLAN_CORRIDAS.csv").set_index("estrategia")
    filas = []
    for f in sorted(Path(carpeta).glob("*/trades/*.csv")):
        nombre = f.stem
        nulo = nombre.startswith("NULO_")
        base = nombre[5:] if nulo else nombre
        if base not in p.index and base.startswith("F19__") and "sentidorev" in base:
            cand = "F19_rev__" + base[5:]
            if cand in p.index:
                base = cand
        if base not in p.index:
            print("sin plan:", nombre)
            continue
        if p.loc[base, "motor"] != "SQX":          # las familias de motor EdgeLab las agrega la nube con el mismo formato
            continue
        d = pd.read_csv(f)
        ca, cc, cl, cpa, cpc = (_col(d, k) for k in ("abre", "cierra", "lado", "p_abre", "p_cierra"))
        if None in (cc, cl, cpa, cpc):
            raise SystemExit(f"{f}: columnas no reconocidas {list(d.columns)} → completar COLS en tools/fabrica_sqx.py")
        lado = np.where(d[cl].astype(str).str.lower().str.startswith(("b", "l", "1")), 1, -1)
        inst = p.loc[base, "instrumento"]
        fut = SIMBOLO_A_FUTURO.get(inst, inst)
        try:
            if fut in ESTIMADOS:                   # K34: spread estimado, declarado en el pre-registro
                with costos.estimados_permitidos("FABRICA_SQX: spread estimado declarado en PREREGISTRO.md"):
                    fr = costos.friccion_rt_puntos(fut)
            else:
                fr = costos.friccion_rt_puntos(fut)
        except costos.CostoNoMedido as e:          # sin costo canónico (p. ej. NG): no entra hasta que Nico apruebe el costo
            print("sin costo canónico, se omite:", nombre, e)
            continue
        bruto = lado * (pd.to_numeric(d[cpc]) - pd.to_numeric(d[cpa]))
        fr_vec = _friccion_en_unidades_serie(fut, float(fr), d[cpa], d[cpc])
        salida = pd.to_datetime(d[cc])
        # ADENDA_V3: el día de la operación es el de Nueva York (los símbolos de SQX están en NY + 7 h: una salida a las 17:00-24:00 de
        # NY caía en el día siguiente). La semilla del placebo sale del nombre de la corrida (`*_nulo_s<k>`; sin sufijo = 1).
        dia = (salida - pd.Timedelta(hours=DESFASE_DATOS_H)).dt.normalize()
        sem = int(f.parent.parent.name.rsplit("_s", 1)[1]) if nulo and "_nulo_s" in f.parent.parent.name else (1 if nulo else 0)
        filas.append(pd.DataFrame({"estrategia": base, "nulo": nulo, "semilla": sem, "familia": p.loc[base, "familia"], "instrumento": inst,
                                   "arquetipo": p.loc[base, "arquetipo"], "estado": p.loc[base, "estado"], "salida": salida, "dia": dia,
                                   "bruto": bruto.values, "neto": (bruto.to_numpy(dtype=float) - fr_vec)}))
    o = pd.concat(filas, ignore_index=True)
    o = o[o.dia < "2026-09-30"]
    o["bloque"] = [a5_bloque(int(x.strftime("%Y%m%d"))) for x in o.dia]
    o.to_csv(OPS, index=False, compression="gzip")
    print(o.groupby(["nulo", "bloque"]).size().to_string())
    return o


def _mensual(o: pd.DataFrame, bloque: str) -> pd.DataFrame:
    x = o[o.bloque == bloque]
    return x.groupby(["estrategia", x.salida.dt.to_period("M")]).neto.sum().unstack(0)


def _elegir(o: pd.DataFrame) -> tuple[list[str], dict, pd.DataFrame]:
    M = _mensual(o, "DESC").fillna(0.0)
    n_ops = o[o.bloque == "DESC"].groupby("estrategia").size()
    activos = (M != 0).sum()
    t = M.mean() / (M.std(ddof=1) / np.sqrt(len(M)))
    meta = o.drop_duplicates("estrategia").set_index("estrategia")[["familia", "instrumento", "arquetipo", "estado"]]
    s = meta.join(pd.DataFrame({"t": t, "ops": n_ops, "meses_activos": activos})).dropna(subset=["t"])
    s = s[(s.ops >= MIN_OPS) & (s.meses_activos >= MIN_MESES)]
    reps, meseta = [], {}
    for (fam, inst), g in s.groupby(["familia", "instrumento"]):
        ok = (g.t.median() > 0) and ((g.t > 0).mean() >= 2 / 3)
        meseta[f"{fam}|{inst}"] = dict(celdas=len(g), t_mediana=round(float(g.t.median()), 2), positivas=round(float((g.t > 0).mean()), 2), meseta=ok)
        if ok:                                   # representante: la celda de t mediano (no la mejor: evita elegir el pico)
            reps.append(g.iloc[(g.t - g.t.median()).abs().argsort().iloc[0]].name)
    r = s.loc[reps].sort_values("t", ascending=False)
    sel, pi, pa = [], {}, {}
    for e, row in r.iterrows():
        if pi.get(row.instrumento, 0) >= TOPE_INST or pa.get(row.arquetipo, 0) >= TOPE_ARQ:
            continue
        sel.append(e)
        pi[row.instrumento] = pi.get(row.instrumento, 0) + 1
        pa[row.arquetipo] = pa.get(row.arquetipo, 0) + 1
        if len(sel) == K:
            break
    return sel, meseta, M


def _canasta(M: pd.DataFrame, sel: list[str], sd_desc: pd.Series) -> pd.Series:
    w = (1.0 / sd_desc[sel]).replace([np.inf], 0.0)
    return (M.reindex(columns=sel).fillna(0.0) * w).sum(axis=1) / w.sum()


def _sh(x: pd.Series) -> dict:
    n = len(x)
    if n < 6 or x.std(ddof=1) == 0:
        return dict(meses=n)
    sh = x.mean() / x.std(ddof=1) * math.sqrt(12)
    t = x.mean() / (x.std(ddof=1) / math.sqrt(n))
    se = math.sqrt(12 / n)
    return dict(meses=n, sharpe=round(sh, 3), t=round(t, 2), ic95=[round(sh - 1.96 * se, 3), round(sh + 1.96 * se, 3)], mde_p80=round(2.487 * se, 3),
                meses_pos=round(float((x > 0).mean()), 3))


def seleccionar() -> dict:
    o = pd.read_csv(OPS, parse_dates=["salida"])
    res = {}
    # primaria: sólo estrategias nuevas (nunca medidas); «todas»: también variantes de lo medido, refutadas y anclas (descriptiva)
    for nombre, filtro in (("nuevas", (~o.nulo) & (o.estado == "nueva")), ("todas", ~o.nulo), ("placebo", o.nulo & (o.estado == "nueva"))):
        x = o[filtro]
        if x.empty:
            continue
        sel, meseta, M = _elegir(x)
        sd = M.std(ddof=1)
        res[nombre] = dict(seleccion=sel, meseta=meseta, canasta_DESC=_sh(_canasta(M, sel, sd)), K=len(sel))
    (OUT / "SELECCION.json").write_text(json.dumps(res, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    print(json.dumps({k: dict(K=v["K"], DESC=v["canasta_DESC"], seleccion=v["seleccion"]) for k, v in res.items()}, indent=1, ensure_ascii=False))
    return res


def rep() -> dict:
    f = OUT / "SELECCION.json"
    if not subprocess.run(["git", "log", "-1", "--format=%H", "--", str(f.relative_to(ROOT))], cwd=ROOT, capture_output=True, text=True).stdout.strip():
        raise SystemExit("SELECCION.json no está committeada: la selección se congela antes de leer REP")
    if (OUT / "RESULTADO_REP.json").exists():
        raise SystemExit("REP ya se leyó: una sola lectura por proceso")
    S = json.loads(f.read_text(encoding="utf-8"))
    o = pd.read_csv(OPS, parse_dates=["salida"])
    res = {}
    for nombre in ("nuevas", "todas", "placebo"):
        if nombre not in S:
            continue
        x = o[(o.nulo == (nombre == "placebo")) & ((o.estado == "nueva") if nombre != "todas" else True)]
        sd = _mensual(x, "DESC").fillna(0.0).std(ddof=1)
        R = _mensual(x, "REP").fillna(0.0)
        res[nombre] = _sh(_canasta(R, S[nombre]["seleccion"], sd))
    p = res.get("nuevas", {})
    res["veredicto_primario"] = ("A_FAVOR" if p.get("t", 0) >= 1.645 else "EN_CONTRA" if p.get("t", 0) <= 0 else "NO_CONCLUYENTE")
    (OUT / "RESULTADO_REP.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(res, indent=1, ensure_ascii=False))
    return res


# ===================================================================================== ADENDA_V3: viabilidad sin forward
def sesiones(bloque: str, desde: str = INICIO) -> pd.DatetimeIndex:
    """Días hábiles del bloque A5 entre `desde` y FIN (el denominador de la potencia: la canasta vale 0 los días sin operación)."""
    d = pd.bdate_range(desde, FIN)
    return d[[a5_bloque(int(x.strftime("%Y%m%d"))) == bloque for x in d]]


def diario(o: pd.DataFrame, bloque: str) -> pd.DataFrame:
    """Neto por día de NY y estrategia, con 0 en los días hábiles del bloque sin operación (desde la primera operación de cada una)."""
    x = o[o.bloque == bloque]
    D = x.groupby(["dia", "estrategia"]).neto.sum().unstack().reindex(sesiones(bloque)).fillna(0.0)
    for e, ini in o.groupby("estrategia").dia.min().items():         # antes de que existan datos del instrumento: NaN, no 0
        if e in D: D.loc[D.index < ini, e] = np.nan
    return D


def viabilidad(o: pd.DataFrame) -> pd.DataFrame:
    """V1–V2 (conteos y magnitudes sin signo; no usan si la estrategia gana o pierde):
    V1 frecuencia: >= 30 operaciones en DESC y >= 30 ESPERADAS en REP y en HOLDOUT (tasa de DESC x sesiones de cada bloque desde que
       hay datos del instrumento). Sin eso la estrategia no puede confirmarse con datos que ya existen (K29/K49): queda SIN_POTENCIA.
    V2 movimiento/fricción: |bruto| medio >= 3 x la fricción canónica. Debajo de eso el costo se come cualquier ventaja realista."""
    x = o[o.bloque == "DESC"]
    ini = o.groupby("estrategia").dia.min()
    g = x.groupby("estrategia").agg(ops=("neto", "size"), mov=("bruto", lambda s: s.abs().mean()),
                                    fric=("bruto", "size"))
    g["fric"] = (x.bruto - x.neto).groupby(x.estrategia).mean()
    filas = []
    for e, r in g.iterrows():
        desde = max(pd.Timestamp(INICIO), ini[e]).strftime("%Y-%m-%d")
        n_desc, n_rep, n_hol = (len(sesiones(b, desde)) for b in ("DESC", "REP", "HOLDOUT"))
        tasa = r.ops / max(n_desc, 1)
        edge_req = round(float(r.fric / r.mov), 4) if r.mov > 0 else float("inf")
        filas.append(dict(estrategia=e, ops_desc=int(r.ops), ops_rep_esp=round(tasa * n_rep, 1), ops_holdout_esp=round(tasa * n_hol, 1),
                          ratio_mov_friccion=round(r.mov / r.fric, 2) if r.fric > 0 else float("inf"),
                          edge_requerido=edge_req))
    v = pd.DataFrame(filas).set_index("estrategia")
    v["V1_frecuencia"] = (v.ops_desc >= MIN_OPS) & (v.ops_rep_esp >= MIN_OPS_LECTURA) & (v.ops_holdout_esp >= MIN_OPS_LECTURA)
    v["V2_mov_friccion"] = v.ratio_mov_friccion >= RATIO_MOV_FRICCION
    v["V2_honesta"] = v.edge_requerido <= 0.07
    v["viable"] = v.V1_frecuencia & v.V2_mov_friccion
    return v


def _t(s: pd.Series) -> float:
    s = s.dropna()
    return float(s.mean() / (s.std(ddof=1) / math.sqrt(len(s)))) if len(s) > 2 and s.std(ddof=1) > 0 else float("nan")


def canasta_diaria(D: pd.DataFrame, sel: list[str], sd: pd.Series) -> pd.Series:
    """Canasta 1/desvío diario de DESC; un día sin datos de una estrategia (antes de su historia) no cuenta en el denominador."""
    w = 1.0 / sd[sel].replace(0, np.nan)
    X = D.reindex(columns=sel)
    return (X * w).sum(axis=1, min_count=1) / X.notna().mul(w).sum(axis=1).replace(0, np.nan)


def potencia_lectura(c_desc: pd.Series) -> dict:
    """K49 con la maquinaria del proyecto (`a5.plan_lectura`): UNA lectura de REP + HOLDOUT A5 (días hábiles de los dos bloques,
    2012-2026), efecto = FACTOR_EFECTO x media diaria de DESC, al nivel LORD++ reservado de la familia."""
    from edgelab.research import a5 as A5
    c = c_desc.dropna()
    n = len(sesiones("REP")) + len(sesiones("HOLDOUT"))
    return A5.plan_lectura(FAMILIA_LORD, c.index.strftime("%Y%m%d").astype(int), c.to_numpy(), n, factor=FACTOR_EFECTO)


def _familia_monodireccional(familia: str, estrategia: str) -> str:
    """Separa direcciones opuestas (cont/rev, fade/cont, go/fill) en familias distintas para no destruir mesetas."""
    m = re.search(r"(?:^|_)sentido([A-Za-z0-9]+)(?:_|$)", str(estrategia))
    if not m:
        return str(familia)
    suf = f"_{m.group(1)}"
    fam = str(familia)
    return fam if fam.endswith(suf) else f"{fam}{suf}"


def elegir_v3(o: pd.DataFrame, viab: pd.DataFrame) -> dict:
    """Selección sólo en DESC. Pool: estrategias viables (V1–V2). Meseta y representante de t mediano por familia-instrumento (como v2,
    con t diario). Orden por t; topes por instrumento y arquetipo; V3 diversificación: se salta una candidata con correlación diaria
    DESC > CORR_MAX con alguna ya elegida. K: la menor cantidad >= 12 que da potencia >= 0,8 en la lectura; si ni con K_MAX alcanza,
    se informa SIN_POTENCIA_PREVIA (no se lee nada: K49)."""
    D = diario(o, "DESC")
    viables = [e for e in D.columns if e in viab.index and viab.loc[e, "viable"]]
    meta = o.drop_duplicates("estrategia").set_index("estrategia")[["familia", "instrumento", "arquetipo"]].copy()
    meta["familia"] = [_familia_monodireccional(f, e) for e, f in meta["familia"].items()]
    t = pd.Series({e: _t(D[e]) for e in viables}).dropna()
    s = meta.loc[t.index].assign(t=t)
    reps, meseta = [], {}
    for (fam, inst), g in s.groupby(["familia", "instrumento"]):
        ok = bool((g.t.median() > 0) and ((g.t > 0).mean() >= 2 / 3))
        meseta[f"{fam}|{inst}"] = dict(celdas=len(g), t_mediana=round(float(g.t.median()), 2), positivas=round(float((g.t > 0).mean()), 2), meseta=ok)
        if ok: reps.append(g.iloc[(g.t - g.t.median()).abs().argsort().iloc[0]].name)
    orden = s.loc[reps].sort_values("t", ascending=False)
    sd = D.std(ddof=1)
    sel, pi, pa, saltadas, planes = [], {}, {}, {}, {}
    for e, r in orden.iterrows():
        if r.t < T_MIN_INDIVIDUAL:
            saltadas[e] = f"t<{T_MIN_INDIVIDUAL}"
            continue
        if pi.get(r.instrumento, 0) >= TOPE_INST_V3 or pa.get(r.arquetipo, 0) >= TOPE_ARQ_V3:
            saltadas[e] = "tope"; continue
        if sel:
            cmax = float(D[sel].corrwith(D[e]).abs().max())
            if cmax > CORR_MAX: saltadas[e] = f"correlación {cmax:.2f}"; continue
        if len(sel) >= K:
            t_actual = _t(canasta_diaria(D, sel, sd))
            t_nuevo = _t(canasta_diaria(D, sel + [e], sd))
            if not (t_nuevo > t_actual):
                saltadas[e] = f"diluye ({t_nuevo:.2f}<={t_actual:.2f})"
                continue
        sel.append(e); pi[r.instrumento] = pi.get(r.instrumento, 0) + 1; pa[r.arquetipo] = pa.get(r.arquetipo, 0) + 1
        if len(sel) >= K:
            planes[len(sel)] = potencia_lectura(canasta_diaria(D, sel, sd))
            if planes[len(sel)].get("potencia", 0) >= POT_MIN or len(sel) >= K_MAX: break
    if sel and len(sel) not in planes: planes[len(sel)] = potencia_lectura(canasta_diaria(D, sel, sd))
    plan = planes.get(len(sel), {})
    c = canasta_diaria(D, sel, sd) if sel else pd.Series(dtype=float)
    return dict(seleccion=sel, K=len(sel), meseta=meseta, saltadas=saltadas, plan_lectura=plan,
                potencia_por_K={k: round(float(v.get("potencia", 0)), 3) for k, v in planes.items()},
                canasta_DESC=dict(dias=int(c.notna().sum()), t=round(_t(c), 2),
                                  sharpe_anual=round(float(c.mean() / c.std(ddof=1) * math.sqrt(252)), 2) if len(c.dropna()) > 2 else None),
                estado=("LISTA_PARA_LEER" if plan.get("potencia", 0) >= POT_MIN else "SIN_POTENCIA_PREVIA"))


def compuerta_placebo(o: pd.DataFrame, viab: pd.DataFrame, t_real: float) -> dict:
    """V4: el MISMO proceso (viabilidad, meseta, orden, topes, correlación) sobre cada semilla de placebo, sólo DESC. El proceso sirve si
    el t de la canasta real supera el percentil 90 de las canastas placebo, con >= 10 semillas. Menos semillas: PLACEBO_INCOMPLETO
    (bloquea la lectura). Una sola semilla no es un nulo: es una muestra."""
    ts = {}
    for sem, x in o[o.nulo].groupby("semilla"):
        vx = viabilidad(x)
        r = elegir_v3(x, vx)
        ts[int(sem)] = r["canasta_DESC"]["t"] if r["seleccion"] else 0.0
    vals = np.array([v for v in ts.values() if v == v], float)
    if len(vals) < SEMILLAS_MIN:
        return dict(estado="PLACEBO_INCOMPLETO", semillas=len(vals), t_placebo=ts)
    pctl = float((vals < t_real).mean())
    return dict(estado="PASA" if pctl >= PCTL_PLACEBO else "NO_PASA", semillas=len(vals), percentil_real=round(pctl, 3), t_placebo=ts)


def seleccionar_v3() -> dict:
    o = pd.read_csv(OPS, parse_dates=["salida", "dia"])
    real = o[(~o.nulo) & (o.estado == "nueva")]
    viab = viabilidad(real)
    res = elegir_v3(real, viab)
    res["viabilidad"] = dict(evaluadas=int(len(viab)), viables=int(viab.viable.sum()), sin_frecuencia=int((~viab.V1_frecuencia).sum()),
                             sin_mov_friccion=int((~viab.V2_mov_friccion).sum()))
    res["placebo"] = compuerta_placebo(o[o.estado == "nueva"], viab, res["canasta_DESC"]["t"])
    if res["estado"] == "LISTA_PARA_LEER" and res["placebo"]["estado"] != "PASA":
        res["estado"] = "BLOQUEADA_PLACEBO"
    viab.to_csv(OUT / "VIABILIDAD.csv")
    (OUT / "SELECCION_V3.json").write_text(json.dumps(res, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    print(json.dumps({k: res[k] for k in ("estado", "K", "canasta_DESC", "potencia_por_K", "viabilidad", "placebo", "seleccion")},
                     indent=1, ensure_ascii=False, default=float))
    return res


def confirmar() -> dict:
    """UNA lectura de la canasta congelada en REP + HOLDOUT A5 (sin forward). Exige: SELECCION_V3.json committeada, estado
    LISTA_PARA_LEER (potencia >= 0,8 al nivel LORD++ y placebo PASA) y la apertura registrada ANTES de leer (holdout_ventanas)."""
    from edgelab.funnel.escalera import resumen_sesiones
    from edgelab.research import holdout_ventanas as HV
    f = OUT / "SELECCION_V3.json"
    if not subprocess.run(["git", "log", "-1", "--format=%H", "--", str(f.relative_to(ROOT))], cwd=ROOT, capture_output=True, text=True).stdout.strip():
        raise SystemExit("SELECCION_V3.json no está committeada: la canasta se congela antes de leer")
    if (OUT / "RESULTADO_CONFIRMACION.json").exists(): raise SystemExit("la confirmación ya se leyó: una sola lectura por proceso")
    S = json.loads(f.read_text(encoding="utf-8"))
    if S["estado"] != "LISTA_PARA_LEER": raise SystemExit(f"no se lee: estado {S['estado']} (K49 / compuerta de placebo)")
    plan = S["plan_lectura"]
    HV.registrar_apertura(FAMILIA_LORD, "FABRICA_SQX_V3", int(sesiones("HOLDOUT")[0].strftime("%Y%m%d")), int(plan["n_dias"]), plan=plan)
    o = pd.read_csv(OPS, parse_dates=["salida", "dia"])
    o = o[(~o.nulo) & o.estrategia.isin(S["seleccion"])]
    sd = diario(o, "DESC").std(ddof=1)
    res = {}
    for nombre, bloques in (("REP+HOLDOUT", ("REP", "HOLDOUT")), ("REP", ("REP",)), ("HOLDOUT", ("HOLDOUT",))):
        c = pd.concat([canasta_diaria(diario(o, b), S["seleccion"], sd) for b in bloques]).dropna().sort_index()
        rs = resumen_sesiones(c.to_numpy(), c.index.strftime("%Y%m%d").to_numpy(), n_boot=5000)
        anual = c.groupby(c.index.year).sum()
        res[nombre] = dict(dias=len(c), media=float(c.mean()), ic90=rs["ic"], p=rs["p_unilateral"], t=round(_t(c), 2),
                           sharpe_anual=round(float(c.mean() / c.std(ddof=1) * math.sqrt(252)), 2), frac_anios_pos=round(float((anual > 0).mean()), 2))
    p = res["REP+HOLDOUT"]; nivel = plan.get("alfa", 0.05)
    se = (p["ic90"][1] - p["ic90"][0]) / (2 * 1.6448536)
    res["veredicto"] = ("CONFIRMADA" if p["p"] <= nivel and p["media"] > 0 else
                        "REFUTADA" if p["ic90"][1] < 0 else "SIN_RECHAZO")
    res["nivel"], res["plan"] = nivel, plan
    (OUT / "RESULTADO_CONFIRMACION.json").write_text(json.dumps(res, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    print(json.dumps(res, indent=1, ensure_ascii=False, default=float))
    return res


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        print(__doc__)
    elif a[0] == "plan":
        plan()
    elif a[0] == "ingerir":
        ingerir(a[1])
    elif a[0] == "seleccionar":                 # ADENDA_V3: reemplaza la selección v2 (la v2 queda como función, sin uso)
        seleccionar_v3()
    elif a[0] == "rep":
        raise SystemExit("ADENDA_V3: la lectura REP sola tenía potencia ≈ 0,3 (K49). La decisión es `confirmar` (REP + HOLDOUT A5).")
    elif a[0] == "confirmar":
        confirmar()
    else:
        print(__doc__)
