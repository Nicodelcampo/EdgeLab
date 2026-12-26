"""Segunda ronda, paso 3: ¿la fuente es creíble en los años nuevos? Cuenta líquidas y mira precios y volumen, sin mirar retornos de la regla.
Uso: python -I R2_fuente.py <tmp>"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from R2_comun import costo  # noqa: E402
from R2_probar import cargar_pref  # noqa: E402

d = cargar_pref(sys.argv[1], "n_", False); a = d["dia"] // 10000; c = costo(d)[0]; v = ~d["_indice"]; F = []
for y in np.unique(a):
    q = (a == y) & v; n = len(np.unique(d["dia"][a == y])); L = q & (d["dv14"] >= 100e6)
    f = dict(anio=y, dias=n, elegibles=q.sum() / n, m100=L.sum() / n, m300=(q & (d["dv14"] >= 300e6)).sum() / n, senal=(L & (d["rv5"] >= 4)).sum() / n,
             min_faltan=390 - d["n"][L].mean(), costo_liq=np.median(c[L]), atr_pct=100 * np.median(d["atr"][L]), salto_30=int((L & (np.abs(d["gap"]) > 0.3)).sum()))
    for k in ("SPY", "MSFT", "GE", "INTC"):
        z = (a == y) & (d["tk"] == k)
        if z.any(): f[k] = f"{d['base'][z][0]:.1f}/{np.median(d['dv'][z] / d['base'][z]) / 1e6:.0f}M"
    F.append(f)
T = pd.DataFrame(F).round(1); T.to_csv(Path(__file__).resolve().parent / "R2_T0_FUENTE.csv", index=False)
pd.set_option("display.width", 220); print(T.to_string(index=False))
b = [json.loads(x) for x in (Path(sys.argv[1]) / "bitacora_prueba.jsonl").read_text().splitlines()]
print("días incompletos:", {k: n for x in b for k, n in x["incompletos"].items() if k[:6] not in ("202507",)})
