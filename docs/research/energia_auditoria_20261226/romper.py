"""Rehace ENERGIA_AL_REVES con la tabla de base.py y la corta por cada sospecha. Uso: PYTHONPATH=. python romper.py <base.pkl>"""
import sys, warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from edgelab import costos
B = pd.read_pickle(sys.argv[1]); COS = dict(CL=costos.friccion_rt_puntos("MCL", "base"), NG=costos.friccion_rt_puntos("NG", "base"))
def armar(s, ent="e571", sal="e955", umbral=.75, corte=.7, modo="repo", minv=0):
    R = B[s].copy(); f = pd.to_datetime(R.index.astype(str)); R["f"] = f; R["cont"] = np.r_[False, (np.diff(f) / np.timedelta64(1, "D")) <= 5]
    r = (R.hi - R.lo).where(R.hi > R.lo); tramo = (~R.cont).cumsum(); R["u"] = r.groupby(tramo).transform(lambda y: y.rolling(20, min_periods=10).mean().shift(1))
    pv = lambda x: x.shift(1).where(R.cont)
    if modo in ("repo", "sin_hoy"): v = R.u / pv(R.c955)
    elif modo == "puntos": v = R.u                                            # sin dividir por el precio
    elif modo == "cada_dia": v = (r / R.c955).groupby(tramo).transform(lambda y: y.rolling(20, min_periods=10).mean().shift(1))   # cada rango por su propio precio
    q = v.rolling(250, min_periods=100).rank(pct=True)
    if modo == "sin_hoy":                                                     # percentil contra las 250 anteriores, sin contar la propia
        V = v.to_numpy(); q = pd.Series(np.nan, R.index)
        for i in range(100, len(V)):
            h = V[max(0, i - 250):i]; h = h[np.isfinite(h)]
            if np.isfinite(V[i]) and len(h) >= 100: q.iloc[i] = (h < V[i]).mean()
    x = pv(R.c955 - R.e571) / R.u; d = x.rolling(60, min_periods=30).std().shift(1)
    R["x"], R["q"], R["alta"] = x, q, q > corte; R["op"] = (x.abs() > umbral * d) & np.isfinite(x) & np.isfinite(d) & np.isfinite(q)
    R["lado"] = -np.sign(x); R["bruto"] = R.lado * (R[sal] - R[ent]) / R.u; R["neto"] = R.bruto - COS[s] / R.u; R["cu"] = COS[s] / R.u; R["s"] = s
    ds = R.f.dt.dayofweek; R["dsem"] = ds; R["eia"] = ds == (2 if s == "CL" else 3); R["ayer_eia"] = R.eia.shift(1).fillna(False).astype(bool)
    dm = R.f.dt.day; R["roll"] = dm.between(12, 22) if s == "CL" else (dm >= 22); R["gap"] = (R.ap - R.ci.shift(1)).abs().where(R.cont) / R.u; R["corta"] = (R.m_fin < 1000); R["ayer_corta"] = R.corta.shift(1).fillna(False).astype(bool)
    return R[R.op & np.isfinite(R.neto)]
