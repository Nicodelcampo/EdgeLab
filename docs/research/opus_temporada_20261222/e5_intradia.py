"""E5: mecanismos intradía. (a) primera parte de la temporada; (b) reacción a balances tras el cierre de EE.UU. y su seguimiento nocturno; (c) reacción pre-apertura;
(d) Europa contra EE.UU. en horas de EE.UU.; (e) control por cambio de mes. Todo plano dentro de la sesión CME."""
import json, numpy as np, pandas as pd
from comun import *
rng = np.random.default_rng(11); out = {}; F = ["ES", "NQ", "YM", "RTY"]; E_ = ["DEUIDXEUR", "FRAIDXEUR"]; MM = {s: Mk(s) for s in F + E_ + ["JPNIDXJPY", "AUSIDXAUD"]}
def ser(s, a, b, st=1.5): M = MM[s]; g, c = M.ret(a, b, st); return pd.DataFrame(dict(g=g, c=c), index=M.ses)
def cesta(L): return pd.concat(L).groupby(level=0).mean().dropna()
def tom(ses):
    """Víspera del fin de mes y 3 primeros días hábiles (calendario, sin mirar datos)."""
    t = pd.to_datetime(np.asarray(ses).astype(str)).to_numpy().astype("datetime64[D]"); m0 = t.astype("datetime64[M]").astype("datetime64[D]"); m1 = (t.astype("datetime64[M]") + 1).astype("datetime64[D]"); return (np.busday_count(m0, t) < 3) | (np.busday_count(t, m1) <= 2)
def pcal(net, dq, uq, iq, a, b, reps=1500):
    w = (dq >= a) & (dq <= b); obs = net[w].mean() - net[~w].mean(); L = b - a; z = []
    for _ in range(reps): v = ((dq - rng.integers(0, 91, len(uq))[iq] - a) % 91) <= L; z.append(net[v].mean() - net[~v].mean())
    return round(float((1 + (np.array(z) >= obs).sum()) / (reps + 1)), 4)
def cal(nom, X, vent=((10, 45), (10, 24), (25, 45))):
    ses = X.index.to_numpy(); n = (X.g - X.c).to_numpy(); dq = dias_q(ses); Q = pd.to_datetime(ses.astype(str)).to_period("Q").astype(str).to_numpy(); uq, iq = np.unique(Q, return_inverse=True); tm = tom(ses)
    for a, b in vent:
        w = (dq >= a) & (dq <= b); v = ses < 20160101
        out[f"{nom}_{a}_{b}"] = {**resumen(ses[w], n[w], ses, X.g.to_numpy()[w]), "fuera": round(n[~w].mean(), 4), "p_cal": pcal(n, dq, uq, iq, a, b), "n06_15": round(n[w & v].mean(), 4) if v.any() else None, "n16_26": round(n[w & ~v].mean(), 4), "sin_tom": round(n[w & ~tm].mean(), 4), "fuera_sin_tom": round(n[~w & ~tm].mean(), 4), "solo_tom": round(n[w & tm].mean(), 4)}
cal("US4_1830_1600", cesta([ser(s, -330, 960) for s in F])); cal("US4_0930_1600", cesta([ser(s, 570, 960) for s in F])); cal("US4_1830_0930", cesta([ser(s, -330, 570) for s in F])); cal("EU2_0300_1600", cesta([ser(s, 180, 960) for s in E_])); cal("EU2_0930_1600", cesta([ser(s, 570, 960) for s in E_])); cal("JPN_1830_1600", ser("JPNIDXJPY", -330, 960).dropna()); cal("AUS_1930_0200", ser("AUSIDXAUD", -270, 120).dropna())
# (d) pares largo Europa corto EE.UU.
for a, b in ((570, 690), (570, 960), (690, 960), (180, 960)):
    for u in ("ES", "NQ", "RTY"):
        e = cesta([ser(s, a, b, None) for s in E_]); r = ser(u, a, b, None).dropna(); j = e.index.intersection(r.index); cal(f"EU2-{u}_{a}_{b}", pd.DataFrame(dict(g=e.g[j] - r.g[j], c=e.c[j] + r.c[j])), ((10, 45), (25, 45)))
# (b)(c) reacción a balances
def reac(nom, s, sig, a, b, contigua):
    M = MM[s]; g, c = M.ret(a, b); v = sig / M.atr; um = pd.Series(np.abs(v)).rolling(120, min_periods=60).quantile(0.5).shift(1).to_numpy()
    if contigua: um = um
    act = np.isfinite(v) & np.isfinite(um) & (np.abs(v) > um); return pd.DataFrame(dict(g=np.sign(v) * g, c=c, act=act, t=M.temp), index=M.ses).dropna(subset=["g"])
def junta(nom, L):
    X = pd.concat(L); todos = np.unique(X.index)
    for k, w in dict(sigue_temp=X.act & X.t, sigue_fuera=X.act & ~X.t).items(): z = X[w].groupby(level=0).mean(numeric_only=True); r = resumen(z.index, (z.g - z.c).to_numpy(), todos, z.g.to_numpy()); q = resumen(z.index, (-z.g - z.c).to_numpy(), todos); out[f"{nom}_{k}"] = {**r, "revierte_neto": q["neto"], "revierte_sh": q["sh"], "revierte_sh22": q["sh22"], "revierte_p": q["p"]}
for nom, a, b in (("AMC_1830_0930", -330, 570), ("AMC_1830_1600", -330, 960), ("AMC_0930_1600", 570, 960)):
    L = []
    for s in F:
        M = MM[s]; o = M.P["o"].reindex(columns=[960]).to_numpy()[:, 0]; c = M.P["c"].reindex(columns=[990]).to_numpy()[:, 0]; z = np.r_[np.nan, (c - o)[:-1]]; z[(M.gap > 4) | M.emp] = np.nan; L.append(reac(nom, s, z, a, b, True))
    junta(nom, L)
for ini in (240, 420):
    for grupo, ss in (("US4", F), ("EU2", E_)):
        L = []
        for s in ss: M = MM[s]; L.append(reac("", s, M.P["c"][540].to_numpy() - M.P["o"][ini].to_numpy(), 570, 960, False))
        junta(f"BMO_{grupo}_desde{ini // 60}h_0930_1600", L)
# primera media hora/hora de EE.UU. -> resto del día
for fin in (600, 630):
    for grupo, ss in (("US4", F), ("EU2", E_)):
        L = [reac("", s, MM[s].P["c"][fin - 30].to_numpy() - MM[s].P["o"][570].to_numpy(), fin, 960, False) for s in ss]; junta(f"APERT_{grupo}_{fin}_1600", L)
for k, v in out.items(): print(k, {a: (float(b) if isinstance(b, np.floating) else b) for a, b in v.items()})
json.dump(out, open(D.parent / "E5.json", "w"), indent=1, default=float)
