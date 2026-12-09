#!/usr/bin/env python3
"""C2VZ_GLOBEX_HOLDOUT_A6: lectura informativa (HOLDOUT-A6 §A6-2) del HOLDOUT A5 de C2VZ_GLOBEX (familia C2VZ_INTRADIA), roll ajustado.

Pre-registro: docs/research/c2vz_globex_holdout_a6_20261209/PREREGISTRO.md. Regla congelada: `c2vz_globex_20261130.operaciones` (señal
C2_VZ al cierre CBOE, compra en la vela 18:00 ET de la sesión CME siguiente, stop 0,5 × ATR20 regular, salida 09:30 ET; costos canónicos),
sobre NQ, ES, YM y RTY, con el lector de `c2vz_intradia_20261130.leer_m1` (K68). `potencia` sólo usa operaciones REP (ya leídas en
`RESULTADO_GLOBEX.json`); `leer` registra la apertura y recién después filtra las HOLDOUT.

Uso:
  python tools/c2vz_globex_holdout_a6.py potencia
  python tools/c2vz_globex_holdout_a6.py leer
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from statistics import NormalDist

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT, ROOT / "tools"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import c2vz_globex_20261130 as G  # noqa: E402
import c2vz_intradia_20261130 as C  # noqa: E402
from edgelab.holdout import a5_bloque  # noqa: E402

N01 = NormalDist()
OUT = ROOT / "docs/research/c2vz_globex_holdout_a6_20261209"
PRE = OUT / "PREREGISTRO.md"
FAMILIA = "C2VZ_INTRADIA"
CID = "C2VZ_INTRADIA::globex_holdout_A5_informativa_A6_20261209"
ALFA = 0.05
DESDE = "2011-01"     # primer mes con las cuatro implícitas y M1 de los índices (la regla de C2VZ arranca en 2011)


def _ops(bloque: str) -> pd.DataFrame:
    cb = pd.read_parquet(ROOT / "data/m1nt8/cboe_volatility_daily.parquet")
    cb = cb[cb.index < "2026-10-01"]
    O = pd.concat([G.operaciones(r, col, cb, True) for r, col in C.IV.items()])
    return O[O.bloque == bloque].copy()


def _meses_del_bloque(bloque: str) -> pd.PeriodIndex:
    dias = pd.bdate_range(f"{DESDE}-01", "2026-09-30")
    m = pd.Series([a5_bloque(int(d.strftime("%Y%m%d"))) for d in dias], index=dias)
    p = m[m == bloque].index.to_period("M")
    return pd.PeriodIndex(sorted(set(p)))


def _mensual(O: pd.DataFrame, bloque: str) -> pd.Series:
    """R neto sumado por mes del bloque, con 0 en los meses del bloque sin operaciones (la cartera de 4 índices, 1 R por operación)."""
    s = O.assign(mes=pd.to_datetime(O.dia).dt.to_period("M")).groupby("mes").R.sum()
    return s.reindex(_meses_del_bloque(bloque), fill_value=0.0)


def _sh(m: pd.Series) -> dict:
    n = len(m)
    mu, sd = float(m.mean()), float(m.std(ddof=1))
    t = mu / (sd / math.sqrt(n))
    return dict(meses=n, sharpe=round(math.sqrt(12) * mu / sd, 3), t=round(t, 2), media_R_mes=round(mu, 3))


def potencia() -> None:
    O = _ops("REP")
    m = _mensual(O, "REP")
    rep = _sh(m)
    n_h = len(_meses_del_bloque("HOLDOUT"))
    se = math.sqrt(12 / n_h)
    z = N01.inv_cdf(1 - ALFA)
    sd_op = float(O.R.std(ddof=1))
    ops_mes = len(O) / len(m)
    res = dict(rep=rep, rep_ops=len(O), rep_R_op=round(float(O.R.mean()), 4), sd_op=round(sd_op, 3), ops_por_mes=round(ops_mes, 2),
               meses_holdout=n_h, ops_holdout_previstas=int(round(ops_mes * n_h)), se_sh_holdout=round(se, 3),
               potencia_efecto_completo=round(N01.cdf(rep["sharpe"] / se - z), 3),
               potencia_mitad=round(N01.cdf(0.5 * rep["sharpe"] / se - z), 3), mde_sh_p80=round((z + N01.inv_cdf(0.8)) * se, 3))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "POTENCIA.json").write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(res, indent=1, ensure_ascii=False))


def leer() -> None:
    from registro_global import exigir_contada
    from edgelab.research import holdout_ventanas as HV
    exigir_contada(str(PRE))
    pot = json.loads((OUT / "POTENCIA.json").read_text(encoding="utf-8"))
    plan = dict(tipo="fijo", efecto=pot["rep"]["sharpe"], alfa=ALFA, unidad="Sharpe anual de la serie mensual de R neto (4 índices)",
                n=pot["meses_holdout"], potencia=pot["potencia_efecto_completo"], fuente_efecto="REP de C2VZ_GLOBEX (RESULTADO_GLOBEX.json)",
                problemas=[f"potencia {pot['potencia_efecto_completo']} < 0,8: lectura informativa (A6-2)"])
    HV.registrar_apertura_a6(FAMILIA, CID, 20110101, pot["meses_holdout"], plan=plan, informativa=True)
    O = _ops("HOLDOUT")
    m = _mensual(O, "HOLDOUT")
    st = _sh(m)
    se = math.sqrt(12 / st["meses"])
    z90 = N01.inv_cdf(0.95)
    r = O.R.to_numpy()
    t_op = float(r.mean() / (r.std(ddof=1) / math.sqrt(len(r))))
    res = dict(familia=FAMILIA, cid=CID, **st, p_unilateral=round(1 - N01.cdf(st["t"]), 4),
               ic90_sh=[round(st["sharpe"] - z90 * se, 3), round(st["sharpe"] + z90 * se, 3)], mde_sh_p80=pot["mde_sh_p80"],
               ops=len(O), R_op_neto=round(float(r.mean()), 4), t_op=round(t_op, 2), R_op_bruto=round(float(O.R_bruto.mean()), 4),
               meses_positivos=f"{int((m > 0).sum())}/{len(m)}", peor_mes=round(float(m.min()), 2),
               por_indice={k: dict(n=len(g), R_op=round(float(g.R.mean()), 4)) for k, g in O.groupby("raiz")},
               por_anio={str(k): round(float(v), 2) for k, v in O.groupby(pd.to_datetime(O.dia).dt.year).R.sum().items()},
               rep=pot["rep"], informativa=True, alfa=ALFA)
    (OUT / "RESULTADO.json").write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    m.rename("R_neto_mes").to_csv(OUT / "SERIE_HOLDOUT_MENSUAL.csv")
    print(json.dumps(res, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    {"potencia": potencia, "leer": leer}[sys.argv[1]]()
