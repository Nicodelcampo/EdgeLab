"""Remate: fase real del 8H de Antigravity, su cuenta Hyro con ambas fases, y BH con t de Student."""
import json, sys, numpy as np, pandas as pd, pyarrow.parquet as pq, motor as M
from math import sqrt, gamma, pi
sys.path.insert(0, str(M.DIR.parents[2])); from edgelab.propfirm import cuenta
t = pq.read_table("E:/EdgeLab-rev1206/data/crypto_binance_pit_4h/BTCUSDT_4h.parquet", columns=["dt"])["dt"].to_pandas(); t = pd.DatetimeIndex(t)   # sólo fechas
print("BTC primera vela", t[0], "| ¿grilla completa?", len(t) == len(pd.date_range(t[0], t[-1], freq="4h")), "| horas de apertura de las filas pares (decide al cierre, +4 h):", sorted(set(t[::2].hour)))
d = M.cargar(); G = d["G"]; r = d["r"].to_numpy(); f = (d["F"] / 6).to_numpy(); E, IV = M.elegibles(d); R = M.rasgos(d, E); di = pd.DatetimeIndex(sorted(set(G[d["desc"]].normalize()))); di = di[di >= "2022-01-01"]; ad = di[pd.Series(E.sum(1) >= 10, index=G).groupby(G.normalize()).min().reindex(di).astype(bool).to_numpy()]; P = cuenta.planes()["HYRO_UN_PASO"]; o = {}
for n, s in (("TRIPLE", M.triple(R)), ("FCARRY", M.triple(R) + .25 * R["FNEG"])):
    for ph in (0, 1):
        W, reb = M.pesos(s, E, IV, 4, 10, 2, ph, .125, False, False); g, fu, rot, _ = M.libro(W, reb, r, f, 1); x = pd.Series(g + fu - rot * .001, index=G); p = M.diario(G, x, ad); m = np.minimum(x.groupby(G.normalize()).cumsum().groupby(G.normalize()).min().reindex(ad), 0)
        for v in (.15, .20):
            k = v / (p.std() * sqrt(365)); q = {a: cuenta.resumir(cuenta.correr((p - (1 - ff) * p.mean()) * k, np.minimum(m - (1 - ff) * p.mean(), 0) * k, P, caminos=4000, dias=730, costo_plano=.002 * k), 365) for a, ff in (("mitad", .5), ("cero", 0.))}
            o[f"{n}_fase{ph}_v{v}"] = dict(sh=M.sh(p), **q); print(n, "fase", ph, "decide", ("04/12/20" if ph == 0 else "00/08/16"), "UTC v", v, "Sh", round(M.sh(p), 2), {a: (b["p_retiro12"], b["neto12"]) for a, b in q.items()})
def sf(t, n):
    x = np.linspace(t, 60, 200001); y = gamma((n + 1) / 2) / (sqrt(n * pi) * gamma(n / 2)) * (1 + x * x / n) ** (-(n + 1) / 2); return float(((y[1:] + y[:-1]) / 2 * np.diff(x)).sum()) if t > -50 else 1.
J = lambda n: json.load(open(M.DIR / n)); A = [x["t_m"] for x in J("AUDITORIA.json").values()] + [x["t_m"] for x in J("EXPLORAR1.json")] + [x["t_m"] for x in J("EXPLORAR2.json").values() if "t_m" in x] + [x["t_m"] for k, x in J("CANDIDATO.json").items() if k.startswith("PIT_")]
pv = np.sort([sf(x, 29) for x in A]); N = len(pv); q = np.minimum.accumulate((pv * N / np.arange(1, N + 1))[::-1])[::-1]; p0 = sf(3.89, 29); i = np.searchsorted(pv, p0 * 1.0001) - 1; print("BH t29: n", N, "p", p0, "q", q[i], "Bonferroni", p0 * N); o["bh_t"] = dict(n=N, p=p0, q=float(q[i]), bonf=p0 * N)
v = {k: x for k, x in J("EXPLORAR2.json").items() if k.startswith("L")}; ve = [x["sh"] for k, x in v.items() if any(k.startswith(l) for l in ("L70", "L84", "L98")) and "w0_" not in k]; print("vecinos 27: media", np.mean(ve), "min", min(ve)); o["vecinos"] = [float(np.mean(ve)), float(min(ve))]
json.dump(o, open(M.DIR / "CIERRE.json", "w"), indent=0)
