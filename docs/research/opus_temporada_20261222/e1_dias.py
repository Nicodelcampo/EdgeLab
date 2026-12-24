"""E1: ¿sobrevive el DAX/CAC en horario de EE.UU.? Sin elegir días; elección de días corregida (máximo sobre 31 subconjuntos) con ventana al azar dentro de cada trimestre."""
import itertools, json, numpy as np, pandas as pd
from comun import *
rng = np.random.default_rng(7); out = {}
for sy in (("DEUIDXEUR",), ("FRAIDXEUR",), ("DEUIDXEUR", "FRAIDXEUR")):
    Ms = [Mk(s, 1) for s in sy]; X = pd.concat([pd.DataFrame({"g": (z := M.ret(930, 1320, 1.5))[0], "c": z[1]}, index=M.ses) for M in Ms]).groupby(level=0).mean().dropna(); ses = X.index.to_numpy(); net = (X.g - X.c).to_numpy(); dq = dias_q(ses); dow = pd.to_datetime(ses.astype(str)).weekday.to_numpy(); temp = (dq >= 10) & (dq <= 45); k = "+".join(s[:3] for s in sy)
    out[k + "_todos"] = {**resumen(ses[temp], net[temp], ses, X.g.to_numpy()[temp]), "fuera": round(net[~temp].mean(), 4)}
    for d in range(5): out[k + f"_d{d}"] = {"temp": round(net[temp & (dow == d)].mean(), 4), "fuera": round(net[~temp & (dow == d)].mean(), 4)}
    for nom, a, b in (("placebo_52_87", 52, 87), ("post_46_80", 46, 80), ("10_27", 10, 27), ("28_45", 28, 45), ("pre_m10_9", -10, 9)): w = (dq >= a) & (dq <= b); out[k + "_" + nom] = dict(n=int(w.sum()), neto=round(net[w].mean(), 4), t=round(t_(net[w]), 2))
    subs = [s for n in range(1, 6) for s in itertools.combinations(range(5), n)]; Q = (pd.to_datetime(ses.astype(str)).to_period("Q")).astype(str).to_numpy(); uq, iq = np.unique(Q, return_inverse=True); DM = np.array([np.isin(dow, s) for s in subs])
    def est(w):  # t de la diferencia temporada - resto y t simple, máximo sobre subconjuntos
        A = DM & w; B = DM & ~w; na, nb = A.sum(1), B.sum(1); ma, mb = (A * net).sum(1) / np.maximum(na, 1), (B * net).sum(1) / np.maximum(nb, 1); va = (A * net ** 2).sum(1) / np.maximum(na, 1) - ma ** 2; vb = (B * net ** 2).sum(1) / np.maximum(nb, 1) - mb ** 2
        return (ma - mb) / np.sqrt(va / np.maximum(na, 2) + vb / np.maximum(nb, 2) + 1e-12), ma / np.sqrt(va / np.maximum(na, 2) + 1e-12)
    d0, s0 = est(temp); P = [est(((dq - rng.integers(0, 91, len(uq))[iq] - 10) % 91) <= 35) for _ in range(3000)]; pd_, ps = np.array([p[0] for p in P]), np.array([p[1] for p in P])
    i = subs.index((0, 1, 4)); al = subs.index((0, 1, 2, 3, 4)); b = int(np.argmax(d0))
    out[k + "_multiplicidad"] = dict(LuMaVi_t_dif=round(d0[i], 2), p_sin_corregir=round((pd_[:, i] >= d0[i]).mean(), 4), p_corregida_31=round((pd_.max(1) >= d0[i]).mean(), 4), mejor=str(subs[b]), t_mejor=round(d0[b], 2), p_mejor_corregida=round((pd_.max(1) >= d0[b]).mean(), 4), todos_t=round(d0[al], 2), p_todos=round((pd_[:, al] >= d0[al]).mean(), 4), p_nivel_LuMaVi_corr=round((ps.max(1) >= s0[i]).mean(), 4))
# vecinos horarios, todos los días de temporada
for a in (840, 900, 930, 960, 990, 1050):
    for b in (1200, 1260, 1320):
        for s in ("DEUIDXEUR", "FRAIDXEUR"):
            M = Mk(s, 1) if (a, b) == (840, 1200) or s not in globals() else globals()[s]; globals()[s] = M; g, c = M.ret(a, b, 1.5); n = g - c; o = M.temp; out[f"vec_{s[:3]}_{a}_{b}"] = dict(temp=round(np.nanmean(n[o]), 4), t=round(t_(n[o]), 2), fuera=round(np.nanmean(n[~o]), 4), exc_22=round(np.nanmean(n[o & (M.ses > 20220000)]) - np.nanmean(n[~o & (M.ses > 20220000)]), 4))
json.dump(out, open(D.parent / "E1.json", "w"), indent=1); [print(k, v) for k, v in out.items()]
