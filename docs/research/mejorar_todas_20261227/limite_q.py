"""K68: excluye — operaciones de `operaciones.py`. Entrar con orden límite en Q: nivel, llenado, resultado por operación y lo que se pierde. Uso: limite_q.py CARPETA_LOCAL"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parents[1] / "combinaciones_intradia_20261227")]
from medir import CORTE, reglas
from puntaje import condiciones, mercados, panel, t_dia
from edgelab.sdk import senales as S
def main():
    MM = mercados(); P = {s: panel(M) for s, M in MM.items()}
    for n, s, o in reglas(Path(sys.argv[1]), MM):
        if n not in ("Q", "P", "E"): continue
        o = o.reset_index(drop=True); x = condiciones(o, s, MM, P); M = MM[s]; i = P[s]["fila"].reindex(o.fecha).to_numpy().astype(int); a = P[s]["ancho"][i]; y = (o.t_out.dt.hour * 60 + o.t_out.dt.minute).to_numpy(); print(n, "resultado bruto en rangos p5 a p95", x.R.quantile([.05, .25, .5, .75, .95]).round(3).tolist(), "dura", np.median(y - x.m), "min")
        for k in (.02, .03, .05, .08, .12):
            ll = np.zeros(len(o), bool); mal = np.zeros(len(o), bool)
            for q, (r, m, yy, l, e) in enumerate(zip(i, x.m.to_numpy(int), y, x.lado, o.precio)):
                w = slice(m - S.M0, max(min(m + 30, yy - 1) - S.M0, m - S.M0)); z = l * ((M.L if l > 0 else M.H)[r, w] - e); ll[q] = len(z) > 0 and np.nanmin(np.r_[9e9, z]) <= -k * a[q] - .25
            v = x.R + k - x.costoR
            for et, w in (("antes", x.fecha < CORTE), ("ahora", x.fecha >= CORTE)): print(f"  límite {k} {et}: llena {ll[w].mean():.2f} | por operación llena {v[w & ll].mean():+.4f} t {t_dia(v[w & ll], x.fecha[w & ll]):.2f} | la misma sin límite {(x.R - x.costoR)[w & ll].mean():+.4f} | las que no llenan {(x.R - x.costoR)[w & ~ll].mean():+.4f} | por año {v[w & ll].groupby(x.fecha[w & ll] // 10000).mean().gt(0).mean():.2f}")
if __name__ == "__main__": main()
