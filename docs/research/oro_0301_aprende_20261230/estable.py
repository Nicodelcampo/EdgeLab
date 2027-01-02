"""K68: ajusta — matrices de base.py. Segunda ronda: pronóstico acumulado, tamaño por fuerza y stop de 0,75 sobre LA FIJA. Uso: estable.py MATRICES (antes, aprende.py --factores). Sólo DESC."""
import sys
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import numpy as np, pandas as pd
AQ = Path(__file__).resolve().parent
_s = spec_from_file_location("aprende", AQ / "aprende.py"); A = module_from_spec(_s); sys.modules["aprende"] = A; _s.loader.exec_module(A)
Z, K = A.Z, A.K


def desvios(p): p = pd.Series(p); return p / (p ** 2).expanding(60).mean().shift(1) ** .5


def fuerza(p): p = pd.Series(p).abs(); return (p / p.rolling(250, min_periods=60).median().shift(1)).clip(.5, 2.).fillna(1.).to_numpy()


def medir(G, ses, p, h, stop, varia):
    k = np.searchsorted(G.ses, ses); o = Z.opera(G, k, Z.lados(p), h, "15:55", stop); w = pd.Series(fuerza(p), ses).reindex(o.fecha).to_numpy() if varia else np.ones(len(o)); o["w"] = w; o["g"] = o.neto * w; d = {}
    for t, a in (("2020", 20200101), ("2022", 20220101), ("todo", 0)): z = o[o.fecha >= a]; n = (ses >= max(a, o.fecha.min())).sum(); v = np.r_[z.g, np.zeros(n - len(z))]; d |= {f"ops_{t}": len(z), f"neto_{t}": z.g.sum() / z.w.sum(), f"t_{t}": K.t(z.g), f"sharpe_{t}": v.mean() / v.std() * 252 ** .5}
    z = o[o.fecha >= 20200101]; y = z.fecha // 10000; q = z.g / z.w.mean(); ac = q.cumsum(); return d | dict(riesgo=d["neto_2020"] / stop, pares=q[y % 2 == 0].mean(), impares=q[y % 2 == 1].mean(), sin_10=np.sort(q)[:-10].mean(), caida=float((ac - ac.cummax()).min()), usd=(z.neto * z.u * 10 * z.w).sum() / z.w.sum(), gana=(z.g > 0).mean()), o


def main(X):
    G = X["GC"]; D = {h: A.cargar(h) for h in A.HORAS}; P = {h: pd.Series(Z.pron(D[h][2], D[h][1], D[h][0] // 10000), D[h][0]) for h in A.HORAS}; L = []; O = {}
    for i, h in enumerate(A.HORAS):
        ses = D[h][0]; acu = pd.concat([desvios(P[x]) for x in A.HORAS[max(0, i - 4):i + 1]], axis=1).reindex(ses).mean(axis=1, skipna=False).to_numpy(); p = P[h].to_numpy()
        for nom, q, s, w in (("LA FIJA", p, .5, False), ("ACUMULADA", acu, .5, False), ("TAMAÑO POR FUERZA", p, .5, True), ("STOP 0,75", p, .75, False), ("LAS TRES JUNTAS", acu, .75, True)): d, o = medir(G, ses, q, h, s, w); L.append(dict(hora=h, variante=nom) | d); O[h, nom] = o
    T = pd.DataFrame(L).round(4); T.to_csv(AQ / "ESTABLE.csv", index=False); f = T[T.variante == "LA FIJA"].set_index("hora"); R = []
    for nom, t in T.groupby("variante", sort=False):
        t = t.set_index("hora"); v = t.drop("03:01"); b = f.drop("03:01"); R.append(dict(variante=nom, vecinas_neto_2020=v.neto_2020.mean(), vecinas_riesgo=v.riesgo.mean(), vecinas_sharpe_2020=v.sharpe_2020.mean(), mejora_2020=int((v.sharpe_2020 > b.sharpe_2020).sum()), vecinas_sharpe_2022=v.sharpe_2022.mean(), mejora_2022=int((v.sharpe_2022 > b.sharpe_2022).sum()), vecinas_todo=v.neto_todo.mean(), pares=v.pares.mean(), impares=v.impares.mean(), sin_10=v.sin_10.mean(), caida=v.caida.mean()))
    R = pd.DataFrame(R).round(4); R.to_csv(AQ / "ESTABLE_VECINAS.csv", index=False); print(R.T.to_string()); print(T[T.hora == "03:01"].T.to_string()); a = pd.DataFrame({n: O["03:01", n].groupby(O["03:01", n].fecha // 10000).neto.mean() for n in ("LA FIJA", "STOP 0,75", "LAS TRES JUNTAS")}).round(3); a.to_csv(AQ / "ESTABLE_ANIOS.csv"); print(a.T.to_string())


if __name__ == "__main__": A.exigir_subido(AQ); main({s: Z.B.Mkt(s, Path(sys.argv[1])) for s in Z.B.TODOS if s != "EMD"})
