"""Cortes descriptivos declarados en el pre-registro, sobre las operaciones ya guardadas. No deciden. K68: excluye — ya aplicado en OPS.csv.gz."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

DIR = Path(__file__).resolve().parent; sys.path.insert(0, str(DIR.parents[2]))
from edgelab.sdk import calendario_japon as J  # noqa: E402

YENES = 12_500_000                                  # tamaño del contrato 6J


def corte(d: pd.DataFrame) -> dict[str, float]:
    r = d.R.to_numpy(); return dict(ops=len(r), neto=round(r.mean(), 3), t=round(r.mean() / r.std(ddof=1) * len(r) ** .5, 1), total=round(r.sum(), 1), sin_la_mejor=round(np.sort(r)[:-1].mean(), 3), sin_3_mejores=round(np.sort(r)[:-3].mean(), 3), usd=round((r * d.unidad * .5 * YENES).mean()))


o = pd.read_csv(DIR / "OPS.csv.gz"); o = o[o.clase == "EVENTO"]; f = o.fecha.astype(int); a = f // 10000; q = f.map(J.dias_de_pago(2006, 2026)); R = {}
for b in ("DESC", "REP"):
    z = o.bloque == b; R[b] = corte(o[z]); R |= {f"{b}_{n}": corte(o[z & m]) for n, m in dict(hasta2012=a <= 2012, de2013a2019=(a > 2012) & (a < 2020), desde2020=a >= 2020, dia25=q == "dia", ultimo=q == "ultimo").items()}
R["TODO"] = corte(o); R["TODO_desde2020"] = corte(o[a >= 2020]); R["TODO_sin_2_noches"] = corte(o[~f.isin([20160428, 20160624])]); R["mejor_REP"] = dict(R=round(float(o[f == 20160428].R.iloc[0]), 2))
(DIR / "DESCRIPTIVO.json").write_text(json.dumps(R, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n"); print(json.dumps(R))
