"""Tabla de controles, azar común a todas las variantes y elección cruzada. Uso: PYTHONPATH=. python tabla.py <salida.pkl> <tabla.csv>"""
import sys
import numpy as np, pandas as pd

N = 500
t_ = lambda x: x.mean() / x.std() * len(x) ** .5 if len(x) > 15 and x.std() > 0 else np.nan


def matrices(d):
    ses = sorted(set().union(*[x.index for x in d.values()])); f = lambda c: pd.DataFrame({m: x[c] for m, x in d.items()}).reindex(ses)
    return np.array(ses), {c: f(c).to_numpy(float) for c in ("s", "g", "g1", "c", "ca")}


def dia(A, s, g="g", c="c"):
    """Neto medio por día entre los mercados activos (vacío si ninguno)."""
    x = np.where((s != 0) & np.isfinite(A[g]), s * A[g] - A[c], np.nan); k = np.isfinite(x).sum(1); return np.where(k > 0, np.nansum(x, 1) / np.maximum(k, 1), np.nan), x


def fila(r, i, d, orb):
    ses, A = matrices(d); s = np.nan_to_num(A["s"]); y, x = dia(A, s); q = np.isfinite(y); Y = pd.Series(y[q], ses[q]); an = Y.index // 10000; mes = Y.groupby(Y.index // 100).sum()
    ok = np.isfinite(A["g"]).any(1).sum() / 21; b = np.nanmean(np.where(np.isfinite(x), s * A["g"], np.nan)); siempre, _ = dia(A, np.where(np.isfinite(A["g"]), np.sign(np.nansum(s)) or 1., 0)); o = orb.reindex(Y.index)
    f = dict(regla=r, v=i, ops=int(np.isfinite(x).sum()), ops_mes=np.isfinite(x).sum() / ok, dias_mes=len(Y) / ok, bruto=b, costo=np.nanmean(np.where(np.isfinite(x), A["c"], np.nan)), neto=np.nanmean(x), t=t_(Y), n19=Y[an <= 2019].mean(), t19=t_(Y[an <= 2019]), n20=Y[an >= 2020].mean(), t20=t_(Y[an >= 2020]),
             par=t_(Y[an % 2 == 0]), impar=t_(Y[an % 2 == 1]), anios=f"{(Y.groupby(an).mean() > 0).sum()}/{an.nunique()}", merc=f"{(np.nanmean(x, 0) > 0).sum()}/{x.shape[1]}", sin3m=(Y.sum() - mes.nlargest(3).sum()) / len(Y), tarde=pd.Series(dia(A, s, "g1")[0]).mean(), adverso=np.nanmean(dia(A, s, c="ca")[1]), siempre=np.nanmean(siempre),
             largos=np.nanmean(np.where(s > 0, x, np.nan)) if (s > 0).any() else np.nan, cortos=np.nanmean(np.where(s < 0, x, np.nan)) if (s < 0).any() else np.nan, corr_orb=Y.reindex(orb.index).fillna(0).corr(orb), malos=Y[(o < 0).to_numpy()].mean(), n_malos=int((o < 0).sum()))
    return f, Y


def azar(Z, reglas, rng):
    """t por día con la señal corrida de fecha; el mismo corrimiento relativo para todas."""
    T = np.full((N, len(reglas)), np.nan); M_ = np.full_like(T, np.nan); K = rng.uniform(.02, .98, N)
    for j, k in enumerate(reglas):
        ses, A = matrices(Z[k]); s = np.nan_to_num(A["s"])
        for h, p in enumerate(K):
            y, _ = dia(A, np.roll(s, int(p * len(s)), 0)); y = y[np.isfinite(y)]; T[h, j] = t_(y); M_[h, j] = y.mean() if len(y) else np.nan
    return T, M_


if __name__ == "__main__":
    import warnings; warnings.filterwarnings("ignore")
    Z = pd.read_pickle(sys.argv[1]); reglas = sorted(Z); o = pd.read_csv("docs/estrategias/ORB_NQ.csv.gz"); orb = o.groupby("sesion").R_bruto.sum(); F, S = [], {}
    for k in reglas: f, S[k] = fila(*k, Z[k], orb); F.append(f)
    F = pd.DataFrame(F); T, B = azar(Z, reglas, np.random.default_rng(7)); mx = np.nanmax(T, 1); tt = F.t.to_numpy(); F["azar"] = np.nanmean(B, 0); F["p"] = [(1 + np.nansum(T[:, j] >= tt[j])) / (N + 1) for j in range(len(F))]; F["p_corr"] = [(1 + (mx >= x).sum()) / (N + 1) for x in tt]
    F.round(4).to_csv(sys.argv[2], index=False); pd.to_pickle(S, sys.argv[1] + ".dias"); pd.set_option("display.width", 330); pd.set_option("display.max_columns", 50)
    print(F.round(3).to_string(index=False)); print("mejor t del azar: mediana %.2f, 95%% %.2f" % (np.nanmedian(mx), np.nanquantile(mx, .95)))
    for r, g in F.groupby("regla"):
        a, b = g.loc[g.par.idxmax()] if g.par.notna().any() else None, g.loc[g.impar.idxmax()] if g.impar.notna().any() else None
        if a is not None and b is not None: print(f"cruzada {r}: elige pares v{a.v} t {a.par:.1f} -> impares {a.impar:.1f} | elige impares v{b.v} t {b.impar:.1f} -> pares {b.par:.1f}")
