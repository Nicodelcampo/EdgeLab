"""A: qué anticipa el estado sobre el día. B: las 26 estrategias armadas y las 472 de la memoria. Uso: estrategias.py MATRICES OPCIONES"""
# K68: ajusta — ver estado.py.
import glob, sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
MM, OP = Path(sys.argv[1]), Path(sys.argv[2])
import estado as E
from estado import B
ETF = lambda s: "QQQ" if s == "NQ" else "SPY"; m0 = B.M0
REV = "C2VZ DEVUELVE DEVUELVE_CON_MIEDO IBS_CON_MIEDO IBS_SESION IBS_US2 IBS_US2_1555 REVERSION_DE_DIA PANICO".split(); ROT = ["ORB_NQ", "RUPTURA_PREVIA"]


def a(sym):
    M = B.Mkt(sym, MM); F = E.fotos(OP, ETF(sym)); k = E.cruce(M.ses, F); H, L = M.rango(570, 955); O, C = M.p(571), M.p(955); Z = np.column_stack([M.p(570 + 15 * i) for i in range(26)]); r = np.diff(Z, axis=1); ran = (H - L) / M.u
    ac = (r[:, 1:] * r[:, :-1]).sum(1) / (r ** 2).sum(1); q = M.ok & (k >= 0) & np.isfinite(ran) & np.isfinite(ac) & (H > L); out = []
    for nom, y in (("rango del día (ATR)", ran), ("tendencia |C−A|/rango", np.abs(C - O) / (H - L)), ("autocorrelación 15 min", ac)):
        for med in ("dist", "neta_p", "gex_p", "vix_p"):
            x = F[med].to_numpy(); G = E.giros(len(x)); X = np.stack([np.roll(x, g)[k[q]] for g in G]); c = 0. if med == "dist" else None; yy = y[q]; d = E.contraste(yy, M.ses[q], X, c); s = E.contraste(E.sin_vix(yy, F.vix_p.to_numpy()[k[q]]), M.ses[q], X, c); an = M.ses[q] // 10000; h = lambda w: E.contraste(yy[w], M.ses[q][w], X[:, w], c)["brecha"]
            out.append(dict(merc=sym, medida=nom, estado=med) | {i: d[i] for i in ("alto", "bajo", "brecha", "p")} | dict(p_sin_vix=s["p"], hasta17=h(an < 2018), de18=h(an >= 2018)))
    return out


def leer(f):
    d = pd.read_csv(f); n = Path(f).name[:-7]; assert all(E.a5_bloque(int(x)) == "DESC" for x in d.sesion.unique()), n
    t = pd.to_datetime(d.entra_ny); u = pd.to_datetime(d.sale_ny); mi = lambda q: (q.dt.hour * 60 + q.dt.minute - 1440 * (q.dt.hour >= 18)).to_numpy(); d["ent"], d["sal"] = mi(t), mi(u); d["neto"] = np.nan
    for s, i in d.groupby("mercado").groups.items(): d.loc[i, "neto"] = d.R_bruto[i] - B.costo(s, d.ent[i].to_numpy(), np.minimum(d.sal[i].to_numpy(), 1000))[0] / d.U[i]
    if n == "YEN_PAGO": o = pd.read_csv(Path(__file__).parents[1] / "canasta_divisas_20261226/OPERACIONES.csv"); d["neto"] = d.sesion.map(o[o.pata.str.contains("YEN", case=False)].set_index("fecha").R_neto)   # su archivo redondea el ATR a cero
    assert np.isfinite(d.neto.dropna()).all(), n; return n, d.dropna(subset=["neto"])


def b(f):
    n, d = leer(f); P = []
    for s, g in d.groupby("mercado"):
        F = E.fotos(OP, ETF(s)); k = E.cruce(g.sesion, F); ind = s in B.INDICES; ret = np.zeros(len(g))
        if ind:                                                  # movimiento desde la foto (16:05) hasta la entrada, para ubicar el precio contra gamma cero
            M = B.Mkt(s, MM); ref = pd.Series(M.p(966), index=M.ses); i = np.searchsorted(M.ses, g.sesion); a = np.array([M.F[j, e - m0 - 1] if e > m0 else np.nan for j, e in zip(i, g.ent)], float); r0 = ref.reindex(F.index[np.maximum(k, 0)]).to_numpy(); ret = np.nan_to_num((a - r0) / g.precio_entrada.to_numpy() * 100)
        G = E.giros(len(F)); q = k >= 0; k, ret, g = k[q], ret[q], g[q]; P.append((g, *(np.stack([np.roll(F[c].to_numpy(), w)[k] for w in G]) + (ret if c == "dist" else 0) for c in ("dist", "neta_p", "gex_p", "vix_p"))))
    g = pd.concat([p[0] for p in P]); y, dia = g.neto.to_numpy(), g.sesion.to_numpy(); an = dia // 10000; f0 = E.fotos(OP, "SPY"); v = f0.vix_p.to_numpy()[np.maximum(E.cruce(dia, f0), 0)]; nn = min(p[1].shape[0] for p in P); out = []
    for j, c in enumerate(("dist", "neta_p", "gex_p", "vix_p")):
        X = np.concatenate([p[j + 1][:nn] for p in P], 1); co = 0. if c == "dist" else None; r = E.contraste(y, dia, X, co); s = E.contraste(E.sin_vix(y, v), dia, X, co); h = lambda w: E.contraste(y[w], dia[w], X[:, w], co)["brecha"]; md = np.median(dia)
        out.append(dict(estrategia=n, tipo="revierte" if n in REV else "ruptura" if n in ROT else "otra", estado=c, ops=len(y), neto=y.mean()) | r | dict(p_sin_vix=s["p"], mitad1=h(dia < md), mitad2=h(dia >= md)))
        if c == "dist":
            for z in (-.5, .5): out[-1][f"flip{z:+}"] = E.contraste(y, dia, X + z, co)["brecha"]
    return out


