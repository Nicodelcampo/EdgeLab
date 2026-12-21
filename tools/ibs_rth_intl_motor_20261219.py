#!/usr/bin/env python3
"""IBS_RTH_INTL_MOTOR_20261219: IBS bajo en el cierre local → comprar la sesión local siguiente (apertura → 5 min antes del cierre)
en 6 índices internacionales CFD (Dukascopy M1, spread medido). El menú (6 mercados × umbral 0,10/0,20) lo resuelve la política
doble del motor (`edgelab.discovery.politica_motor`) con cortes calibrados en 200 placebos de IBS barajado, sólo en DESC.

  python tools/ibs_rth_intl_motor_20261219.py          # etapa 1: sólo DESC → DESC_MOTOR.json
  python tools/ibs_rth_intl_motor_20261219.py --rep    # etapa 2: sólo si la etapa 1 nominó con potencia ≥ 0,5; regla_fija lee REP una vez

K61: la señal se conoce al cierre local del día d; se opera d+1. K68: excluye pares no contiguos (otro bloque A5 o hueco > 4 días).
Reglas y decisión: docs/research/ibs_rth_intl_motor_20261219/PREREGISTRO.md."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT, ROOT / "tools"):
    if str(p) not in sys.path: sys.path.insert(0, str(p))

from evaluar_ibs_global_sectores_20261214 import INTL_6_CFG  # noqa: E402
from edgelab.discovery import politica_motor as PM  # noqa: E402
from edgelab.research import lectura_dos_preguntas as L  # noqa: E402
from edgelab.sdk import regla_fija as RF  # noqa: E402
from edgelab.sdk.datos import cargar_sesiones_dukascopy_m1  # noqa: E402
from edgelab.sdk.stats import bloques_contiguos  # noqa: E402

DIR = ROOT / "docs/research/ibs_rth_intl_motor_20261219"
UMBRALES, VENTANA_R, HUECO_DIAS, ADVERSO, N_PLACEBOS, SEMILLA = (0.10, 0.20), 120, 4, 3.0, 200, 20261219


def pares(inst: str, tz: str, ap: int, ci: int, mi: int, mv: int, bloques: tuple[str, ...]) -> pd.DataFrame:
    """Por sesión operada d+1: IBS de la víspera d, bruto y costo en R (1 R = desvío de 120 sesiones previas apertura → p_ibs)."""
    s = cargar_sesiones_dukascopy_m1(inst, tz, ap, ci, mi, min_velas=mv, bloques=bloques)
    fe = s.fecha.to_numpy(np.int64); bid = bloques_contiguos(fe, s.blq.to_numpy(str))
    ibs = ((s.c - s.l) / (s.h - s.l)).to_numpy(float)
    pb = (np.log(s.p_ibs / s.o) * 1e4).to_numpy(float)
    U = pd.Series(pb).rolling(VENTANA_R, min_periods=VENTANA_R // 2).std().shift(1).to_numpy(float)
    costo_pb = (s.spread / s.o * 1e4).to_numpy(float)
    dias = pd.to_datetime(pd.Series(fe).astype(str), format="%Y%m%d")
    ok = (bid[1:] == bid[:-1]) & (dias.diff().dt.days.to_numpy()[1:] <= HUECO_DIAS) & np.isfinite(ibs[:-1]) & np.isfinite(U[1:]) & (U[1:] > 0)
    j = np.flatnonzero(ok) + 1
    return pd.DataFrame(dict(mercado=inst, fecha=fe[j], bloque=s.blq.to_numpy(str)[j], ibs=ibs[j - 1],
                             bruto=pb[j] / U[j], costo=costo_pb[j] / U[j]))


def matriz(P: dict[str, pd.DataFrame], meses: np.ndarray, ibs_col: str = "ibs") -> np.ndarray:
    """Serie mensual neta por celda (mercado × umbral) en los meses dados."""
    cols = []
    for m, x in P.items():
        mes = (x.fecha // 100).to_numpy(); R = (x.bruto - x.costo).to_numpy()
        for u in UMBRALES:
            e = x[ibs_col].to_numpy() < u
            cols.append(pd.Series(R[e]).groupby(mes[e]).sum().reindex(meses).fillna(0.0).to_numpy())
    return np.column_stack(cols)


def celdas() -> list[str]:
    return [f"{c[0]}<{u:.2f}" for c in INTL_6_CFG for u in UMBRALES]


def etapa_desc() -> dict:
    P = {c[0]: pares(*c, bloques=("DESC",)) for c in INTL_6_CFG}
    assert all(set(x.bloque) == {"DESC"} for x in P.values())
    meses = sorted(set.intersection(*[set(x.fecha // 100) for x in P.values()]))
    X = matriz(P, np.asarray(meses))
    rng = np.random.default_rng(SEMILLA); plac = []
    for _ in range(N_PLACEBOS):
        Q = {m: x.assign(ibs_p=rng.permutation(x.ibs.to_numpy())) for m, x in P.items()}
        plac.append(matriz(Q, np.asarray(meses), "ibs_p"))
    cortes = PM.calibrar(plac); d = PM.decidir(X, cortes)
    pot = L.potencia_siguiente(d["t_elegida"], len(meses), sum(v for k, v in L.meses_por_bloque("2016-01", "2026-09").items() if k in ("REP", "HOLDOUT")))
    n_ops = {f"{m}<{u:.2f}": int((x.ibs < u).sum()) for m, x in P.items() for u in UMBRALES}
    out = dict(meses_desc=len(meses), desde=int(meses[0]), hasta=int(meses[-1]), celdas=celdas(), ops_desc=n_ops, cortes=cortes, decision=d,
               potencia_rep_holdout=pot, sigue_a_rep=bool(d["nomina"] and pot["potencia"] >= 0.5),
               por_celda={c: dict(t=round(t, 2), neto_mes=round(float(X[:, i].mean()), 4)) for i, (c, t) in enumerate(zip(celdas(), d["t_celdas"]))})
    (DIR / "DESC_MOTOR.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    if not out["sigue_a_rep"]:   # decisión final en DESC: no se arma REP (pre-registro); RESULTADO.json para `edgelab cerrar`
        corto = {f"{c[:3]}_{c[-4:].replace('.', '')}": v for c, v in out["por_celda"].items()}
        R = dict(veredicto="NO_NOMINA" if not d["nomina"] else "NOMINA_SIN_POTENCIA", desc_motor=out, celdas=corto,
                 ops_mes_desc=round(sum(n for k, n in n_ops.items() if k.endswith("0.20")) / len(meses), 1),
                 t_mejor=round(d["t_ind"], 2), corte_ind=round(cortes["c_ind"], 2), corte_con=round(cortes["c_con"], 2))
        (DIR / "RESULTADO.json").write_text(json.dumps(R, indent=1, ensure_ascii=False, default=float) + "\n", encoding="utf-8", newline="\n")
    return out


def etapa_rep() -> dict:
    D = json.loads((DIR / "DESC_MOTOR.json").read_text(encoding="utf-8"))
    if not D["sigue_a_rep"]: raise SystemExit("la etapa DESC no nominó con potencia ≥ 0,5: no se lee REP (pre-registro)")
    w = dict(zip(D["celdas"], D["decision"]["pesos"]))

    def operaciones() -> dict[str, pd.DataFrame]:
        filas = []
        for c in INTL_6_CFG:
            x = pares(*c, bloques=("DESC", "REP"))
            for u in UMBRALES:
                peso = w[f"{c[0]}<{u:.2f}"]
                if peso <= 0: continue
                e = x.ibs < u
                filas.append(pd.DataFrame(dict(fecha=x.fecha, bloque=x.bloque, clase=np.where(e, "EVENTO", "NADA"), bruto=peso * x.bruto,
                                               costo=peso * x.costo, R=peso * (x.bruto - x.costo), R_adv=peso * (x.bruto - ADVERSO * x.costo), stop=0.0)))
        return {"IBS_RTH_INTL_MOTOR": pd.concat(filas, ignore_index=True)}
    return RF.correr(DIR, operaciones, semilla=SEMILLA, extra=dict(desc_motor=D["decision"], cortes=D["cortes"]))


if __name__ == "__main__":
    r = etapa_rep() if "--rep" in sys.argv else etapa_desc()
    print(json.dumps(r if "--rep" in sys.argv else {k: r[k] for k in ("meses_desc", "cortes", "decision", "potencia_rep_holdout", "sigue_a_rep", "por_celda")},
                     indent=1, ensure_ascii=False, default=float)[:6000])
