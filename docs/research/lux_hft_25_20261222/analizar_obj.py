"""Tablas del objetivo: media por celda, diferencia contra cada control (t agrupada por día) y 25 % contra los otros objetivos."""
import glob
import numpy as np, pandas as pd

OBJ = {0: "0", 1: "12,5", 2: "25", 3: "50", 4: "100"}
STOP = {0: "x1", 1: "x05", 2: "ext", 3: "sin"}
M = ["bruto", "neto", "hit", "h30", "thit"]

def fam(f): return "O2" if f.str.startswith("O2").all() else None
def clase(s):
    return np.where(s.str.startswith("O2"), s, np.where(s.str.contains("_1m|_5m|_15m|_60m"), "Lux", "HFT_" + s))

R, D = [], []
for f in sorted(glob.glob("obj_out/sum_*.parquet")):
    S = pd.read_parquet(f); S["clase"] = clase(S.fuente)
    R.append(S.groupby(["clase", "fuente", "inst", "ent", "obj", "stop", "per", "grupo", "dia"], as_index=False, observed=True)[M + ["n"]].sum())
S = pd.concat(R, ignore_index=True); del R

def tabla(S, claves):
    """Por celda: media R y controles; t de R-control por linealización por día (grupos de claves, cada una estadístico de razón)."""
    g = S.groupby(claves + ["grupo", "dia"], observed=True, sort=False)[M + ["n"]].sum().reset_index()
    tot = g.groupby(claves + ["grupo"], observed=True)[M + ["n"]].sum()
    g = g.join(tot, on=claves + ["grupo"], rsuffix="_T")
    for m in ("neto", "bruto", "hit", "h30"):
        g["u_" + m] = (g[m] - g[m + "_T"] / g.n_T * g.n) / g.n_T
    mu = tot[["bruto", "neto", "hit", "h30"]].div(tot.n, axis=0); mu["n"] = tot.n
    mu["min_hit"] = tot.thit / tot.hit.replace(0, np.nan)
    ix = claves + ["dia"]
    U = {gr: x.set_index(ix)[["u_neto", "u_bruto", "u_hit", "u_h30"]] for gr, x in g.groupby("grupo")}
    out = mu.xs("R", level="grupo").copy()
    out["t_neto0"] = out.neto / np.sqrt((U["R"].u_neto ** 2).groupby(level=claves).sum())
    for c in ("C1", "C2", "C3"):
        if c not in U: continue
        u = U["R"].sub(U[c], fill_value=0)
        se = np.sqrt((u ** 2).groupby(level=claves).sum())
        mc = mu.xs(c, level="grupo")
        out[f"n_{c}"] = mc.n
        for m in ("hit", "h30", "neto"):
            d = out[m] - mc[m]; out[f"{m}_{c}"] = mc[m]; out[f"d{m}_{c}"] = d; out[f"t{m}_{c}"] = d / se["u_" + m].reindex(out.index)
        out[f"min_{c}"] = mc.min_hit
    return out.reset_index()

def nombrar(x):
    x = x.copy()
    if "obj" in x: x["obj"] = x.obj.map(OBJ)
    if "stop" in x: x["stop"] = x["stop"].map(STOP)
    return x

nombrar(tabla(S, ["clase", "ent", "obj", "stop"])).to_csv("obj_general.csv", index=False, float_format="%.5f")
nombrar(tabla(S, ["clase", "ent", "obj", "stop", "per"])).to_csv("obj_periodo.csv", index=False, float_format="%.5f")
nombrar(tabla(S[S.obj == 2], ["clase", "inst", "ent", "stop"])).to_csv("obj25_mercado.csv", index=False, float_format="%.5f")
x = S[(S.obj == 2) & (S.clase == "Lux")]
nombrar(tabla(x, ["fuente", "ent", "stop"])).to_csv("obj25_lux_marco.csv", index=False, float_format="%.5f")
nombrar(tabla(S[S.obj == 2], ["fuente", "inst", "ent", "stop", "per"])).to_csv("obj25_celdas.csv", index=False, float_format="%.5f")

P = pd.concat([pd.read_parquet(f) for f in glob.glob("obj_out/dif_*.parquet")], ignore_index=True)
P["clase"] = clase(P.fuente)
def pares_t(claves):
    g = P.groupby(claves + ["dia"], observed=True)[["sum", "size"]].sum().reset_index()
    tot = g.groupby(claves, observed=True)[["sum", "size"]].sum()
    g = g.join(tot, on=claves, rsuffix="_T")
    g["u2"] = ((g["sum"] - g.sum_T / g.size_T * g["size"]) / g.size_T) ** 2
    out = tot.copy(); out["dif_25_menos"] = out["sum"] / out["size"]; out["t"] = out.dif_25_menos / np.sqrt(g.groupby(claves, observed=True).u2.sum())
    return out.reset_index().rename(columns={"size": "n"}).drop(columns="sum")
p = pares_t(["clase", "ent", "stop", "contra"]); p["contra"] = p.contra.map(OBJ); p["stop"] = p["stop"].map(STOP)
p.to_csv("obj_25_vs_otros.csv", index=False, float_format="%.5f")
print("ok")
