"""K68: sin futuros. Las dos tesis que mejor salieron, con sus vecinas y sus controles. Entrada 09:35 del día siguiente; cobertura con SPY real. Uso: pistas.py PANEL.npz"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
AQUI = Path(__file__).parent; sys.path[:0] = [str(AQUI), str(AQUI.parent / "bnf_desviacion_20261227")]
import acciones as A, vida as V
from tesis import medir
def main():
    S = A.Panel(sys.argv[1]); R = S.R; MR = S.MR; spy = {p: R[p][:, list(S.nom).index("SPY")] for p in (1, 3)}; UF, UC = np.nonzero(S.uni); T = S.tramo; c = S.c; a = A.corre(c[::-1], 1)[::-1]; a[np.r_[True, T[1:] != T[:-1]]] = np.nan; r1 = c / a - 1; r20 = np.expm1(V.rodar(np.log1p(r1), 20, T)); h10, h15 = S.hund[-.1][UF], S.hund[-.15][UF]; r1, r20, dev, z, dvp, cc = (x[UF, UC] for x in (r1, r20, S.dev, S.z, S.dvp, S.c)); sem = ((pd.to_datetime(pd.Series(S.dias).astype(str)) - pd.Timestamp("2003-01-06")).dt.days // 7).to_numpy(); an = S.dias // 10000; F = []
    RR = {p: np.clip(R[p][UF, UC], -.5, .5) for p in (1, 3)}
    def fila(grupo, nombre, m, sg, p, costo=20, minimo=1):
        q = m & np.isfinite(RR[p]); f, v = UF[q], RR[p][q]; n = np.bincount(f, minlength=len(S.dias)); d = n >= minimo; x = np.divide(np.bincount(f, v, len(S.dias)), n, out=np.zeros(len(n)), where=n > 0)
        if d.sum() < 40: return
        cub = sg * (x - spy[p]) * 1e4 - costo - 2; solo = sg * x * 1e4 - costo; d &= np.isfinite(cub); k = medir(cub[d], sem[d], an[d]); k["dias_mes_2018"] /= pd.Series(S.dias[(S.dias >= 20180101) & S.desc] // 100).nunique(); F.append(dict(grupo=grupo, regla=nombre, plazo=p, ops=int(n[d].sum()), por_dia=n[d].mean(), **k, sin_cubrir=solo[d].mean(), desvio=cub[d].std(), contra_acciones=(sg * (x - MR[p]) * 1e4 - costo)[d].mean()))
    base = (dev < 0) & (r1 >= .03) & (r20 < -.15) & (h10 < .05)
    for p in (1, 3):
        fila("rebote", "base: sube 3 %, cayó 15 % en 20, menos de 5 % hundidas", base, -1, p)
        for u in (.0, .02, .05, .08): fila("rebote", f"sube {u:.0%}", (dev < 0) & (r1 >= u) & (r20 < -.15) & (h10 < .05), -1, p)
        for u in (-.05, -.10, -.20, -.30): fila("rebote", f"cayó {-u:.0%} en 20", (dev < 0) & (r1 >= .03) & (r20 < u) & (h10 < .05), -1, p)
        for u in (.02, .03, .08, 1): fila("rebote", f"menos de {u:.0%} hundidas", (dev < 0) & (r1 >= .03) & (r20 < -.15) & (h10 < u), -1, p)
        fila("rebote", "muchas hundidas (más de 10 %)", (dev < 0) & (r1 >= .03) & (r20 < -.15) & (h10 > .1), -1, p)
        fila("rebote", "control: misma caída, ese día no sube ni baja 3 %", (dev < 0) & (abs(r1) < .03) & (r20 < -.15) & (h10 < .05), -1, p); fila("rebote", "control: misma caída, ese día baja 3 %", (dev < 0) & (r1 <= -.03) & (r20 < -.15) & (h10 < .05), -1, p); fila("rebote", "control: sube 3 % sin haber caído", (r1 >= .03) & (r20 > 0) & (h10 < .05), -1, p)
        for u in (3e7, 1e8): fila("rebote", f"sólo más de {u / 1e6:.0f} millones por día", base & (dvp > u), -1, p)
        fila("rebote", "precio mayor a 15", base & (cc > 15), -1, p); fila("rebote", "costo 35 pb", base, -1, p, 35); fila("rebote", "días con 3 o más", base, -1, p, 20, 3)
        for u in (-2, -2.5, -3, -3.5, -4):
            for q in (.05, .10, .20): fila("venta obligada", f"z {u}, más de {q:.0%} hundidas 15 %", (z <= u) & (h15 > q), 1, p)
        fila("venta obligada", "control: z entre -2 y 0, más de 10 % hundidas", (z > -2) & (z < 0) & (h15 > .1), 1, p); fila("venta obligada", "control: z -3, menos de 5 % hundidas", (z <= -3) & (h15 < .05), 1, p); fila("venta obligada", "z -3, más de 10 %, más de 30 millones", (z <= -3) & (h15 > .1) & (dvp > 3e7), 1, p); fila("venta obligada", "z -3, más de 10 %, costo 35 pb", (z <= -3) & (h15 > .1), 1, p, 35)
    F = pd.DataFrame(F); F.to_csv(AQUI / "PISTAS.csv", index=False, float_format="%.2f"); pd.set_option("display.width", 260); pd.set_option("display.max_colwidth", 60); print(F.round(1).to_string())
    for g, m, sg in (("rebote", base, -1), ("venta obligada", (z <= -3) & (h15 > .1), 1)):
        q = m & np.isfinite(RR[1]); e = sg * (RR[1][q] - spy[1][UF[q]]) * 1e4 - 22; print(g, "por año", pd.Series(e).groupby(an[UF[q]]).agg(["size", "mean"]).round(0).T.to_string()); t = pd.Series(e).groupby(S.nom[UC[q]]).sum().sort_values(); print("acciones distintas", len(t), "suma", round(t.sum()), "peores y mejores", t.head(3).round(0).to_dict(), t.tail(5).round(0).to_dict())
if __name__ == "__main__": main()