def memoria():
    """472 estrategias: brecha estandarizada por estado, y si el efecto va según sean de seguir o de revertir (medido por su relación con la tendencia del día)."""
    z = np.load(sorted(glob.glob("data/sinapsis/memoria_*.npz"))[-1], allow_pickle=True); ses = z["ses"]; q = np.array([E.a5_bloque(int(x)) == "DESC" for x in ses]); Y = z["Y"][:, q].astype(float); ses = ses[q]; print("sesiones DESC", q.sum(), "de", len(q)); F = E.fotos(OP, "SPY"); k = E.cruce(ses, F); M = B.Mkt("ES", MM); H, L = M.rango(570, 955); te = pd.Series(np.abs(M.p(955) - M.p(571)) / (H - L), index=M.ses).reindex(ses).to_numpy(); q = (k >= 0) & np.isfinite(te); Y, k, te = Y[:, q], k[q], te[q]
    W = np.isfinite(Y); ok = (W.sum(1) >= 60) & E.limpias(z); Y, W = Y[ok], W[ok]; cl, me = z["clase"][ok], z["mercado"][ok]; mu = np.nanmean(Y, 1, keepdims=True); sd = np.nanstd(Y, 1, keepdims=True); S = np.where(W, (Y - mu) / sd, 0.); t = (te - te.mean()) / te.std(); tipo = (S @ t) / W.sum(1); L = []; G = E.giros(len(F))
    for c in ("dist", "neta_p", "gex_p", "vix_p"):
        x = F[c].to_numpy(); T = []
        for g in G:
            v = np.roll(x, g)[k]; a, b_ = (v > 0, v < 0) if c == "dist" else (v > 2 / 3, v < 1 / 3); na, nb = W[:, a].sum(1), W[:, b_].sum(1); T.append(np.where((na >= 20) & (nb >= 20), (S[:, a].sum(1) / np.maximum(na, 1) - S[:, b_].sum(1) / np.maximum(nb, 1)) / np.sqrt(1 / np.maximum(na, 1) + 1 / np.maximum(nb, 1)), np.nan))
        T = np.array(T); f = {"nº |t|>2": lambda u: (np.abs(u) > 2).sum(), "máx |t|": lambda u: np.nanmax(np.abs(u)), "relación con el tipo": lambda u: np.corrcoef(u[np.isfinite(u)], tipo[np.isfinite(u)])[0, 1]}
        for cc in np.unique(cl): f[f"t media {cc}"] = lambda u, w=cl == cc: np.nanmean(u[w])
        for n, h in f.items(): v = np.array([h(u) for u in T]); L.append(dict(estado=c, medida=n, real=v[0], azar_mediana=np.median(v[1:]), azar_5=np.quantile(v[1:], .05), azar_95=np.quantile(v[1:], .95), p=(1 + (np.abs(v[1:] - np.median(v[1:])) >= abs(v[0] - np.median(v[1:]))).sum()) / len(v)))
        if c == "dist": o = np.argsort(-np.abs(np.nan_to_num(T[0])))[:8]; print("más movidas:", [(str(z["regla"][ok][i])[:38], str(me[i]), round(T[0][i], 1)) for i in o])
    return pd.DataFrame(L)


if __name__ == "__main__":
    fl = "%.3f"
    with Pool(4) as p: A = p.map_async(a, ("ES", "NQ")); R = p.map_async(b, sorted(glob.glob("docs/estrategias/*.csv.gz")), 1); X = p.apply_async(memoria); print("A\n", pd.DataFrame([r for x in A.get() for r in x]).to_string(index=False, float_format=fl)); T = pd.DataFrame([r for x in R.get() for r in x]); C = X.get()
    T.to_csv(Path(__file__).parent / "ESTRATEGIAS.csv", index=False, float_format="%.4f")
    for c in ("dist", "gex_p"): print("\nB", c); print(T[T.estado == c].drop(columns="estado").sort_values("p").to_string(index=False, float_format=fl))
    for c, g in T.groupby("estado"): q = g.p.dropna(); print(c, "con dato", len(q), "p<0,05:", (q < .05).sum(), "esperado", round(len(q) * .05, 1), "| z medio revierte", round(g[g.tipo == "revierte"].z.mean(), 2), "otra", round(g[g.tipo == "otra"].z.mean(), 2), "ruptura", g[g.tipo == "ruptura"].z.round(2).tolist())
    print("\nMEMORIA\n", C.to_string(index=False, float_format=fl))
