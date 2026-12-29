"""K68: no aplica. Mirada posterior a TABLA.csv (elegida DESPUÉS de ver resultados: sólo pista). Espejo de las reglas 12 y 19, y dónde están los efectos 16, 20 y 21. Uso: indagar.py CARPETA -> INDAGAR.csv"""
import sys
from pathlib import Path
import numpy as np, pandas as pd


def main():
    T = pd.read_pickle(Path(sys.argv[1]) / "ops.pkl"); T["r"] = T.regla.str[:3].str.strip(); f = []; t = lambda x: x.mean() / x.std() * len(x) ** .5
    def fila(n, k, g=1):
        d = pd.DataFrame(dict(b=1e4 * g * k.bruto, c=1e4 * k.costo, s=1e4 * g * k.solo, l=1e4 * g * k.tarde)).groupby(k.fecha).mean(); d["n"] = d.b - d.c; y = d.index // 10000; o = np.sort(d.n)
        f.append(dict(que=n, ops=len(k), dias=len(d), bruto=d.b.mean(), t_bruto=t(d.b), costo=d.c.mean(), neto=d.n.mean(), t_neto=t(d.n), antes18=d.n[y < 2018].mean(), desde18=d.n[y >= 2018].mean(), desde20=d.n[y >= 2020].mean(), tarde=(d.l - d.c).mean(), sin10mejores=o[:-10].mean(), anios=f"{(d.n.groupby(y).mean() > 0).sum()}/{y.nunique()}"))
    a = T[T.r == "12"]; fila("12 al revés, fin de trimestre", a[a.clase == 1], -1); fila("12 al revés, otros fines de mes", a[a.clase == 0], -1); fila("12 al revés, todo fin de mes", a, -1); fila("  sólo vender ganadoras", a[a.lado > 0], -1); fila("  sólo comprar perdedoras", a[a.lado < 0], -1)
    a = T[(T.r == "19")]; b = a[a.clase == 1]; fila("19 al revés, desde 2011", b, -1); fila("19 al revés, antes de 2011", a[a.clase == 0], -1); fila("  desde 2011, 200 más operadas", b[b.grande], -1); fila("  desde 2011, el resto", b[~b.grande], -1)
    a = T[(T.r == "16") & (T.clase == 1)]; h = a.groupby("fecha").cumcount(); fila("16 comprar", a[a.lado > 0]); fila("16 vender", a[a.lado < 0]); q = a.costo < 3e-4; fila("16 con costo menor a 3 pb", a[q]); fila("16 con costo de 3 pb o más", a[~q])
    a = T[(T.r == "20") & (T.clase == 1)]; q = a.costo < 3e-4; fila("20 comprar", a[a.lado > 0]); fila("20 vender", a[a.lado < 0]); fila("20 con costo menor a 3 pb", a[q]); fila("20 con costo de 3 pb o más", a[~q])
    a = T[(T.r == "21") & (T.clase == 1)]; m = pd.to_datetime(a.fecha.astype(str)); v = (m.dt.dayofweek == 4) & (m.dt.day.between(15, 21)) & (m.dt.month % 3 == 0); fila("21 terceros viernes", a[v]); fila("21 fin de mes y junio", a[~v])
    R = pd.DataFrame(f).round(2); R.to_csv(Path(__file__).resolve().parent / "INDAGAR.csv", index=False); print(R.to_string(index=False))


if __name__ == "__main__": main()
