"""Grilla de la regla. Uso: grilla.py <tabla de regla.py>."""
# K68: no aplica — usa el panel ya ajustado.
import sys
import numpy as np, pandas as pd
import fenomeno as E
if __name__ == "__main__":
    pd.set_option("display.width", 230); pd.set_option("display.max_rows", 200); Q = pd.read_parquet(sys.argv[1]); Q = Q[Q.trab.notna() & Q.mov.notna()]; Q["im"] = Q.dia // 10000 % 2 == 1; Q["h"] = (Q.hora + 19) % 24; T = {a: Q[Q.sym == a] for a in Q.sym.unique()}; d = lambda x, c="neto": x.groupby("dia")[c].mean(); C14 = E.FUT; R = []
    # el promedio de seis lugares no reparte parejo: se corta por su propio lugar dentro del activo
    Q["tl"] = Q.groupby(["sym", "h"]).trab.rank(pct=True)
    for g, l in E.GR.items():
        S = Q[Q.sym.isin(l)]; c = "bruto" if g.startswith("div") else "neto"
        for h in range(0, 9):
            for a in (.2, .33, .5):
                for b in (.33, .5, .67):
                    M = S[(S.h == h) & (S.mov >= b)]; x = M[M.tl <= a]; r = M[M.tl > .5]
                    for zo in (0, 1):
                        z = x if not zo else x[x.zona >= .5]; w = d(z, c); R.append(dict(grupo=g, hora=h, trab=a, mov=b, zona=zo, ops=len(z), bruto=z.bruto.mean(), neto=z[c].mean(), t=E.t(w), impar=z[c][z.im].mean(), par=z[c][~z.im].mean(), destrabado=r.bruto.mean()))
    R = pd.DataFrame(R); R.round(4).to_csv(E.AQ / "GRILLA.csv", index=False); print("Promedio de las 81 y cuántas ganan"); print(R.groupby(["grupo", "zona"]).agg(bruto=("bruto", "mean"), destrabado=("destrabado", "mean"), neto=("neto", "mean"), t=("t", "median"), t_max=("t", "max"), impar=("impar", "mean"), par=("par", "mean"), a_favor=("neto", lambda x: (x > 0).mean())).round(3).to_string())
    for k in ("hora", "trab", "mov"): print(R[R.grupo.str.startswith("14")].groupby(["zona", k])[["ops", "bruto", "destrabado", "neto", "t", "impar", "par"]].mean().round(3).to_string())
    x = Q[(Q.mov >= .5) & (Q.tl <= .33) & Q.h.between(0, 8)]; r = Q[(Q.mov >= .5) & (Q.tl > .5) & Q.h.between(0, 8)]; print("Por activo, promedio 00 a 08, trabado 33 %, movimiento 50 %"); print(pd.DataFrame(dict(bruto=x.groupby("sym").bruto.mean(), destrabado=r.groupby("sym").bruto.mean(), neto=x.groupby("sym").neto.mean(), t=x.groupby("sym").apply(lambda z: E.t(d(z, "bruto")), include_groups=False), impar=x[x.im].groupby("sym").neto.mean(), par=x[~x.im].groupby("sym").neto.mean(), dias=x.groupby("sym").dia.nunique())).round(3).to_string())
