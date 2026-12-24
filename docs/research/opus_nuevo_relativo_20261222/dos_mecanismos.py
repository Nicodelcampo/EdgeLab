"""(1) Cobertura cambiaria hacia el fixing de Londres (16:00 Londres): si el S&P subio desde el fixing anterior, el extranjero cubierto vende dolares -> compra 6E/6B/6J hasta el fixing.
(2) Bonos de la vispera -> petroleo a la manana: controles (movimiento propio del CL, miercoles EIA, regimen accion-bono, fuente alternativa, otros objetivos)."""
import json, numpy as np, pandas as pd
from base import *
A = {s: leer(s) for s in ("ES", "NQ", "YM", "ZN", "ZB", "CL", "6E", "6B", "6J", "HG", "GC", "NG", "RTY", "SI")}; rng = np.random.default_rng(5); RES = {}
t = pd.to_datetime(SES.astype(str), format="%Y%m%d"); FIX = np.array([int((pd.Timestamp(d.year, d.month, d.day, 16, tz="Europe/London").tz_convert("America/New_York")).hour) for d in t]); dow = np.asarray(t.dayofweek)
def en(m, minuto_rel):       # log precio a (hora del fixing + minutos), por sesion
    j = (FIX * 60 + minuto_rel + 345) // 15; return m.L[np.arange(N), j]
def prueba(nom, z, objs, ini, fin, um=1.0, lado=1, cond=None):
    """objs: canasta de mercados, 1/n de riesgo cada uno; ini/fin: funciones m -> log precio."""
    T = np.zeros(N); Bt = np.zeros(N); C = np.zeros(N); pbs = np.zeros(N); n = np.zeros(N); 
    for o in objs:
        m = A[o]; y = np.where(m.limpia, fin(m) - ini(m), np.nan); u = desvio(y); ok = np.isfinite(y) & np.isfinite(u) & np.isfinite(m.costo); Bt += np.where(ok, y / u, 0); C += np.where(ok, m.costo / u, 0); pbs += np.where(ok, y, 0); n += ok
    ok = (n > 0) & np.isfinite(z); n = np.maximum(n, 1); y, c, pb = Bt / n, C / n, pbs / n; act = ok & (np.abs(z) > um); act = act if cond is None else act & cond; s = lado * np.sign(np.nan_to_num(z)); pn = s * y - c; x = medir(pn, act, True)
    if x["ops"] < 40: RES[nom] = x; return x
    x["bruto"] = round(float((s * y)[act].mean()), 3); x["pb"] = round(float((s * pb)[act].mean() * 1e4), 1); x["costo"] = round(float(c[act].mean()), 3); v = np.flatnonzero(ok); sa = np.where(act, s, 0)[v]; yy = y[v]; pl = []
    for k in rng.integers(10, len(v) - 10, 400): w = np.roll(sa, int(k)); pl.append((w * yy).sum() / max((w != 0).sum(), 1))
    x["p_plac"] = round(float((1 + (np.array(pl) >= x["bruto"]).sum()) / 401), 3); x["largo"], x["corto"] = (round(float(pn[act & (s == q)].mean()), 3) for q in (1, -1)); e = SES // 10000
    x["epocas"] = [round(float((s * y)[act & (e >= i) & (e <= j)].mean()), 2) if (act & (e >= i) & (e <= j)).any() else None for i, j in ((2006, 2011), (2012, 2016), (2017, 2021), (2022, 2026))]; RES[nom] = x; return x
def dia(s, w="DIA"):
    m = A[s]; c = m.L[:, g("15:45")]; d = np.where(m.limpia, c - previo(m, c), np.nan); return previo(m, d / desvio(d))
F = lambda k: (lambda m: en(m, k)); H = lambda h: (lambda m: m.L[:, g(h)])
# --- 1. cobertura hacia el fixing
FX3 = ("6E", "6B", "6J"); FX2 = ("6E", "6B")
def desde_fix(s, corte):     # accion desde el fixing anterior hasta `corte` minutos antes del de hoy
    m = A[s]; d = en(m, corte) - previo(m, en(m, 0)); d = np.where(m.limpia, d, np.nan); return d / desvio(d)
for s in ("ES", "NQ", "YM"):
    for ob, nom in ((("6E",), "6E"), (("6B",), "6B"), (("6J",), "6J"), (FX2, "FX2")): prueba(f"FIX {s} z(fix-1..-105) {nom} -90..0", desde_fix(s, -105), ob, F(-90), F(0))
