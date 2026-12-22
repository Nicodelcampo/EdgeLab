"""Mecanismo 1: sacar la suerte del horario (promediar TODAS las fases) y ver qué componente trae la ventaja. 20 pb ida y vuelta, deriva real, 0,5/0,5."""
import json, itertools, numpy as np, pandas as pd, motor as M
d = M.cargar(); G = d["G"]; r = d["r"].to_numpy(); f = (d["F"] / 6).to_numpy(); dias0 = pd.DatetimeIndex(sorted(set(G[d["desc"]].normalize()))); out = []; SER = {}
c = pd.read_csv(M.DIR.parent / "cripto_prop_hyro_20261215/SERIES_DESC_REP.csv.gz", usecols=["dt", "bloque"]); k = c.index[c.bloque != "DESC"] + 1
cb = pd.read_csv(M.DIR.parent / "cripto_prop_hyro_20261215/SERIES_DESC_REP.csv.gz", skiprows=set(k), parse_dates=["dt"]).set_index("dt"); cb.index = cb.index.tz_localize(None) if cb.index.tz is not None else cb.index; assert (cb.bloque == "DESC").all(); print(cb.describe().T.iloc[:, :3])
for uni in ("BYB", "PIT"):
    E, IV = M.elegibles(d, uni == "BYB"); dias = dias0[dias0 >= ("2022-01-01" if uni == "BYB" else "2021-01-01")]
    for L in (21, 42, 84):
        R = M.rasgos(d, E, L); S = {k: R[k] for k in ("CM4", "XSM", "MOM", "OFI")}; S["FNEG"] = np.where(E, R["FNEG"], np.nan); S["TRIPLE"] = M.triple(R); S["FCARRY"] = S["TRIPLE"] + .25 * R["FNEG"]
        val = np.isfinite(S["TRIPLE"]).sum(1) >= 10; act = pd.Series(val, index=G).groupby(G.normalize()).min().reindex(dias).astype(bool); ad = dias[act.to_numpy()]
        for n, s in S.items():
            for (K, H), step in itertools.product(((4, 10), (6, 12)), (2, 6)):
                if n == "FNEG" and L != 42: continue
                P = []; Q = []; RT = []
                for ph in range(step):
                    W, reb = M.pesos(s, E, IV, K, H, step, ph, 0., False, False); g, fu, rot, _ = M.libro(W, reb, r, f, 1); P.append(M.diario(G, g + fu - rot * .001, ad)); Q.append(M.diario(G, g + fu, ad)); RT.append(M.diario(G, rot, ad).mean() * 30.4)
                p = sum(P) / step; b = sum(Q) / step; q = M.resumen(p); fs = [M.sh(x) for x in P]
                j = p.index.intersection(cb.index); q.update(uni=uni, L=L, s=n, K=K, step=step, sh_b=round(M.sh(b), 2), rot=round(np.mean(RT), 1), fmin=round(min(fs), 2), fmax=round(max(fs), 2), dias=len(ad), corr_combo=round(float(np.corrcoef(p[j], cb.taker[j])[0, 1]), 2), sh_combo=round(M.sh(cb.taker[j]), 2))
                out.append(q); SER[f"{uni}_{n}_{L}_K{K}_s{step}"] = p
t = pd.DataFrame(out); pd.set_option("display.width", 250, "display.max_rows", 300, "display.max_columns", 40)
print(t.drop(columns=["anios"]).to_string()); t.to_json(M.DIR / "EXPLORAR1.json", orient="records", indent=0); pd.DataFrame(SER).to_pickle(M.CA / "ser1.pkl")