def T(**k): return pd.concat([armar(s, **k) for s in B])
def l(n, X, col="neto"):
    d = X.groupby(level=0)[col].sum(); m = X[col].groupby(X.index // 100).sum(); tt = lambda z: z.mean() / z.std() * len(z) ** .5
    print(f"{n:46s} ops {len(X):5d}  neto/op {X[col].mean():+.4f}  bruto/op {X.bruto.mean():+.4f}  t día {tt(d):+.2f}  t mes {tt(m):+.2f}")
if __name__ == "__main__":
    Z = T(); A = Z[Z.alta]; l("REGLA rehecha", A); l("volatilidad baja", Z[~Z.alta]); l("todo", Z)
    for s in B: l(s, A[A.s == s])
    print("-- medida de volatilidad"); [l("vol " + m, (lambda q: q[q.alta])(T(modo=m))) for m in ("puntos", "cada_dia", "sin_hoy")]
    print("-- entrada tarde"); [l("entra " + e, (lambda q: q[q.alta])(T(ent=e))) for e in ("e572", "e576", "e645")]
    print("-- contrato"); l("ventana de roll", A[A.roll]); l("fuera de la ventana de roll", A[~A.roll]); l("sin las reaperturas > 0,5 U (hoy)", A[~(A.gap > .5)]); l("salto dentro de sesión > 0,4 U", A[A.salto_int > .4 * A.u]); l("sin ese salto", A[~(A.salto_int > .4 * A.u)])
    print("-- hora"); mm = A.index // 100 % 100; mv = mm.isin([3, 11]); inv = mm.isin([12, 1, 2]); l("invierno (dic-feb)", A[inv]); l("marzo y noviembre", A[mv]); l("resto (hora de verano)", A[~inv & ~mv])
    for s in B:
        R = B[s]; f = pd.to_datetime(R.index.astype(str)); g = (R.e632 - R.e625).abs() / (R.hi - R.lo); e = f.dayofweek == (2 if s == "CL" else 3); w = f.month.isin([12, 1, 2]); print("  salto 10:25-10:32 en día EIA contra otros", s, "invierno", round(g[e & w].mean() / g[~e & w].mean(), 2), "verano", round(g[e & ~w].mean() / g[~e & ~w].mean(), 2))
    print("-- sesiones cortas"); l("hoy corta", A[A.corta]) if A.corta.sum() > 2 else print("  ops en sesión corta", A.corta.sum()); l("ayer corta", A[A.ayer_corta]) if A.ayer_corta.sum() > 2 else print("  ops con ayer corta", A.ayer_corta.sum()); l("sin cortas", A[~A.corta & ~A.ayer_corta])
    print("-- EIA"); l("día EIA", A[A.eia]); l("otros días", A[~A.eia]); l("ayer fue EIA", A[A.ayer_eia]); l("ni hoy ni ayer", A[~A.eia & ~A.ayer_eia])
    for a, b in (("e571", "e625"), ("e625", "e645"), ("e645", "e870"), ("e870", "e955")): z = A.lado * (A[b] - A[a]) / A.u; print(f"  tramo {a}-{b} bruto: EIA {z[A.eia].mean():+.4f} | otros {z[~A.eia].mean():+.4f} | todos {z.mean():+.4f}")
    print("-- 2020 y épocas"); y = A.index // 10000; print("meses de 2020 leídos (CL)", sorted(set(B["CL"].index[B["CL"].index // 10000 == 2020] // 100 % 100)), "ops 2020", (y == 2020).sum(), "neto/op", A.neto[y == 2020].mean().round(3)); l("sin 2020", A[y != 2020]); l("CL con precio < 30", A[(A.s == "CL") & (A.e571 < 30)]); l("hasta 2013", A[y < 2014]); l("2014-2019", A[(y >= 2014) & (y < 2020)]); l("desde 2020", A[y >= 2020]); l("desde 2022", A[y >= 2022])
    print("-- costo"); print("  costo en U:", A.groupby("s").cu.mean().round(4).to_dict())
    for k in (1.5, 2, 3): W = A.copy(); W["neto"] = W.bruto - W.cu * np.where(W.s == "NG", k, 1); l(f"gas a {k} veces el costo", W)
    d = A.groupby(level=0).neto.sum(); print("-- concentración: neto por día", round(d.mean(), 4), "sin 10 mejores", round(d.sort_values()[:-10].mean(), 4), "sin 10 peores", round(d.sort_values()[10:].mean(), 4), "recortado 5 % por lado", round(d[(d > d.quantile(.05)) & (d < d.quantile(.95))].mean(), 4), "mediana", round(d.median(), 4), "acierto", round((d > 0).mean(), 3))
    rng = np.random.default_rng(1); me = A.neto.groupby(A.index // 100).agg(["sum", "size"]).to_numpy(); bo = [(lambda q: q[:, 0].sum() / q[:, 1].sum())(me[rng.integers(0, len(me), len(me))]) for _ in range(4000)]; print("bootstrap por mes, neto/op 95 %", np.quantile(bo, [.025, .5, .975]).round(4), "error", np.std(bo).round(4), "meses", len(me))
    A[["s", "lado", "bruto", "neto"]].round(5).to_pickle(sys.argv[1] + ".ops")
