"""C: reglas propias del archivo contra niveles prestados de otras fechas. D: controles duros del estado, familias de la memoria y rupturas. Uso: a_fondo.py MATRICES OPCIONES"""
# K68: ajusta — ver estado.py.
import glob, sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
MM, OP = Path(sys.argv[1]), Path(sys.argv[2])
import estado as E, estrategias as S
from estado import B
from edgelab.sdk import senales as Q
m0 = B.M0; fl = "%.3f"; HORAS = np.arange(580, 901, 5)


def reglas(sym):
    M = B.Mkt(sym, MM); F = E.fotos(OP, S.ETF(sym)); k = E.cruce(M.ses, F); q0 = M.ok & (k >= 0); k = np.maximum(k, 0); real = pd.DataFrame(Q.cargar_con_pasado(sym).C[:, :966 - m0]).ffill(axis=1).to_numpy()[:, -1]
    i = pd.Series(np.arange(len(M.ses)), index=M.ses).reindex(F.index[k]).to_numpy(); q0 &= np.isfinite(i); i = np.nan_to_num(i).astype(int); ref, rr = M.p(966)[i], real[i]; atr = M.u / rr * 100; C5 = np.column_stack([M.p(h) for h in HORAS]); L5 = np.column_stack([M.rango(h - 5, h)[0] for h in HORAS]), np.column_stack([M.rango(h - 5, h)[1] for h in HORAS])
    dist = F.dist.to_numpy()[k] + (M.p(580) - ref) / rr * 100; pos = dist > 0; out = []
    for g in (0, *np.linspace(150, len(F) - 150, 24).astype(int)):
        niv = {}
        for c in ("call", "put", "flip"): x = ((F[c] / F.spot - 1) * 100).to_numpy(); y = np.roll(x, g)[k]; ad = pd.Series(atr).to_numpy(); kk = np.roll(np.arange(len(F)), g)[k]; ed = pd.Series(atr, index=M.ses).reindex(F.index[kk]).to_numpy(); niv[c] = (ref + (y if g == 0 else y * ad / ed) / 100 * rr)[:, None]
        for n, est, L, lado, modo in (("rechazo pared puts, gamma +", pos, "put", 1, 0), ("rechazo pared calls, gamma +", pos, "call", -1, 0), ("ruptura pared puts, gamma −", ~pos, "put", -1, 1), ("ruptura pared calls, gamma −", ~pos, "call", 1, 1), ("cruza gamma cero hacia abajo", None, "flip", -1, 1), ("cruza gamma cero hacia arriba", None, "flip", 1, 1)):
            Z = niv[L]; prev = C5[:, :-1]; now = C5[:, 1:]
            with np.errstate(invalid="ignore"): hit = (lado * (prev - Z) > 0) & (lado * (now - Z) > 0) & (lado * ((L5[1] if lado > 0 else L5[0])[:, 1:] - Z) <= 0) if modo == 0 else (lado * (prev - Z) < 0) & (lado * (now - Z) > 0)
            q = q0 & hit.any(1) & (est if est is not None else True); f = np.flatnonzero(q); T = B.operar(M, f, HORAS[1:][hit[f].argmax(1)], 955, lado, .3); out.append(T.assign(regla=n, giro=g))
    return pd.concat(out)


def tabla_c(T):
    L = []; T["neto"] = T.bruto - T.costo; sg = lambda t: t.groupby(["regla", "giro"]).bruto.mean().unstack()
    W = sg(T)
    for n, r in W.iterrows(): x = T[(T.regla == n) & (T.giro == 0)]; g = r.drop(0); an = x.fecha // 10000; L.append(dict(regla=n, ops=len(x), dias=x.fecha.nunique(), bruto=x.bruto.mean(), costo=x.costo.mean(), neto=x.neto.mean(), t=B.t_dia(x.neto, x.fecha), prestado=g.mean(), p=(1 + (g >= r[0]).sum()) / (len(g) + 1), hasta17=x.neto[an < 2018].mean(), de18=x.neto[an >= 2018].mean()))
    return pd.DataFrame(L)


