"""K68: ajusta — mismas matrices que medir.py. Prueba de futuro: altera todo desde las 10:00 en sesiones muy separadas; las operaciones de esas sesiones con entrada hasta las 10:00 no pueden cambiar. Uso: control.py MATRICES DESPLAZAMIENTO"""
import sys
from pathlib import Path
import numpy as np
AQ = Path(__file__).resolve().parent; sys.path[:0] = [str(AQ)]
import golpes as G, medir as Y
B = G.B; J = 600 - B.M0


def armar(d, fs=None):
    D = {}
    for s in B.TODOS:
        M = B.Mkt(s, d)
        if fs is not None:
            r = np.random.default_rng(5); i = np.flatnonzero(np.isin(M.ses, fs))
            for k in "OHLCFV": z = np.array(getattr(M, k)); z[i, J:] += (r.normal(0, .3, (len(i), z.shape[1] - J)) * M.u[i, None]).astype(z.dtype) if k != "V" else 5000; setattr(M, k, z)
        D[s] = Y.Dia(M, *G.detectar(M))
    return D


if __name__ == "__main__":
    d, a = Path(sys.argv[1]), int(sys.argv[2]); T = Y.operar(*(lambda D: (D, Y.senales(D)))(armar(d))); ses = np.load(d / "ES_s.npz")["ses"]; con = np.isin(ses, T[T.ent <= 600].fecha); fs, k = [], a
    while k < len(ses):                                    # más de 310 sesiones entre alteradas: el umbral usa 250 máximos, cada uno con 60 sesiones de pasado
        r = np.flatnonzero(con[k:]);
        if not len(r): break
        fs.append(ses[k + r[0]]); k += r[0] + 330
    U = Y.operar(*(lambda D: (D, Y.senales(D)))(armar(d, fs))); h = lambda A: set(map(tuple, A[A.fecha.isin(fs) & (A.ent <= 600)][["regla", "clase", "sym", "fecha", "lado", "ent"]].to_numpy())); j = lambda A: len(A[A.fecha.isin(fs) & (A.ent > 600)])
    print("sesiones", len(fs), "operaciones revisadas", len(h(T)), "distintas", len(h(T) ^ h(U)), sorted(h(T) ^ h(U))[:4], "| después de las 10:00, sin y con cambio:", j(T), j(U))
