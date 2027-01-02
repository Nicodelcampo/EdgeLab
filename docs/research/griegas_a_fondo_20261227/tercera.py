"""K68: excluye — sesiones con empalme afuera. Segunda ronda de IDEAS.md y las griegas como condición de las 19 reglas. Uso: tercera.py CARPETA MEJORAR.pkl"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
from reglas import AQUI, H, INDICES, armar, cadenas, costo, en, eventos, flujos, grande, mercados, t_dia
from puntaje import pendiente
from segunda import puesto
from edgelab.sdk import senales as S


def main():
    D = Path(sys.argv[1]); MM = mercados(); Z = cadenas(D); X = pd.read_pickle(sys.argv[2]); T, K, P = [], [], []; v = S._cboe()[["vix_open", "vix_close"]].dropna()
    for s, M in MM.items():
        z = Z[s]; a, C, u, pc, pos, ok = armar(s, M, z); r = {t: u(t) / pc - 1 for t in (630, 780, 840, 900, 930)}; f = flujos(z, pos, r); c = costo(s, M, a, u); q = ok & M.pedidas(); mov = lambda x, y: (u(y) - u(x)) / a; fila = np.clip(np.nan_to_num(pos).astype(int), 0, len(z["fecha"]) - 1)
        tam = np.nan_to_num(S._de_la_vispera(M, pd.read_csv(AQUI.parent / "cadenas_causales_20261227" / "SERIES.csv.gz", parse_dates=["fecha"], index_col=0)[f"tamano_{s}"])); R = {}; g13 = en(z["M"][fila, 2, 0, H[840]] + z["M"][fila, 2, 1, H[840]], r[780])
        for k, t, g in (("G4", 840, f["gA", 840]), ("G5", 780, g13)): w = -g * r[t] * 100 + tam * r[t]; R[k] = (np.sign(r[t]), (w * r[t] > 0) & grande(w), t, 955)
        dias = pd.to_datetime(pd.Series(M.ses.astype(str))); hoy = v.vix_open.reindex(dias).to_numpy(); ayer = S._de_la_vispera(M, v.vix_close); dv = np.log(ayer / hoy); gap = u(575) / pc - 1; A = pd.DataFrame(dict(d=dv, g=gap)); b = (A.d.rolling(250, min_periods=120).cov(A.g) / A.g.rolling(250, min_periods=120).var()).shift(1).to_numpy(); res = dv - b * gap; w = f["vA"] * res
        R["V4"] = (np.sign(w), grande(w), 575, 955); R["V5"] = (np.sign(w), grande(w) & (dv > 0) & (w > 0), 575, 955); fed = eventos(M.ses, ["FOMC_DECISION"], 840); R["R1"] = (-np.ones(len(a)), fed, 885, 955); R["R1 seguir"] = (np.sign(u(885) - u(840)), fed, 885, 955); R["R1 con el día"] = (np.sign(u(885) - pc), fed, 885, 955)
        for k, (l, w, x, y) in R.items(): e = l * mov(x, y); T.append(pd.DataFrame(dict(regla=k, mercado=s, fecha=M.ses, si=np.where(q & w & (l != 0), e, np.nan), no=np.where(q & ~w & (l != 0), e, np.nan), costo=c)))
        b = lambda x: np.where(ok, x, np.nan); K.append(pd.DataFrame(dict(mercado=s, fecha=M.ses, gamma=puesto(b(f["gamma", "previo"])), vence_hoy=puesto(b(f["vence", "previo"])), vencio_ayer=puesto(b(f["otros"][:, 2])), vanna=puesto(b(f["vanna", "previo"])))))
    T, K = pd.concat(T), pd.concat(K); F = []; pd.set_option("display.width", 250, "display.max_columns", 30)
    for k in T.regla.unique():
        for e, d in (("todo", 0), ("2018+", 20180101), ("2022+", 20220101)):
            x = T[(T.regla == k) & (T.fecha >= d)]; y = x.dropna(subset=["si"]); F.append(dict(regla=k, desde=e, ops=len(y), dias_mes=y.fecha.nunique() / max((x.fecha // 100).nunique(), 1), bruto=y.si.mean(), costo=y.costo.mean(), neto=(y.si - y.costo).mean(), t=t_dia(y.si - y.costo, y.fecha), sin_condicion=x.no.mean(), **{s: y[y.mercado == s].si.mean() for s in INDICES}))
    F = pd.DataFrame(F); F.round(4).to_csv(AQUI / "SEGUNDA_RONDA.csv", index=False); print(F.round(3).to_string()); y = T[(T.regla == "R1")].dropna(subset=["si"]); y = y.groupby("fecha").si.mean(); print("Fed por año", y.groupby(y.index // 10000).agg(["mean", "size"]).round(2).T.to_string()); print("mediana", y.median().round(3), "sin los 5 mejores", y.sort_values()[:-5].mean().round(3))
    X = X.merge(K, on=["mercado", "fecha"], how="left", suffixes=("", "_g")); G = []; L = ["gamma", "vence_hoy", "vencio_ayer", "vanna"]
    for n in list(X.regla.unique()) + ["TODAS SEGUIDORAS", "TODAS CONTRARIAS"]:
        x = X[(X.regla == n) | (X.clase.str.upper() + "S" == n.replace("TODAS ", ""))]; f = dict(regla=n, ops=int(x.gamma.notna().sum()))
        if f["ops"] < 80: continue
        for k in L: b = pendiente(x.R, x[k], x.fecha, x.regla); f |= {k: b[0], "t_" + k: b[1]}
        ne = x.R - x.costoR; f |= dict(neto_gamma_baja=ne[x.gamma < 1 / 3].mean(), neto_gamma_alta=ne[x.gamma > 2 / 3].mean()); G.append(f)
    G = pd.DataFrame(G); G.round(4).to_csv(AQUI / "COMO_CONDICION.csv", index=False); print(G.round(3).to_string())


if __name__ == "__main__": main()
