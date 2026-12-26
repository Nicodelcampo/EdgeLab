"""Única lectura de los años pares y de los mercados guardados para las cuatro nominadas."""
import warnings; warnings.filterwarnings("ignore")
from R2_vuelta2 import *
from R2_a_f_g import noche, IND

PAR = lambda d: d[~IMPAR(d.ses)]; N = dict(rv=1.25, mov=.5, cmax=.04)


def muestra(nombre, d, T, dobla=True):
    r = med(d, nombre); r["mes"] = round(len(d) / max(1, d.ses.floordiv(100).nunique()), 1); r["desde2017"] = round((d.g - d.c)[d.ses > 20170000].mean(), 4); r["costo_x1.5"] = round((d.g - 1.5 * d.c).mean(), 4); T.append(r)


def por_sym(n, d): print(n, d.assign(n=d.g - d.c).groupby("sym").agg(n=("n", "mean"), ops=("n", "size")).round(3).T.to_string(), sep="\n")


if __name__ == "__main__":
    T = []; D = PAR(d2(**N)); muestra("D pares", D, T); muestra("D pares, 1 min tarde", PAR(d2(**N, atraso=1)), T); muestra("D placebo volumen normal", PAR(d2(**{**N, "rv": .7, "rvmax": 1.1})), T)
    A = PAR(pd.concat([noche(s, "vol 20%", -330, 565) for s in IND])); muestra("A pares", A, T); muestra("A pares, 1 min tarde", PAR(pd.concat([noche(s, "vol 20%", -330, 565, 1) for s in IND])), T)
    muestra("A placebo todas las noches", PAR(pd.concat([noche(s, "todas", -330, 565) for s in IND])), T); muestra("A en EMD, todos los años", noche("EMD", "vol 20%", -330, 565), T); muestra("A placebo EMD todas", noche("EMD", "todas", -330, 565), T)
    E = PAR(pd.concat([limite(s, -355, -240, .2, 120) for s in ELIGE_E])); muestra("E pares", E, T); muestra("E pares, a mercado al minuto", PAR(pd.concat([limite(s, -355, -240, .2, 120, True) for s in ELIGE_E])), T)
    muestra("E pares sin HG", E[E.sym != "HG"], T); muestra("E placebo 09:30", PAR(pd.concat([limite(s, 570, 660, .2, 805) for s in ELIGE_E])), T)
    k = "1a hora>0.2 con el salto"; C = PAR(pd.concat([reglas_c(local(s))[k] for s in ("DAX", "CAC", "NIK")])); G = pd.concat([reglas_c(local(s))[k] for s in ("FTSE", "ASX")])
    muestra("C pares", C, T); muestra("C FTSE y ASX", G, T); muestra("C 1 min tarde (pares + guardados)", pd.concat([PAR(pd.concat([reglas_c(local(s), 1)[k] for s in ("DAX", "CAC", "NIK")])), *[reglas_c(local(s), 1)[k] for s in ("FTSE", "ASX")]]), T)
    print(pd.DataFrame(T).to_string(index=False)); pd.DataFrame(T).to_csv("R2_RESERVA.csv", index=False)
    por_sym("D", D); por_sym("A", A); por_sym("E", E); por_sym("C", pd.concat([C, G]))
