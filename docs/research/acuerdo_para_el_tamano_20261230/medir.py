"""K68: ajusta — matrices de base.py; las operaciones vienen sin empalmes. T, R, Z y ORB_NQ en una sola tabla: ¿el acuerdo entre mercados y el modelo junto dicen cuánto arriesgar? Uso: medir.py MATRICES OPERACIONES.pkl. Sólo DESC; no guarda operaciones."""
import sys
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import numpy as np, pandas as pd
AQ = Path(__file__).resolve().parent
_s = spec_from_file_location("metodo", AQ.parent / "metodo_factores_20261230" / "metodo.py"); MT = module_from_spec(_s); sys.modules["metodo"] = MT; _s.loader.exec_module(MT)
from edgelab.holdout import a5_bloque  # noqa: E402
from edgelab.sdk import barrido as R, contexto_minuto as CM  # noqa: E402
from edgelab.sdk.tanda import exigir_subido  # noqa: E402
CUATRO = ("T", "R", "Z", "ORB_NQ")


def tabla(archivo, X):
    F = []
    for a in pd.read_pickle(archivo):
        if a[0] in CUATRO: t = a[-1]; F.append(pd.DataFrame(dict(regla=a[0], mercado=a[1], ses=t.fecha.astype(int), minuto=t.m0.astype(int) - 360, lado=t.lado, r=t.b - t.costo)))
    T = pd.concat(F); return T[T.ses.map(a5_bloque).eq("DESC") & (T.ses >= 20090101)].sort_values(["ses", "minuto", "regla"], kind="stable").reset_index(drop=True)


def acuerdo(X, T):
    P, _, _, V = MT.avisos(X, 571, 955); s = pd.Series(0., T.index); vale = pd.Series(False, T.index); k = np.searchsorted(P.index, T.ses); ok = (k < len(P)) & (P.index.to_numpy()[np.minimum(k, len(P) - 1)] == T.ses.to_numpy())
    for m in P:
        if m == "NQ": continue
        c = V["NQ"].rolling(60, min_periods=45).corr(V[m]).shift(1).reindex(P.index).to_numpy(); a = np.where(np.abs(c) >= .3, np.sign(c), 0.) * P[m].to_numpy(); z = np.where(ok, a[np.minimum(k, len(a) - 1)], np.nan); s += np.nan_to_num(z) * T.lado; vale |= np.isfinite(z)
    return s.where(vale)


def tamano(f, y):
    """1,5 / 1 / 0,5 por tercio, con cortes de los años anteriores."""
    w = pd.Series(np.nan, f.index)
    for a in np.unique(y):
        antes = f[(y < a) & f.notna()]
        if len(antes) >= 100: q = (y == a) & f.notna(); w[q] = np.where(f[q] >= antes.quantile(2 / 3), 1.5, np.where(f[q] <= antes.quantile(1 / 3), .5, 1.))
    return w


def sharpe(g, ses): d = pd.Series(np.asarray(g)).groupby(np.asarray(ses)).sum(); return float(d.mean() / d.std() * len(d) ** .5 / (len(np.unique(np.asarray(ses) // 100)) / 12) ** .5)


def juicio(nom, f, T, az):
    y = T.ses // 10000; w = tamano(f, y); q = w.notna(); t, w, y, f = T[q].reset_index(drop=True), w[q].reset_index(drop=True), y[q].reset_index(drop=True), f[q].reset_index(drop=True); r = t.r.to_numpy()
    c = np.corrcoef(f, r)[0, 1]; nulo = np.array([np.corrcoef(np.roll(f, k), r)[0, 1] for k in R.corridas(len(f), 500, az)]); mej = lambda s: sharpe(w[s] * r[s], t.ses[s]) - sharpe(r[s], t.ses[s]); nw = np.array([sharpe(np.roll(w, k) * r, t.ses) for k in R.corridas(len(f), 500, az)]); to = pd.Series(True, t.index); d = dict(medida=nom, ops=len(t), corr=c, p=(1 + (nulo >= c).sum()) / 501, sharpe_parejo=sharpe(r, t.ses), sharpe_variable=sharpe(w * r, t.ses), p_tamano=(1 + (nw >= sharpe(w * r, t.ses)).sum()) / 501, alto=r[w == 1.5].mean(), medio=r[w == 1].mean(), bajo=r[w == .5].mean(), mejora_impares=mej(y % 2 == 1), mejora_pares=mej(y % 2 == 0), mejora_2020=mej(y >= 2020))
    return d | {f"dif_{k}": r[(w == 1.5) & (t.regla == k)].mean() - r[(w == .5) & (t.regla == k)].mean() for k in CUATRO} | {f"n_{k}": int((t.regla == k).sum()) for k in CUATRO}


def main(D, archivo):
    X = {s: MT.O.B.Mkt(s, D) for s in MT.O.B.TODOS if s != "EMD"}; T = tabla(archivo, X); az = np.random.default_rng(30); a = acuerdo(X, T); s, e = CM.contexto(X, T); W = pd.concat([s, e], axis=1); W["acuerdo"] = a.fillna(0) / 3
    for k in CUATRO: W[f"es {k}"] = (T.regla == k) * 1.
    y = (T.ses // 10000).to_numpy(); print("operaciones", T.regla.value_counts().to_dict()); F = [juicio("ACUERDO", a, T, az)]
    for nom, Z in (("JUNTOS", W), ("JUNTOS sin acuerdo", W.drop(columns="acuerdo"))): j = R.juzgar(Z, T.r, y, np.random.default_rng(30), veces=200, aprende_min=500, dia=T.ses); print(nom, round(j["corr"], 4), "p", round(j["p"], 3)); F.append(juicio(nom, pd.Series(j["pronostico"]), T, az))
    t = pd.DataFrame(F).round(4); t.to_csv(AQ / "TABLA.csv", index=False); print(t.T.to_string()); g = a.clip(-4, 4); q = a.notna(); z = T.r[q].groupby(g[q]).agg(["size", "mean"]).round(3); z.to_csv(AQ / "SALDO.csv"); print(z.T.to_string())


if __name__ == "__main__": exigir_subido(AQ); main(Path(sys.argv[1]), sys.argv[2])
