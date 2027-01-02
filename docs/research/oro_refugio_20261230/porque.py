"""K68: ajusta — matrices de base.py. Tercera ronda: falta de datos o falta de relación antes de 2020, y qué suma al lado de T, R, Z y ORB_NQ. Uso: porque.py MATRICES OPERACIONES.pkl. Sólo DESC; de las operaciones ajenas sólo salen sumas."""
import sys
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import numpy as np, pandas as pd
AQ = Path(__file__).resolve().parent
_s = spec_from_file_location("romper", AQ / "romper.py"); Z = module_from_spec(_s); sys.modules["romper"] = Z; _s.loader.exec_module(Z)
from edgelab.holdout import a5_bloque  # noqa: E402
from edgelab.sdk import causa as K  # noqa: E402
from edgelab.sdk.tanda import exigir_subido  # noqa: E402


def ridge(x, y, q): w = x.astype(float); return q.astype(float) @ (w.T @ np.linalg.solve(w @ w.T + 10. * x.shape[1] * np.eye(len(w)), y - y.mean(0))) if len(w) < x.shape[1] else q.astype(float) @ np.linalg.solve(w.T @ w + 10. * x.shape[1] * np.eye(x.shape[1]), w.T @ (y - y.mean(0)))


def main(X, archivo):
    G, k, y, W = Z.datos(X, "GC", "03:01", "15:55"); an = G.ses[k] // 10000; x = W.to_numpy(np.float32); az = np.random.default_rng(30); F = []; ult = an >= 2020
    for n in (800, 1100, 1400, 0):
        c = []
        for _ in range(20 if n else 1):
            p = np.full(len(y), np.nan)
            for a in range(2020, 2027): e = np.flatnonzero(an < a); e = np.sort(az.choice(e, n, replace=False)) if n else e; p[an == a] = ridge(x[e], y[e], x[an == a])
            w = np.where(np.abs(p[ult]) >= np.median(np.abs(p[ult])), np.sign(p[ult]), 0.); c.append((np.corrcoef(p[ult], y[ult])[0, 1], (w * y[ult])[w != 0].mean()))
        F.append(dict(prueba=f"2020-26 aprendiendo de {n or 'todos los'} días", corr=np.mean([v[0] for v in c]), bruto_mitad_fuerte=np.mean([v[1] for v in c]), dias=int(ult.sum())))
    Y = np.column_stack([y, *(np.roll(y, int(g * len(y))) for g in az.uniform(.05, .95, 100))]); P = np.full(Y.shape, np.nan)
    for a in np.unique(an): P[an == a] = ridge(x[an != a], Y[an != a], x[an == a])
    for nom, q in (("2009-19 aprendiendo de los demás años", ~ult), ("2020-26 aprendiendo de los demás años", ult)): c = np.array([np.corrcoef(P[q, i], Y[q, i])[0, 1] for i in range(Y.shape[1])]); w = np.where(np.abs(P[q, 0]) >= np.median(np.abs(P[q, 0])), np.sign(P[q, 0]), 0.); F.append(dict(prueba=nom, corr=c[0], bruto_mitad_fuerte=(w * y[q])[w != 0].mean(), dias=int(q.sum()), p=(1 + (c[1:] >= c[0]).sum()) / 101))
    T = pd.DataFrame(F).round(4); T.to_csv(AQ / "PORQUE.csv", index=False); print(T.to_string())
    g = Z.lados(Z.pron(W, y, an)); L = []
    for nom, d, f in (("a tiempo", 0, 1.), ("5 minutos tarde", 5, 1.), ("15 minutos tarde", 15, 1.), ("costo 1,5 veces", 0, 1.5)):
        o = Z.B.operar(G, k, np.full(len(k), 181 + d), np.full(len(k), 955), g, .5); z = (o.bruto - f * o.costo)[o.fecha >= 20200101]; L.append(dict(caso=nom, ops=len(z), neto=z.mean(), t=K.t(z), usd_neto=((o.bruto - f * o.costo) * o.u * 10)[o.fecha >= 20200101].mean()))
    pd.DataFrame(L).round(4).to_csv(AQ / "PORQUE_COSTO.csv", index=False); print(pd.DataFrame(L).round(3).to_string())
    o = Z.opera(G, k, g, "03:01", "15:55"); dias = pd.Index([int(s) for s in X["NQ"].ses[X["NQ"].ok] if s >= 20200101]); oro = o.groupby("fecha").neto.sum().reindex(dias).fillna(0.); N = []; sh = lambda v: float(v.mean() / v.std() * 252 ** .5); R = {a[0]: a[-1] for a in pd.read_pickle(archivo)}
    for nom, q in (("ORB_NQ", ["ORB_NQ"]), ("T+R+Z", ["T", "R", "Z"]), ("T+R+Z+ORB_NQ", ["T", "R", "Z", "ORB_NQ"])):
        v = pd.concat([R[r].assign(neto=lambda t: t.b - t.costo) for r in q]); v = v[v.fecha.map(a5_bloque).eq("DESC")]; v = v.groupby(v.fecha.astype(int)).neto.sum().reindex(dias).fillna(0.); u = v / v.std() + oro / oro.std(); caida = lambda s: float((s.cumsum() - s.cumsum().cummax()).min() / s.std()); N.append(dict(base=nom, correlacion=float(np.corrcoef(v, oro)[0, 1]), sharpe_base=sh(v), sharpe_oro=sh(oro), sharpe_juntos=sh(u), caida_base=caida(v), caida_juntos=caida(u)))
    pd.DataFrame(N).round(3).to_csv(AQ / "PORQUE_JUNTO.csv", index=False); print(pd.DataFrame(N).round(3).to_string())


if __name__ == "__main__": exigir_subido(AQ); main({s: Z.B.Mkt(s, Path(sys.argv[1])) for s in Z.B.TODOS if s != "EMD"}, sys.argv[2])
