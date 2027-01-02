"""K68: ajusta — matrices de base.py. ORO_REFUGIO_0301 reaprendiendo cada mes con 42 maneras que se eligen por lo que ya acertaron. Uso: aprende.py MATRICES --factores HORA... (guarda en /dev/shm) y después aprende.py MATRICES. Sólo DESC."""
import sys
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import numpy as np, pandas as pd
AQ = Path(__file__).resolve().parent
_s = spec_from_file_location("romper", AQ.parent / "oro_refugio_20261230" / "romper.py"); Z = module_from_spec(_s); sys.modules["romper"] = Z; _s.loader.exec_module(Z)
from edgelab.sdk import causa as K  # noqa: E402
from edgelab.sdk.tanda import exigir_subido  # noqa: E402
HORAS = ("00:31", "01:31", "02:01", "02:31", "03:01", "03:31", "04:01", "05:01", "06:01")
GR = {"todo": None, **Z.GRUPOS}; MEMORIA = {"igual": 0., "4 años": 4., "2 años": 2.}; CACHE = Path("/dev/shm/oro0301"); APRENDE = 800


def factores(X, h): G, k, y, W = Z.datos(X, "GC", h, "15:55"); CACHE.mkdir(exist_ok=True); W.astype(np.float32).to_pickle(CACHE / f"{h[:2]}{h[3:]}.pkl"); np.savez(CACHE / f"{h[:2]}{h[3:]}.npz", ses=G.ses[k], y=y)


def cargar(h): d = np.load(CACHE / f"{h[:2]}{h[3:]}.npz"); return d["ses"], d["y"], pd.read_pickle(CACHE / f"{h[:2]}{h[3:]}.pkl")


