#!/usr/bin/env python3
"""FF1: continuación del día en la última media hora (rebalanceo de ETF apalancados). Pre-registro
docs/research/flujos_forzados_20261210/PREREGISTRO_FF1.md.   python tools/ff1_cierre_letf.py --bloque DESC"""
import argparse, json, math, sys
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "tools"))
import ath_plantillas as P  # noqa: E402
from edgelab import costos  # noqa: E402
OUT = ROOT / "docs/research/flujos_forzados_20261210"; RNG = np.random.default_rng(20261211)


def tabla(sym):
    D, A, ses, blq = P.cargar(sym)
    t = A.index; hm = t.hour * 60 + t.minute; d = t.normalize()
    def en(m, col, src=A): s = (hm == m) & (t.weekday < 5); return pd.Series(src[col].to_numpy()[s], index=d[s])
    T = pd.DataFrame(dict(o930=en(570, "o"), c1530=en(929, "c"), c1600=en(959, "c"), real=en(929, "c", D))).dropna()
    T["r_dia"] = T.c1530 / T.o930 - 1; T["r_ult"] = T.c1600 / T.c1530 - 1
    T["umbral"] = T.r_dia.abs().rolling(250, min_periods=120).quantile(2 / 3).shift(1)
    T["blq"] = [P.a5_bloque(int(x.strftime("%Y%m%d"))) for x in T.index]
    T["costo"] = float(costos.friccion_rt_puntos(sym, "base")) / T.real
    return T


def medir(T, bloque, e2):
    X = T[(T.blq == bloque)].dropna(subset=["umbral"]) if e2 else T[T.blq == bloque]
    if e2: X = X[X.r_dia.abs() > X.umbral]
    neto = (np.sign(X.r_dia) * X.r_ult - X.costo) * 1e4; bruto = np.sign(X.r_dia) * X.r_ult * 1e4
    n = len(neto); m = neto.mean(); se = neto.std(ddof=1) / math.sqrt(n); t = m / se
    perm = np.array([(RNG.choice([-1, 1], n) * X.r_ult.to_numpy() * 1e4 - X.costo.to_numpy() * 1e4).mean() for _ in range(2000)])
    Y = T[T.blq == bloque]; b = np.polyfit(Y.r_dia, Y.r_ult, 1)[0]
    res = Y.r_ult - b * Y.r_dia; se_b = math.sqrt((res ** 2).sum() / (len(Y) - 2) / ((Y.r_dia - Y.r_dia.mean()) ** 2).sum())
    mes = neto.groupby(X.index.to_period("M")).sum()
    return dict(n=n, pb_neto=m, pb_bruto=float(bruto.mean()), t=t, p_unilateral=float(0.5 * math.erfc(t / math.sqrt(2))), MDE_pb=2.49 * se,
                p_vs_placebo_signo=float((perm >= m).mean()), pendiente=b, t_pendiente=b / se_b, meses_pos=float((mes > 0).mean()),
                serie={str(k): float(v) for k, v in mes.items()})


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--bloque", required=True); ap.add_argument("--pruebas", default=""); a = ap.parse_args()
    res = {}
    for sym in ("NQ", "ES"):
        T = tabla(sym)
        for e, e2 in (("E1", False), ("E2", True)):
            k = f"FF1-{sym}-{e}"
            if a.pruebas and k not in a.pruebas.split(","): continue
            res[k] = medir(T, a.bloque, e2); print(k, {x: round(v, 4) for x, v in res[k].items() if x != "serie"}, flush=True)
    (OUT / f"RESULTADO_FF1_{a.bloque}.json").write_text(json.dumps(res, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
