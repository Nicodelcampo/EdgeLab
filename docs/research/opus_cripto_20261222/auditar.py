"""Auditoría del motor de Antigravity: réplica, y qué le pasa al Sharpe al corregir cada supuesto. Sólo DESC."""
import json, numpy as np, pandas as pd, motor as M
d = M.cargar(); G = d["G"]; r = d["r"].to_numpy(); f = (d["F"] / 6).to_numpy(); E, IV = M.elegibles(d); R = M.rasgos(d, E); S = {"TRIPLE": M.triple(R)}; S["FCARRY"] = S["TRIPLE"] + .25 * R["FNEG"]
dias = pd.DatetimeIndex(sorted(set(G[d["desc"]].normalize()))); dias = dias[dias >= "2022-01-01"]; act = pd.Series((E.sum(1) >= 10), index=G).groupby(G.normalize()).min().reindex(dias).astype(bool)
print("dias DESC 2022+", len(dias), "activos con calentamiento sólo-DESC", int(act.sum()), "monedas elegibles medianas", np.median(E.sum(1)[E.sum(1) > 0]))
nt = pd.read_csv(M.DIR.parent / "s2i_neon_cripto/kaggle_out/TOP_DAILY_DESC_2022P.csv.gz", index_col=0, parse_dates=True); nt = nt.reindex(dias); O = {}
ad = dias[act.to_numpy()]
for n, c in (("TRIPLE", "B_BYB_COMBO_TRIPLE_42_K4H10_8H"), ("FCARRY", "B_BYB_COMBO_FCARRY_42_K4H10_8H")):
    a = nt[c].fillna(0); print(n, "NEON todos", round(M.sh(a), 2), "activos", round(M.sh(a[ad]), 2), "calentamiento", round(M.sh(a.drop(ad)), 2))
    for tag, kw, der, cost in [("original 5pb/lado (fase 0)", dict(step=2, fase=0, cap=.125), 0, 5), ("original fase 1", dict(step=2, fase=1, cap=.125), 0, 5), ("+10pb/lado", dict(step=2, fase=0, cap=.125), 0, 10),
        ("+deriva real", dict(step=2, fase=0, cap=.125), 1, 10), ("+neutral 0,5/0,5", dict(step=2, fase=0, cap=0.), 1, 10), ("neutral fase 1", dict(step=2, fase=1, cap=0.), 1, 10), ("neutral, 4H", dict(step=1, fase=0, cap=0.), 1, 10)]:
        W, reb = M.pesos(S[n], E, IV, 4, 10, kw["step"], kw["fase"], kw["cap"], False, False); g, fu, rot, net = M.libro(W, reb, r, f, der)
        s = M.diario(G, g + fu - rot * cost / 1e4, ad); b = M.diario(G, g + fu, ad); q = M.resumen(s); q.update(sh_bruto=round(M.sh(b), 2), corr_neon=round(float(np.corrcoef(s, a[ad])[0, 1]), 3), rot_mes=round(float(M.diario(G, rot, ad).mean() * 30.4), 1), neto_medio=round(float(net[net != 0].mean()), 3))
        # atraso: la decisión del cierre t se ejecuta un bar (4H) después
        W2 = np.vstack([np.zeros((1, W.shape[1])), W[:-1]]); g2, fu2, rot2, _ = M.libro(W2, np.r_[False, reb[:-1]], r, f, der); q["sh_atraso4h"] = round(M.sh(M.diario(G, g2 + fu2 - rot2 * cost / 1e4, ad)), 2)
        O[f"{n}|{tag}"] = q; print(n, tag, q)
json.dump(O, open(M.DIR / "AUDITORIA.json", "w"), indent=1)
