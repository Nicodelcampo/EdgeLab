"""Seis ideas con motivo previo, una versión de cada una, contra su control. Uso: COT_LEGADO=<tabla pública «legacy» de la CFTC> medir.py <matrices> [control]. Escribe TABLA.csv y MERCADOS.csv."""
# K68: ajusta — matrices sin el salto de contrato; la sesión del empalme y la siguiente no se operan. RECORRIDO: el primer cruce de un nivel arma la señal; las operaciones salen de `base.operar`.
import os, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np, pandas as pd
AQ = Path(__file__).resolve().parent; sys.path[:0] = [str(AQ.parent / "momentum_con_motivo_20261226")]
import base as B
from edgelab.sdk import cot as COT
J = lambda h: h - B.M0; SIN_COT = ("NKD",)


def preparar(s, d):
    M = B.Mkt(s, d); c = M.p(960); ay = M.ayer(c); q = pd.Series(c).ffill()
    return dict(M=M, c=c, ay=ay, x=(c - ay) / M.u, tend=np.mean([np.sign((q - q.shift(k)).to_numpy()) for k in (20, 60, 120)], 0))


def cargados(P, s):
    """+1 / −1 si los especuladores están en su quinto más comprado / vendido de 156 semanas; el informe del martes se usa desde el lunes."""
    d = pd.read_csv(os.environ["COT_LEGADO"], usecols=["report_date_as_yyyy_mm_dd", "cftc_contract_market_code", "open_interest_all", "noncomm_positions_long_all", "noncomm_positions_short_all"], dtype={"cftc_contract_market_code": str}); cod = COT.CODIGOS[COT.informe_de(s)][s]
    d = d[d.cftc_contract_market_code.str.strip().isin(cod)]; d["f"] = pd.to_datetime(d.report_date_as_yyyy_mm_dd.str[:10]); d = d[d.f < "2026-09-23"].sort_values("open_interest_all").drop_duplicates("f", keep="last").set_index("f").sort_index(); n = ((d.noncomm_positions_long_all - d.noncomm_positions_short_all) / d.open_interest_all).dropna(); r = n.rolling(156, min_periods=104).rank(pct=True)
    for a, b in COT.CON_ATRASO: r = r[(r.index < a) | (r.index > b)]
    f = (r.index + pd.to_timedelta(6 - r.index.dayofweek, unit="D")); z = pd.DataFrame(dict(f=f, r=r.to_numpy())).sort_values("f"); t = pd.DataFrame(dict(f=P["M"].fecha)); r = pd.merge_asof(t, z, on="f", tolerance=pd.Timedelta(days=6), allow_exact_matches=False).r.to_numpy(); return np.where(r >= .8, 1, np.where(r <= .2, -1, 0))


def pierde_tendencia(D):
    """Sesiones siguientes a una pérdida de la cartera de tendencia peor que el 5 % de sus 250 anteriores."""
    g = pd.DataFrame({s: pd.Series(np.r_[np.nan, P["tend"][:-1]] * P["x"], P["M"].ses) for s, P in D.items()}); r = g.mean(axis=1).where(g.notna().sum(axis=1) >= 8).dropna(); malo = r < r.rolling(250, min_periods=120).quantile(.05).shift(1); return pd.Series(np.r_[False, malo.to_numpy()[:-1]], r.index)


def cruce(M, alto, bajo, valido, tope=840):
    """Primer minuto desde 09:30 en que se pasa el nivel, si hasta ahí no se había pasado en la sesión. Entra al minuto siguiente."""
    H, L = M.H, M.L; a, b = J(570), J(tope); pre_h, pre_l = np.fmax.reduce(H[:, :a], 1), np.fmin.reduce(L[:, :a], 1); h, l = np.nan_to_num(H[:, a:b], nan=-np.inf) > alto[:, None], np.nan_to_num(L[:, a:b], nan=np.inf) < bajo[:, None]; k = b - a
    jh, jl = (np.where(z.any(1), z.argmax(1), k) for z in (h, l)); jh, jl = np.where(pre_h > alto, k, jh), np.where(pre_l < bajo, k, jl); ok = valido & (np.minimum(jh, jl) < k) & (jh != jl); return ok, np.where(jh < jl, 1.0, -1.0), 570 + np.minimum(jh, jl) + 1


