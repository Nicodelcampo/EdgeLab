"""FABRICA_SQX (2026-11-30): muchas estrategias simples generadas con grillas fijas (SQX o EdgeLab), elegidas con una regla simple sólo sobre
meses DESC de A5 y validadas como CANASTA (proceso), no una por una. Diseño: docs/research/fabrica_sqx_20261130/PLAN.md; pre-registro:
docs/research/fabrica_sqx_20261130/PREREGISTRO.md; catálogo: config/fabrica_sqx/ideas.json.

  python tools/fabrica_sqx.py plan                     # expande el catálogo: lista de corridas (familia × instrumento × celda) → PLAN_CORRIDAS.csv
  python tools/fabrica_sqx.py ingerir <carpeta>        # trades de SQX (sqx/fabrica/<corrida>/trades/*.csv) → OPS.csv.gz normalizado
  python tools/fabrica_sqx.py seleccionar              # sólo meses DESC: meseta por familia-instrumento, topes, K → SELECCION.json (+ placebo)
  python tools/fabrica_sqx.py rep                      # UNA lectura de la canasta elegida en meses REP (exige SELECCION.json committeada)

Unidad: P&L neto en puntos del instrumento = P&L bruto de SQX − fricción canónica del futuro equivalente (`edgelab.costos`), por operación,
asignado al mes de la salida. Todo se agrega por mes y se normaliza por el desvío mensual de DESC de cada estrategia (sin escala común).
Nunca usa meses REP (salvo `rep`), HOLDOUT, EMBARGO ni TERMINAL.
"""
from __future__ import annotations

import itertools
import json
import math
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
        salida = pd.to_datetime(d[cc])
        filas.append(pd.DataFrame({"estrategia": base, "nulo": nulo, "familia": p.loc[base, "familia"], "instrumento": inst,
                                   "arquetipo": p.loc[base, "arquetipo"], "estado": p.loc[base, "estado"], "salida": salida,
                                   "bruto": bruto.values, "neto": (bruto - fr).values}))
    o = pd.concat(filas, ignore_index=True)
    o = o[o.salida < "2026-09-30"]
    o["bloque"] = [a5_bloque(int(x.strftime("%Y%m%d"))) for x in o.salida]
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


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        print(__doc__)
    elif a[0] == "plan":
        plan()
    elif a[0] == "ingerir":
        ingerir(a[1])
    elif a[0] == "seleccionar":
        seleccionar()
    elif a[0] == "rep":
        rep()
    else:
        print(__doc__)
