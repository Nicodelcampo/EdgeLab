"""K68: ajusta — matrices de base.py. Qué forma de buscar factores conserva (A), cuántos casos pide (B), si sirve en las 27 estrategias (C) y si dos activos relacionados multiplican (D). Uso: metodo.py MATRICES A|B|C|D. Sólo DESC."""
import sys
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import numpy as np, pandas as pd
AQ = Path(__file__).resolve().parent; ORO = AQ.parent / "oro_direccion_shanghai_20261230"
_s = spec_from_file_location("estudio", ORO / "estudio.py"); O = module_from_spec(_s); sys.modules["estudio"] = O; _s.loader.exec_module(O)
from edgelab.holdout import a5_bloque  # noqa: E402
from edgelab.sdk import barrido as R, causa as K, contexto_minuto as CM, senales as S  # noqa: E402
from edgelab.sdk.filtros import corrimiento  # noqa: E402
from edgelab.sdk.tanda import exigir_subido, minuto_utc  # noqa: E402
SOLOS = ("juntos", "mejor", "treinta")


def oro(X, m):
    G = X["GC"]; salto, espera = O.MOMENTOS[m]; A, E = O.factores(X, salto, espera, O.diario(G.ses), corrimiento(S.cargar_con_pasado("GC"))); return G, A, E, O.objetivos(G, salto, espera)


def parte_a(X):
    F = []
    for m in O.MOMENTOS:
        G, A, E, y = oro(X, m); Z = pd.concat([A, R.cruces(A, E)], axis=1)
        for h, v in y.items():
            k = G.ok & np.isfinite(v) & (G.ses >= 20090101); a = G.ses[k] // 10000
            for n, W in (("solos", A[k]), ("con cruces", Z[k])):
                for f in SOLOS: j = R.juzgar(W, v[k], a, np.random.default_rng(30), f, 100, aprende_min=800, dia=None); F.append(dict(momento=m, sale=h, factores=n, forma=f, corr=j["corr"], p=j["p"], alto_menos_bajo=j["alto"] - j["bajo"])); print(F[-1], flush=True)
    T = pd.DataFrame(F); T.round(4).to_csv(AQ / "A_FORMAS.csv", index=False); print(T.groupby(["factores", "forma"])["corr"].agg(["mean", "min"]).round(4)); print((T.assign(pasa=T.p <= .05).groupby(["factores", "forma"]).pasa.sum()))


def parte_b(X):
    G, A, E, _ = oro(X, "ANTES_0230"); k = G.ok & (G.ses >= 20090101); A = A[k]; C = R.cruces(A, E[k]); az = np.random.default_rng(30); F = []; vivos = np.flatnonzero((A != 0).mean().to_numpy() > .5); cr = np.flatnonzero((C != 0).mean().to_numpy() > .15)
    est = lambda x: (x - x.mean()) / x.std()
    for n in (600, 1200, 2300):
        a, c = A.iloc[-n:], C.iloc[-n:]; b = np.arange(n) * 8 // n
        for techo in (.1, .2):
            for tipo in ("uno", "un cruce", "treinta"):
                Y = []
                for _ in range(20):
                    f = a.iloc[:, az.choice(vivos)].to_numpy() if tipo == "uno" else c.iloc[:, az.choice(cr)].to_numpy() if tipo == "un cruce" else a.iloc[:, az.choice(vivos, 30, replace=False)].to_numpy() @ az.choice([-1., 1.], 30)
                    Y.append(techo * est(f) + np.sqrt(1 - techo ** 2) * az.normal(size=n))
                Y = np.column_stack(Y)
                for nom, W in (("solos", a), ("con cruces", pd.concat([a, c], axis=1))):
                    for forma in SOLOS: P = R.adelante(W, Y, b, forma, aprende_min=int(n * .35)); q = np.isfinite(P[:, 0]); F.append(dict(casos=n, techo=techo, plantado=tipo, factores=nom, forma=forma, recupera=np.mean([np.corrcoef(P[q, i], Y[q, i])[0, 1] for i in range(20)]) / techo))
        print(n, flush=True)
    T = pd.DataFrame(F); T.round(3).to_csv(AQ / "B_CASOS.csv", index=False); print(T.pivot_table(index=["techo", "plantado", "factores", "forma"], columns="casos", values="recupera").round(2).to_string())


