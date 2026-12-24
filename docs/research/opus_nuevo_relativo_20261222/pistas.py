"""Tres pistas del mapa 2 con vecinos: bonos(vispera)->CL, acciones(vispera)->bonos, acciones(vispera)->6E/6B. Todo en unidades de desvio del objetivo (60 previas)."""
import json, numpy as np, pandas as pd
from base import *
A = {s: leer(s) for s in ("ES", "NQ", "YM", "ZN", "ZB", "CL", "6E", "6B", "HG", "GC", "6J", "RTY")}; rng = np.random.default_rng(3); CONT = 0; RES = {}
def z_dia(s, w="DIA"):
    m = A[s]
    if w == "RTH": d = r(m, "09:30", "15:45")
    else: c = m.L[:, g("15:45")]; d = c - previo(m, c)
    d = np.where(m.limpia, d, np.nan); return previo(m, d / desvio(d))
def prueba(nom, z, t, a, b, um=1.0, lado=1, det=False, cond=None):
    global CONT; CONT += 1; m = A[t]; y = r(m, a, b); u = desvio(np.where(m.limpia, y, np.nan)); ok = m.limpia & np.isfinite(z) & np.isfinite(y) & np.isfinite(u); act = ok & (np.abs(z) > um)
    if cond is not None: act &= cond
    s = lado * np.sign(z); br = s * y / u; pn = br - m.costo / u; x = medir(pn, act, boot=True); x["bruto"] = round(float(br[act].mean()), 4); x["pb"] = round(float((s * y)[act].mean() * 1e4), 1)
    x["costo_pb"] = round(float(m.costo[act].mean() * 1e4), 1); pl = []; v = np.flatnonzero(ok); sa = np.where(act, s, 0)[v]; yy = (y / u)[v]
    for k in rng.integers(10, len(v) - 10, 300): w = np.roll(sa, int(k)); pl.append((w * yy).sum() / max((w != 0).sum(), 1))
    x["p_plac"] = round(float((1 + (np.array(pl) >= br[act].mean()).sum()) / 301), 3); x["largo"], x["corto"] = (round(float(pn[act & (s == q)].mean()), 3) for q in (1, -1))
    e = SES // 10000; x["epocas"] = [round(float(br[act & (e >= i) & (e <= j)].mean()), 2) if (act & (e >= i) & (e <= j)).any() else None for i, j in ((2006, 2011), (2012, 2016), (2017, 2021), (2022, 2026))]; RES[nom] = x; return x
for f in ("ZN", "ZB"):
    for w in ("DIA", "RTH"):
        z = z_dia(f, w)
        for a, b in (("18:30", "15:45"), ("18:30", "09:00"), ("03:00", "12:00"), ("08:00", "12:00"), ("09:00", "12:00"), ("09:30", "11:00"), ("09:30", "12:00"), ("09:30", "14:30"), ("12:00", "15:45")): prueba(f"{f}_{w}->CL {a}-{b} 1.0", z, "CL", a, b, 1.0, -1)
        for um in (0.5, 0.75, 1.25, 1.5): prueba(f"{f}_{w}->CL 09:30-12:00 {um}", z, "CL", "09:30", "12:00", um, -1)
for f in ("ES", "NQ", "YM"):
    for t in ("ZN", "ZB"):
        for w in ("DIA", "RTH"):
            z = z_dia(f, w)
            for a, b in (("18:30", "15:45"), ("18:30", "08:15"), ("08:15", "15:45"), ("09:30", "15:45")): prueba(f"{f}_{w}->{t} {a}-{b} 1.0", z, t, a, b)
            for um in (0.5, 1.5): prueba(f"{f}_{w}->{t} 18:30-15:45 {um}", z, t, "18:30", "15:45", um)
for f in ("ES", "YM"):
    for t in ("6E", "6B"):
        for w in ("DIA", "RTH"):
            z = z_dia(f, w)
            for a, b in (("18:30", "15:45"), ("03:00", "12:00"), ("08:15", "12:00"), ("09:30", "11:00"), ("09:30", "12:00"), ("09:30", "15:45")): prueba(f"{f}_{w}->{t} {a}-{b} 1.0", z, t, a, b)
            for um in (0.5, 1.5): prueba(f"{f}_{w}->{t} 09:30-12:00 {um}", z, t, "09:30", "12:00", um)
json.dump(RES, open(AQUI / "pistas.json", "w"), indent=0); T = pd.DataFrame(RES).T; pd.set_option("display.width", 250); print(CONT); print(T.drop(columns=["ops"]).to_string())
