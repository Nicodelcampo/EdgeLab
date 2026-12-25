"""Segunda familia: la última media hora se repite (Heston, Korajczyk y Sadka). Largo/corto por lo que cada acción hizo en 15:30-16:00 en
los 14 días previos. Pregunta: ¿los extremos y las grandes dejan más que el costo? Uso: python -I media_hora.py <tmp> eleccion [csv]"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from detalle import linea  # noqa: E402
from medir import Datos, cargar  # noqa: E402


def senal(D, cual):
    d = D.d; a = d["atr"]; h14, h1 = d["hh"][:, 25].astype(float), d["hh"][:, 12].astype(float)
    dia = (1 + d["gap"]) * D.px(360) - 1
    return {"14d": h14, "14d/atr": h14 / a, "14d/atr+ayer": (h14 + 0.15 * h1) / a, "14d/atr-dia": (h14 - 0.01 * dia) / a}[cual]


def canasta(D, cual, dvmin, K, te=360, ts=390, dvmax=np.inf):
    d = D.d; m = (d["dv14"] >= dvmin) & (d["dv14"] < dvmax); s = senal(D, cual)
    a, b = D.top(s, m, K), D.top(-s, m, K)
    return a | b, D.ret(te, ts, 1), np.where(a, 1.0, -1.0)


def main():
    D = Datos(cargar(sys.argv[1], sys.argv[2])); F = []
    for cual in ("14d", "14d/atr", "14d/atr+ayer", "14d/atr-dia"):
        for dv in (30e6, 100e6, 500e6):
            for K in (5, 20, 60): F.append(linea(f"{cual} vol>{dv/1e6:.0f}M K{K}", D, *canasta(D, cual, dv, K)))
    for ts in (375, 385): F.append(linea(f"14d/atr vol>100M K20 sale{ts}", D, *canasta(D, "14d/atr", 100e6, 20, ts=ts)))
    F.append(linea("14d/atr vol>100M K20 entra15:46", D, *canasta(D, "14d/atr", 100e6, 20, te=375)))
    T = pd.DataFrame(F).round(2)
    if len(sys.argv) > 3: T.to_csv(sys.argv[3], index=False)
    pd.set_option("display.width", 260)
    print(T[["var", "ops", "dias", "bruto", "t_e", "mediana", "gana", "ex_10_16", "ex_17_25", "anios_pos", "ex_sin10", "esp2"]].to_string(index=False))


if __name__ == "__main__":
    main()
