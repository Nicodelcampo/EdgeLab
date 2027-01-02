"""Lectura única de H|GC/HG|converge|5 en años impares, con el panel corregido."""
from probar import *

if __name__ == "__main__":
    k, F, G, C = "H|GC/HG|converge|5", [], fut("GC"), fut("HG")
    for t in (0, 1):
        a = razon(G, C, 5, 1, t).dropna()
        for n, d in (("pares", par(a)), ("IMPARES", impar(a))):
            F.append(dict(fila(f"{n}, tarde {t}", d), t_mes=mes(d), meses=d.ses.floordiv(100).nunique())); F.append(dict(fila(f"{n}, tarde {t}, costo de hoy", con_hoy(k, d)), t_mes=mes(con_hoy(k, d))))
    d = impar(razon(G, C, 5, 1)); F.append(fila("IMPARES a favor del oro", d[d.lado > 0])); F.append(fila("IMPARES a favor del cobre", d[d.lado < 0]))
    z = azar(k, d, np.random.default_rng(2), 1000); print("lado al azar, p", (z[:, 1] >= fila("", d)["t"]).mean())
    F = pd.DataFrame(F); F.to_csv(AQUI / "PRUEBA_ORO_COBRE.csv", index=False); print(F.to_string(index=False))
