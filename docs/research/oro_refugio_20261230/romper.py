"""K68: ajusta — matrices de base.py. Segunda ronda: vecinas, otros metales, grupos de factores y azar del modelo de las 03:01. Uso: romper.py MATRICES [horas|resto|metales]. Sólo DESC."""
import sys
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import numpy as np, pandas as pd
AQ = Path(__file__).resolve().parent
_s = spec_from_file_location("refugio", AQ / "medir.py"); D = module_from_spec(_s); sys.modules["refugio"] = D; _s.loader.exec_module(D)
from edgelab.sdk import barrido as R, causa as K, contexto_minuto as CM  # noqa: E402
from edgelab.sdk.tanda import exigir_subido  # noqa: E402
B, m = D.B, D.m
GRUPOS = {"el propio oro": ("GC", "el propio"), "plata y cobre": ("SI", "HG"), "bonos y tasa": ("ZN", "ZB", "tasa", "motivo tasa", "motivo bono"), "monedas": ("6E", "6B", "6J", "motivo dólar"), "acciones y miedo": ("ES", "NQ", "YM", "RTY", "NKD", "VIX", "motivo acciones", "motivo miedo"), "energía": ("CL", "NG")}


def datos(X, sym, h, sale):
    G = X[sym]; a, b = m(h), m(sale); y = (G.p(b) - G.p(a)) / G.u; k = np.flatnonzero(G.ok & np.isfinite(y) & (G.ses >= 20090101)); s, e = CM.contexto(X, pd.DataFrame(dict(mercado=sym, ses=G.ses[k], minuto=a, lado=1.)), 250)
    c = pd.DataFrame({f"motivo {q}": D.previo(G, z)[k] for q, z in D.motivos(X, G.ses)[1].items()}); return G, k, y[k], pd.concat([s, e, c], axis=1)


def lados(p, corte=.5):
    p = pd.Series(p); med = p.abs().rolling(250, min_periods=60).quantile(corte).shift(1) if corte > 0 else p.abs().rolling(250, min_periods=60).median().shift(1) * 0; return np.where(p.abs() >= med, np.sign(p), 0.)


def opera(G, k, g, h, sale, stop=.5):
    o = B.operar(G, k, np.full(len(k), m(h)), np.full(len(k), m(sale)), g, stop); o["neto"] = o.bruto - o.costo; return o


def fila(nom, o, G, corr=np.nan):
    y = o.fecha // 10000; z = o.neto; r = z[y >= 2020]; return dict(variante=nom, ops=len(o), corr=corr, bruto=o.bruto.mean(), neto=z.mean(), t=K.t(z), ops_2020=len(r), bruto_2020=o.bruto[y >= 2020].mean(), t_bruto_2020=K.t(o.bruto[y >= 2020]), neto_2020=r.mean(), t_2020=K.t(r), pares_2020=z[(y >= 2020) & (y % 2 == 0)].mean(), impares_2020=z[(y >= 2020) & (y % 2 == 1)].mean(), sin_10_2020=np.sort(r)[:-10].mean(), antes=z[y < 2020].mean())


def pron(W, y, an, **k): return R.adelante(W, y[:, None], an, aprende_min=800, **k)[:, 0]


def cor(p, y): q = np.isfinite(p); return float(np.corrcoef(p[q], y[q])[0, 1])


def horas(X):
    F, N = [], []; az = np.random.default_rng(30); giro = az.uniform(.05, .95, 200)
    for h in ("00:31", "01:31", "02:01", "02:31", "03:01", "03:31", "04:01", "05:01", "06:01"):
        G, k, y, W = datos(X, "GC", h, "15:55"); an = G.ses[k] // 10000; Y = np.column_stack([y, *(np.roll(y, int(g * len(y))) for g in giro)]); P = R.adelante(W, Y, an, aprende_min=800); F.append(fila(f"hora {h}", opera(G, k, lados(P[:, 0]), h, "15:55"), G, cor(P[:, 0], y))); f = []
        for c in range(Y.shape[1]): w = lados(P[:, c]) * Y[:, c]; q = lados(P[:, c]) != 0; f.append((w[q].mean(), w[q & (an >= 2020)].mean()))
        N.append(f); print(F[-1]["variante"], round(F[-1]["neto_2020"], 3), flush=True)
    N = np.array(N); otras = np.delete(N, 4, 0).mean(0); fija = N[4]; p = lambda v, j: (1 + (v[1:, j] >= v[0, j]).sum()) / 201
    A = pd.DataFrame([dict(que="fija 03:01", bruto_todo=fija[0, 0], p_todo=p(fija, 0), bruto_2020=fija[0, 1], p_2020=p(fija, 1)), dict(que="promedio de las ocho vecinas", bruto_todo=otras[0, 0], p_todo=p(otras, 0), bruto_2020=otras[0, 1], p_2020=p(otras, 1)), dict(que="mejor de las nueve", bruto_todo=N.max(0)[0, 0], p_todo=p(N.max(0), 0), bruto_2020=N.max(0)[0, 1], p_2020=p(N.max(0), 1))]).round(4); A.to_csv(AQ / "ROMPER_AZAR.csv", index=False); print(A.to_string()); return F