def duro(sym):
    """Estado contra el día, quitando VIX, rango y resultado de los dos días previos."""
    M = B.Mkt(sym, MM); F = E.fotos(OP, S.ETF(sym)); k = E.cruce(M.ses, F); H, L = M.rango(570, 955); C = M.p(955); ran = (H - L) / M.u; O = M.p(571); r15 = np.diff(np.column_stack([M.p(570 + 15 * i) for i in range(26)]), axis=1); ac = (r15[:, 1:] * r15[:, :-1]).sum(1) / (r15 ** 2).sum(1); d1 = (C - M.ayer(C)) / M.u; X = np.column_stack([M.ayer(ran), M.ayer(ran, 2), M.ayer(d1), np.abs(M.ayer(d1)), M.ayer(d1, 2), F.vix_p.to_numpy()[np.maximum(k, 0)], F.vix_p.to_numpy()[np.maximum(k, 0)] ** 2]); q = M.ok & (k >= 0) & np.isfinite(X).all(1) & np.isfinite(ran) & np.isfinite(ac) & (H > L); X = np.c_[np.ones(q.sum()), X[q]]; out = []
    for nom, y in (("rango", ran), ("tendencia", np.abs(C - O) / (H - L)), ("autocorrelación", ac)):
        r = y[q] - X @ np.linalg.lstsq(X, y[q], rcond=None)[0]
        for c in ("dist", "neta_p", "gex_p"): x = F[c].to_numpy(); d = E.contraste(r, M.ses[q], np.stack([np.roll(x, g)[k[q]] for g in E.giros(len(x))]), 0. if c == "dist" else None); out.append(dict(merc=sym, medida=nom, estado=c, brecha=d["brecha"], p=d["p"]))
    return out


def familias():
    """Las 472 de la memoria: ganancia media en cada estado, por familia y mercado. Sale FAMILIAS.csv con una línea por estrategia."""
    z = np.load(sorted(glob.glob("data/sinapsis/memoria_*.npz"))[-1], allow_pickle=True); ses = z["ses"]; Fs = {e: E.fotos(OP, e) for e in ("SPY", "QQQ")}; R = []; M = B.Mkt("ES", MM); H, L = M.rango(570, 955); D = pd.DataFrame(dict(te=np.abs(M.p(955) - M.p(571)) / (H - L), ra=(H - L) / M.u, d=(M.p(955) - M.ayer(M.p(955))) / M.u), index=M.ses); D["ra1"], D["d1"] = D.ra.shift(), D.d.shift(); D = D.reindex(ses)
    for j in np.flatnonzero(E.limpias(z)):
        F = Fs[S.ETF(z["mercado"][j])]; k = E.cruce(ses, F); y = z["Y"][j].astype(float); q = np.isfinite(y) & (k >= 0) & np.isfinite(D.te.to_numpy()); v = F.gex_p.to_numpy()[np.maximum(k, 0)]; a, b = q & (v > 2 / 3), q & (v < 1 / 3)
        if min(a.sum(), b.sum()) < 20: continue
        X = np.c_[np.ones(q.sum()), D[["ra1", "d1"]].fillna(0).to_numpy()[q], np.nan_to_num(F.vix_p.to_numpy()[k[q]], nan=.5)]; r = np.full(len(y), np.nan); r[q] = y[q] - X @ np.linalg.lstsq(X, y[q], rcond=None)[0]; sd = y[q].std(); es = sd * np.sqrt(1 / a.sum() + 1 / b.sum())
        R.append(dict(campana=z["campana"][j], regla=z["regla"][j], mercado=z["mercado"][j], clase=z["clase"][j], dias=int(q.sum()), media=y[q].mean() / sd, gamma_alta=y[a].mean() / sd, gamma_baja=y[b].mean() / sd, t=(y[b].mean() - y[a].mean()) / es, t_controlada=(np.nanmean(r[b]) - np.nanmean(r[a])) / es, tipo=np.corrcoef(y[q], D.te.to_numpy()[q])[0, 1]))
    return pd.DataFrame(R)