Z = desde_fix("ES", -105)
for a, b in ((-90, -30), (-60, 0), (-30, 0), (-90, 15), (-90, 60), (0, 60), (0, 240), (15, 240)): prueba(f"FIX ES FX2 {a}..{b}", Z if a <= -60 or a == -90 else Z, FX2, F(a), F(b))
for c, a in ((-195, -180), (-135, -120), (-60, -45)): prueba(f"FIX ES corte{c} FX2 {a}..0", desde_fix("ES", c), FX2, F(a), F(0))
for um in (0, 0.5, 1.5): prueba(f"FIX ES FX2 -90..0 um{um}", Z, FX2, F(-90), F(0), um)
zc = dia("ES"); prueba("CIERRE ES FX2 -90..0", zc, FX2, F(-90), F(0)); prueba("CIERRE ES 6E -90..0", zc, ("6E",), F(-90), F(0)); prueba("CIERRE ES 6E -90..0 um.5", zc, ("6E",), F(-90), F(0), .5)
fm = pd.Series(t.to_period("M")).to_numpy(); hab = np.array([np.busday_count(d.date(), (d + pd.offsets.MonthBegin(1)).date()) for d in t]); prueba("FIX ES FX2 fin de mes (ult 3)", Z, FX2, F(-90), F(0), 0, 1, hab <= 3); prueba("FIX ES FX2 resto", Z, FX2, F(-90), F(0), 1, 1, hab > 3)
# --- 2. bonos -> petroleo
zb, zn = dia("ZB"), dia("ZN"); b = np.where(np.isfinite(zb), (zb + zn) / 2, zn); cl = dia("CL"); es = dia("ES"); hg = dia("HG"); W = (H("09:30"), H("12:00"))
for um in (0.5, 0.75, 1.0, 1.25): prueba(f"BONO->CL um{um}", b, ("CL",), *W, um, -1)
prueba("CL propio sigue", cl, ("CL",), *W); prueba("ES->CL sigue", es, ("CL",), *W); prueba("HG->CL sigue", hg, ("CL",), *W); prueba("6E->CL sigue", dia("6E"), ("CL",), *W)
def resid(y, X, v=120):
    e = np.full(N, np.nan); X = np.column_stack(X); ok = np.flatnonzero(np.isfinite(y) & np.isfinite(X).all(1))
    for j in range(60, len(ok)): k = ok[max(0, j - v):j]; e[ok[j]] = y[ok[j]] - X[ok[j]] @ np.linalg.lstsq(X[k], y[k], rcond=None)[0]
    return e / desvio(e)
prueba("BONO neto de CL", resid(b, [cl]), ("CL",), *W, 1, -1); prueba("BONO neto de CL y ES", resid(b, [cl, es]), ("CL",), *W, 1, -1)
prueba("BONO sin miercoles", b, ("CL",), *W, 1, -1, dow != 2); prueba("BONO miercoles", b, ("CL",), *W, 1, -1, dow == 2)
prueba("BONO y acciones opuestas", b, ("CL",), *W, 1, -1, np.sign(b) != np.sign(es)); prueba("BONO y acciones juntas", b, ("CL",), *W, 1, -1, np.sign(b) == np.sign(es))
prueba("BONO, CL ya acompano", b, ("CL",), *W, 1, -1, np.sign(cl) == -np.sign(b)); prueba("BONO, CL no acompano", b, ("CL",), *W, 1, -1, np.sign(cl) == np.sign(b))
for o in ("NG", "HG", "GC", "SI", "ES", "6E"): prueba(f"BONO->{o}", b, (o,), *W, 1, -1)
prueba("BONO->CL+HG", b, ("CL", "HG"), *W, 1, -1); mb = [np.where(A[k].limpia, r(A[k], "18:15", "09:15"), np.nan) for k in ("ZN", "ZB")]; no = mb[0] / desvio(mb[0]); prueba("bono de la NOCHE->CL", no, ("CL",), *W, 1, -1); prueba("bono vispera+noche->CL", (b + no) / 2 ** .5, ("CL",), *W, 1, -1)
b2 = previo(A["ZN"], b); prueba("BONO hace 2 sesiones->CL", b2, ("CL",), *W, 1, -1)
json.dump(RES, open(AQUI / "dos_mecanismos.json", "w"), indent=0); pd.set_option("display.width", 250); print(len(RES)); print(pd.DataFrame(RES).T.to_string())
