"""Familias 1 y 6 ampliadas: seguir la dirección desde la apertura en las acciones en juego, sin stop corto.
Uso: python -I en_juego.py <tmp> eleccion [salida.csv]. Grilla: hora de entrada, volumen relativo mínimo, fuerza del movimiento (en ATR),
cantidad por día y lado. Placebo: mismas horas y lado, acciones del mismo día con volumen relativo < 1,5 y movimiento igual de fuerte."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from medir import Datos, cargar, fila, t  # noqa: E402

RV = {5: "rv5", 15: "rv15", 30: "rv30"}


def grilla(D, tarde=1):
    d = D.d; F = []
    for te in (5, 15, 30, 60, 90):
        rv = d[RV.get(te, "rv60")]; m0 = D.px(te) - 1; f0 = np.abs(m0) / d["atr"]; r = D.ret(te, 390, tarde); sg = np.sign(m0)
        for lado in (1, -1):
            for mn in (0.0, 0.25, 0.5):
                pl = (rv < 1.5) & (f0 > mn) & (sg == lado)
                con = fila("placebo", D, D.top(f0, pl, 20), r, lado)
                for rmin in (2, 4, 8):
                    for K in (3, 10):
                        s = D.top(rv, (rv >= rmin) & (f0 > mn) & (sg == lado), K)
                        f = fila(f"t{te} {'largo' if lado > 0 else 'corto'} mov>{mn} rv>={rmin} K{K}", D, s, r, lado)
                        if f: F.append({**f, "placebo_ex": con["exceso"] if con else np.nan})
    return pd.DataFrame(F)


if __name__ == "__main__":
    D = Datos(cargar(sys.argv[1], sys.argv[2])); T = grilla(D).round(2)
    if len(sys.argv) > 3: T.to_csv(sys.argv[3], index=False)
    print("variantes", len(T), "positivas en exceso", int((T.exceso > 0).sum()))
    print(T.sort_values("t_e", ascending=False).head(40).to_string(index=False))
