"""Piloto de detectores sobre paneles artificiales (plan: docs/research/OPUS_DETECTOR_ADAPTATIVO_V2.md).

Uso:
  python tools/detectores/piloto_adaptativo.py correr <salida.jsonl> [--semilla 20261219] [--escala 1]
  python tools/detectores/piloto_adaptativo.py leer <salida.jsonl>

`correr` sólo guarda, por mundo y detector, columnas elegidas, p y condición de mitades (sin leer ninguna verdad en
el detector). `leer` calibra umbrales en nulos pares y reporta en impares y en las alternativas."""
import argparse
import json
import os
import sys
from pathlib import Path

for k in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ.setdefault(k, "1")
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import numpy as np  # noqa: E402

from edgelab.discovery import detector_adaptativo as A  # noqa: E402
from edgelab.discovery.confirmacion_sintetica import cota  # noqa: E402

DETECTORES = {"R": (0.,), "V1": (.5,), "V2": (0., .5, 1.)}
CASOS = {"nulo": 3000, "compartida": 1000, "par": 1000, "aislada": 1000, "correlacion": 1000, "opuesta": 1000,
         "mal_declarada": 1000, "estres": 1000, "estres_familiar": 1000}
NULOS = ("nulo", "estres", "estres_familiar")


def correr(salida, semilla, escala, sorteos=199, minimo=30):
    with open(salida, "x", encoding="utf8") as fh:
        for ci, (caso, total) in enumerate(CASOS.items()):
            for i in range(int(total * escala)):
                rng = np.random.default_rng([semilla, ci, i])
                M, N, verdad, fam = A.panel_artificial(caso, rng)
                sd = int(rng.integers(2 ** 31))
                fila = dict(caso=caso, i=i, verdad=sorted(verdad))
                for nombre, lams in DETECTORES.items():
                    s = A.detectar_combinado(M, N, fam, lams, sorteos, sd, minimo)
                    fila[nombre] = dict(cols=s["cols"], p=s["p"], ok=s["confirmable"], lam=s["lam"])
                print(json.dumps(fila), file=fh, flush=True)


def _umbral(ps, tasa):
    ps = np.sort(np.asarray(ps))
    mejor = -1.
    for u in np.unique(ps):
        if np.mean(ps <= u) <= tasa:
            mejor = float(u)
    return mejor


def leer(salida, tasas=(.05, .025)):
    filas = [json.loads(x) for x in open(salida, encoding="utf8")]
    por = {}
    for f in filas:
        por.setdefault(f["caso"], []).append(f)
    out = {}
    for tasa in tasas:
        cal = por["nulo"][0::2]
        u = {d: _umbral([f[d]["p"] if f[d]["ok"] else 2. for f in cal], tasa) for d in DETECTORES}
        res = dict(umbrales=u)
        conf = lambda f, d: f[d]["ok"] and f[d]["p"] <= u[d]  # noqa: E731
        hit = lambda f, d: conf(f, d) and len(f[d]["cols"]) == 1 and f[d]["cols"][0] in f["verdad"]  # noqa: E731
        for caso, fs in por.items():
            fs = fs[1::2] if caso == "nulo" else fs
            r = dict(mundos=len(fs))
            for d in DETECTORES:
                if caso in NULOS:
                    r[d] = dict(falsos=int(sum(conf(f, d) for f in fs)))
                else:
                    r[d] = dict(aciertos=int(sum(hit(f, d) for f in fs)),
                                errores=int(sum(conf(f, d) and not hit(f, d) for f in fs)))
            if caso not in NULOS:
                for a, b in (("V2", "R"), ("V2", "V1"), ("V1", "R")):
                    x = int(sum(hit(f, a) and not hit(f, b) for f in fs))
                    y = int(sum(hit(f, b) and not hit(f, a) for f in fs))
                    n = len(fs)
                    r[f"{a}_vs_{b}"] = dict(solo_a=x, solo_b=y, delta=(x - y) / n,
                                            inferior=cota(x, n, .9875, "baja") - cota(y, n, .9875, "alta"),
                                            superior=cota(x, n, .9875, "alta") - cota(y, n, .9875, "baja"))
                r["lam_V2"] = {str(k): int(sum(1 for f in fs if hit(f, "V2") and f["V2"]["lam"] == k))
                               for k in ([0.], [.5], [1.])}
            res[caso] = r
        out[str(tasa)] = res
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("accion", choices=("correr", "leer"))
    ap.add_argument("salida")
    ap.add_argument("--semilla", type=int, default=20261219)
    ap.add_argument("--escala", type=float, default=1.)
    a = ap.parse_args()
    if a.accion == "correr":
        correr(a.salida, a.semilla, a.escala)
    else:
        print(json.dumps(leer(a.salida), indent=1))
