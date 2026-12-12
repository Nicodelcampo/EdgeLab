"""Falsos de F12, P12 y F24 con 1.000 mundos nulos nuevos por familia y nulo (MUESTRA_NULOS, 2026-12-12).
Pre-registro: docs/research/muestra_nulos_20261212/PREREGISTRO.md. Reusa `edgelab/discovery/muestra_confirmacion.py` y el banco.
  python tools/muestra_nulos.py salida_dir [--reps 1000 --trozo 50 --procesos 4]
Escribe salida_dir/filas.csv, resumen.csv, decision.json e imprime `RESULTADO_JSON {...}` al final.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
import warnings
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
warnings.filterwarnings("ignore")

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from tools.muestra_banco import FAMILIAS, _ctx  # noqa: E402

PARES = {"F12": "E0_sinfwd", "P12": "E0", "F24": "E0_sinfwd"}   # alternativa: base pareada
MUNDOS = ("neto_cero", "realista")
COTA = 0.01


def _trabajo(args):
    modulo, mundo, r_ini, r_fin = args
    from edgelab.discovery import muestra_confirmacion as MC
    t0 = time.time()
    D = MC.correr_nulos(_ctx(modulo), r_ini, r_fin, mundo)
    print(f"{modulo.split('.')[-1]} {mundo} {r_ini}-{r_fin} {time.time() - t0:.0f}s", flush=True)
    return D


def _par(D, a, b, mundo, B=4000, seed=20261212):
    """Diferencia pareada de P(algún falso) a − b en `mundo`, con IC 95 % por bootstrap de mundos (todas las familias)."""
    x = D[(D.mundo == mundo) & (D.protocolo == a)].set_index(["familia", "rep"]).falsas.gt(0)
    y = D[(D.mundo == mundo) & (D.protocolo == b)].set_index(["familia", "rep"]).falsas.gt(0)
    d = (x.astype(float) - y.reindex(x.index).astype(float)).to_numpy()
    rng = np.random.default_rng(seed)
    bs = d[rng.integers(0, len(d), (B, len(d)))].mean(1)
    return dict(a=a, b=b, mundo=mundo, n=len(d), tasa_a=float(x.mean()), tasa_b=float(y.mean()), dif=float(d.mean()),
                lo=float(np.quantile(bs, 0.025)), hi=float(np.quantile(bs, 0.975)))


def decision(D: pd.DataFrame) -> dict:
    out = {}
    for a, b in PARES.items():
        f = {m: _par(D, a, b, m) for m in MUNDOS}
        pasa = all(v["dif"] <= 0 and v["hi"] <= COTA for v in f.values())
        out[a] = dict(base=b, falsos=f, pasa_criterio_3=pasa)
    por_fam = (D.assign(algun=D.falsas.gt(0)).groupby(["familia", "mundo", "protocolo"]).algun.mean().round(4)
               .unstack("protocolo").reset_index().to_dict("records"))
    return dict(alternativas=out, adopta_F12=out["F12"]["pasa_criterio_3"], por_familia=por_fam)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("salida")
    ap.add_argument("--familias", nargs="*", default=list(FAMILIAS))
    ap.add_argument("--reps", type=int, default=1000)
    ap.add_argument("--trozo", type=int, default=50)
    ap.add_argument("--procesos", type=int, default=4)
    a = ap.parse_args(argv)
    out = Path(a.salida); out.mkdir(parents=True, exist_ok=True)
    trabajos = [(f, m, i, min(i + a.trozo, a.reps)) for f in a.familias for m in MUNDOS for i in range(0, a.reps, a.trozo)]
    t0 = time.time()
    with Pool(a.procesos) as p:
        D = pd.concat(p.map(_trabajo, trabajos, chunksize=1), ignore_index=True)
    D.to_csv(out / "filas.csv", index=False)
    res = (D.assign(algun_falso=D.falsas.gt(0)).groupby(["familia", "mundo", "protocolo"]).algun_falso.mean().reset_index())
    res.to_csv(out / "resumen.csv", index=False)
    dec = decision(D); dec["segundos"] = round(time.time() - t0)
    (out / "decision.json").write_text(json.dumps(dec, ensure_ascii=False, indent=1), encoding="utf-8")
    print("RESULTADO_JSON " + json.dumps(dec["alternativas"], ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
