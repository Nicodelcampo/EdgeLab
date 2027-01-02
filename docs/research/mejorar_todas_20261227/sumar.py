"""K68: excluye — mismas operaciones que `medir.py`. Prueba de fondo de «sumar otra unidad cuando va a favor»: contra una unidad, contra dos desde el inicio y contra sumar a la misma hora sin mirar si gana. Uso: sumar.py CARPETA_LOCAL"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
AQUI = Path(__file__).parent; sys.path[:0] = [str(AQUI), str(AQUI.parent / "combinaciones_intradia_20261227")]
from medir import CORTE, reglas
from puntaje import condiciones, mercados, panel, t_dia
from edgelab.sdk import senales as S
NIVELES = (.08, .15, .25, .35)
def main():
    D = Path(sys.argv[1]); MM = mercados(); P = {s: panel(M) for s, M in MM.items()}; T = []
    for n, s, o in reglas(D, MM):
        if n in ("Q", "P"): continue          # sus salidas quedan a menos de un nivel
        o = o.reset_index(drop=True); x = condiciones(o, s, MM, P); M = MM[s]; i = P[s]["fila"].reindex(o.fecha).to_numpy().astype(int); y = o.t_out.dt.hour.to_numpy() * 60 + o.t_out.dt.minute.to_numpy(); y = np.where(o.fecha != o.sale, -999, np.where(y >= 1080, y - 1440, y)); e = np.where(np.isfinite(o.precio), o.precio, P[s]["C"][i, x.m.to_numpy() - S.M0 - 1]); K = {f"s{k}": np.full(len(x), np.nan) for k in NIVELES}; mt = np.full(len(x), np.nan); it = 1 if n == "ORB_NQ" else 0; Pr = []
        for q, (r, m, yy, l, en, b) in enumerate(zip(i, x.m.to_numpy(int) + it, y, x.lado, e, x.R)):
            m0, y0, a = m - S.M0, yy - S.M0, P[s]["ancho"][r]
            if y0 <= m0: Pr.append(None); continue
            z = l * ((M.H if l > 0 else M.L)[r, m0:y0 - 1] - en) / a; op = l * (M.O[r, m0:y0 - 1] - en) / a; Pr.append(l * (P[s]["C"][r, m0:y0] - en) / a)
            for k in NIVELES:
                t = np.flatnonzero(z >= k)
                if len(t): K[f"s{k}"][q] = b - max(k, np.nan_to_num(op[t[0]], nan=k)); mt[q] = t[0] if k == .15 else mt[q]
        med = np.nanmedian(mt) if np.isfinite(mt).any() else 60; med = int(med); reloj_ = np.array([b - z[med] if z is not None and len(z) > med + 1 else np.nan for z, b in zip(Pr, x.R)]); T.append(x[["fecha", "R", "costoR", "lado"]].assign(regla=n if n[:6] not in ("AFLOJA", "TARDE_") else n.split("_")[0], reloj=reloj_, minutos=mt, mediana=med, **K))
    T = pd.concat(T, ignore_index=True); F = []
    for n in list(T.regla.unique()) + ["TODAS"]:
        for et, w in (("antes", T.fecha < CORTE), ("ahora", T.fecha >= CORTE)):
            x = T[w & ((T.regla == n) | (n == "TODAS"))]
            if len(x) < 60: continue
            c = x.costoR; d = lambda v: v.groupby(x.fecha).sum(); t = lambda v: d(v).mean() / d(v).std() * d(v).size ** .5; caida = lambda v: (d(v).cumsum().cummax() - d(v).cumsum()).max(); u = x.R - c; f = dict(regla=n, etapa=et, ops=len(x), una=u.mean(), t_una=t(u), gan_caida_una=u.sum() / caida(u))
            for k in NIVELES: a = x[f"s{k}"] - c; h = a.notna(); f |= {f"suma_{k}": a.mean(), f"t_{k}": t_dia(a[h], x.fecha[h])}
            a = (x["s0.15"] - c); r = x.reloj - c; f |= dict(entran=a.notna().mean(), min=x.minutos.median(), reloj=r.mean(), t_reloj=t_dia(r[r.notna()], x.fecha[r.notna()]), t_con=t(u + a.fillna(0)), gan_caida_con=(u + a.fillna(0)).sum() / caida(u + a.fillna(0))); F.append(f)
    F = pd.DataFrame(F); F.round(4).to_csv(AQUI / "SUMAR.csv", index=False); pd.set_option("display.width", 260, "display.max_columns", 40); print(F.round(3).to_string())
    x = T[T.regla == "ORB_NQ"]; print("ORB por año, unidad agregada a 0,15:", (x["s0.15"] - x.costoR).groupby(x.fecha // 10000).mean().round(3).to_dict())
if __name__ == "__main__": main()