def parte_c(X):
    F, L = [], []
    for f in sorted((AQ.parents[1] / "estrategias").glob("*.csv.gz")):
        T = CM.de_operaciones(pd.read_csv(f)); T = T[T.ses.map(a5_bloque).eq("DESC") & T.mercado.isin(list(X))].reset_index(drop=True); n = f.name[:-7]
        if len(T) < 150: F.append(dict(regla=n, ops=len(T))); continue
        s, e = CM.contexto(X, T); W = pd.concat([s, e], axis=1); a = T.ses.to_numpy() // 10000; j = R.juzgar(W, T.r, a, np.random.default_rng(30), veces=200, aprende_min=100, dia=T.ses); d = dict(regla=n, ops=len(T), factores=W.shape[1], casos=j["casos"], bruto=T.r.mean())
        if "corr" in j:
            p = pd.Series(j["pronostico"]); q = p.notna(); al = p > p[q].groupby(a[q]).transform("median").reindex(p.index); sep = lambda w: T.r[q & w & al].mean() - T.r[q & w & ~al].mean(); d |= dict(corr=j["corr"], p=j["p"], alto=j["alto"], bajo=j["bajo"], impares=sep(a % 2 == 1), pares=sep(a % 2 == 0)); L.append(j["corr"])
        F.append(d); print({k: round(v, 3) if isinstance(v, float) else v for k, v in d.items()}, flush=True)
    T = pd.DataFrame(F); g = T.p.notna() & (T.ops >= 300); T["pasa"] = False; T.loc[g, "pasa"] = R.en_grupo(T.p[g]) & (T.impares[g] > 0).to_numpy() & (T.pares[g] > 0).to_numpy(); T.round(4).to_csv(AQ / "C_ESTRATEGIAS.csv", index=False)
    print(f"promedio de correlación {np.mean(L):.4f}, a favor {np.sum(np.array(L) > 0)} de {len(L)}, pasan {int(T.pasa.sum())}; lo esperable por azar: p menor que 0,1 en {0.1 * g.sum():.1f}, hubo {int((T.p[g] <= .1).sum())}")


