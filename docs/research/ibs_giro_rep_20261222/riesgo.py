"""Caída máxima diaria por regla y bloque, declarada en el PREREGISTRO. Sólo usa OPS.csv.gz (DESC y REP ya leídos)."""
import json
from pathlib import Path

import pandas as pd

D = Path(__file__).parent; o = pd.read_csv(D / "OPS.csv.gz"); o = o[o.clase == "EVENTO"]; S = {}
for (r, b), x in o.groupby(["regla", "bloque"]):
    d = x.groupby("fecha").R.sum() / 4; c = d.cumsum(); m = d.groupby(d.index // 100).sum()
    S.setdefault(b, {})[r] = dict(R_total=round(float(d.sum()), 2), caida_max=round(float((c.cummax().clip(lower=0) - c).max()), 2), peor_mes=round(float(m.min()), 2), mes_del_peor=int(m.idxmin()), R_total_sin_el_peor=round(float(d.sum() - m.min()), 2))
(D / "RIESGO.json").write_text(json.dumps(S, indent=1) + "\n", encoding="utf-8", newline="\n"); print(json.dumps(S, indent=1))
