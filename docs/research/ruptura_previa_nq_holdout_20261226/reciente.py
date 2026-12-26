"""Agregado después de la lectura, por pedido de Nico: ¿dejó de ganar desde 2025? Junta DESC y HOLDOUT; REP no se calcula. Descriptivo: no cambia la regla ni la decisión.
K68: excluye — como regla.py."""
import json
from pathlib import Path

import numpy as np
import pandas as pd

import regla

x = pd.concat([regla.operaciones(b) for b in ("DESC", "HOLDOUT")]).sort_values("fecha"); e = x[x.clase == "EVENTO"]; g = np.random.default_rng(1); out = {}


def fila(v: pd.DataFrame, n: pd.DataFrame) -> dict:
    r = v.R.to_numpy(); B = r[g.integers(0, len(r), (5000, len(r)))].mean(1); s = np.sort(r)[::-1]
    return dict(ops=len(r), bruto=round(float(v.bruto.mean()), 3), neto=round(float(r.mean()), 3), total=round(float(r.sum()), 1), ic90=np.percentile(B, [5, 95]).round(3).tolist(), sin_3_mejores=round(float(s[3:].sum()), 1), sin_contexto=round(float(n.R.mean()), 3),
                aciertos=round(float((r > 0).mean()), 3), mejor=round(float(s[0]), 1), costo=round(float(v.costo.mean()), 3), unidad=round(float(v.unidad.mean()), 0))


n = x[x.clase == "NADA"]; T = {str(a): (a * 10000, a * 10000 + 9999) for a in range(2020, 2027)} | {"2020-2024": (20200101, 20241231), "2025-2026": (20250101, 20260930), "desde 2025-03": (20250301, 20260930)}
for k, (a, b) in T.items(): out[k] = fila(e[e.fecha.between(a, b)], n[n.fecha.between(a, b)])
v, w = (e[e.fecha.between(*T[k])].R.to_numpy() for k in ("2020-2024", "2025-2026")); d = [g.choice(v, len(v)).mean() - g.choice(w, len(w)).mean() for _ in range(5000)]
out["antes_menos_reciente"] = dict(diferencia=round(float(v.mean() - w.mean()), 3), ic90=np.percentile(d, [5, 95]).round(3).tolist())
r, m = e[e.fecha < 20250101].R.to_numpy(), len(w); c = np.convolve(e.R.to_numpy(), np.ones(m), "valid"); antes = np.convolve(r, np.ones(m), "valid")
out["tramos_previos_iguales"] = dict(ops=m, peores_o_iguales=round(float((antes <= w.sum()).mean()), 3), azar_peores_o_iguales=round(float(np.mean([g.choice(r, m).sum() <= w.sum() for _ in range(5000)])), 3))
q = e[e.fecha >= 20250101]; out["meses_desde_2025"] = {f"{k[0]} {k[1]}": round(float(z), 1) for k, z in q.groupby([q.fecha // 100, "bloque"]).R.sum().items()}
(Path(__file__).parent / "RECIENTE.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
for k, z in out.items(): print(k, z)