def rupturas():
    out = []
    for n in S.ROT:
        _, d = S.leer(f"docs/estrategias/{n}.csv.gz"); M = B.Mkt("NQ", MM); F = E.fotos(OP, "QQQ"); k = E.cruce(d.sesion, F); d, k = d[k >= 0], k[k >= 0]; i = np.searchsorted(M.ses, d.sesion); ref = pd.Series(M.p(966), index=M.ses).reindex(F.index[k]).to_numpy(); ret = (M.F[i, d.ent.to_numpy() - m0 - 1] - ref) / d.precio_entrada.to_numpy() * 100; f0 = F.dist.to_numpy()[k]; an = d.sesion.to_numpy() // 10000; bajo = f0 + ret < 0; ses = M.ses[M.ok & (M.ses >= d.sesion.min()) & (M.ses <= F.index.max())]; sh = lambda w: (lambda s: s.mean() / s.std() * 252 ** .5)(d[w].groupby("sesion").neto.sum().reindex(ses, fill_value=0.)); meses = len(ses) / 21
        for nom, w in (("todas", bajo | ~bajo), ("bajo gamma cero", bajo), ("sobre gamma cero", ~bajo), ("foto de ayer negativa", f0 < 0), ("foto de ayer positiva", f0 >= 0), ("compras bajo", bajo & (d.lado == "COMPRA").to_numpy()), ("compras sobre", ~bajo & (d.lado == "COMPRA").to_numpy()), ("ventas bajo", bajo & (d.lado != "COMPRA").to_numpy()), ("ventas sobre", ~bajo & (d.lado != "COMPRA").to_numpy()), ("día a favor desde ayer", ret * np.where(d.lado == "COMPRA", 1, -1) > 0), ("día cae desde ayer", ret < 0), ("día sube desde ayer", ret >= 0)):
            y = d.neto[w]; out.append(dict(estrategia=n, grupo=nom, ops=int(w.sum()), por_mes=w.sum() / meses, neto=y.mean(), t=B.t_dia(y, d.sesion[w]), R_mes=y.sum() / meses, sharpe=sh(w), anios=f"{(y.groupby(an[w]).sum() > 0).sum()}/{len(np.unique(an[w]))}", mitad1=y[an[w] <= np.median(an)].mean(), mitad2=y[an[w] > np.median(an)].mean()))
    return pd.DataFrame(out)


if __name__ == "__main__":
    with Pool(4) as p:
        r, d, f, u = p.map_async(reglas, B.INDICES, 1), p.map_async(duro, ("ES", "NQ"), 1), p.apply_async(familias), p.apply_async(rupturas); print("D controles duros\n", pd.DataFrame([x for y in d.get() for x in y]).pivot_table(index=["medida", "estado"], columns="merc", values=["brecha", "p"]).round(3).to_string()); W = f.get(); U = u.get(); T = pd.concat(r.get())
    print("\nC\n", tabla_c(T).to_string(index=False, float_format=fl)); print("\nRUPTURAS\n", U.to_string(index=False, float_format=fl)); W.to_csv(Path(__file__).parent / "FAMILIAS.csv", index=False, float_format="%.3f"); g = W.groupby(["campana", "clase"]).agg(n=("t", "size"), dias=("dias", "median"), alta=("gamma_alta", "mean"), baja=("gamma_baja", "mean"), t=("t", "mean"), t_contr=("t_controlada", "mean"), tipo=("tipo", "mean")).reset_index(); print("\nFAMILIAS\n", g.sort_values("t").to_string(index=False, float_format=fl)); print(W.groupby("clase")[["t", "t_controlada"]].mean().round(2)); w = W[W.clase == "INDICES"]; print("índices: relación tipo–t", w.tipo.corr(w.t).round(3), "controlada", w.tipo.corr(w.t_controlada).round(3)); print(w[w.gamma_baja > 0].sort_values("t", ascending=False).head(15).drop(columns=["clase"]).to_string(index=False, float_format=fl))
