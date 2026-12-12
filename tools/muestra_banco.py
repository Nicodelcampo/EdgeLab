"""Corre las cuatro fuentes de muestra para la confirmación contra su base en el banco de señales plantadas (2026-12-12).

Pre-registro: docs/research/muestra_confirmacion_20261212/PREREGISTRO.md. Necesita `edgelab/discovery/banco_plantado.py` (PR 210).

  python tools/muestra_banco.py salida_dir [--familias ...] [--r0 200 --r1 100 --procesos 4]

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

FAMILIAS = ("edgelab.research.reversion_extremos_mc", "edgelab.research.orb_v2_multiclase",
            "edgelab.research.externas_estructurales_a5", "edgelab.research.orb_v3_mecanica")
EFECTOS = (0.05, 0.10, 0.15, 0.25)
# alternativa: (base, (diseño, escenario) principal, (diseño, escenario) de costo o None)
ALTERNATIVAS = {
    "P13": ("E0", ("W1", "constante"), None),
    "P12": ("E0", ("W1", "constante"), None),
    "M_comb": ("E0_exist", ("W3", "parcial"), ("W3", "no_transfiere")),
    "M_solo": ("E0_exist", ("W3", "parcial"), ("W3", "no_transfiere")),
    "H_larga": ("E0_corta", ("W1", "constante"), ("W2", "reciente")),
    "F12": ("E0_sinfwd", ("W1", "constante"), None),
    "F24": ("E0_sinfwd", ("W1", "constante"), None),
    "S6": ("E0_sinfwd", ("W1", "constante"), None),
    "S12": ("E0_sinfwd", ("W1", "constante"), None),
    "S24": ("E0_sinfwd", ("W1", "constante"), None),
}
_CTX: dict = {}


def _ctx(modulo):
    from edgelab.discovery import banco_plantado as BP, control_nullius as CN, muestra_confirmacion as MC
    if modulo not in _CTX:
        T = CN.cargar_tabla_desc_estricta(modulo)
        _CTX[modulo] = MC.Contexto(BP.panel_desde_tabla(modulo, T), T.fuente.to_numpy())
    return _CTX[modulo]


def _trabajo(args):
    modulo, diseno, mundo, escenario, ef, reps = args
    from edgelab.discovery import muestra_confirmacion as MC
    t0 = time.time()
    X = _ctx(modulo)
    if diseno == "W1":
        D = MC.correr_w1(X, [ef], reps, mundo)
    elif diseno == "W2":
        D = MC.correr_w2(X, [ef], reps, mundo)
    else:
        D = MC.correr_w3(X, [ef], reps, escenario, mundo)
    print(f"{modulo.split('.')[-1]} {diseno} {mundo} {escenario} {ef} {reps} reps {time.time() - t0:.0f}s", flush=True)
    return D


def _sub(D, diseno, escenario):
    return D[(D.diseno == diseno) & (D.escenario == escenario)]


def decision(D: pd.DataFrame) -> dict:
    """Regla pre-registrada, las 4 familias juntas, pareado por mundo (familia, réplica), a 0,10 R. Una alternativa se adopta si:
    (1) en su escenario principal detecta más que su base (cota inferior del IC 95 % > 0); (2) si tiene escenario de costo, ahí no
    pierde más de 0,02 (diferencia puntual ≥ −0,02); (3) en los dos nulos no sube P(algún falso) (punto ≤ 0 y cota superior ≤ +0,01);
    (4) FDR no más de 0,05 sobre la base en cada escenario donde se mide. Entre las que cumplen (3) y (4) se ordena por ganancia."""
    from edgelab.discovery import control_nullius as CN
    dp = CN.diferencia_pareada
    nulos = D[(D.diseno == "W1") & (D.efecto == 0.0)]
    out, tabla = {}, {}
    for a, (b, prin, costo) in ALTERNATIVAS.items():
        Dp = _sub(D, *prin)
        g = dp(Dp, a, b, "realista", 0.10, "detecto")
        c = dp(_sub(D, *costo), a, b, "realista", 0.10, "detecto") if costo else None
        fal = {m: dp(nulos, a, b, m, 0.0, "algun_falso") for m in ("neto_cero", "realista")}
        fdr = {}
        for esc in [prin] + ([costo] if costo else []):
            R = CN.resumir(_sub(D, *esc))
            f = R[(R.mundo == "realista") & (R.efecto == 0.10)].set_index("protocolo").fdr
            fdr["/".join(esc)] = dict(alt=float(f.get(a, np.nan)), base=float(f.get(b, np.nan)))
        pot = {k: float(_sub(D, *prin).query("mundo == 'realista' and efecto == 0.10 and protocolo == @k").detecto.mean()) for k in (a, b)}
        r = dict(detecta_mas=bool(g["lo"] > 0), costo_ok=bool(c is None or c["dif"] >= -0.02),
                 sin_subir_falsos=bool(all(v["dif"] <= 0 and v["hi"] <= 0.01 for v in fal.values())),
                 fdr_ok=bool(all(not np.isfinite(v["alt"]) or not np.isfinite(v["base"]) or v["alt"] <= v["base"] + 0.05 for v in fdr.values())))
        r["cumple"] = all(r.values())
        out[a] = dict(base=b, potencia_010=pot, ganancia=g, costo=c, falsos=fal, fdr_010=fdr, regla=r)
    limpias = sorted([a for a, v in out.items() if v["regla"]["sin_subir_falsos"] and v["regla"]["fdr_ok"]],
                     key=lambda a: -out[a]["ganancia"]["dif"])
    for (dis, esc), G in D.groupby(["diseno", "escenario"]):
        R = CN.resumir(G)
        tabla[f"{dis}/{esc}"] = R[R.efecto.isin([0.0, 0.10])].round(4).to_dict("records")
    porfam = {}
    for a, (b, prin, _) in ALTERNATIVAS.items():
        G = _sub(D, *prin)
        G = G[(G.mundo == "realista") & (G.efecto == 0.10) & G.protocolo.isin([a, b])]
        porfam[a] = G.groupby(["familia", "protocolo"]).detecto.mean().unstack().round(3).to_dict()
    return dict(alternativas=out, adoptadas=[a for a, v in out.items() if v["regla"]["cumple"]],
                orden_sin_subir_falsos=limpias, potencia_por_familia_010=porfam, tabla=tabla)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("salida")
    ap.add_argument("--familias", nargs="*", default=list(FAMILIAS))
    ap.add_argument("--r0", type=int, default=200)
    ap.add_argument("--r1", type=int, default=100)
    ap.add_argument("--procesos", type=int, default=4)
    a = ap.parse_args(argv)
    out = Path(a.salida); out.mkdir(parents=True, exist_ok=True)
    from edgelab.discovery import muestra_confirmacion as MC
    trabajos = []
    for m in a.familias:
        trabajos += [(m, "W1", mu, "constante", 0.0, a.r0) for mu in ("neto_cero", "realista")]
        trabajos += [(m, "W3", "realista", e, ef, a.r1) for e in MC.ESC_M for ef in EFECTOS]
        trabajos += [(m, "W1", "realista", "constante", ef, a.r1) for ef in EFECTOS]
        trabajos += [(m, "W2", "realista", "reciente", ef, a.r1) for ef in EFECTOS]
    t0 = time.time()
    with Pool(a.procesos) as pool:
        partes = pool.map(_trabajo, trabajos, chunksize=1)
    D = pd.concat(partes, ignore_index=True)
    D["familia"] = D.familia.astype(str)
    D.to_csv(out / "filas.csv", index=False)
    from edgelab.discovery import control_nullius as CN
    R = pd.concat([CN.resumir(g).assign(familia="todas", diseno=d, escenario=e) for (d, e), g in D.groupby(["diseno", "escenario"])] +
                  [CN.resumir(g).assign(familia=f, diseno=d, escenario=e) for (f, d, e), g in D.groupby(["familia", "diseno", "escenario"])])
    R.to_csv(out / "resumen.csv", index=False)
    dec = decision(D)
    dec["segundos"] = round(time.time() - t0)
    (out / "decision.json").write_text(json.dumps(dec, indent=1, default=float), encoding="utf-8")
    print(R[R.familia == "todas"].round(3).to_string())
    print("RESULTADO_JSON " + json.dumps({k: v for k, v in dec.items() if k != "tabla"}, default=float))


if __name__ == "__main__":
    main()