def maneras(D, h, ses, Y):
    """Pronóstico [manera, día, columna] para la hora `h`, reaprendiendo cada mes con las sesiones de meses anteriores. `Y` [día, columna] por hora, ya recortado."""
    mes = ses // 100; M = np.unique(mes); cual = {}; P = []; nom = []; W = D[h][2]; x = W.to_numpy(np.float64)
    for j, H in (("una hora", (h,)), ("nueve horas", HORAS)):
        for g, pre in GR.items():
            c = np.arange(x.shape[1]) if pre is None else np.flatnonzero([n.startswith(pre) for n in W]); p = len(c)
            for t, a in MEMORIA.items():
                nom.append(f"{g} · {t} · {j}"); Q = np.full((len(ses), Y[h].shape[1]), np.nan); A = np.zeros((p, p)); b = np.zeros((p, Y[h].shape[1])); sx = np.zeros(p); sy = np.zeros(Y[h].shape[1]); w = 0.; n = 0; ant = None
                for m in M:
                    if ant is not None:
                        d = .5 ** ((((m // 100 - ant // 100) * 12 + m % 100 - ant % 100) / 12) / a) if a else 1.
                        for hh in H:
                            q = (D[hh][0] // 100 == ant); xx = D[hh][2].to_numpy()[q][:, c].astype(np.float64); yy = Y[hh][q]; u = 1 / len(H); A += u * xx.T @ xx; b += u * xx.T @ yy; sx += u * xx.sum(0); sy += u * yy.sum(0); w += u * len(xx)
                        n += int((mes == ant).sum())
                        if d < 1: A *= d; b *= d; sx *= d; sy *= d; w *= d
                    ant = m
                    if n >= APRENDE: Q[mes == m] = x[mes == m][:, c] @ np.linalg.solve(A + 10. * p * np.eye(p), b - np.outer(sx, sy) / w)
                P.append(Q)
    return nom, np.array(P)


def juntar(P, y, ses, forma, vida=250):
    """Combina las maneras. Cada una va en desvíos de sus pronósticos pasados; `aprende`: peso de cada mes = acierto pasado con lo reciente pesando más, nunca negativo."""
    vale = np.isfinite(P[0, :, 0]); i = np.flatnonzero(vale); E = P[:, i]; r = y[i]; mes = ses[i] // 100; s = np.sqrt(np.cumsum(E ** 2, 1) / np.arange(1, len(i) + 1)[None, :, None]); F = np.zeros(E.shape[1:]); f = .5 ** (1 / vida); sz = np.zeros(E[:, 0].shape); szz = sz.copy(); srr = np.zeros(E.shape[2]); ini = 0
    for m in np.unique(mes):
        q = np.flatnonzero(mes == m); z = E[:, q] / (s[:, q[0] - 1][:, None] if q[0] else np.sqrt((E[:, q] ** 2).mean((1,), keepdims=True)) * 0 + 1e-3)
        c = sz / np.sqrt(np.maximum(szz * srr, 1e-12)); w = np.ones_like(c) if forma == "promedio" or ini < 60 else np.maximum(c, 0) if forma == "aprende" else (c == c.max(0)) * 1.
        w = np.where(w.sum(0) > 0, w, 0.); F[q] = (w[:, None] * z).sum(0) / np.maximum(w.sum(0), 1e-9)
        for k in range(len(q)): sz = f * sz + z[:, k] * r[q[k]]; szz = f * szz + z[:, k] ** 2; srr = f * srr + r[q[k]] ** 2
        ini += len(q)
    G = np.full(P.shape[1:], np.nan); G[i] = F; return G


def fila(nom, G, k, lado, h, stop=.5):
    o = Z.opera(G, k, lado, h, "15:55", stop); o["mgc"] = o.neto * o.u * 10; d = dict(variante=nom)
    for t, a in (("2020", 20200101), ("2022", 20220101), ("todo", 0)):
        z = o[o.fecha >= a]; n = len(k[G.ses[k] >= max(a, o.fecha.min())]); s = z.groupby("fecha").neto.sum(); v = np.r_[s, np.zeros(max(n - len(s), 0))]; d |= {f"ops_{t}": len(z), f"bruto_{t}": z.bruto.mean(), f"neto_{t}": z.neto.mean(), f"t_{t}": K.t(z.neto), f"sharpe_{t}": v.mean() / v.std() * 252 ** .5}
    z = o[o.fecha >= 20200101]; y = z.fecha // 10000; ac = z.neto.cumsum(); return d | dict(pares=z.neto[y % 2 == 0].mean(), impares=z.neto[y % 2 == 1].mean(), sin_10=np.sort(z.neto)[:-10].mean(), caida=float((ac - ac.cummax()).min()), usd=z.mgc.mean(), gana=(z.neto > 0).mean()), o


def puerta(F, y, costo=.035, n=120):
    """Opera sólo si los últimos `n` pronósticos fuertes, operados o no, pagaron el costo."""
    l = Z.lados(F); g = pd.Series(np.where(l != 0, l * y - costo, np.nan)); m = g.dropna().rolling(n, min_periods=n // 2).mean().shift(1).reindex(g.index); return np.where(m > 0, l, 0.)


def main(X):
    D = {h: cargar(h) for h in HORAS}; G = X["GC"]; az = np.random.default_rng(30); giro = az.uniform(.05, .95, 200); L, N, FI = [], [], []; pesos = None
    for h in sys.argv[2:] or HORAS:
        solo = h != "03:01"; ses, y0, W = D[h]; Y = {}
        for hh in HORAS: y = np.clip(D[hh][1], -.75, .75); Y[hh] = np.column_stack([y] if solo else [y, *(np.roll(y, int(g * len(y))) for g in giro)])
        nom, P = maneras(D, h, ses, Y); k = np.searchsorted(G.ses, ses); assert (G.ses[k] == ses).all(); yy = np.column_stack([D[h][1]] if solo else [D[h][1], *(np.roll(D[h][1], int(g * len(ses))) for g in giro)]); an = ses // 10000
        f0 = Z.pron(W, D[h][1], an); L.append(dict(hora=h) | fila("LA FIJA", G, k, Z.lados(f0), h)[0])
        for f in ("promedio", "aprende", "la mejor de ayer"):
            F = juntar(P, np.clip(yy, -.75, .75), ses, f); d, o = fila(f.upper(), G, k, Z.lados(F[:, 0]), h); L.append(dict(hora=h) | d)
            if f == "aprende": A = F
            if not solo: b = np.array([[(w := Z.lados(F[:, c]))[q] @ yy[q, c] / max((w[q] != 0).sum(), 1) for q in (an >= 2020, an >= 2022)] for c in range(F.shape[1])]); N.append(dict(forma=f, bruto_2020=b[0, 0], p_2020=(1 + (b[1:, 0] >= b[0, 0]).sum()) / 201, azar95_2020=np.quantile(b[1:, 0], .95), bruto_2022=b[0, 1], p_2022=(1 + (b[1:, 1] >= b[0, 1]).sum()) / 201))
        a = A[:, 0]; L += [dict(hora=h) | fila("APRENDE con puerta", G, k, puerta(a, D[h][1]), h)[0], dict(hora=h) | fila("APRENDE un tercio", G, k, Z.lados(a, 2 / 3), h)[0], dict(hora=h) | fila("APRENDE stop 0,75", G, k, Z.lados(a), h, .75)[0], dict(hora=h) | fila("LA FIJA stop 0,75", G, k, Z.lados(f0), h, .75)[0]]
        if not solo:
            pd.DataFrame(N).round(4).to_csv(AQ / "AZAR.csv", index=False); print(pd.DataFrame(N).round(4).to_string()); q = an >= 2020; m = pd.DataFrame(dict(manera=nom, corr_2020=[np.corrcoef(p[q, 0], D[h][1][q])[0, 1] for p in P], corr_2022=[np.corrcoef(p[an >= 2022, 0], D[h][1][an >= 2022])[0, 1] for p in P])).round(4); m.to_csv(AQ / "MANERAS.csv", index=False); print(m.sort_values("corr_2020").to_string())
            anio = pd.DataFrame({n: (o := fila(n, G, k, Z.lados(v), h)[1]).groupby(o.fecha // 10000).neto.mean() for n, v in (("LA FIJA", f0), ("APRENDE", a))}).round(3); anio.to_csv(AQ / "ANIOS.csv"); print(anio.T.to_string())
    T = pd.DataFrame(L).round(4); T.to_csv(AQ / f"TABLA_{'TODAS' if len(sys.argv) < 3 else sys.argv[2][:2] + sys.argv[2][3:]}.csv", index=False); print(T.to_string())


if __name__ == "__main__":
    X = {s: Z.B.Mkt(s, Path(sys.argv[1])) for s in Z.B.TODOS if s != "EMD"}
    if "--factores" in sys.argv: [factores(X, h) for h in sys.argv[3:]]
    else: exigir_subido(AQ); main(X)
