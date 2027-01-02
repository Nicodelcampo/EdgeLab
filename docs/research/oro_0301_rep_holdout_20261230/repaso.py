"""K68: excluye — sólo repasa operaciones ya leídas, sin elegir nada. El placebo con el día que quedó vacío completado, y a cuántas pruebas distintas equivalían las nueve horas vecinas de DESC. Uso: repaso.py CARPETA_LOCAL CARPETA_FACTORES_DESC"""
import json
import sys
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

import numpy as np
import pandas as pd

D = Path(__file__).resolve().parent; _s = spec_from_file_location("leer_oro", D / "leer.py"); L = module_from_spec(_s); sys.modules["leer_oro"] = L; _s.loader.exec_module(L); K, Z = L.Z.K, L.Z


def main(local: Path, fac: Path) -> None:
    x = pd.read_pickle(local / "ORO_LECTURA.pkl"); x = x[x.fecha >= 20200101]; vacios = x.al_reves.isna(); x = x.assign(al_reves=x.al_reves.fillna(-x.bruto)); n = x[x.bloque != "DESC"]; S = {}
    for nom, z in (("NUEVOS", n), ("REP", n[n.bloque == "REP"]), ("HOLDOUT", n[n.bloque == "HOLDOUT"]), ("desde_2023", n[n.y >= 2023]), ("DESC", x[x.bloque == "DESC"])): e, p = K.lados_barajados(z.lado, z.bruto, z.al_reves, z.y, np.random.default_rng(12), z.w); S[nom] = dict(sobre_placebo=round(e, 4), p_placebo=round(p, 4))
    R = {}
    for h in L.E.A.HORAS: d = np.load(fac / f"{h[:2]}{h[3:]}.npz"); W = pd.read_pickle(fac / f"{h[:2]}{h[3:]}.pkl"); g = Z.lados(Z.pron(W, d["y"], d["ses"] // 10000)); R[h] = pd.Series(g * d["y"], d["ses"])
    T = pd.DataFrame(R); T = T[T.index >= 20200101]; S |= dict(dias_completados=int(vacios.sum()), horas_vecinas=len(R), pruebas_distintas=round(K.pruebas_distintas(T), 1)); print(json.dumps(S, indent=1)); (D / "REPASO.json").write_text(json.dumps(S, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__": main(Path(sys.argv[1]), Path(sys.argv[2]))
