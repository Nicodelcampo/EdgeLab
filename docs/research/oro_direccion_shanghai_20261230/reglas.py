"""K68: ajusta — matrices de base.py. Los factores que pasaron, hechos regla: stop, costo, otras horas, sin los mejores días, y todos juntos en un modelo que aprende sólo del pasado. Uso: reglas.py MATRICES. Sólo DESC."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
AQ = Path(__file__).resolve().parent; sys.path.insert(0, str(AQ))
import estudio as D  # noqa: E402
from edgelab.sdk import barrido as R, causa as K, en_cuenta as EC, senales as S  # noqa: E402
from edgelab.sdk.filtros import corrimiento  # noqa: E402
from edgelab.sdk.tanda import exigir_subido, minuto_utc  # noqa: E402


def fuerte(w, g):
    """Lado cuando el factor está en la mitad más fuerte de sus 250 opiniones previas."""
    s = pd.Series(np.where(w != 0, np.abs(w), np.nan)); c = s.rolling(500, min_periods=60).median().shift(1).to_numpy(); return np.where((w != 0) & (np.abs(w) >= c), np.sign(w) * g, 0.)


def lados(A, E, m):
    alto = lambda e: E[e].to_numpy() > .43
    if m == "ANTES_2200": return {"R2 prima china de ayer": fuerte(A["prima china, tarde de ayer"].to_numpy() * alto("rango GC 120m"), 1.)}
    L = {"R1 oro 90m con volumen de plata": fuerte(A["GC 90m"].to_numpy() * alto("AG0 volumen"), 1.), "R3 oro desde la referencia": fuerte(A["GC desde la referencia china"].to_numpy(), 1.), "R4 al revés de las acciones": fuerte(A["ES desde las 18"].to_numpy(), -1.)}
    v = np.array(list(L.values())); L["R5 votan dos o más"] = np.where(((v > 0).sum(0) >= 2) & ((v < 0).sum(0) == 0), 1., np.where(((v < 0).sum(0) >= 2) & ((v > 0).sum(0) == 0), -1., 0.)); return L


def fila(G, t, dura, w):
    n = np.arange(len(G.ses)); sal = np.full(len(n), D.SALE) if dura is None else t + dura; w = np.where(G.ses >= 20090101, w, 0.); o = D.B.operar(G, n, t, sal, w, .5); z = o.bruto - o.costo; a = o.fecha // 10000; r = z[a >= 2020]; u = o.u * 10
    d = dict(ops=len(o), acierto=(o.bruto > 0).mean(), bruto=o.bruto.mean(), neto=z.mean(), t_neto=K.t(z), impares=z[a % 2 == 1].mean(), pares=z[a % 2 == 0].mean(), neto_2020=r.mean(), t_2020=K.t(r), sin_10=z.sort_values().iloc[:-10].mean(), usd_bruto_2020=(o.bruto * u)[a >= 2020].mean(), compra=z[o.lado > 0].mean(), vende=z[o.lado < 0].mean())
    both = [D.B.operar(G, n, t, sal, np.full(len(n), g), .5).set_index("fecha").bruto.reindex(G.ses).to_numpy() for g in (1., -1.)]; d["p_corrida"] = K.p_corrida(w, n, lambda x: float(np.nanmean(np.where(x > 0, both[0], np.where(x < 0, both[1], np.nan)))))[1]; return d


def modelo(A, y, ses, c, az, veces=200, lam=3000.):
    """Regresión con freno que cada año aprende sólo de los anteriores. Devuelve la correlación con lo que pasó, su p contra el resultado corrido, y lo que deja operar la mitad de pronósticos más fuertes."""
    x = A.to_numpy(float); a = ses // 10000; Y = np.column_stack([y, *(np.roll(y, k) for k in R.corridas(len(y), veces, az))]); p = np.full(Y.shape, np.nan)
    for h in range(2014, 2027):
        e, q = a < h, a == h
        if q.any() and e.sum() > 400: m = Y[e].mean(0); p[q] = x[q] @ np.linalg.solve(x[e].T @ x[e] + lam * np.eye(x.shape[1]), x[e].T @ (Y[e] - m))
    q = np.isfinite(p[:, 0]); r = np.array([np.corrcoef(p[q, k], Y[q, k])[0, 1] for k in range(Y.shape[1])]); f = pd.Series(np.abs(p[q, 0])); w = f >= f.groupby(a[q]).transform("median"); b = np.sign(p[q, 0]) * y[q]
    return dict(dias=int(q.sum()), corr=r[0], p=(1 + (r[1:] >= r[0]).sum()) / (veces + 1), acierto=(b > 0).mean(), acierto_fuertes=(b[w] > 0).mean(), bruto_fuertes=b[w].mean(), neto_fuertes=(b - c[q])[w].mean(), t_neto=K.t((b - c[q])[w]), neto_2020=(b - c[q])[w & (a[q] >= 2020)].mean())


if __name__ == "__main__":
    exigir_subido(AQ); d = Path(sys.argv[1]); X = {s: D.B.Mkt(s, d) for s in D.B.TODOS if s != "EMD"}; G = X["GC"]; Q = corrimiento(S.cargar_con_pasado("GC")); I = D.diario(G.ses); az = np.random.default_rng(30); F, H, Z = [], [], []
    for m, (salto, espera) in D.MOMENTOS.items():
        A, E = D.factores(X, salto, espera, I, Q); t = minuto_utc(G.ses, salto) + espera; dura = 120 if m == "ANTES_2200" else None
        for h, y in D.objetivos(G, salto, espera).items(): k = G.ok & np.isfinite(y) & (G.ses >= 20090101); Z.append(dict(momento=m, sale=h, **modelo(A[k], y[k], G.ses[k], (.692 / G.u)[k], az)))
        T = R.barrer(A[k], D.objetivos(G, salto, espera)["hasta las 08:15"][k], az, 100, dia=None)[0].head(8).round(2); print(m, "solos:", list(zip(T.factor, T.t)))
        if m == "DESPUES_0230": continue
        for r, w in lados(A, E, m).items():
            f = fila(G, t, dura, w); q = G.ok & (w != 0); F.append(dict(regla=r, **f, **K.alcanza(G.ses[q], G.ses[G.ok], "GC", "01:31-08:15" if dura is None else "21:01-23:00")))
            for otra in (-120, -90, -60, 60, 90, 120) if dura is None else (60, 120, 180, 240):                      # la misma cuenta, decidida a otra hora
                v = (pd.Timestamp("2020-01-01 " + salto) + pd.Timedelta(minutes=otra)).strftime("%H:%M"); A2, E2 = D.factores(X, v, 0, I, Q)
                if "GC desde la referencia china" not in A2: A2["GC desde la referencia china"] = R.causal((D.en(G, minuto_utc(G.ses, v)) - D.en(G, minuto_utc(G.ses, v) - 195)) / G.u, signo=True)
                H.append(dict(regla=r, hora=v, **{a: b for a, b in fila(G, minuto_utc(G.ses, v), dura, lados(A2, E2, m)[r]).items() if a in ("ops", "bruto", "neto", "t_neto", "neto_2020")}))
    for n, T in (("REGLAS", F), ("OTRAS_HORAS", H), ("JUNTOS", Z)): T = pd.DataFrame(T).round(4); T.to_csv(AQ / f"{n}.csv", index=False); print(T.T.to_string() if n == "REGLAS" else T.to_string())
