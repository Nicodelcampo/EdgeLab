"""K68: no aplica, acciones sin contratos. La alteración es menor a 10 % para no inventar divisiones de acciones, que se conocen antes y se excluyen. Prueba que ninguna regla mira el futuro: altera al azar todo precio desde la hora de entrada de un día (y todos los días siguientes) y exige las mismas acciones y lados ese día.
Uso: control.py CARPETA EVENTOS.pkl"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
AQ = Path(__file__).resolve().parent; sys.path.insert(0, str(AQ))
import medir as M


def caso(arg):
    car, y, m, dia, h, E, SES = arg; real = M.abrir
    def alterado(c, a, b, solo=False):
        z = real(c, a, b, solo); r = np.random.default_rng(dia + h); n = len(z["tk"]); f = lambda x: x * r.uniform(.9, 1.1, x.shape).astype("f4")
        for d, s in enumerate(z["ses"]):
            if s < dia: continue
            z["X"][:, d] = f(z["X"][:, d])
            if not solo: q = M.HORAS >= (h if s == dia else 0); z["O"][:, d, q] = f(z["O"][:, d, q]); q = M.HORAS > (h if s == dia else -1); z["C"][:, d, q] = f(z["C"][:, d, q])
        assert n; return z
    def quien(T): k = T[(T.fecha == dia) & (T.regla.map(ENTRA) == h)]; return set(zip(k.regla, k.clase, k.tk, k.lado))
    a = quien(M.mes((car, y, m, E, SES))); M.abrir = alterado; b = quien(M.mes((car, y, m, E, SES))); M.abrir = real; return y, m, dia, h, len(a), len(a ^ b)


class Entrada(dict):
    def __missing__(s, r): k = r[:2]; return {"13": 360, "14": 0, "17": 270, "18": 330, "20": 389, "21": 389}.get(k, -1 if k in ("15", "16") else 15)


ENTRA = Entrada()


def main():
    car = Path(sys.argv[1]); E, SES = M.eventos(sys.argv[2]); L = []
    for y, m, k in ((2005, 1, 4), (2012, 12, 14), (2018, 6, 10), (2024, 12, 12)):
        s = M.abrir(car, y, m, True)["ses"]; v = [int(x) for x in s if x % 100 >= 1]; vi = [x for x in v if M.pd.Timestamp(str(x)).dayofweek == 4]
        for h in (0, 15, 270, 330, 360, 389): L.append((car, y, m, vi[1] if h in (270, 330) else v[k], h, E, SES))
    with ProcessPoolExecutor(3) as p:
        for r in p.map(caso, L): print("%d-%02d día %d hora %d: %d elegidas, %d distintas" % r)


if __name__ == "__main__": main()