def parte_d(X):
    az = np.random.default_rng(30); F = []
    for a, b, sale in ((91, 495, "01:31-08:15"), (181, 495, "03:01-08:15"), (586, 955, "09:46-15:55")):
        P, Y, U = {}, {}, {}; cal = np.unique(np.concatenate([M.ses[M.ok] for M in X.values()])); dia = {}
        for s, M in X.items():
            y = (M.p(b) - M.p(a)) / M.u; k = M.ok & np.isfinite(y) & (M.ses >= 20090101); T = pd.DataFrame(dict(mercado=s, ses=M.ses[k], minuto=a, lado=1.)); s1, e1 = CM.contexto({s: M}, T, 250); W = pd.concat([s1.loc[:, [c for c in s1 if c.startswith(s)]], e1.loc[:, [c for c in e1 if c.startswith(s)]]], axis=1)
            p = R.adelante(W, y[k][:, None], M.ses[k] // 10000, aprende_min=500)[:, 0]; med = pd.Series(np.abs(p)).rolling(250, min_periods=60).median().shift(1).to_numpy(); P[s] = pd.Series(np.where(np.abs(p) >= med, np.sign(p), 0.), M.ses[k]).where(np.isfinite(p)).reindex(cal); Y[s] = pd.Series(y[k], M.ses[k]).reindex(cal); U[s] = pd.Series(O.B.costo(s, np.full(k.sum(), a), np.full(k.sum(), b))[0] / M.u[k], M.ses[k]).reindex(cal)
            z = np.asarray(M.p(960), float); dia[s] = pd.Series((z - M.ayer(z)) / M.u, M.ses).reindex(np.unique(np.concatenate([N.ses for N in X.values()])))
        D = pd.DataFrame(dia); J = []
        for i in X:
            for j in X:
                if i == j: continue
                c = D[i].rolling(60, min_periods=45).corr(D[j]).shift(1).reindex(cal); x = pd.DataFrame(dict(a=P[i], b=P[j] * np.sign(c), y=Y[i], costo=U[i], c=c)).dropna(); x = x[x.c.abs() >= .3]
                if len(x) >= 200: J.append(x.assign(par=f"{i}<{j}"))
        def mide(L, corre):
            z = pd.concat([x.assign(b=np.roll(x.b.to_numpy(), int(corre * len(x)))) if corre else x for x in L]); A, Bb, y = z.a.to_numpy(), z.b.to_numpy(), z.y.to_numpy(); solo_a = (A * y)[(A != 0) & (Bb == 0)].mean(); solo_b = (Bb * y)[(A == 0) & (Bb != 0)].mean(); q = (A != 0) & (A == Bb); w = (A != 0) & (A == -Bb)
            return dict(solo_a=solo_a, solo_b=solo_b, coinciden=(A * y)[q].mean(), se_oponen=(A * y)[w].mean(), excedente=(A * y)[q].mean() - solo_a - solo_b, neto_solo_a=(A * y - z.costo.to_numpy())[(A != 0) & (Bb == 0)].mean(), neto_coinciden=(A * y - z.costo.to_numpy())[q].mean(), casos_coinciden=int(q.sum()))
        o = mide(J, 0); nulo = np.array([mide(J, c)["excedente"] for c in az.uniform(.05, .95, 200)]); f = dict(horario=sale, pares=len(J), **o, azar_95=np.quantile(nulo, .95), p=(1 + (nulo >= o["excedente"]).sum()) / 201); F.append(f); print({k: round(float(v), 4) if not isinstance(v, str) else v for k, v in f.items()}, flush=True)
        G = pd.concat(J); q = (G.a != 0) & (G.a == G.b); G = G[q].assign(neto=lambda x: x.a * x.y - x.costo).groupby("par").neto.agg(["mean", "size", K.t]).sort_values("t", ascending=False); print(G.head(4).round(3).to_string())
    pd.DataFrame(F).round(4).to_csv(AQ / "D_DOS_ACTIVOS.csv", index=False)


def avisos(X, a, b):
    """Por mercado: aviso propio fuerte (−1, 0, 1), lo que pasó y su costo, y el movimiento diario para medir quién se relaciona con quién."""
    cal = np.unique(np.concatenate([M.ses[M.ok] for M in X.values()])); todo = np.unique(np.concatenate([M.ses for M in X.values()])); P, Y, U, V = {}, {}, {}, {}
    for s, M in X.items():
        y = (M.p(b) - M.p(a)) / M.u; k = M.ok & np.isfinite(y) & (M.ses >= 20090101); s1, e1 = CM.contexto({s: M}, pd.DataFrame(dict(mercado=s, ses=M.ses[k], minuto=a, lado=1.)), 250); W = pd.concat([t.loc[:, [c for c in t if c.startswith(s)]] for t in (s1, e1)], axis=1)
        p = R.adelante(W, y[k][:, None], M.ses[k] // 10000, aprende_min=500)[:, 0]; med = pd.Series(np.abs(p)).rolling(250, min_periods=60).median().shift(1).to_numpy(); P[s] = pd.Series(np.where(np.abs(p) >= med, np.sign(p), 0.), M.ses[k]).where(np.isfinite(p)).reindex(cal); Y[s] = pd.Series(y[k], M.ses[k]).reindex(cal)
        U[s] = pd.Series(O.B.costo(s, np.full(k.sum(), a), np.full(k.sum(), b))[0] / M.u[k], M.ses[k]).reindex(cal); z = np.asarray(M.p(960), float); V[s] = pd.Series((z - M.ayer(z)) / M.u, M.ses).reindex(todo)
    return pd.DataFrame(P), pd.DataFrame(Y), pd.DataFrame(U), pd.DataFrame(V)


def parte_e(X):
    az = np.random.default_rng(30); F = []
    for a, b, nom in ((586, 955, "09:46"), (631, 955, "10:31"), (691, 955, "11:31")):
        P, Y, U, V = avisos(X, a, b); k = P.notna().sum(1) >= 8; P, Y, U = P[k], Y[k], U[k]; n = len(P); lazo = np.zeros((n, len(X), len(X)))
        for i, s in enumerate(P):
            for j, t in enumerate(P):
                if i != j: c = V[s].rolling(60, min_periods=45).corr(V[t]).shift(1).reindex(P.index).to_numpy(); lazo[:, i, j] = np.where(np.abs(c) >= .3, np.sign(c), 0.)
        p, y, u, fe = P.fillna(0).to_numpy(), Y.to_numpy(), U.to_numpy(), np.repeat(P.index.to_numpy()[:, None], len(X), 1)
        def saldo(o): return p * np.einsum("nij,nj->ni", lazo, o)
        def bruto(o, k): z = saldo(o); q = (p != 0) & np.isfinite(y) & (z >= 3 if k == 3 else z <= 0 if k == 0 else z == k); return q, (p * y)[q]
        for g in (0, 1, 2, 3):
            q, x = bruto(p, g); f, ne, mer = fe[q], x - u[q], np.tile(np.array(list(P)), (n, 1))[q]; an = f // 10000; d = dict(entra=nom, saldo="3 o más" if g == 3 else "0 o menos" if g == 0 else str(g), ops=len(x), dias=len(np.unique(f)), bruto=x.mean(), neto=ne.mean(), t_neto=O.B.t_dia(pd.Series(ne), pd.Series(f)), impares=ne[an % 2 == 1].mean(), pares=ne[an % 2 == 0].mean(), neto_2020=ne[an >= 2020].mean())
            if g == 3: nu = np.array([bruto(np.roll(p, c, 0), 3)[1].mean() for c in R.corridas(n, 200, az)]); d |= dict(azar_95=np.quantile(nu, .95), p=(1 + (nu >= x.mean()).sum()) / 201); M = pd.DataFrame(dict(m=mer, ne=ne, b=x)).groupby("m").agg(ops=("ne", "size"), bruto=("b", "mean"), neto=("ne", "mean")); print(nom, M.round(3).T.to_string(), flush=True)
            F.append(d)
    T = pd.DataFrame(F).round(4); T.to_csv(AQ / "E_VARIOS.csv", index=False); print(T.to_string())


def parte_f(X):
    az = np.random.default_rng(30); P, Y, U, V = avisos(X, 586, 955); k = P.notna().sum(1) >= 8; P, Y, U = P[k], Y[k], U[k]; n = len(P); nom = list(P); p, y, u = P.fillna(0).to_numpy(), Y.to_numpy(), U.to_numpy(); lazo = np.zeros((n, len(nom), len(nom)))
    for i, s in enumerate(nom):
        for j, t in enumerate(nom):
            if i != j: c = V[s].rolling(60, min_periods=45).corr(V[t]).shift(1).reindex(P.index).to_numpy(); lazo[:, i, j] = np.where(np.abs(c) >= .3, np.sign(c), 0.)
    def tes(o):
        z = p * np.einsum("nij,nj->ni", lazo, o); q = (p != 0) & np.isfinite(y) & (z >= 3); return [K.t((p * y - u)[q[:, i], i]) if q[:, i].sum() >= 60 else -9. for i in range(len(nom))]
    real = tes(p); nulo = np.array([max(tes(np.roll(p, c, 0))) for c in R.corridas(n, 200, az)]); w = nom.index("NQ"); print("t neto por mercado", dict(zip(nom, np.round(real, 2))), "· tope del mejor de 15 por azar", round(float(np.quantile(nulo, .95)), 2), "· p de NQ contra el mejor", (1 + (nulo >= real[w]).sum()) / 201)
    M = X["NQ"]; ajeno = np.einsum("nj,nj->n", lazo[:, w], p); fila = np.searchsorted(M.ses, P.index); orb = pd.read_csv(AQ.parents[1] / "estrategias" / "ORB_NQ.csv.gz"); orb = orb.groupby("sesion").R_bruto.sum(); F = []
    for nm, lado in (("saldo 3 (la regla)", np.where(p[:, w] * ajeno >= 3, p[:, w], 0.)), ("saldo 2", np.where(p[:, w] * ajeno >= 2, p[:, w], 0.)), ("saldo 4", np.where(p[:, w] * ajeno >= 4, p[:, w], 0.)), ("sólo los otros, 3", np.where(np.abs(ajeno) >= 3, np.sign(ajeno), 0.)), ("sólo el propio", p[:, w])):
        o = O.B.operar(M, fila, 586, 955, lado, .5); z = o.bruto - o.costo; an = o.fecha // 10000; d = dict(que=nm, ops=len(o), bruto=o.bruto.mean(), neto=z.mean(), t=K.t(z), impares=z[an % 2 == 1].mean(), pares=z[an % 2 == 0].mean(), neto_2020=z[an >= 2020].mean(), t_2020=K.t(z[an >= 2020]), sin_10=z.sort_values().iloc[:-10].mean(), compra=z[o.lado > 0].mean(), vende=z[o.lado < 0].mean(), usd_bruto_2020=(o.bruto * o.u * 2)[an >= 2020].mean())
        r = o.fecha.map(orb); d |= dict(dias_con_orb=int(r.notna().sum()), neto_con_orb=z[r.notna()].mean(), neto_sin_orb=z[r.isna()].mean(), neto_sin_orb_2020=z[r.isna() & (an >= 2020)].mean(), corr_orb=float(np.corrcoef(z[r.notna()], r[r.notna()])[0, 1]), **K.alcanza(o.fecha, M.ses[M.ok], "NQ", "09:46-15:55")); F.append(d)
    T = pd.DataFrame(F).round(4); T.to_csv(AQ / "F_NASDAQ.csv", index=False); print(T.T.to_string())


if __name__ == "__main__":
    exigir_subido(AQ); d = Path(sys.argv[1]); X = {s: O.B.Mkt(s, d) for s in O.B.TODOS if s != "EMD"}; {"A": parte_a, "B": parte_b, "C": parte_c, "D": parte_d, "E": parte_e, "F": parte_f}[sys.argv[2]](X)
