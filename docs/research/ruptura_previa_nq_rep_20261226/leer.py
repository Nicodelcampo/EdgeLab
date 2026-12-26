"""RUPTURA_PREVIA en NQ: lectura única de REP desde 2020 con la misma ficha, código y datos sellados de la lectura de HOLDOUT, y la regla entera junta.
Uso: leer.py ensayo (no calcula REP) | leer.py leer (una sola vez).

K68: excluye — igual que regla.py: sesión con cambio de contrato, la siguiente y las que siguen a un hueco."""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

DIR = Path(__file__).resolve().parent; ROOT = DIR.parents[2]; sys.path[:0] = [str(ROOT), str(DIR.parent / "ruptura_previa_nq_holdout_20261226")]
import regla  # noqa: E402
from edgelab.sdk import regla_fija as RF  # noqa: E402

FAMILIA = regla.FAMILIA


def resumen(o: pd.DataFrame, nombre: str) -> dict[str, Any]:
    """Medidas de siempre más concentración, caída e intervalo del neto por operación."""
    x = RF.medir(o.assign(bloque=nombre), "EVENTO", nombre); e = o[o.clase == "EVENTO"].sort_values("fecha"); r = e.R.to_numpy(); s = np.sort(r)[::-1]; q = r.cumsum(); m = e.groupby(e.fecha // 100).R.sum()
    B = r[np.random.default_rng(1).integers(0, len(r), (5000, len(r)))].mean(1); racha = max((len(k) for k in "".join("p" if v <= 0 else "g" for v in r).split("g")), default=0)
    return x | dict(total=round(float(r.sum()), 2), sin_3_mejores=round(float(s[3:].sum()), 2), sin_10_mejores=round(float(s[10:].sum()), 2), peor_caida=round(float((q - np.maximum(np.maximum.accumulate(q), 0)).min()), 2), racha=racha,
                    meses_positivos=round(float((m > 0).mean()), 2), ic90_neto=np.percentile(B, [5, 95]).round(3).tolist())


def juntar(P: dict[str, pd.DataFrame]) -> dict[str, Any]:
    """Los cortes declarados en el pre-registro sobre los bloques disponibles."""
    t = pd.concat(P.values()); f = t.fecha // 10000; fuera = pd.concat([v for k, v in P.items() if k != "DESC"]); return dict(TOTAL=resumen(t, "TOTAL"), FUERA_DE_DESC=resumen(fuera, "FUERA"), D2020_2024=resumen(t[f < 2025], "ANTES"), D2025_2026=resumen(t[f >= 2025], "RECIENTE"), FUERA_2025_2026=resumen(fuera[fuera.fecha // 10000 >= 2025], "FUERA"))


def main(modo: str) -> None:
    regla.sellos(); P = {b: regla.operaciones(b) for b in ("DESC", "HOLDOUT")}
    if modo == "ensayo": print(json.dumps({k: [v["ops"], v["neto"], v["total"], v["racha"], v["ic90_neto"]] for k, v in juntar(P).items()})); return
    if modo != "leer": raise SystemExit(__doc__)
    from edgelab.funnel.libro_lord import LibroLord
    if (DIR / "RESULTADO.json").exists(): raise SystemExit("ya se leyó: la lectura de REP es una sola")
    if not RF._esta_en_registro_global(DIR / "PREREGISTRO.md", ROOT): raise SystemExit("K51: la campaña no está contada")
    L = LibroLord(); L.reservar(FAMILIA, DIR.name); P = {"DESC": P["DESC"], "REP": regla.operaciones("REP"), "HOLDOUT": P["HOLDOUT"]}; R: dict[str, Any] = {k: resumen(v, k) for k, v in P.items()}; x = R["REP"]
    x["lectura"] = "EN_CONTRA" if x["neto"] <= 0 else "A_FAVOR" if x["p"] <= 0.05 and x["neto_adverso"] > 0 else "NO_CONCLUYE"
    R |= juntar(P); R["lord"] = L.resolver(FAMILIA, DIR.name, [("RUPTURA_PREVIA", x["p"])]); e = P["REP"][P["REP"].clase == "EVENTO"]; R["REP"]["mensual"] = {str(k): round(float(v), 2) for k, v in e.groupby(e.fecha // 100).R.sum().items()}
    e.round(6).to_csv(DIR / "OPS_LECTURA.csv.gz", index=False, compression={"method": "gzip", "mtime": 0})
    (DIR / "RESULTADO.json").write_text(json.dumps(R, indent=1, ensure_ascii=False, default=float) + "\n", encoding="utf-8", newline="\n"); print(json.dumps(R, ensure_ascii=False, default=float))


if __name__ == "__main__": main(sys.argv[1] if len(sys.argv) > 1 else "")
