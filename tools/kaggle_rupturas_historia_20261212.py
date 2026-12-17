#!/usr/bin/env python3
"""Arma el script autocontenido del cuaderno privado de Kaggle de RUPTURAS-HISTORIA (pre-registro
docs/research/rupturas_historia_20261212/PREREGISTRO.md). Embebe el motor `tools/rupturas_historia_motor.py` y la lista de días DESC de
A5 (edgelab.holdout.a5_bloque) hasta 2026-09-30; el cuaderno filtra la CSV de SQX por esa lista antes de convertir precios y verifica con
`assert` que no llegó otro día. Los resultados salen por el registro entre marcadores (la salida no se baja a la nube de Duet).

  python tools/kaggle_rupturas_historia_20261212.py > /tmp/rupturas_historia.py
"""
from __future__ import annotations

import datetime as dt
import inspect
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "tools"))

PALABRAS_VEDADAS = re.compile(r"hold\s*out|termina[l]|sellad", re.I)      # las que el puente rechaza (kaggle_banco_tenencia_20261212)
SEMILLA = 20261212

# K33: spreads y fricciones ESTIMADOS (la CSV de SQX es sólo bid). En pips: (spread base, spread adverso, comisión+desliz base, adverso).
# Comisión y desliz de FTMO como en docs/research/usdjpy_ruptura3h_20261211/PREREGISTRO.md (5 USD por lote ida y vuelta).
FX = [("CTRL", "USDJPY_M1_dukas-M1-.csv", 0.01, "20160101", "20260930", 0.5, 1.0, 1.2, 1.95),
      ("C1", "USDJPY_M1_dukas-M1-.csv", 0.01, "20030505", "20151231", 1.0, 2.0, 1.2, 1.95),
      ("C2", "EURUSD_M1_dukas-M1-.csv", 0.0001, "20030505", "20260930", 0.6, 1.2, 0.9, 1.4)]
# Oro: fricción ida y vuelta (spread + comisión + desliz) = máx(fracción del precio, piso en USD por onza).
ORO = ("C3", "XAUUSD_M1_dukas-M1-.csv", "20030505", "20260930", (0.0003, 0.50), (0.0006, 1.00))


def tramos_desc(desde="20030101", hasta="20260930") -> list[tuple[int, int]]:
    """Días DESC como tramos (primer y último día hábil DESC consecutivos): el cuaderno los expande a días hábiles."""
    dd = dias_desc(desde, hasta); out = []; a = prev = dd[0]
    for d in dd[1:]:
        p = dt.datetime.strptime(str(prev), "%Y%m%d").date(); q = dt.datetime.strptime(str(d), "%Y%m%d").date()
        if (q - p).days > 3 or (q.weekday() != 0 and (q - p).days > 1):
            out.append((a, prev)); a = d
        prev = d
    out.append((a, prev))
    return out


def dias_desc(desde="20030101", hasta="20260930") -> list[int]:
    from edgelab.holdout import a5_bloque
    d = dt.date(int(desde[:4]), int(desde[4:6]), int(desde[6:])); h = dt.date(int(hasta[:4]), int(hasta[4:6]), int(hasta[6:]))
    out = []
    while d <= h:
        if d.weekday() < 5:
            f = int(d.strftime("%Y%m%d"))
            if a5_bloque(f) == "DESC":
                out.append(f)
        d += dt.timedelta(days=1)
    return out


