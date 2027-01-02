"""1: qué versión de la gamma anticipa mejor si el día sigue o revierte. 2: contra sustitutos más simples. 3: qué se puede esperar al aplicarla. Uso: importancia.py MATRICES OPCIONES"""
# K68: ajusta — matrices de momentum_con_motivo_20261226/base.py; los estados son porcentuales.
import glob, sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
MM, OP = Path(sys.argv[1]), Path(sys.argv[2]); sys.path.insert(0, str(Path(__file__).parents[1] / "gamma_regimen_todas_20261226"))
import estado as E
from estado import B
IND = ("ES", "NQ", "YM", "RTY"); G = 100


def tabla_fotos():
    """Todas las medidas conocidas al cierre de la víspera, en su puesto del último año (las que son signo quedan como signo). Alto = debería revertir."""
    P = {}; d = {s: pd.read_csv(OP / f"definiciones_{s}.csv").set_index("fecha") for s in ("SPY", "QQQ")}; n = {s: E.fotos(OP, s) for s in ("SPY", "QQQ")}; ix = d["SPY"].index
    for s in d:
        for c in d[s]: P[f"{s} {c}"] = E.puesto(d[s][c])
        P[f"{s} signo"] = (n[s].neta > 0).astype(float); P[f"{s} distancia a gamma cero"] = E.puesto(n[s].dist)
    P["GEX público"] = n["SPY"].gex_p; P["mezcla SPY, QQQ y GEX"] = pd.concat([P["SPY todo"], P["QQQ todo"], P["GEX público"]], axis=1).mean(axis=1, skipna=False)
    v = pd.read_parquet("data/m1nt8/cboe_volatility_daily.parquet"); f = next((c for c in v.columns if "date" in c.lower() or "fecha" in c.lower()), None); v.index = pd.to_datetime(v[f] if f else v.index).strftime("%Y%m%d").astype(int); v = v[~v.index.duplicated()].sort_index(); s = n["SPY"].spot; r = np.log(s).diff()
    P["− VIX"] = 1 - E.puesto(v.vix_close); P["− VIX9D/VIX"] = 1 - E.puesto((v.vix9d_close / v.vix_close).dropna()); P["− volatilidad de 20 días"] = 1 - E.puesto(r.rolling(20).std()); P["− volatilidad de 5 días"] = 1 - E.puesto(r.rolling(5).std()); P["precio contra media de 20"] = E.puesto(s / s.rolling(20).mean() - 1); P["resultado de ayer"] = E.puesto(r); P["resultado de 5 días"] = E.puesto(r.rolling(5).sum())
    P["precio contra media de 10"], P["precio contra media de 50"] = E.puesto(s / s.rolling(10).mean() - 1), E.puesto(s / s.rolling(50).mean() - 1); P["GAMMA SPY + PRECIO 20"] = (P["SPY todo"] + P["precio contra media de 20"]) / 2; P["GEX PÚBLICO + PRECIO 20"] = (P["GEX público"] + P["precio contra media de 20"]) / 2
    return pd.DataFrame({k: x.reindex(ix) for k, x in P.items()})


def dia(sym):
    M = B.Mkt(sym, MM); H, L = M.rango(570, 955); O, C = M.p(571), M.p(955); r = np.diff(np.column_stack([M.p(570 + 15 * i) for i in range(26)]), axis=1); te = np.abs(C - O) / (H - L); ac = (r[:, 1:] * r[:, :-1]).sum(1) / (r ** 2).sum(1); ra = (H - L) / M.u; q = M.ok & np.isfinite(te) & np.isfinite(ac) & (H > L)
    z = lambda x: (x - x[q].mean()) / x[q].std(); return pd.DataFrame(dict(sigue=(z(te) + z(ac)) / 2, rango1=M.ayer(ra), rango2=M.ayer(ra, 2), sigue1=M.ayer((z(te) + z(ac)) / 2)), index=M.ses)[q]