def semana(P, corre=0.):
    M = P["M"]; w = (M.fecha - pd.to_timedelta(M.fecha.dayofweek, unit="D")); h, l = np.fmax.reduce(M.H, 1).astype(float), np.fmin.reduce(M.L, 1).astype(float); g = pd.DataFrame(dict(w=w, h=h, l=l)); S = g.groupby("w").agg(h=("h", "max"), l=("l", "min"), n=("h", "size")); pv = (w - pd.Timedelta(days=7)); a, b, n = (S[k].reindex(pv).to_numpy(float) for k in ("h", "l", "n"))
    a, b = a + corre * M.u, b - corre * M.u; g["cm"] = g.groupby("w").h.cummax().groupby(g.w).shift(1); g["cn"] = g.groupby("w").l.cummin().groupby(g.w).shift(1); a2, b2 = np.where(g.cm > a, np.inf, a), np.where(g.cn < b, -np.inf, b); return cruce(M, a2, b2, n >= 3)


def cien(P, corre=0.):
    M = P["M"]; h, l = pd.Series(np.fmax.reduce(M.H, 1).astype(float)), pd.Series(np.fmin.reduce(M.L, 1).astype(float)); a, b = h.rolling(100, min_periods=90).max().shift(1), l.rolling(100, min_periods=90).min().shift(1); sin = lambda z: (z.astype(float).rolling(40, min_periods=40).sum().shift(1) == 0).to_numpy(); u = M.u
    return cruce(M, np.where(sin(h > a), a + corre * u, np.inf), np.where(sin(l < b), b - corre * u, -np.inf), np.isfinite(a.to_numpy()))


def senales(D):
    """(idea, clase 1 = regla o 0 = control, mercado, filas, entrada, lado)"""
    S = []; f = lambda k, c, s, on, ent, g: S.append((k, c, s, np.flatnonzero(on & (np.nan_to_num(g) != 0)), ent, np.nan_to_num(g))); tp = pierde_tendencia(D); es, zn = D["ES"], D["ZN"]; dia = lambda P: pd.Series(P["x"], P["M"].ses)
    for s, P in D.items():
        M = P["M"]; t, x = M.ayer(P["tend"]), M.ayer(P["x"]); m = tp.reindex(M.ses).fillna(False).to_numpy(bool); f("1 TENDENCIA_PIERDE", 1, s, m & (np.abs(t) == 1), 571, -t); f("1 TENDENCIA_PIERDE", 0, s, m & (np.abs(t) < 1), 571, np.sign(x))
        if s not in SIN_COT:
            c = cargados(P, s); z = (M.p(600) - P["ay"]) / M.u
            for k, y, u, e in (("2 APRETADOS", z, .5, 601), ("3 LLAMADO_DE_MARGEN", x, 1., 571)): f(k, 1, s, c * y < -u, e, np.sign(y)); f(k, 0, s, c * y > u, e, np.sign(y))
        if s in (*B.INDICES, *B.BONOS):
            a, b = (pd.Series(Q["M"].ayer(Q["x"]), Q["M"].ses).reindex(M.ses).to_numpy() < -.5 for Q in (es, zn)); f("4 CAEN_JUNTOS", 1, s, a & b, 571, -np.ones(len(a))); f("4 CAEN_JUNTOS", 0, s, a ^ b, 571, -np.ones(len(a)))
        for k, fn in (("5 STOPS_DE_LA_SEMANA", semana), ("6 EXTREMO_DE_100", cien)):
            for c, v in ((1, 0.), (0, .25), (0, -.25)): ok, g, e = fn(P, v); f(k, c, s, ok, e, g)
    return S


def operar(D, S):
    def uno(z):
        k, c, s, i, e, g = z; T = B.operar(D[s]["M"], i, e if np.isscalar(e) else e[i], 955, g[i], 1.0, c); return T.assign(idea=k)
    with ThreadPoolExecutor(4) as p: T = pd.concat(list(p.map(uno, S)), ignore_index=True)
    T["n"] = T.bruto - T.costo; T["y"] = T.fecha // 10000; return T


def t_moneda(T, C, ds):
    """t del bruto por sorteo: cada fila de C da vuelta días enteros."""
    g = T.groupby("fecha").bruto.agg(["sum", "size"]); X = C[:, np.searchsorted(ds, g.index)] * g["sum"].to_numpy(); m = X.sum(1) / g["size"].sum(); return X.sum(1) / np.sqrt(((X - m[:, None] * g["size"].to_numpy()) ** 2).sum(1))


