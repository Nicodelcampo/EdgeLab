"""Resultados EN VIVO de la fábrica SQX: se llama al terminar cada lote. Reingiere todas las operaciones y reescribe
`docs/research/fabrica_sqx_20261130/VIVO.md` con, por estrategia y SÓLO en meses DESC:
  - operaciones, neto medio por operación y t (real);
  - placebo: semillas disponibles, t medio y percentil del t real dentro de los t placebo de la misma estrategia;
  - viabilidad de ADENDA_V3 (V1 frecuencia, V2 movimiento/fricción).
No selecciona, no arma canasta, no toca REP ni HOLDOUT (eso es `fabrica_sqx.py seleccionar/confirmar`).

  python tools/sqx_vivo.py
"""
from __future__ import annotations

import io
import math
import sys
import time
from contextlib import redirect_stdout
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import fabrica_sqx as F  # noqa: E402

VIVO = F.OUT / "VIVO.md"


def _md(df: pd.DataFrame) -> str:
    """Tabla markdown sin dependencias (pandas.to_markdown exige tabulate)."""
    df = df.reset_index()
    fmt = lambda v: "" if (isinstance(v, float) and v != v) else (f"{v:.3g}" if isinstance(v, float) else str(v))
    filas = ["| " + " | ".join(map(str, df.columns)) + " |", "|" + "---|" * len(df.columns)]
    filas += ["| " + " | ".join(fmt(v) for v in r) + " |" for r in df.itertuples(index=False)]
    return "\n".join(filas)


def _t(x):
    x = x.dropna()
    return x.mean() / (x.std(ddof=1) / math.sqrt(len(x))) if len(x) > 2 and x.std(ddof=1) > 0 else float("nan")


def main():
    with redirect_stdout(io.StringIO()):
        F.ingerir(str(ROOT / "sqx/fabrica"))
    o = pd.read_csv(F.OPS, parse_dates=["salida", "dia"])
    d = o[o.bloque == "DESC"]
    real = d[~d.nulo]
    g = real.groupby("estrategia").agg(familia=("familia", "first"), inst=("instrumento", "first"), estado=("estado", "first"),
                                       ops=("neto", "size"), neto=("neto", "mean"), t=("neto", _t))
    pl = d[d.nulo].groupby(["estrategia", "semilla"]).neto.apply(_t).unstack()
    g["semillas"] = pl.notna().sum(axis=1).reindex(g.index).fillna(0).astype(int)
    g["t_placebo_medio"] = pl.mean(axis=1).reindex(g.index)
    g["pctl_vs_placebo"] = [float((pl.loc[e].dropna() < g.t[e]).mean()) if e in pl.index and pl.loc[e].notna().any() else np.nan for e in g.index]
    try:
        v = F.viabilidad(o[~o.nulo])
        g = g.join(v[["viable", "V1_frecuencia", "V2_mov_friccion"]])
    except Exception as e:                         # la viabilidad no debe tumbar el resumen
        g["viable"] = np.nan; print("viabilidad:", e)
    g = g.round(3).sort_values(["familia", "inst", "estrategia"])
    fam = g.groupby("familia").agg(estrategias=("ops", "size"), viables=("viable", "sum"), t_mediano=("t", "median"),
                                   frac_t_pos=("t", lambda s: (s > 0).mean()), semillas=("semillas", "min"),
                                   pctl_mediano=("pctl_vs_placebo", "median")).round(2)
    txt = [f"# Fábrica SQX — resultados en vivo (sólo DESC)\n",
           f"Estado: VIVO — se regenera al terminar cada lote (`tools/sqx_vivo.py`). Última: {time.strftime('%Y-%m-%d %H:%M')}. "
           "No selecciona ni lee REP/HOLDOUT: la decisión es `fabrica_sqx.py seleccionar` + `confirmar` (ADENDA_V3).\n",
           "- `pctl_vs_placebo`: fracción de semillas placebo de la MISMA estrategia con t menor que el real (0,5 = como el azar).",
           "- Mirar esto no elige nada: la selección es mecánica y está pre-registrada; ningún umbral se cambia por lo que muestre.\n",
           "## Por familia\n", _md(fam), "\n## Por estrategia\n", _md(g)]
    VIVO.write_text("\n".join(txt) + "\n", encoding="utf-8")
    print(f"VIVO.md: {len(g)} estrategias, {int(g.semillas.max()) if len(g) else 0} semillas máx.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