def medir(x):
    """Correlación de cada medida con «el día sigue», media de los cuatro índices, contra la serie corrida; sola y quitando los controles."""
    nom, V, ses, Y, K, giros = x; k = E.cruce(ses, V); out = []
    for g in giros:
        v = np.roll(V.to_numpy(float), g, 0)[np.maximum(k, 0)]; v[k < 0] = np.nan; C = []
        for y, X in zip(Y, K):
            q = np.isfinite(y) & np.isfinite(v).all(1) & (np.isfinite(X).all(1) if X is not None else True); a, b = v[q, 0], y[q]; Z = np.c_[np.ones(q.sum()), v[q, 1:], *((X[q],) if X is not None else ())]
            a, b = (w - Z @ np.linalg.lstsq(Z, w, rcond=None)[0] for w in (a, b)); C.append(np.corrcoef(a, b)[0, 1])
        out.append((np.mean(C), min(np.sign(C)) == max(np.sign(C))))
    c = np.array([o[0] for o in out]); return nom, c[0], (1 + (c[1:] <= c[0]).sum()) / len(c), (c[0] - c[1:].mean()) / c[1:].std(), out[0][1]


def costo_tipico():
    """Costo de una operación intradía de índices en desvíos de su resultado diario: mediana de las armadas que operan de 09:30 a 15:55."""
    import estrategias as S
    c = []
    for f in sorted(glob.glob("docs/estrategias/*.csv.gz")):
        _, d = S.leer(f); d = d[d.mercado.isin(IND) & (d.ent >= 570)]
        if len(d) > 100: c.append((d.R_bruto - d.neto).mean() / d.groupby(["mercado", "sesion"]).R_bruto.sum().std())
    print("costo en desvíos, por estrategia", np.round(c, 3)); return float(np.median(c))