if __name__ == "__main__":
    d = Path(sys.argv[1])
    with ThreadPoolExecutor(4) as p: D = dict(zip(B.TODOS, p.map(lambda s: preparar(s, d), B.TODOS)))
    T = operar(D, senales(D))
    if len(sys.argv) > 2:          # altera el precio desde un minuto después de cada decisión en sesiones salteadas: la señal de esas sesiones no puede cambiar
        for corte, ideas in ((571, ("1", "3", "4")), (601, ("2",))):
            fs = np.unique(T.fecha)[::200]; E = {}
            for s, P in D.items():
                M = B.Mkt(s, d); i = np.isin(M.ses, fs)
                for k in "OHLCF": z = np.array(getattr(M, k)); z[np.ix_(i, np.arange(J(corte), z.shape[1]))] *= 1.03; setattr(M, k, z)
                E[s] = M
            D2 = {s: dict(D[s], M=E[s], **{k: v for k, v in zip(("c", "ay", "x", "tend"), (lambda M: (lambda c: (c, M.ayer(c), (c - M.ayer(c)) / M.u, np.mean([np.sign((pd.Series(c).ffill() - pd.Series(c).ffill().shift(q)).to_numpy()) for q in (20, 60, 120)], 0)))(M.p(960)))(E[s]))}) for s in D}
            U = operar(D2, senales(D2)); key = ["idea", "clase", "sym", "fecha", "ent"]; h = lambda A: set(map(tuple, A[A.fecha.isin(fs) & A.idea.str[0].isin(ideas)][key + ["lado"]].to_numpy())); a, b = h(T), h(U); print(f"control de futuro {corte // 60}:{corte % 60:02d} ideas {ideas}: revisadas {len(a)}, distintas {len(a ^ b)}")
        i = T[(T.idea.str[0].isin(["5", "6"])) & (T.clase == 1)]; mal = 0
        for r in i.itertuples(): M = D[r.sym]["M"]; j = np.searchsorted(M.ses, r.fecha); w = slice(0, int(r.ent) - B.M0); e = np.nanmax(M.H[j, w]) if r.lado > 0 else np.nanmin(M.L[j, w]); u = M.H[j, int(r.ent) - B.M0 - 1] if r.lado > 0 else M.L[j, int(r.ent) - B.M0 - 1]; mal += not (e == u or np.isnan(u))
        print("cruces:", len(i), "| el minuto anterior a la entrada no es el extremo de la sesión hasta ahí:", mal); sys.exit()
    ds = np.unique(T.fecha); C = np.random.default_rng(5).choice([-1., 1.], (1000, len(ds))); F, Z = [], []
    for k, x in T.groupby("idea"):
        a, b = x[x.clase == 1], x[x.clase == 0]; Z.append(np.abs(t_moneda(a, C, ds))); q = a.groupby("fecha").n.sum().sort_values(); F.append(dict(idea=k, ops=len(a), dias=len(q), mes=len(q) / 144, bruto=a.bruto.mean(), t_bruto=B.t_dia(a.bruto, a.fecha), costo=a.costo.mean(), neto=a.n.mean(), t_neto=B.t_dia(a.n, a.fecha), control=b.bruto.mean(), ops_control=len(b), par=a.n[a.y % 2 == 0].mean(), impar=a.n[a.y % 2 == 1].mean(), de20=a.n[a.y >= 2020].mean(), sin5=q.iloc[:-5].sum() / len(a), mercados=f"{(a.groupby('sym').n.mean() > 0).sum()}/{a.sym.nunique()}"))
    F = pd.DataFrame(F); mx = np.max(Z, 0); F["p_mejor_de_6"] = [(mx >= t).mean() for t in F.t_bruto]; F.round(4).to_csv(AQ / "TABLA.csv", index=False); pd.set_option("display.width", 260); pd.set_option("display.max_columns", 40); print(F.round(3).to_string(index=False)); print("listón 95 % del mejor de seis:", np.quantile(mx, .95).round(2))
    cl = {**{s: "índices" for s in (*B.INDICES, "EMD", "NKD")}, **{s: "metales" for s in B.METALES}, **{s: "energía" for s in B.ENERGIA}, **{s: "bonos" for s in B.BONOS}, **{s: "divisas" for s in B.DIVISAS}}; G = T[T.clase == 1].assign(grupo=lambda z: z.sym.map(cl)).groupby(["idea", "grupo"]).agg(ops=("n", "size"), bruto=("bruto", "mean"), neto=("n", "mean")).round(3); G.to_csv(AQ / "MERCADOS.csv"); print(G.unstack().to_string())
