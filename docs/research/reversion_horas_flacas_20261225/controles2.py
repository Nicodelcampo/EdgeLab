"""Las mismas reglas con el rango medio bien calculado (sólo sesiones previas seguidas, mínimo 10). Sin variantes nuevas."""
from base import *
from prueba import n2, extra
F = []; B = pd.concat([n2(panel(s)) for s in CLASE["indices"]]); M = pd.concat([golpe(panel(s), -355, 115, .2, 120) for s in CLASE["metales"]])
for n, d in (("N2", B), ("N2 compras", B[B.lado > 0]), ("base metales 0,2", M)):
    im = (d.ses // 10000) % 2 == 1
    for c, k in (("todos", im | ~im), ("impares", im), ("pares", ~im), ("2019+", d.ses > 20190101)): F.append(fila(d[k], regla=n, corte=c) | extra(d[k]))
T = pd.DataFrame(F); T.to_csv(AQUI / "T10_RANGO_CORREGIDO.csv", index=False); pd.set_option("display.width", 220); print(T.to_string(index=False))