def esperable(F, costo):
    """Con la memoria: tipo medido en unos años, mejora en los otros. Sin elegir nada por la ganancia."""
    z = np.load(sorted(glob.glob("data/sinapsis/memoria_*.npz"))[-1], allow_pickle=True); ok = E.limpias(z) & (z["clase"] == "INDICES"); Y = z["Y"][ok].astype(float); ses = z["ses"]; k = E.cruce(ses, F); D = dia("ES").sigue.reindex(ses).to_numpy(); R = []
    for g in (0, *np.unique(np.linspace(126, len(F) - 126, G).astype(int))):
        v = np.roll(F["elegida"].to_numpy(), g)[np.maximum(k, 0)]; v[k < 0] = np.nan; fila = []
        for impar in (0, 1):
            a, b = (ses // 10000 % 2 == impar), (ses // 10000 % 2 != impar); a, b = a & np.isfinite(D), b & np.isfinite(v); W = np.isfinite(Y); n = (W & a).sum(1); d = np.where(a, D - np.nanmean(D[a]), 0.); tipo = np.nansum(np.where(W, Y - np.nanmean(Y, 1, keepdims=True), 0) * d, 1) / np.maximum(n, 1) / np.nanstd(D[a]); ba, al = b & (v < 1 / 3), b & (v > 2 / 3); u = (n >= 60) & ((W & ba).sum(1) >= 20) & ((W & al).sum(1) >= 20); m = lambda w: np.nanmean(np.where(w, Y, np.nan), 1)
            fila.append(pd.DataFrame(dict(camp=z["campana"][ok][u], tipo=tipo[u], baja=m(ba)[u], alta=m(al)[u], todas=m(b)[u], medio=m(b & (v >= 1 / 3) & (v <= 2 / 3))[u])))
        t = pd.concat(fila); t["grupo"] = pd.cut(t.tipo, [-9, -.05, .1, .25, 9], labels=["revierte", "neutra", "sigue algo", "sigue mucho"]); R.append(t.groupby("grupo", observed=False)[["todas", "baja", "medio", "alta"]].mean().assign(n=t.groupby("grupo", observed=False).size(), pagan_siempre=(t.todas > costo).groupby(t.grupo, observed=False).mean(), pagan_baja=(t.baja > costo).groupby(t.grupo, observed=False).mean(), pasan=((t.todas <= costo) & (t.baja > costo)).groupby(t.grupo, observed=False).mean(), sin_alta=t.assign(x=(t.baja + t.medio) / 2).groupby("grupo", observed=False).x.mean(), giro=g))
    return pd.concat(R)


if __name__ == "__main__":
    P = tabla_fotos(); D = [dia(s) for s in IND]; ses = np.unique(np.concatenate([d.index for d in D])); Y = [d.sigue.reindex(ses).to_numpy() for d in D]; con = ["rango1", "rango2", "sigue1"]; K = [d[con].reindex(ses).to_numpy() for d in D]; an = ses // 10000; gi = [0, *np.unique(np.linspace(126, len(P) - 126, G).astype(int))]; T = []; comun = P.dropna().index; Pc = P.loc[comun]; simples = [c for c in P if c.startswith("−") or c == "precio contra media de 20" or c.startswith("resultado")]
    print("días en común", len(comun), comun.min(), comun.max(), "sesiones", len(ses)); f = lambda q: [np.where(q, y, np.nan) for y in Y]; no = [None] * 4
    for c in P:
        T += [((c, "sola"), Pc[[c]], ses, Y, no, gi), ((c, "impares"), Pc[[c]], ses, f(an % 2 == 1), no, [0]), ((c, "pares"), Pc[[c]], ses, f(an % 2 == 0), no, [0]), ((c, "quita días previos"), Pc[[c]], ses, Y, K, gi)]
        if c not in simples: T.append(((c, "quita todo lo simple"), Pc[[c, *simples]], ses, Y, K, gi))
        else: T.append(((c, "quita gamma"), Pc[[c, "QQQ todo", "SPY todo", "GEX público"]], ses, Y, K, gi))
    with Pool(4) as p: R = p.map(medir, T, 4)
    A = {}
    for (c, q), r, pv, z, mismo in R: A.setdefault(c, {}).update({q: r, **({f"p {q}": pv} if q not in ("impares", "pares") else {}), **({"4 de 4": mismo} if q == "sola" else {})})
    A = pd.DataFrame([{"medida": c, **v} for c, v in A.items()]).sort_values("sola"); print(A.to_string(index=False, float_format="%.3f", na_rep="")); A.to_csv(Path(__file__).parent / "DEFINICIONES.csv", index=False, float_format="%.4f"); print(P[["SPY todo", "QQQ todo", "GEX público", "QQQ signo", "− VIX", "− volatilidad de 5 días", "precio contra media de 20"]].corr().round(2).to_string())
    NN = ("SPY todo", "GEX público", "precio contra media de 20", "GAMMA SPY + PRECIO 20", "− VIX"); c = costo_tipico(); print("costo típico", round(c, 3))
    with Pool(4) as p: XX = p.starmap(esperable, [(P.loc[comun, [n]].rename(columns={n: "elegida"}), c) for n in NN], 1)
    for n, X in zip(NN, XX):
        r = X[X.giro == 0].drop(columns="giro"); g = X[X.giro != 0]; dif = lambda t: t.baja - t.alta; r["baja−alta"] = dif(r); az = lambda k, i: g.loc[[i], k]
        r["p"] = [(1 + (dif(g.loc[[i]]) >= dif(r.loc[[i]]).iloc[0]).sum()) / (g.giro.nunique() + 1) for i in r.index]; r["pasan_azar"] = [az("pasan", i).median() for i in r.index]; r["pagan_baja_azar"] = [az("pagan_baja", i).median() for i in r.index]; r["p_pagan"] = [(1 + (az("pagan_baja", i) >= r.pagan_baja[i]).sum()) / (g.giro.nunique() + 1) for i in r.index]; print("\nesperable con", n); print(r.to_string(float_format="%.3f"))
