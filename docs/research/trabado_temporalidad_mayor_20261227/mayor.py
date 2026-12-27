"""Trabado, doble pico y amplitud en velas diarias, 1 a 20 sesiones. Sólo DESC. Uso: mayor.py <matrices> <tmp de leer.py>."""
# K68: ajusta — matrices con el salto de contrato quitado; no se entra en la sesión del empalme ni en la siguiente.
import importlib.util as U, itertools, json, sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
DIR = Path(__file__).resolve().parent; sys.path[:0] = [str(DIR.parents[2])]
S = U.spec_from_file_location("trabado_rep", DIR.parent / "trabado_amplitud_rep_20261227/leer.py"); T = U.module_from_spec(S); sys.modules["trabado_rep"] = T; S.loader.exec_module(T)
from edgelab.holdout import a5_bloque  # noqa: E402
H_ = (1, 3, 5, 10, 20); g_ = np.random.default_rng(5)


def lugar(x): return T.lugar(x, np.ones(len(x), bool))


def diario(a):
    s, d, tmp = a; z = np.load(f"{d}/{s}_s.npz"); u, ses = z["u"], z["ses"]; O, H, L, C = (np.load(f"{d}/{s}_{k}.npy", mmap_mode="r") for k in "OHLC"); n = len(ses); fin = 1350
    with np.errstate(all="ignore"): h, l = np.nanmax(H, 1), np.nanmin(L, 1)
    F = pd.DataFrame(np.asarray(C)).ffill(axis=1); c, sal = F.iloc[:, -1].to_numpy(float), F.iloc[:, fin - 1].to_numpy(float); Ob = pd.DataFrame(np.asarray(O)[:, 5:35]).bfill(axis=1); en = Ob.iloc[:, 0].to_numpy(float); tr = np.cumsum(~z["cont"]); de = np.array([a5_bloque(int(v)) == "DESC" for v in ses]); nd = np.cumsum(~de); lim = np.load(f"{tmp}/{s}_limpia.npy"); co = T.costo(s, np.full(n, 1085), np.full(n, 990), "base") / u
    X = pd.DataFrame(dict(sym=s, i=np.arange(n), dia=ses, de=de)); dc = np.abs(np.diff(c, prepend=np.nan))
    for N in (20, 40, 60, 120):
        r = (pd.Series(h).rolling(N).max() - pd.Series(l).rolling(N).min()) / u / N ** .5; e = np.abs(pd.Series(c).diff(N)) / pd.Series(dc).rolling(N).sum(); X[f"tb{N}"] = lugar((lugar(r.shift(1).to_numpy()) + lugar(e.shift(1).to_numpy())) / 2)        # hasta la víspera del movimiento
    for w in (1, 5): m = pd.Series(c).diff(w).to_numpy() / u; m[np.r_[np.full(w, 99), tr[w:] - tr[:-w]] > 0] = np.nan; X[f"m{w}"] = m; X[f"p{w}"] = lugar(np.abs(m))
    for a_, b_, k in ((5, 20, "re"), (21, 120, "vi")):
        q = np.full(n, np.inf)
        for i in range(130, n):
            G = np.sign(X.m5[i]) if np.isfinite(X.m5[i]) else 0
            if G == 0 or tr[i] != tr[i - 125]: continue
            v = h if G > 0 else -l; j = np.arange(i - b_, i - a_ + 1); j = j[(v[j] > v[j - 1]) & (v[j] > v[j - 2]) & (v[j] >= v[j + 1]) & (v[j] >= v[j + 2])]; x = (v[j] - G * c[i]) / u[i]; x = x[x > 0]; q[i] = x.min() if len(x) else np.inf
        X[k] = q
    for k in H_:                                                                     # entra en i+1 y sale en i+k; todo el tramo contiguo y DESC
        f = np.full(n, np.nan); i = np.arange(n - k); ok = de[i] & (nd[i + k] == nd[i]) & (tr[i + k] == tr[i]) & lim[i + 1] & lim[i]; f[:n - k] = np.where(ok, (sal[i + k] - en[i + 1]) / u[i], np.nan); X[f"f{k}"] = f
        f = np.full(n, np.nan); f[:n - k] = np.where(de[i] & (nd[i + k] == nd[i]) & (tr[i + k] == tr[i]), (sal[i + k] - sal[i]) / u[i], np.nan); X[f"a{k}"] = f
    X["co"] = co; return X


def sueltas(x, k):
    """Sin superponer operaciones del mismo mercado."""
    out = []
    for _, q in x.groupby("sym"):
        u = -99
        for r, i in zip(q.index, q.i):
            if i >= u + k: out.append(r); u = i
    return x.loc[out]