CUERPO = r'''
import glob, json, os, time
ENTRADA = os.environ.get("ENTRADA", "/kaggle/input")
DESC = set(int(x.strftime("%Y%m%d")) for a, b in DESC_TRAMOS for x in pd.bdate_range(str(a), str(b)))
assert max(DESC) < 20261001
DS = {str(d) for d in DESC}

def leer(nombre, desde, hasta):
    ps = sorted(glob.glob(ENTRADA + "/**/" + nombre, recursive=True))
    if not ps: return None
    partes = []
    for D in pd.read_csv(ps[0], dtype={"Date": str, "Time": str}, usecols=["Date", "Time", "Open", "High", "Low", "Close"], chunksize=2_000_000):
        D = D[D["Date"].isin(DS) & (D["Date"] >= desde) & (D["Date"] <= hasta)]
        if len(D): partes.append(D)
    D = pd.concat(partes, ignore_index=True)
    out = pd.DataFrame(dict(dia=D["Date"].astype(np.int64).to_numpy(),
                            minuto=(D["Time"].str[:2].astype(int) * 60 + D["Time"].str[3:5].astype(int)).to_numpy(),
                            o=D["Open"].to_numpy(float), h=D["High"].to_numpy(float), l=D["Low"].to_numpy(float), c=D["Close"].to_numpy(float)))
    out = out.drop_duplicates(["dia", "minuto"], keep="last").sort_values(["dia", "minuto"]).reset_index(drop=True)
    assert set(int(x) for x in np.unique(out.dia)) <= DESC
    return out

def emitir(nombre, d):
    print("===H " + nombre + "===\n" + json.dumps(d, default=float) + "\n===FIN===", flush=True)

def principal():
    t0 = time.time(); res = {}
    for i, (nom, arch, pip, desde, hasta, sb, sa, cb, ca) in enumerate(FX):
        D = leer(arch, desde, hasta)
        if D is None: print(nom, "sin datos", flush=True); continue
        dias = sorted(int(x) for x in np.unique(D.dia)); meses = sorted(set(d // 100 for d in dias))
        base = correr_ruptura(D, sb * pip, cb * pip)
        adv = correr_ruptura(D, sa * pip, ca * pip)
        cero = correr_ruptura(D, 0.0, 0.0)
        O, C, pos = matrices_dia(D, dias)
        rng = np.random.default_rng(SEMILLA + i)
        E = e0(meses_de(base.dia), base.R, meses, placebo_ruptura(base, O, C, pos, dias, sb * pip, cb * pip), rng, n_dias=len(dias))
        costo = (base.R_bruto - base.R)
        d = dict(n=len(base), dias=len(dias), primera=dias[0], ultima=dias[-1], ops_mes=len(base) / len(meses),
                 R_bruto_sin_spread=float(cero.R_bruto.mean()), R_bruto=float(base.R_bruto.mean()), R_neto=float(base.R.mean()),
                 R_adverso=float(adv.R.mean()), costo_R=float(costo.mean()), ancho_mediano_pips=float(base.ancho.median() / pip),
                 placebo_direccion=float((-base.R_bruto - costo).mean()),
                 por_lado={str(k): [int(v["count"]), round(float(v["mean"]), 4)] for k, v in base.groupby("lado").R.agg(["count", "mean"]).iterrows()},
                 por_hora={str(k): [int(v["count"]), round(float(v["mean"]), 4)] for k, v in base.groupby("m0").R.agg(["count", "mean"]).iterrows()},
                 por_periodo=periodos(base.dia, base.R), **E)
        res[nom] = d; emitir(nom, d); print(nom, round(time.time() - t0), "s", flush=True)
        del D, O, C
    nom, arch, desde, hasta, (pb, fb), (pa, fa) = ORO
    D = leer(arch, desde, hasta)
    if D is None:
        print(nom, "sin datos", flush=True)
    else:
        dias = sorted(int(x) for x in np.unique(D.dia)); meses = sorted(set(d // 100 for d in dias))
        ops, ok, seg = donch_ops(D, dias)
        cb_ = costo_oro(ops.e, pb, fb) / ops.unidad; ca_ = costo_oro(ops.e, pa, fa) / ops.unidad
        ops["R"] = ops.R_bruto - cb_
        _, pos = tramos(dias, D.dia.to_numpy()[:1])
        rng = np.random.default_rng(SEMILLA + 10)
        E = e0(meses_de(ops.dia), ops.R, meses, placebo_donch(ops, D, seg, dias, pos, lambda p: costo_oro(p, pb, fb)), rng, n_dias=len(dias))
        d = dict(n=len(ops), dias=len(dias), primera=dias[0], ultima=dias[-1], tramos=int(len(np.unique(seg))), ops_mes=len(ops) / len(meses),
                 R_bruto=float(ops.R_bruto.mean()), R_neto=float(ops.R.mean()), R_adverso=float((ops.R_bruto - ca_).mean()),
                 costo_R=float(cb_.mean()), placebo_direccion=float((-ops.R_bruto - cb_).mean()),
                 por_lado={str(k): [int(v["count"]), round(float(v["mean"]), 4)] for k, v in ops.groupby("lado").R.agg(["count", "mean"]).iterrows()},
                 por_codigo={str(k): int(v) for k, v in ops.codigo.value_counts().items()},
                 por_periodo=periodos(ops.dia, ops.R), **E)
        res[nom] = d; emitir(nom, d); print(nom, round(time.time() - t0), "s", flush=True)
    fam = ["C1", "C2", "C3"]
    ps = [res[k]["p_e0"] if k in res and res[k]["n"] >= 30 else 1.0 for k in fam]
    ok_bh = bh(ps, 0.10)
    resumen = {k: dict(p_e0=p, bh=bool(b), gana_e0=bool(res.get(k, {}).get("gana_e0", False)),
                       pasa=bool(b and res.get(k, {}).get("gana_e0", False) and res.get(k, {}).get("R_adverso", -1) > 0))
               for k, p, b in zip(fam, ps, ok_bh)}
    print("===RESULTADO===\n" + json.dumps(resumen) + "\n===FIN===", flush=True)

principal()
'''


def armar() -> str:
    import rupturas_historia_motor as M
    import ast
    arbol = ast.parse(inspect.getsource(M))
    for n in ast.walk(arbol):                                                   # sin docstrings: el cuaderno queda chico
        if isinstance(n, (ast.FunctionDef, ast.Module)) and n.body and isinstance(n.body[0], ast.Expr) and isinstance(getattr(n.body[0], "value", None), ast.Constant) and isinstance(n.body[0].value.value, str):
            n.body = n.body[1:] or [ast.Pass()]
    motor = ast.unparse(arbol)
    partes = ["# EdgeLab RUPTURAS-HISTORIA (2026-12-12): solo dias DESC de A5. Generado por tools/kaggle_rupturas_historia_20261212.py.",
              motor, f"SEMILLA = {SEMILLA}", f"FX = {FX!r}", f"ORO = {ORO!r}", f"DESC_TRAMOS = {tramos_desc()!r}", CUERPO]
    txt = "\n".join(partes)
    import pandas as pd
    ida = sorted(int(x.strftime("%Y%m%d")) for a, b in tramos_desc() for x in pd.bdate_range(str(a), str(b)))
    assert ida == dias_desc(), "los tramos no reproducen la lista de días DESC"
    malas = PALABRAS_VEDADAS.findall(txt)
    if malas:
        raise SystemExit(f"el script menciona palabras que el puente rechaza: {sorted(set(malas))}")
    return txt


if __name__ == "__main__":
    sys.stdout.write(armar())