def resto(X):
    F = []; G, k, y, W = datos(X, "GC", "03:01", "15:55"); an = G.ses[k] // 10000; p = pron(W, y, an); o = opera(G, k, lados(p), "03:01", "15:55"); F.append(fila("LA FIJA", o, G, cor(p, y)))
    for s in ("08:15", "11:30", "13:30", "16:30"): G, k2, y2, W2 = datos(X, "GC", "03:01", s); q = pron(W2, y2, G.ses[k2] // 10000); F.append(fila(f"sale {s}", opera(G, k2, lados(q), "03:01", s), G, cor(q, y2)))
    for s in (.3, .75, 1., 50.): F.append(fila(f"stop {s if s < 9 else 'no'}", opera(G, k, lados(p), "03:01", "15:55", s), G))
    for f in (3., 30., 100.): q = pron(W, y, an, freno=f); F.append(fila(f"freno {f:.0f}", opera(G, k, lados(q), "03:01", "15:55"), G, cor(q, y)))
    for c, n in ((0, "todas"), (2 / 3, "un tercio"), (.8, "un quinto")): F.append(fila(f"opera {n}", opera(G, k, lados(p, c), "03:01", "15:55"), G))
    q = np.full(len(y), np.nan)
    for a in np.unique(an):
        w = (an >= a - 6) & (an <= a)
        if (an[w] < a).sum() >= 600: z = R.adelante(W[w].reset_index(drop=True), y[w][:, None], an[w], aprende_min=600)[:, 0]; q[np.flatnonzero(w)[an[w] == a]] = z[an[w] == a]
    F.append(fila("seis años de memoria", opera(G, k, lados(q), "03:01", "15:55"), G, cor(q, y))); est = ("se movió", "rango medio", "hora", "día ", "es compra")
    for n, g in GRUPOS.items():
        es = [c for c in W if c.startswith(g)]
        for t, V in ((f"sin {n}", W.drop(columns=es)), (f"sólo {n}", W[es])): q = pron(V, y, an); F.append(fila(t, opera(G, k, lados(q), "03:01", "15:55"), G, cor(q, y)))
    es = [c for c in W if any(z in c for z in est)]; q = pron(W.drop(columns=es), y, an); F.append(fila("sin estados", opera(G, k, lados(q), "03:01", "15:55"), G, cor(q, y))); es = [c for c in W if c.startswith("motivo")]
    for t, V in (("sin motivos", W.drop(columns=es)), ("sólo motivos", W[es])): q = pron(V, y, an); F.append(fila(t, opera(G, k, lados(q), "03:01", "15:55"), G, cor(q, y)))
    d = o.groupby("fecha").neto.sum(); L = []
    for r in ("ORO_MADRUGADA", "ORB_NQ"): z = pd.read_csv(AQ.parents[1] / "estrategias" / f"{r}.csv.gz"); z = z.groupby("sesion").R_bruto.sum(); j = d.index.intersection(z.index); n = d[~d.index.isin(z.index)]; n = n[n.index >= 20200101]; L.append(dict(regla=r, dias_juntos=len(j), correlacion=float(np.corrcoef(d[j], z[j])[0, 1]), sola_ops_2020=len(n), sola_neto_2020=n.mean(), sola_t_2020=K.t(n)))
    pd.DataFrame(L).round(4).to_csv(AQ / "ROMPER_JUNTO.csv", index=False); print(pd.DataFrame(L).round(3).to_string()); a = o.groupby(o.fecha // 10000).neto.agg(["size", "mean"]).round(3); a.to_csv(AQ / "ROMPER_ANIOS.csv"); print(a.T.to_string()); return F


def metales(X):
    F = []; Z = {s: datos(X, s, "03:01", "15:55") for s in ("GC", "SI", "HG")}
    for s in ("SI", "HG"): G, k, y, W = Z[s]; p = pron(W, y, G.ses[k] // 10000); F.append(fila(f"{s} con su modelo", opera(G, k, lados(p), "03:01", "15:55"), G, cor(p, y)))
    T = pd.concat([W.assign(_s=s, _f=G.ses[k], _y=y) for s, (G, k, y, W) in Z.items()]).sort_values(["_f", "_s"], kind="stable").reset_index(drop=True); p = pron(T.drop(columns=["_s", "_f", "_y"]), T._y.to_numpy(), T._f.to_numpy() // 10000); L = []
    for s, (G, k, y, _) in Z.items(): q = p[(T._s == s).to_numpy()]; o = opera(G, k, lados(q), "03:01", "15:55"); L.append(o); F.append(fila(f"{s} con el modelo de los tres", o, G, cor(q, y)))
    o = pd.concat(L); d = fila("los tres, un modelo", o, Z["GC"][0]); d["t"] = B.t_dia(o.neto, o.fecha); r = o[o.fecha >= 20200101]; d["t_2020"] = B.t_dia(r.neto, r.fecha); F.append(d); return F


if __name__ == "__main__": exigir_subido(AQ); X = {s: B.Mkt(s, Path(sys.argv[1])) for s in B.TODOS if s != "EMD"}; T = pd.DataFrame({"horas": horas, "resto": resto, "metales": metales}[sys.argv[2]](X)).round(4); T.to_csv(AQ / f"ROMPER_{sys.argv[2].upper()}.csv", index=False); print(T.drop(columns=["pares_2020", "impares_2020"]).round(3).to_string()); print(T[["variante", "pares_2020", "impares_2020"]].to_string() if len(T) < 12 else "")
