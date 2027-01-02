"""Altera el futuro de sesiones sueltas: los hechos y condiciones de esas sesiones no pueden moverse. Uso: control.py <matrices>."""
# K68: ajusta — mismas matrices; sólo prueba que no entre el futuro.
import sys
from pathlib import Path
import numpy as np
AQ = Path(__file__).resolve().parent; sys.path.insert(0, str(AQ))
import matriz as MA
U, d = MA.U, Path(sys.argv[1]); real = U.cargar; t = "/dev/shm/ctl.npz"; MA.armar(d, t); A = dict(np.load(t)); fs = real(d)["ES"].ses[320::1300]; n = mal = 0
for q, m in enumerate(MA.HORAS):
    def malo(p, m=m):
        D = real(p)
        for M in D.values():
            i = np.flatnonzero(np.isin(M.ses, fs))
            for k in "OHLCVF": z = np.array(getattr(M, k)); z[i, m - MA.B.M0:] *= 1.2 if k != "V" else 7; setattr(M, k, z)
        return D
    U.cargar = malo; MA.armar(d, t); E = dict(np.load(t)); llave = lambda Z: Z["fecha"] * 1000 + Z["sym"] * 10 + Z["hora"]; ka, kb = llave(A), llave(E); c, i, j = np.intersect1d(ka, kb, return_indices=True); s = np.isin(A["fecha"][i], fs) & (A["hora"][i] == q); i, j = i[s], j[s]
    for v in ("F", "S", "N"): n += A[v][i].size; mal += int((~np.isclose(A[v][i], E[v][j], equal_nan=True)).sum())
print("datos revisados", n, "| cambiados por el futuro", mal); Path(t).unlink()
