"""K68: excluye — la sesión del empalme y la siguiente; las acumuladas van sobre precios sin escalones. Paso 3 de IDEAS.md: seguir de noche o de día la tendencia de la diferencia entre dos mercados, con el costo de las dos patas; sólo DESC. Uso: relativo.py CARPETA_LOCAL"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

AQUI = Path(__file__).resolve().parent; sys.path[:0] = [str(AQUI)]
from piezas import EPOCAS, S, corrimiento, m_t, mercado  # noqa: E402

PARES = (("NQ", "ES"), ("NQ", "YM"), ("RTY", "ES"), ("YM", "ES"), ("NQ", "RTY")); CONTROL = (("GC", "SI"), ("ZB", "ZN"), ("6E", "6B"))


def datos(s):
    M, _, ok, a, c = mercado(s, 20060101); p = pd.Series(M.ultimo(960) - corrimiento(M)); return pd.DataFrame(dict(cambio=(p - p.shift(1)).to_numpy() / a, noche=(M.primera(M.O, 570, 5) - M.primera(M.O, -355, 10)) / a, dia=(M.primera(M.O, 955, 5) - M.primera(M.O, 570, 5)) / a, costo=c, ok=ok, contigua=M.contigua), index=M.ses)


def par(A, B, x, y):
    J = A.join(B, lsuffix="_a", rsuffix="_b", how="inner"); d = (J.cambio_a - J.cambio_b).fillna(0).cumsum(); m = d.rolling(20).mean(); lado = np.where((d > m) & (m > m.shift(6)), 1.0, np.where((d < m) & (m < m.shift(6)), -1.0, 0.0)); J["lado"] = pd.Series(lado, index=J.index).shift(1); J = J[J.ok_a & J.ok_b & J.contigua_a & (J.lado.abs() == 1)]
    return pd.concat([pd.DataFrame(dict(par=f"{x}−{y}", tramo=t, fecha=J.index, lado=J.lado, bruto=J.lado * (J[f"{t}_a"] - J[f"{t}_b"]), costo=J.costo_a + J.costo_b)) for t in ("noche", "dia")]).dropna()


def main(local):
    D = {s: datos(s) for s in {z for p in (*PARES, *CONTROL) for z in p}}; X = pd.concat([par(D[x], D[y], x, y).assign(grupo=g) for g, L in (("índices", PARES), ("control", CONTROL)) for x, y in L], ignore_index=True); X.to_pickle(Path(local) / "RELATIVO.pkl"); F = []
    def fila(n, t, z):
        z = z.groupby("fecha")[["bruto", "costo"]].mean(); f = dict(que=n, tramo=t, n=len(z), bruto=z.bruto.mean(), t=m_t(z.bruto)[1])
        for e, (a, b) in EPOCAS.items():
            q = z[(z.index >= a) & (z.index < b)]
            if len(q) > 40: f |= {f"bruto_{e}": q.bruto.mean(), f"t_{e}": m_t(q.bruto)[1], f"neto_{e}": (q.bruto - q.costo).mean()}
        return f
    for (g, t), z in X.groupby(["grupo", "tramo"]): F.append(fila(f"todos: {g}", t, z)); F += [fila(n, t, w) for n, w in z.groupby("par")]
    F += [fila(f"índices, lado {'a favor del primero' if l > 0 else 'a favor del segundo'}", t, z) for (t, l), z in X[X.grupo == "índices"].groupby(["tramo", "lado"])]; F = pd.DataFrame(F); F.round(4).to_csv(AQUI / "3_RELATIVO.csv", index=False); print(F.round(3).to_string())


if __name__ == "__main__": main(sys.argv[1])
