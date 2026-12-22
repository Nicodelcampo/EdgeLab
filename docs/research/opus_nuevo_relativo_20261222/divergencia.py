"""Mecanismo presion contra informacion: el movimiento del indice en el dia se parte en lo que explican otros mercados (bonos, yen, cobre, petroleo, euro, oro) y el residuo.
Reversion del residuo / continuacion de lo explicado, una pata, hasta 15:45. Y pares de indices con regla de residuo."""
import json, numpy as np, pandas as pd
from base import *
FU = ("ZN", "6J", "HG", "CL", "6E", "GC"); A = {s: leer(s) for s in ("ES", "NQ", "YM", "RTY", *FU)}; RES = {}
def partir(y, X, v=120):
    f = np.full(N, np.nan); ok = np.flatnonzero(np.isfinite(y) & np.isfinite(X).all(1))
    for j in range(60, len(ok)):
        k = ok[max(0, j - v):j]; f[ok[j]] = X[ok[j]] @ np.linalg.lstsq(X[k], y[k], rcond=None)[0]
    return f, y - f
def anota(nom, s, act, y, u, c):
    br = s * y / u; pn = br - c / u; x = medir(pn, act, True)
    if x["ops"] < 60: return
    x["bruto"] = round(float(br[act].mean()), 3); x["pb"] = round(float((s * y)[act].mean() * 1e4), 1); x["cpb"] = round(float(c[act].mean() * 1e4), 1); x["largo"], x["corto"] = (round(float(pn[act & (s == q)].mean()), 3) for q in (1, -1)); e = SES // 10000
    x["epocas"] = [round(float(br[act & (e >= i) & (e <= j)].mean()), 2) if (act & (e >= i) & (e <= j)).any() else None for i, j in ((2006, 2011), (2012, 2016), (2017, 2021), (2022, 2026))]; RES[nom] = x
for ini in ("18:15", "09:30"):
    for t in ("10:30", "12:00", "13:30", "14:45"):
        X = np.column_stack([np.where(A[k].limpia, r(A[k], ini, t), np.nan) for k in FU]); X = np.where(np.isfinite(X), X, np.where(SES[:, None] < 20120201, 0.0, np.nan))
        acum = {}
        for i in ("ES", "NQ", "YM", "RTY"):
            m = A[i]; q = np.where(m.limpia, r(m, ini, t), np.nan); f, e = partir(q, X); zf, ze, zq = f / desvio(f), e / desvio(e), q / desvio(q); y = r(m, t, "15:45"); u = desvio(np.where(m.limpia, y, np.nan)); ok = np.isfinite(ze) & np.isfinite(y) & np.isfinite(u)
            for n, s, act in (("residuo_revierte", -np.sign(ze), np.abs(ze) > 1), ("explicado_sigue", np.sign(zf), np.abs(zf) > 1), ("simple_revierte", -np.sign(zq), np.abs(zq) > 1), ("cae_sin_confirmar_compra", np.ones(N), (zq < -1) & (zf > 0)), ("cae_confirmada_compra", np.ones(N), (zq < -1) & (zf < -1)),
                              ("sube_sin_confirmar_vende", -np.ones(N), (zq > 1) & (zf < 0)), ("macro_adelanta", np.sign(zf), (np.abs(zf) > 1) & (np.sign(zf) != np.sign(zq)))): anota(f"{ini}|{t}|{i}|{n}", s, ok & act, y, u, m.costo)
T = pd.DataFrame(RES).T.reset_index(names="k"); T[["ini", "t", "i", "regla"]] = T.k.str.split("|", expand=True)
json.dump(RES, open(AQUI / "divergencia.json", "w")); print("variantes", len(T))
for c in ("bruto", "sharpe", "sh22"): T[c] = T[c].astype(float)
print(T.groupby(["regla", "ini", "t"])[["bruto", "sharpe", "sh22"]].mean().round(2).unstack("t").to_string()); print(T.sort_values("sharpe", ascending=False).head(14).drop(columns=["ini", "t", "i", "regla"]).to_string())
