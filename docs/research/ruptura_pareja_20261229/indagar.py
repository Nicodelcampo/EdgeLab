"""Revisión de SEGUNDO_INTENTO después de verla: vecinos, si aporta al lado de T y ORB_NQ, y prueba de futuro. Uso: indagar.py MATRICES TRES.pkl -> INDAGAR.csv"""
# K68: ajusta — mismas matrices de medir.py. RECORRIDO: motivo
import sys
from pathlib import Path
import numpy as np, pandas as pd
AQ = Path(__file__).resolve().parent; sys.path.insert(0, str(AQ))
import medir as P
B, M0 = P.B, P.M0


class Alterado:
    """El mismo mercado con todo lo posterior al minuto `t` cambiado en una de cada 400 sesiones (más que la memoria de los umbrales)."""
    def __init__(s, M, t, d): s.__dict__.update(M.__dict__); s._t, s.j = t, np.arange(300 + d, len(M.ses), 400); [setattr(s, k, s._tocar(np.array(getattr(M, k)))) for k in "OHLCF"]
    def _tocar(s, x): x[s.j, s._t - M0:] *= np.where(np.arange(len(s.j)) % 2, 1.02, .98)[:, None]; return x
    p, ayer, ventana, rango = B.Mkt.p, B.Mkt.ayer, B.Mkt.ventana, B.Mkt.rango


def corre(M, r=(570, 630), a=660, b=870, st=.4, vuelve=True): i, e, g, p = P.ruptura(M, *M.rango(*r), a, b, 570, vuelve=vuelve); T = B.operar(M, i, e, 955, g, st, p.astype(int)); T["neto"] = T.bruto - T.costo; return T


if __name__ == "__main__":
    K = {s: B.Mkt(s, Path(sys.argv[1])) for s in P.IDX}; F = []
    for n, k in {"base": {}, "rango 30 min": dict(r=(570, 600)), "rango 45 min": dict(r=(570, 615)), "rango 90 min": dict(r=(570, 660)), "desde 10:45": dict(a=645), "desde 11:30": dict(a=690), "hasta 13:30": dict(b=810), "hasta 15:00": dict(b=900), "stop 0,25": dict(st=.25), "stop 0,6": dict(st=.6), "sin pedir segundo intento": dict(vuelve=False)}.items():
        X = {s: corre(M, **k) for s, M in K.items()}; J = pd.concat(X.values(), ignore_index=True); a, b = X["NQ"], X["NQ"][X["NQ"].clase == 1]; q = b.fecha >= 20180101; r, j = B.medir(a), B.medir(J); F.append(dict(vecino=n, ops_nq=len(b), nq=b.neto.mean(), nq_18=b.neto[q].mean(), t_18=B.t_dia(b.neto[q], b.fecha[q]), nq_antes=b.neto[~q].mean(), resto_18=a.neto[(a.clase == 0) & (a.fecha >= 20180101)].mean(), cuatro=j["neto"], cuatro_18=j["de18"], t_dif_cuatro=j["t_dif"]))
    F = pd.DataFrame(F); F.round(4).to_csv(AQ / "INDAGAR.csv", index=False); print(F.round(3).to_string())
    W = pd.read_pickle(sys.argv[2]); O = pd.concat([W[n] for n in ("T", "ORB_NQ")]); O = O[O.fecha >= 20180101]; x = corre(K["NQ"]); x = x[(x.clase == 1) & (x.fecha >= 20180101)]; por = {f: z[["m0", "y0", "lado"]].to_numpy() for f, z in O.groupby("fecha")}
    ab = np.array([any(o[0] <= e - M0 <= o[1] and o[2] == g for o in por.get(f, ())) for f, e, g in zip(x.fecha, x.ent, x.lado)]); print("desde 2018, con T u ORB abiertas", int(ab.sum()), x.neto[ab].mean().round(3), "solas", int((~ab).sum()), x.neto[~ab].mean().round(3))
    ses = K["NQ"].ses[K["NQ"].ok & (K["NQ"].ses >= 20180101)]; dia = lambda f, v: pd.Series(np.asarray(v), np.asarray(f)).groupby(level=0).sum().reindex(ses, fill_value=0.0); d, z = dia(O.fecha, O.b - O.costo), dia(x.fecha, x.neto); sh = lambda v: v.mean() / v.std() * 252 ** .5; print("Sharpe T+ORB", round(sh(d), 2), {w: round(sh(d + w * z), 2) for w in (.25, .5, 1)}, "corr", round(np.corrcoef(d, z)[0, 1], 2), "con la mitad de la ventaja nueva", {w: round(sh(d + w * (z - (z != 0) * z[z != 0].mean() / 2)), 2) for w in (.25, .5, 1)})
    n = m = 0
    for t in (780,):
        for h in range(0, 400, 10):
            A = Alterado(K["NQ"], t, h); mal = set(A.ses[A.j]); u, v = corre(K["NQ"]), corre(A); f = lambda y: {(r.fecha, r.ent, r.lado, r.clase, round(r.pe, 2)) for r in y.itertuples() if r.fecha in mal and r.ent < t}; n += len(f(u) ^ f(v)); m += len(f(u))
    print("prueba de futuro: distintas", n, "de", m)
