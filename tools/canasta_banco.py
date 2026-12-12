"""Corre el evaluador que agrupa la canasta de mercados contra E0 en el banco de señales plantadas (2026-12-11).

Pre-registro: docs/research/evaluador_canasta_20261211/PREREGISTRO.md. Necesita `edgelab/discovery/banco_plantado.py` (PR 210) y
`edgelab/generador_prior/transferir.py` (PR 205).

  python tools/canasta_banco.py salida_dir [--familias ...] [--r0 200 --r1 100 --procesos 4]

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
EFECTOS = (0.05, 0.07, 0.10, 0.15, 0.25)
NUEVOS = ("J", "J_corr")
_PANELES: dict = {}


def _panel(modulo):
    from edgelab.discovery import banco_plantado as BP, control_nullius as CN
    if modulo not in _PANELES:
        T = CN.cargar_tabla_desc_estricta(modulo)
        _PANELES[modulo] = (BP.panel_desde_tabla(modulo, T), T.fuente.to_numpy())
    return _PANELES[modulo]


def _trabajo(args):
    modulo, mundo, escenario, ef, reps = args
    from edgelab.discovery import evaluador_canasta as EC
    t0 = time.time()
    P, fe = _panel(modulo)
    D = EC.correr(P, fe, [ef], reps, mundo=mundo, escenario=escenario)
    print(f"{modulo.split('.')[-1]} {mundo} {escenario} {ef} {reps} reps {time.time() - t0:.0f}s", flush=True)
    return D


def _sub(D, escenario):
    """Los nulos (efecto 0) son los mismos para todos los escenarios: se suman a cada uno."""
    return D[(D.escenario == escenario) | (D.efecto == 0.0)]


def decision(D: pd.DataFrame) -> dict:
    """Regla pre-registrada. Todo con las 4 familias juntas y pareado por mundo (familia, réplica).
    J (o J_corr) se adopta si: (1) en «parcial» detecta más que E0 a 0,10 R (cota inferior del IC 95 % > 0); (2) en «una_celda» no
    pierde más de 0,02 de potencia a 0,10 R (diferencia puntual ≥ −0,02); (3) en los dos nulos no sube P(algún falso) (punto ≤ 0 y
    cota superior ≤ +0,01); (4) FDR a 0,10 R no más de 0,05 sobre E0 en cada escenario. «canasta» se informa, no decide."""
    from edgelab.discovery import control_nullius as CN
    dp = CN.diferencia_pareada
    escenarios = [e for e in ("una_celda", "parcial", "canasta") if e in set(D.escenario)]
    pares = [(a, b) for a in NUEVOS for b in ("E0", "E0_fecha")] + [("E0_fecha", "E0"), ("J_corr", "J")]
    pot = {e: {f"{a}-{b}": dp(_sub(D, e), a, b, "realista", 0.10, "detecto") for a, b in pares} for e in escenarios}
    fal = {f"{a}-{b}@{m}": dp(D[D.escenario == "una_celda"], a, b, m, 0.0, "algun_falso")
           for m in ("neto_cero", "realista") for a, b in pares}
    fdr, tabla = {}, {}
    for e in escenarios:
        R = CN.resumir(_sub(D, e))
        fdr[e] = R[(R.mundo == "realista") & (R.efecto == 0.10)].set_index("protocolo").fdr.to_dict()
        tabla[e] = R[R.efecto.isin([0.0, 0.10])].round(4).to_dict("records")

    def adopta(a):
        p_par = pot.get("parcial", {}).get(f"{a}-E0")
        p_una = pot["una_celda"][f"{a}-E0"]
        sin_falsos = all(fal[f"{a}-E0@{m}"]["dif"] <= 0 and fal[f"{a}-E0@{m}"]["hi"] <= 0.01 for m in ("neto_cero", "realista"))
        fdr_ok = all(not np.isfinite(fdr[e].get(a, np.nan)) or not np.isfinite(fdr[e].get("E0", np.nan))
                     or fdr[e][a] <= fdr[e]["E0"] + 0.05 for e in escenarios)
        r = dict(detecta_mas_parcial=bool(p_par is not None and p_par["lo"] > 0), no_pierde_una_celda=bool(p_una["dif"] >= -0.02),
                 sin_subir_falsos=bool(sin_falsos), fdr_ok=bool(fdr_ok))
        r["cumple"] = all(r.values())
        return r

    porfam = {e: (_sub(D, e)[(_sub(D, e).mundo == "realista") & (_sub(D, e).efecto == 0.10) & _sub(D, e).protocolo.isin(["E0", "J", "J_corr"])]
                  .groupby(["familia", "protocolo"]).detecto.mean().unstack().round(3).to_dict()) for e in escenarios}
    reglas = {a: adopta(a) for a in NUEVOS}
    return dict(potencia=pot, falsos=fal, fdr_010=fdr, reglas=reglas, adoptar_J=reglas["J"]["cumple"],
                adoptar_J_corr=reglas["J_corr"]["cumple"], potencia_por_familia_010=porfam, tabla=tabla,
                w_mediana=D[D.protocolo.isin(NUEVOS)].groupby(["escenario", "protocolo"]).w_mediana.median().round(3)
                .reset_index().to_dict("records"))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("salida")
    ap.add_argument("--familias", nargs="*", default=list(FAMILIAS))
    ap.add_argument("--r0", type=int, default=200)
    ap.add_argument("--r1", type=int, default=100)
    ap.add_argument("--procesos", type=int, default=4)
    a = ap.parse_args(argv)
    out = Path(a.salida); out.mkdir(parents=True, exist_ok=True)
    trabajos = []
    for m in a.familias:
        trabajos += [(m, "neto_cero", "una_celda", 0.0, a.r0), (m, "realista", "una_celda", 0.0, a.r0)]
        trabajos += [(m, "realista", e, ef, a.r1) for e in ("una_celda", "parcial", "canasta") for ef in EFECTOS]
    t0 = time.time()
    with Pool(a.procesos) as pool:
        partes = pool.map(_trabajo, trabajos, chunksize=1)
    D = pd.concat(partes, ignore_index=True)
    D["familia"] = D.familia.astype(str)
    D.to_csv(out / "filas.csv", index=False)
    from edgelab.discovery import control_nullius as CN
    R = pd.concat([CN.resumir(g).assign(familia="todas", escenario=e) for e, g in
                   ((e, _sub(D, e)) for e in ("una_celda", "parcial", "canasta"))] +
                  [CN.resumir(g2).assign(familia=f, escenario=e) for e in ("una_celda", "parcial", "canasta")
                   for f, g2 in _sub(D, e).groupby("familia")])
    R.to_csv(out / "resumen.csv", index=False)
    dec = decision(D)
    dec["segundos"] = round(time.time() - t0)
    (out / "decision.json").write_text(json.dumps(dec, indent=1, default=float), encoding="utf-8")
    print(R[R.familia == "todas"].round(3).to_string())
    print("RESULTADO_JSON " + json.dumps({k: v for k, v in dec.items() if k != "tabla"}, default=float))


if __name__ == "__main__":
    main()