def t(m): return m.mean() / m.std(ddof=1) * len(m) ** .5 if m.std() > 0 else 0.


if __name__ == "__main__":
    d, tmp = sys.argv[1:3]; pd.set_option("display.width", 200); pd.set_option("display.max_rows", 100)
    with Pool(4) as p: X = pd.concat(p.map(diario, [(s, d, tmp) for s in T.G.FUT]), ignore_index=True)
    for w in (1, 5): s = X.groupby("dia")[f"p{w}"].transform("sum"); n = X.groupby("dia")[f"p{w}"].transform("count"); a = (s - X[f"p{w}"]) / (n - 1).where(n >= 6); X[f"am{w}"] = np.concatenate([lugar(a[X.sym == s].to_numpy()) for s in X.sym.unique()])
    assert (X.groupby("sym").i.diff().dropna() == 1).all(); V = {}
    for w, k in itertools.product((1, 5), H_):
        b = (X[f"p{w}"] >= .5) & (X[f"am{w}"] >= .67) & X[f"f{k}"].notna(); g = np.sign(X[f"m{w}"]); V[f"C amplitud, mov {w}d", k] = (b, g, "f")
        for N in (20, 40, 60, 120): V[f"A trabado {N}, mov {w}d", k] = (b & (X[f"tb{N}"] <= .25), g, "f")
    for L, k in itertools.product((.5, 1.), (3, 5, 10, 20)): V[f"B doble pico a {L}", k] = ((X.m5.abs() > 1) & (X.re <= L) & (X.vi <= L) & X[f"f{k}"].notna(), np.sign(X.m5), "f")
    ll = X.set_index(["sym", "dia"]).index
    for nm, f in (("D aguantar trabado", "desc.parquet"), ("D aguantar doble pico", "picos_desc.parquet")):
        o = pd.read_parquet(Path(tmp) / f); o = o[(o.clase == "EVENTO") & (o.dos if "dos" in o else True) & (o.stop == 0)]; g = pd.Series(o.g.to_numpy(), pd.MultiIndex.from_arrays([o.sym, o.fecha])).reindex(ll).to_numpy()     # sólo las que llegaron vivas a las 16:30
        for k in (1, 3, 5, 10): V[nm, k] = (pd.Series(np.isfinite(g)) & X[f"a{k}"].notna(), pd.Series(g), "a")
    me = np.unique(X.dia[X.de] // 100); R, W = [], []
    for (nm, k), (b, g, c) in V.items():
        x = sueltas(X[b], k); y = g[x.index] * x[f"{c}{k}"] - x.co * (1 if c == "f" else 0); m = y.groupby(x.dia // 100).sum().reindex(me).fillna(0).to_numpy(); a = x.dia // 10000; W.append(m); R.append(dict(regla=nm, sesiones=k, ops=len(x), ops_mes=len(x) / len(me), neto=y.mean(), t=t(m), hasta2016=y[a <= 2016].mean(), t1=t(m[me <= 201612]), desde2017=y[a > 2016].mean(), t2=t(m[me > 201612]), mercados=int((y.groupby(x.sym).mean() > 0).sum())))
    R = pd.DataFrame(R); W = np.stack(W, 1); R.round(4).to_csv(DIR / "MAYOR.csv", index=False); print(R.sort_values("t", ascending=False).round(3).to_string(index=False)); Z = W - W.mean(0); ts = lambda A: A.mean(0) / A.std(0, ddof=1) * len(A) ** .5; az = np.array([ts(Z * g_.choice([-1, 1], len(Z))[:, None]).max() for _ in range(4000)]); j1, j2 = R.t1.idxmax(), R.t2.idxmax()
    out = dict(variantes=len(R), a_favor=int((R.neto > 0).sum()), mejor_t=round(R.t.max(), 2), t_del_azar_p90=round(float(np.quantile(az, .9)), 2), p_contra_la_mejor_del_azar=round(float((az >= R.t.max()).mean()), 3), elegida_hasta_2016=dict(regla=R.regla[j1], sesiones=int(R.sesiones[j1]), t_alli=round(R.t1[j1], 2), desde_2017=round(R.desde2017[j1], 3), t_fuera=round(R.t2[j1], 2)), elegida_desde_2017=dict(regla=R.regla[j2], sesiones=int(R.sesiones[j2]), t_alli=round(R.t2[j2], 2), hasta_2016=round(R.hasta2016[j2], 3), t_fuera=round(R.t1[j2], 2)), por_familia=R.groupby(R.regla.str[0]).agg(variantes=("t", "size"), t_mediano=("t", "median"), neto_mediano=("neto", "median")).round(3).to_dict("index")); print(json.dumps(out, indent=1, ensure_ascii=False)); (DIR / "RESUMEN.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
