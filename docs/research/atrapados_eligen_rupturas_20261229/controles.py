"""K68: no aplica — usa operaciones ya armadas. Controles de medir.py: serie semanal corrida en el tiempo, umbrales y ventanas vecinas, posiciones que no deberían servir y tamaño. Uso: controles.py TRES.pkl -> CONTROLES.csv."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
from edgelab.sdk import causa as K, cot


def preparar(x, r):
    """Para cada operación, qué informe (posición en la serie `r`) regía ese día; -1 si no hay uno de hasta 7 días."""
    f = pd.to_datetime(x.fecha.astype(str)).to_numpy().astype("datetime64[ns]"); d = r.index.to_numpy().astype("datetime64[ns]"); k = np.searchsorted(d, f, side="left") - 1
    return np.where((k >= 0) & (f - d[np.maximum(k, 0)] <= np.timedelta64(7, "D")), k, -1)


def dif(w, lado, neto, anio, q):
    """Neto de «atrapa» menos «acompaña», promedio de las diferencias de cada año pesado por operaciones: que un año bueno no decida."""
    w = np.where(lado > 0, w, 1 - w); a, b = w <= q, w >= 1 - q; na, nb, sa, sb = (np.bincount(anio, z) for z in (a, b, a * neto, b * neto)); v = (na > 4) & (nb > 4)
    if not v.any(): return np.nan
    p = na[v] * nb[v] / (na[v] + nb[v]); return float(((sa[v] / na[v] - sb[v] / nb[v]) * p).sum() / p.sum())


def prueba(x, serie, ventana=156, q=1 / 3):
    """Diferencia y p corriendo la serie semanal entera entre 26 semanas y su largo menos 26: conserva cuánto dura cada posición."""
    r = cot.publica_desde(serie.rolling(ventana, min_periods=ventana * 2 // 3).rank(pct=True)).dropna(); k = preparar(x, r); v = k >= 0; k, x = k[v], x[v]; y = (x.fecha // 10000 - 2000).to_numpy(); g = (x.b - x.costo).to_numpy(); l = x.lado.to_numpy()
    o, p = K.p_corrida(r, k, lambda w: dif(w, l, g, y, q)); return dict(diferencia=o, p_corrida=p, n=len(k))


def main():
    X = {k: v.reset_index(drop=True) for k, v in pd.read_pickle(sys.argv[1]).items()}; F = []; s = cot.neto("NQ", "especulador"); add = lambda c, r, **z: F.append(dict(control=c, regla=r, **z))
    for r, x in X.items(): add("base", r, **prueba(x, s))
    o = X["ORB_NQ"]
    for v in (52, 104, 208): add(f"ventana {v} semanas", "ORB_NQ", **prueba(o, s, v))
    for q in (.2, .25, .4, .5): add(f"corte {q}", "ORB_NQ", **prueba(o, s, q=q))
    add("placebo: gestores de activos en NQ", "ORB_NQ", **prueba(o, cot.neto("NQ", "institucional")))
    for m in ("ES", "YM", "RTY", "GC", "6E"): add(f"placebo: fondos en {m}", "ORB_NQ", **prueba(o, cot.neto(m, "especulador")))
    r = cot.publica_desde(s.rolling(156, min_periods=104).rank(pct=True)).dropna(); k = preparar(o, r); o = o[k >= 0]; w = r.to_numpy()[k[k >= 0]]; w = np.where(o.lado > 0, w, 1 - w); neto = (o.b - o.costo).to_numpy()
    for a, b in ((0, 1 / 3), (1 / 3, 2 / 3), (2 / 3, 1.01)): z = neto[(w > a) & (w <= b)]; add(f"tercio {a:.2f}-{b:.2f}", "ORB_NQ", diferencia=z.mean(), n=len(z))
    sh = lambda y: float(y.mean() / y.std() * np.sqrt(len(y) / o.fecha.floordiv(10000).nunique())); add("Sharpe anual tamaño parejo", "ORB_NQ", diferencia=sh(neto), n=len(neto)); add("Sharpe anual con doble en atrapa", "ORB_NQ", diferencia=sh(neto * np.where(w <= 1 / 3, 2, 1)), n=len(neto)); add("Sharpe anual con mitad en acompaña", "ORB_NQ", diferencia=sh(neto * np.where(w >= 2 / 3, .5, 1)), n=len(neto))
    T = pd.DataFrame(F).round(4); T.to_csv(Path(__file__).resolve().parent / "CONTROLES.csv", index=False); print(T.to_string())


if __name__ == "__main__": main()
