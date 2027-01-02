"""K68: excluye — sesiones con empalme y la siguiente. ¿La vuelta del día después sale del flujo obligado o de ir contra un día grande? Y las órdenes de YM y RTY sin mirar el futuro. Uso: sexta.py CARPETA"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
from reglas import AQUI, armar, cadenas, costo, flujos, grande, mercados, t_dia
from quinta import ordenes, resumen
from edgelab.sdk import estrategias as X_, fichas as F_, senales as S


def main():
    D = Path(sys.argv[1]); MM = mercados(); Z = cadenas(D); T = []; g = np.random.default_rng(8); corr = g.integers(25, 400, 60); N = np.zeros((60, 2)); Q = np.zeros((60, 4)); cv = S._cboe().vix_close.dropna()
    for s, M in MM.items():
        a, C, u, pc, pos, ok = armar(s, M, Z[s]); r = {t: u(t) / pc - 1 for t in (630, 840, 900, 930)}; c = costo(s, M, a, u); q = ok & M.pedidas(); y = (u(955) - u(-355)) / a; e = pd.read_csv(AQUI.parent / "cadenas_causales_20261227" / "SERIES.csv.gz", parse_dates=["fecha"], index_col=0)[f"tamano_{s}"]; tam = np.nan_to_num(S._de_la_vispera(M, e)); vix = S._de_la_vispera(M, cv.rolling(250, min_periods=120).rank(pct=True)); mv = np.where(ok, r[930] * pc / a, np.nan); dia = grande(mv)
        def flujo(k): f = flujos(Z[s], pos, r, k); return np.where(ok, -f["gA", 930] * r[930] * 100 + tam * r[930] + f["A", 930, "todo"], np.nan)
        w = flujo(0); G = grande(w); favor = np.sign(w) == np.sign(mv); L = -np.sign(M.previo(w)); LD = -np.sign(M.previo(mv)); p = lambda x: M.previo(x.astype(float)) == 1
        R = {"N1": (L, p(G)), "día grande con flujo grande a favor": (LD, p(dia & G & favor)), "día grande sin ese flujo": (LD, p(dia & ~(G & favor))), "flujo grande, día no grande": (L, p(G & ~dia)), "N1 con miedo": (L, p(G) & (vix > .5)), "N1 sin miedo": (L, p(G) & (vix <= .5)), "N1 compra con miedo": (L, p(G) & (vix > .5) & (L > 0))}
        for k, (l, h) in R.items(): z = l * y; T.append(pd.DataFrame(dict(regla=k, mercado=s, fecha=M.ses, lado=l, si=np.where(q & h & (l != 0), z, np.nan), no=np.where(q & ~h & (l != 0), z, np.nan), costo=c)))
        for i, k in enumerate(corr): w2 = flujo(int(k)); z = (-np.sign(M.previo(w2)) * y)[q & p(grande(w2))]; N[i] += np.nansum(z), np.isfinite(z).sum(); fg = grande(w2) & (np.sign(w2) == np.sign(mv)); v = [(LD * y)[q & p(h)] for h in (dia & fg, dia & ~fg)]; Q[i] += np.r_[[(np.nansum(m), np.isfinite(m).sum()) for m in v]].ravel()
    T = pd.concat(T); F = resumen(T); F.round(4).to_csv(AQUI / "VUELTA_DEL_FLUJO.csv", index=False); pd.set_option("display.width", 260, "display.max_columns", 30); print(F.round(3).to_string()); b = T[T.regla == "N1"].si.mean(); print("N1 contra cadenas de otra fecha: p", (N[:, 0] / N[:, 1] >= b).mean(), "media", (N[:, 0] / N[:, 1]).mean().round(3))
    x = T[T.regla == "N1"].dropna(subset=["si"]); an = (x.si - x.costo).groupby(x.fecha // 10000).agg(["mean", "size"]); print("N1 por año", an.round(3).T.to_string()); d = pd.read_csv(AQUI.parent / "combinaciones_intradia_20261227" / "OPERACIONES_COMBINACIONES.csv.gz"); d = set(d[(d.n == 1) & (d.puntaje == 4)].fecha); print("días de N1 que también son de «miedo que afloja»", round(np.mean([f in d for f in x.fecha.unique()]), 2))
    A, B = (T[T.regla == k].dropna(subset=["si"]) for k in ("día grande con flujo grande a favor", "día grande sin ese flujo")); real = A.si.mean() - B.si.mean(); z = Q[:, 0] / Q[:, 1] - Q[:, 2] / Q[:, 3]; print("con menos sin", round(real, 3), "p contra otra fecha", (z >= real).mean())
    P = []
    for s in ("ES", "NQ"): o = F_.operar(MM[s], F_.completar(X_.catalogo()["PANICO"]["ficha"]), detalle=True); P += list(o[o.clase == "EVENTO"].fecha)
    P = set(P); m = T[T.regla == "N1 con miedo"].dropna(subset=["si"]); h = m.fecha.isin(P); print("N1 con miedo, días que ya son PANICO", round(h.mean(), 2), "neto adentro", round((m.si - m.costo)[h].mean(), 3), "afuera", round((m.si - m.costo)[~h].mean(), 3), "t", round(t_dia((m.si - m.costo)[~h], m.fecha[~h]), 2))
    O = ordenes(MM, Z); print(O.groupby([O.regla, O.fecha // 100]).si.agg(["mean", "size"]).round(3).unstack(0).to_string()); print(resumen(O.assign(regla="N4 todas")).round(3).to_string())


if __name__ == "__main__": main()
