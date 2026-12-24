"""E2: dónde vive la temporada (tramos de la sesión NY + salto entre sesiones) y si depende del calendario PROPIO de balances. Bruto en ATR, sólo DESC."""
import json, numpy as np, pandas as pd
from comun import *
S = ["DEUIDXEUR", "FRAIDXEUR", "GBRIDXGBP", "JPNIDXJPY", "AUSIDXAUD", "HKGIDXHKD", "USA30IDXUSD", "ES", "NQ", "RTY"]; out = {}
seg = dict(noche=(-360, 120), manana_eu=(120, 570), eeuu=(570, 960), sesion=(-330, 960)); A = {}
def dif(x, w): a, b = x[w & np.isfinite(x)], x[~w & np.isfinite(x)]; return round(a.mean(), 4), round(b.mean(), 4), round((a.mean() - b.mean()) / np.sqrt(a.var() / len(a) + b.var() / len(b)), 2)
for s in S:
    M = Mk(s); L = {}
    if M.dk: pass
    y = M.ses >= 20160101
    O, C = M.P["o"], M.P["c"]
    def pri(a, b): W = O[[k for k in O.columns if a <= k < b]].to_numpy(); ok = np.isfinite(W); return np.full(len(W), np.nan) if not W.shape[1] else np.where(ok.any(1), W[np.arange(len(W)), ok.argmax(1)], np.nan)
    def ult(a, b): W = C[[k for k in C.columns if a <= k < b]].to_numpy()[:, ::-1]; ok = np.isfinite(W); return np.full(len(W), np.nan) if not W.shape[1] else np.where(ok.any(1), W[np.arange(len(W)), ok.argmax(1)], np.nan)
    for k, (a, b) in seg.items(): L[k] = (ult(a, b) - pri(a, b)) / M.atr
    cp = np.r_[np.nan, ult(-360, 1020)[:-1]]; cp[(M.gap > 4) | M.emp] = np.nan; L["salto"] = (pri(-360, 570) - cp) / M.atr
    q = np.full(len(M.ses), np.nan); L["salto_finde"] = np.where(M.dow == 0, L["salto"], np.nan); L["salto_semana"] = np.where(M.dow > 0, L["salto"], np.nan)
    A[s] = (M, L)
    if M.dk:
        sp = M.P["sp"]; L["costo"] = None; print(s, "spread/ATR a las 18:30, 03, 09:30, 15:30 NY:", [round(float(np.nanmedian(sp.reindex(columns=[m]).to_numpy()[:, 0] / M.atr)), 4) for m in (-330, 180, 570, 930)])
    out[s] = {k: dif(v[y], M.temp[y]) for k, v in L.items() if v is not None}; print(s, out[s], flush=True)
# perfil por fracción del trimestre (sesión entera + salto) promediado entre mercados
for k in ("sesion", "salto", "eeuu"):
    for g, ss in (("INTL4", S[:2] + S[3:5]), ("US", ["ES", "NQ", "RTY"])):
        X = pd.concat([pd.Series(np.where(A[s][0].ses >= 20160101, A[s][1][k], np.nan), A[s][0].ses) for s in ss], axis=1).mean(axis=1).dropna(); dq = dias_q(X.index); out[f"perfil_{k}_{g}"] = r = {f"{a}": (round(X[(dq >= a) & (dq < a + 7)].mean(), 3), round(t_(X[(dq >= a) & (dq < a + 7)].to_numpy()), 1)) for a in range(-4, 87, 7)}; print(k, g, r)
json.dump(out, open(D.parent / "E2.json", "w"), indent=1)
