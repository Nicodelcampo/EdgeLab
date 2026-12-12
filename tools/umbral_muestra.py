"""Umbral de BH ajustado junto con la muestra (UMBRAL_MUESTRA, 2026-12-12): para F12, P12 y F24, el q de BH más alto que deja
P(algún falso) en el nivel de su base con q 0,10 en los dos nulos (mundos de calibración), y con ese q, falsos en mundos nuevos
(verificación) y detección y FDR con efecto plantado.
Pre-registro: docs/research/umbral_muestra_20261212/PREREGISTRO.md. Reusa `edgelab/discovery/muestra_confirmacion.py` y el banco.
  python tools/umbral_muestra.py salida_dir [--procesos 4 --trozo 50]
Escribe salida_dir/candidatas.csv.gz, tasas.csv, decision.json e imprime `RESULTADO_JSON {...}` al final.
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
from tools.muestra_nulos import MUNDOS, PARES  # noqa: E402

Q_BASE = 0.10
Q_GRILLA = (0.10, 0.08, 0.06, 0.05, 0.04, 0.03, 0.02, 0.015, 0.01, 0.005)
COTA = 0.01            # verificación: cota superior del IC de la diferencia de falsos, en los dos nulos
MARGEN_FDR = 0.05      # FDR de la alternativa ≤ FDR de la base + 0,05 en cada efecto
EF_PRINCIPAL = 0.10
# conjunto: (semilla, mundos, efectos con sus repeticiones)
CONJUNTOS = {
    "calibracion": (20261213, MUNDOS, {0.0: 1000}),
    "verificacion": (20261214, MUNDOS, {0.0: 1500}),
    "potencia": (20261213, ("realista",), {0.10: 400, 0.05: 100, 0.15: 100, 0.25: 100}),
}


def _trabajo(args):
    conjunto, modulo, mundo, ef, r_ini, r_fin = args
    from edgelab.discovery import muestra_confirmacion as MC
    t0 = time.time()
    D = MC.correr_umbral(_ctx(modulo), ef, r_ini, r_fin, mundo, seed=CONJUNTOS[conjunto][0])
    D.insert(0, "conjunto", conjunto)
    print(f"{conjunto} {modulo.split('.')[-1]} {mundo} {ef} {r_ini}-{r_fin} {time.time() - t0:.0f}s", flush=True)
    return D


def por_mundo(C: pd.DataFrame, qs=Q_GRILLA) -> pd.DataFrame:
    """Una fila por mundo × arma × q: descubiertas, verdaderas y falsas con BH a ese q (y las puertas)."""
    from edgelab.discovery import banco_plantado as BP
    filas = []
    for k, g in C.groupby(["conjunto", "familia", "mundo", "efecto", "rep", "arma"], sort=False):
        g = g[g.celda >= 0]
        ps = g.p.to_numpy(); ok = g.puertas.to_numpy(); v = g.verdadera.to_numpy()
        for q in qs:
            if len(ps):
                c = BP._bh(ps, q) & ok
                d, t = int(c.sum()), int((c & v).sum())
            else:
                d = t = 0
            filas.append((*k, q, d, t, d - t))
    return pd.DataFrame(filas, columns=["conjunto", "familia", "mundo", "efecto", "rep", "arma", "q", "descubiertas",
                                        "verdaderas", "falsas"])


def _serie(W, conjunto, mundo, ef, arma, q, col):
    s = W[(W.conjunto == conjunto) & (W.mundo == mundo) & (W.efecto == ef) & (W.arma == arma) & np.isclose(W.q, q)]
    return s.set_index(["familia", "rep"])[col]


def _par(x, y, B=4000, seed=20261212):
    d = (x.astype(float) - y.reindex(x.index).astype(float)).to_numpy()
    bs = d[np.random.default_rng(seed).integers(0, len(d), (B, len(d)))].mean(1)
    return dict(n=len(d), a=float(x.mean()), b=float(y.mean()), dif=float(d.mean()), lo=float(np.quantile(bs, 0.025)),
                hi=float(np.quantile(bs, 0.975)))


def decision(W: pd.DataFrame) -> dict:
    W = W.assign(algun_falso=W.falsas.gt(0), detecto=W.verdaderas.gt(0),
                 fdp=W.falsas / W.descubiertas.clip(lower=1))
    out = {}
    for a, b in PARES.items():
        tope = {m: float(_serie(W, "calibracion", m, 0.0, b, Q_BASE, "algun_falso").mean()) for m in MUNDOS}
        curva = {str(q): {m: float(_serie(W, "calibracion", m, 0.0, a, q, "algun_falso").mean()) for m in MUNDOS} for q in Q_GRILLA}
        validos = [q for q in Q_GRILLA if all(curva[str(q)][m] <= tope[m] for m in MUNDOS)]
        if not validos:
            out[a] = dict(base=b, tope=tope, curva=curva, q=None, adopta=False); continue
        q = max(validos)
        verif = {m: _par(_serie(W, "verificacion", m, 0.0, a, q, "algun_falso"),
                         _serie(W, "verificacion", m, 0.0, b, Q_BASE, "algun_falso")) for m in MUNDOS}
        pot = {str(ef): _par(_serie(W, "potencia", "realista", ef, a, q, "detecto"),
                             _serie(W, "potencia", "realista", ef, b, Q_BASE, "detecto")) for ef in CONJUNTOS["potencia"][2]}
        fdr = {str(ef): dict(a=float(_serie(W, "potencia", "realista", ef, a, q, "fdp").mean()),
                             b=float(_serie(W, "potencia", "realista", ef, b, Q_BASE, "fdp").mean()))
               for ef in CONJUNTOS["potencia"][2]}
        pasa_f = all(v["hi"] <= COTA for v in verif.values())
        pasa_p = pot[str(EF_PRINCIPAL)]["lo"] > 0
        pasa_fdr = all(v["a"] <= v["b"] + MARGEN_FDR for v in fdr.values())
        out[a] = dict(base=b, tope=tope, curva=curva, q=q, verificacion=verif, potencia=pot, fdr=fdr, pasa_falsos=pasa_f,
                      pasa_potencia=pasa_p, pasa_fdr=pasa_fdr, adopta=bool(pasa_f and pasa_p and pasa_fdr))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("salida")
    ap.add_argument("--familias", nargs="*", default=list(FAMILIAS))
    ap.add_argument("--trozo", type=int, default=50)
    ap.add_argument("--procesos", type=int, default=4)
    a = ap.parse_args(argv)
    out = Path(a.salida); out.mkdir(parents=True, exist_ok=True)
    trabajos = [(c, f, m, ef, i, min(i + a.trozo, n)) for c, (_, ms, efs) in CONJUNTOS.items() for f in a.familias for m in ms
                for ef, n in efs.items() for i in range(0, n, a.trozo)]
    t0 = time.time()
    with Pool(a.procesos) as p:
        C = pd.concat(p.map(_trabajo, trabajos, chunksize=1), ignore_index=True)
    C.to_csv(out / "candidatas.csv.gz", index=False)
    W = por_mundo(C)
    (W.assign(algun_falso=W.falsas.gt(0), detecto=W.verdaderas.gt(0))
       .groupby(["conjunto", "familia", "mundo", "efecto", "arma", "q"])[["algun_falso", "detecto"]].mean().reset_index()
       .to_csv(out / "tasas.csv", index=False))
    dec = dict(alternativas=decision(W), segundos=round(time.time() - t0))
    (out / "decision.json").write_text(json.dumps(dec, ensure_ascii=False, indent=1), encoding="utf-8")
    print("RESULTADO_JSON " + json.dumps({k: dict(q=v["q"], adopta=v["adopta"]) for k, v in dec["alternativas"].items()},
                                         ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
