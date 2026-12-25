"""Controles de la suma de cajas. Uso: INTA=<temporal> python comprobar.py"""
import numpy as np

import plan as P

if __name__ == "__main__":
    D = P.abre("todo", .5); peor = 0.0
    for cap in P.ARR:                                                                  # 1. la plata cierra: neto = cobrado - gastado si nada va a propio
        for a, m in P.PLANES:
            if a == "P" or "propio" in m: continue
            x = P.corre(D, cap, a, m, rep=1e18); peor = max(peor, np.abs(x[:, 1] - (x[:, 4] - x[:, 5])).max())
    print("1. mayor descuadre USD:", round(peor, 4))
    x = P.corre(D, 1000, "LH", "guardar")
    lu, hy = D["lucid"][0], D["hyro"][0]; tot = np.zeros(lu.shape[1])                    # 2. sin crecer, juntas = Lucid sola + Hyro sola, camino por camino
    for z, n, pr, k in ((lu, 5, 97.6, 1.0), (hy, 3, 129.0, 10000.0)):
        for i in range(len(tot)):
            pas = np.nonzero(z[:, i, 1] > n)[0]; e = pas[0] if len(pas) else 26; tot[i] += z[e, i, 0] * k + z[e, i, 3] * pr - min(z[e, i, 1], n) * pr
    print("2. juntas menos la suma por separado, mayor diferencia USD:", round(np.abs(tot - x[:, 1]).max(), 4))
    y = [np.corrcoef(P.corre(D, 500, "L", "guardar")[:, 1], P.corre(D, 500, b, "guardar")[:, 1])[0, 1].round(2) for b in "HF"]; print("3. correlación del neto a 24 meses de Lucid con Hyro y con FTMO:", y)
    print("4. calibración a mitad, 500 USD (estudio): Lucid 12 m", P.corre(D, 500, "L", "guardar")[:, 0].mean().round(), "(1.164) | Hyro 24 m", P.corre(D, 500, "H", "guardar")[:, 1].mean().round(), "(1.040) | FTMO 24 m", P.corre(D, 500, "F", "guardar")[:, 1].mean().round(), "(3.253, reinvirtiendo)")
    for cap in P.ARR:                                                                  # 5. diferencia pareada entre los dos arranques
        d = P.corre(D, cap, "L", "crecer")[:, 1] - P.corre(D, cap, "LH", "crecer")[:, 1]; print("5.", cap, "Lucid solo menos Lucid+Hyro, crecer, 24 m:", round(d.mean()), "+-", round(d.std() / len(d) ** .5))
