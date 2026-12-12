"""Corre el protocolo de control de Nullius contra la cadena estándar en el banco de señales plantadas (2026-12-11).

Pre-registro: docs/research/evaluador_nullius_banco_20261211/PREREGISTRO.md. Necesita `edgelab/discovery/banco_plantado.py` (PR 210).

  python tools/nullius_banco.py salida_dir [--familias ...] [--r0 200 --r1 100 --B 10000 --procesos 4]

Escribe salida_dir/filas.csv (una fila por familia, mundo, protocolo, efecto y réplica), resumen.csv, decision.json, e imprime
`RESULTADO_JSON {...}` al final.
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
_PANELES: dict = {}


def _panel(modulo):
    from edgelab.discovery import banco_plantado as BP, control_nullius as CN
    if modulo not in _PANELES:
        T = CN.cargar_tabla_desc_estricta(modulo)
        _PANELES[modulo] = BP.panel_desde_tabla(modulo, T)
    return _PANELES[modulo]


def _trabajo(args):
    modulo, mundo, ef, reps, B = args
    from edgelab.discovery import control_nullius as CN
    t0 = time.time()
    D = CN.correr(_panel(modulo), [ef], reps, mundo=mundo, B=B)
    print(f"{modulo.split('.')[-1]} {mundo} {ef} {reps} reps {time.time() - t0:.0f}s", flush=True)
    return D


def decision(D: pd.DataFrame) -> dict:
    """Aplica la regla pre-registrada. Todo con las familias juntas y pareado por mundo."""
    from edgelab.discovery import control_nullius as CN
    dp = CN.diferencia_pareada
    pot = {f"{a}-{b}": dp(D, a, b, "realista", 0.10, "detecto")
           for a, b in (("N", "E"), ("N", "E0"), ("N_ctrl", "E0"), ("E0_np", "E0"), ("N_rec", "N_ctrl"), ("E0", "E"))}
    fal = {f"{a}-{b}@{m}": dp(D, a, b, m, 0.0, "algun_falso")
           for m in ("neto_cero", "realista") for a, b in (("N", "E"), ("N", "E0"), ("N_ctrl", "E0"), ("E0_np", "E0"),
                                                           ("N_rec", "N_ctrl"))}
    R = CN.resumir(D)
    fdr = R[(R.mundo == "realista") & (R.efecto == 0.10)].set_index("protocolo").fdr.to_dict()

    def gana(a, b):
        p = pot[f"{a}-{b}"]
        sin_falsos = all(fal[f"{a}-{b}@{m}"]["dif"] <= 0 and fal[f"{a}-{b}@{m}"]["hi"] <= 0.01 for m in ("neto_cero", "realista"))
        fdr_ok = (fdr.get(a, np.nan) <= fdr.get(b, np.nan) + 0.05) if np.isfinite(fdr.get(a, np.nan)) else True
        return dict(detecta_mas=p["lo"] > 0, sin_subir_falsos=sin_falsos, fdr_ok=bool(fdr_ok),
                    cumple=bool(p["lo"] > 0 and sin_falsos and fdr_ok))

    porfam = (D[(D.mundo == "realista") & (D.efecto == 0.10) & D.protocolo.isin(["N_rec", "N_ctrl"])]
              .groupby(["familia", "protocolo"]).detecto.mean().unstack())
    pierde_rec = int((porfam["N_rec"] < porfam["N_ctrl"]).sum())
    puertas = dict(dpot=pot["E0_np-E0"]["dif"],
                   baja_falsos=all(fal[f"E0_np-E0@{m}"]["dif"] < 0 for m in ("neto_cero", "realista")))
    puertas["adoptar"] = bool(puertas["baja_falsos"] and puertas["dpot"] >= -0.02)
    n_e, n_e0 = gana("N", "E"), gana("N", "E0")
    return dict(
        potencia=pot, falsos=fal, fdr_010=fdr, N_vs_E=n_e, N_vs_E0=n_e0,
        adoptar_N=bool(n_e["cumple"] and n_e0["cumple"]),
        mejora_solo_por_sacar_mde=bool(n_e["cumple"] and not n_e0["cumple"]),
        puertas_nullius=puertas,
        recortada_pierde_en_familias=pierde_rec, vuelve_la_media=bool(pierde_rec >= 3),
        potencia_por_familia_010=porfam.round(3).to_dict())


def decision_dias(D: pd.DataFrame) -> dict:
    """Regla del pre-registro docs/research/evaluador_nullius_dias_20261211/: Z_ctrl (control centrado en cero, por días) se adopta
    sólo si detecta más que E0 a 0,10 R (IC > 0) sin subir los falsos (punto ≤ y cota superior ≤ +0,01 en los dos nulos) y con FDR a
    0,10 R no más de 0,05 sobre E0. Z_rec contra Z_ctrl decide la media recortada; Z contra Z_ctrl, las dos puertas."""
    from edgelab.discovery import control_nullius as CN
    dp = CN.diferencia_pareada
    pares = (("Z_ctrl", "E0"), ("Z_rec", "E0"), ("Z_ctrl", "E"), ("Z_ctrl", "N_ctrl"), ("Z_rec", "Z_ctrl"), ("Z", "Z_ctrl"))
    pot = {f"{a}-{b}": dp(D, a, b, "realista", 0.10, "detecto") for a, b in pares}
    fal = {f"{a}-{b}@{m}": dp(D, a, b, m, 0.0, "algun_falso") for m in ("neto_cero", "realista") for a, b in pares}
    R = CN.resumir(D)
    fdr = R[(R.mundo == "realista") & (R.efecto == 0.10)].set_index("protocolo").fdr.to_dict()

    def gana(a, b):
        p = pot[f"{a}-{b}"]
        sin_falsos = all(fal[f"{a}-{b}@{m}"]["dif"] <= 0 and fal[f"{a}-{b}@{m}"]["hi"] <= 0.01 for m in ("neto_cero", "realista"))
        fa, fb = fdr.get(a, np.nan), fdr.get(b, np.nan)
        fdr_ok = bool(fa <= fb + 0.05) if np.isfinite(fa) and np.isfinite(fb) else True
        return dict(detecta_mas=bool(p["lo"] > 0), sin_subir_falsos=bool(sin_falsos), fdr_ok=fdr_ok,
                    cumple=bool(p["lo"] > 0 and sin_falsos and fdr_ok))

    porfam = (D[(D.mundo == "realista") & (D.efecto == 0.10) & D.protocolo.isin(["Z_rec", "Z_ctrl"])]
              .groupby(["familia", "protocolo"]).detecto.mean().unstack())
    pierde_rec = int((porfam["Z_rec"] < porfam["Z_ctrl"]).sum())
    zc, zr = gana("Z_ctrl", "E0"), gana("Z_rec", "E0")
    puertas = dict(dpot=pot["Z-Z_ctrl"]["dif"], baja_falsos=all(fal[f"Z-Z_ctrl@{m}"]["dif"] < 0 for m in ("neto_cero", "realista")))
    puertas["adoptar"] = bool(puertas["baja_falsos"] and puertas["dpot"] >= -0.02)
    return dict(potencia=pot, falsos=fal, fdr_010=fdr, Z_ctrl_vs_E0=zc, Z_rec_vs_E0=zr,
                adoptar_Z_ctrl=zc["cumple"], adoptar_Z_rec=zr["cumple"], recortada_pierde_en_familias=pierde_rec,
                vuelve_la_media=bool(pierde_rec >= 3), puertas_nullius=puertas, potencia_por_familia_010=porfam.round(3).to_dict())


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("salida")
    ap.add_argument("--familias", nargs="*", default=list(FAMILIAS))
    ap.add_argument("--r0", type=int, default=200)
    ap.add_argument("--r1", type=int, default=100)
    ap.add_argument("--B", type=int, default=10_000)
    ap.add_argument("--procesos", type=int, default=4)
    a = ap.parse_args(argv)
    out = Path(a.salida); out.mkdir(parents=True, exist_ok=True)
    trabajos = []
    for m in a.familias:
        trabajos += [(m, "neto_cero", 0.0, a.r0, a.B), (m, "realista", 0.0, a.r0, a.B)]
        trabajos += [(m, "realista", ef, a.r1, a.B) for ef in EFECTOS]
    t0 = time.time()
    with Pool(a.procesos) as pool:
        partes = pool.map(_trabajo, trabajos, chunksize=1)
    D = pd.concat(partes, ignore_index=True)
    D["familia"] = D.familia.astype(str)
    D.to_csv(out / "filas.csv", index=False)
    from edgelab.discovery import control_nullius as CN
    R = pd.concat([CN.resumir(D).assign(familia="todas")] +
                  [CN.resumir(g).assign(familia=f) for f, g in D.groupby("familia")])
    R.to_csv(out / "resumen.csv", index=False)
    dec = decision(D)
    if "Z_ctrl" in set(D.protocolo):
        dec["dias"] = decision_dias(D)
    dec["segundos"] = round(time.time() - t0)
    (out / "decision.json").write_text(json.dumps(dec, indent=1, default=float), encoding="utf-8")
    print(R[R.familia == "todas"].round(3).to_string())
    print("RESULTADO_JSON " + json.dumps(dec, default=float))


if __name__ == "__main__":
    main()
