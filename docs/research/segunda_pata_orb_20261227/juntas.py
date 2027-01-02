"""Segunda vuelta, decidida después de ver CUENTA.csv: las patas que pasaron el criterio, juntas, y RUPTURA_PREVIA con ORB, sola o en su lugar. Uso: juntas.py → JUNTAS.csv

K68: excluye — hereda las operaciones de `medir.py`."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

DIR = Path(__file__).resolve().parent; sys.path.insert(0, str(DIR)); import medir as Q  # noqa: E402

CHICAS = ("TERCER_VIERNES", "TESTIMONIO", "BCE_SIGUE")


def main() -> None:
    d, _ = Q.CU.dias(); d = d[d.index >= Q.DESDE]; dias = d.index.to_numpy(); op = d.R.notna().to_numpy(); media = d.R.mean(); d = d.fillna(0.0); base = (d.R * d.usd).to_numpy(); P, T = Q.patas(dias); out = []
    combos = {"ORB": (1, {}), "ORB + tercer viernes": (1, {"TERCER_VIERNES": 1}), "ORB + las tres chicas": (1, dict.fromkeys(CHICAS, 1)), "ORB + previa": (1, {"RUPTURA_PREVIA": 1}), "previa": (0, {"RUPTURA_PREVIA": 1}), "2 de previa": (0, {"RUPTURA_PREVIA": 2}), "previa + las tres chicas": (0, {"RUPTURA_PREVIA": 1} | dict.fromkeys(CHICAS, 1)), "ORB + previa + las tres chicas": (1, {"RUPTURA_PREVIA": 1} | dict.fromkeys(CHICAS, 1)), "2 de ORB": (2, {})}
    for sem in (5, 77):
        g = np.random.default_rng(sem); n = len(dias); J = ((g.integers(0, n, (Q.N, Q.H // Q.BL + 1))[:, :, None] + np.arange(Q.BL)) % n).reshape(Q.N, -1)[:, :Q.H]
        # nivel: (ORB en R por día, fracción de lo que RUPTURA_PREVIA da en DESC, fracción de lo conservado en las chicas)
        for nom, (a, b, c) in {"fuera de DESC, toda la historia": (.137, float(T.conserva["RUPTURA_PREVIA"]), 1.0), "2025-2026": (.092, .1664 / .3274, .5), "2025-2026, chicas en cero": (.092, .1664 / .3274, 0.0), "2025-2026 fuera de DESC": (.021, .021 / .1598, .5), "sin ventaja": (0.0, 0.0, 0.0)}.items():
            for k, (no, L) in combos.items():
                c0 = np.where(op, base[op].mean() * (1 - a / media) + 2.0 * d.ops, 0.0); p = (base - c0) * no; l = np.minimum((d.lo * d.usd).to_numpy() - c0, 0) * no
                for i, m in L.items():
                    v = P[i]; q = v.p.notna().to_numpy(); t = T.usd_op_desc[i] * b - 2.0 if i == "RUPTURA_PREVIA" else T.usd_op[i] * c; s = np.where(q, t * v.n[q].mean() - v.p[q].mean(), 0.0); p = p + (v.p.fillna(0.0).to_numpy() + s) * m; l = l + np.minimum(v.lo.fillna(0.0).to_numpy() + s, 0) * m
                R = Q.correr(p, l, J); x = R[:, 1]; out.append(dict(semilla=sem, nivel=nom, cuenta=k, neto12=x.mean(), mediana12=np.median(x), pierde=(x < 0).mean(), cobra=(R[:, 7] >= 0).mean(), quemadas=R[:, 4].mean(), usd_mes_mercado=p.mean() * 21, desvio_dia=p.std()))
    C = pd.DataFrame(out); C.round(3).to_csv(DIR / "JUNTAS.csv", index=False, lineterminator="\n"); print(C.pivot_table(index=["nivel", "cuenta"], columns="semilla", values=["neto12", "pierde", "mediana12"], sort=False).round(2).to_string())


if __name__ == "__main__": main()
