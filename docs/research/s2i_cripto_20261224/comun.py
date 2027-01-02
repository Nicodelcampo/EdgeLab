"""Base: canastas, retornos por ventana, medidas y placebo. Convención: se entra al open de la hora h con la posición que ya estaba decidida al cierre
de la vela de 4 h previa, se sale al cierre de la hora final. Cada variante da, por día y moneda, lo que paga ir comprado (RL) o vendido (RS) y si operó."""
import importlib.util, sys
from pathlib import Path
import numpy as np, pandas as pd
AQUI = Path(__file__).resolve().parent; ROOT = AQUI.parents[2]; CA = Path(sys.argv[1]); sys.path[:0] = [str(ROOT)]
def trae(ruta, nombre, **pon):
    sp = importlib.util.spec_from_file_location(nombre, ruta); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); [setattr(m, k, v) for k, v in pon.items()]; return m
M = trae(AQUI.parent / "opus_cripto_20261222/motor.py", "motor", CA=CA); d4 = M.cargar(); G = d4["G"]; COL = list(d4["cols"])
zz = np.load(CA / "p1h.npz"); H = pd.DatetimeIndex(zz["t"]); hd = zz["desc"]; ND = len(H) // 24; DD = H[::24]; DOK = hd[::24]; N = len(COL)
O, HI, LO, C = (zz[k].astype("float64").reshape(ND, 24, N) for k in "ohlc"); QV = zz["q"].reshape(ND, 24, N)
P0 = np.load(CA / "p4h.npz")["P0"].astype("float64"); E4, IV = M.elegibles(d4, True)
def fc84():
    R = M.rasgos(d4, E4, 84); s = M.triple(R) + .5 * R["FNEG"]; W = 0
    for ph in range(6): W = W + M.pesos(s, E4, IV, 6, 12, 6, ph, 0., False, False)[0] / 6
    return W, s
def ofi():
    """XS_TAKER_FLOW_7D_DB congelada, en monedas de Bybit: compras agresivas / volumen de 7 días, 6 por lado, banda 12, peso parejo, una decisión por día."""
    nd = len(G) // 6; q = d4["QV"].to_numpy().reshape(nd, 6, N).sum(1); t = d4["TQV"].to_numpy().reshape(nd, 6, N).sum(1); r = lambda x, n, m: pd.DataFrame(x).rolling(n, min_periods=m).sum().to_numpy()
    with np.errstate(all="ignore"): s = 2 * r(t, 7, 5) / r(q, 7, 5) - 1
    q30 = r(q, 30, 25); med = pd.DataFrame(q).rolling(30, min_periods=25).median().to_numpy(); e = np.isfinite(s) & np.isfinite(q30) & d4["byb"][5::6] & (med >= 5e7); e &= pd.DataFrame(np.where(e, q30, np.nan)).rank(axis=1, ascending=False).to_numpy() <= 30
    W = M.pesos(s, e, np.ones_like(s), 6, 12, 1, 0, 0., True, False)[0]; X = np.zeros((len(G), N)); X[5::6] = W; S = np.full((len(G), N), np.nan); S[5::6] = M.z(s, e)
    for i in range(5): X[6 + i::6] = W[:-1]; S[6 + i::6] = S[5::6][:-1]
    return X, S
def previa(W): return np.vstack([np.zeros((1, W.shape[1])), W[:-1]]) * d4["desc"][:, None]      # posición que se TIENE durante la vela
(WF, SF), (WO, SO) = fc84(), ofi(); POS = {"COMBO": P0, "FC84": previa(WF), "OFI": previa(WO)}; PD = {k: v.reshape(-1, 6, N)[:ND] for k, v in POS.items()}   # día, vela de 4 h, moneda
DIAS22 = DOK & (DD >= "2022-01-01"); ACT = {k: DIAS22 & (np.abs(v).sum(2).min(1) > 0) for k, v in PD.items()}
FUN = d4["F"].to_numpy()[::6][:ND]; FUN = np.nan_to_num(FUN); COSTO = np.full(N, 20e-4); COSTO[[COL.index("BTCUSDT"), COL.index("ETHUSDT")]] = 12e-4
NYH = np.array([int((d + pd.Timedelta(hours=16)).tz_localize("UTC").tz_convert("America/New_York").hour) for d in DD]); OFF = 16 - NYH      # UTC = NY + OFF
cierre = pd.DataFrame(C[:, 23], DD); SD = cierre.pct_change(fill_method=None).rolling(30, min_periods=15).std().shift(1).to_numpy(); LIQ = pd.DataFrame(np.nansum(QV, 1), DD).where(np.isfinite(C[:, 23])).rolling(30, min_periods=10).mean().shift(1).to_numpy()
def cortes(a, b): return sum((np.asarray(a) < c) & (c < np.asarray(b)) for c in (8, 16)) / 3.0       # fracción del funding del día cruzada
def tramo(a, b):
    """Horas UTC [a, b) por día. RL, RS (con funding) y operó."""
    a, b = np.broadcast_to(a, ND), np.broadcast_to(b, ND); k = np.arange(ND); r = C[k, b - 1] / O[k, a] - 1; f = cortes(a, b)[:, None] * FUN; ok = np.isfinite(r); r = np.where(ok, r, 0.); f = np.where(ok, f, 0.)
    return dict(L=r - f, S=-r + f, OL=ok * 1., OS=ok * 1., FL=-f, FS=f)
def cuenta(W, V):
    p, n = np.clip(W, 0, None), np.clip(-W, 0, None); t = p * V["OL"] + n * V["OS"]
    return (p * V["L"] * V["OL"] + n * V["S"] * V["OS"]).sum(1), t.sum(1), (t * COSTO).sum(1), (p * V["FL"] * V["OL"] + n * V["FS"] * V["OS"]).sum(1), (t > 0).sum(1)
sh = lambda x, k=365: float(np.mean(x) / np.std(x, ddof=1) * k ** .5) if np.std(x) > 0 else np.nan
def placebo(W, V, act, B=300, semilla=1):
    """Baraja los pesos entre las monedas de la canasta de ese día: mismas monedas, horas y tamaños."""
    w = W[act]; k = int((w != 0).sum(1).max()); o = np.argsort(w == 0, axis=1, kind="stable")[:, :k]; q = np.take_along_axis(w, o, 1); g = {z: np.take_along_axis(np.broadcast_to(V[z], W.shape)[act], o, 1) for z in ("L", "S", "OL", "OS")}; co = COSTO[o]; rg = np.random.default_rng(semilla); sal = []
    for _ in range(B):
        u = np.where(q != 0, rg.random(q.shape), 9.); x = np.take_along_axis(q, np.argsort(u, 1), 1); p, n = np.clip(x, 0, None), np.clip(-x, 0, None); t = p * g["OL"] + n * g["OS"]; b = (p * g["L"] * g["OL"] + n * g["S"] * g["OS"]).sum(1); sal.append((b.sum() / max(t.sum(), 1e-9) * 1e4, sh(b - (t * co).sum(1))))
    return np.array(sal)
def mide(W, V, act, B=300):
    b, t, c, f, n = (x[act] for x in cuenta(W, V)); T = max(t.sum(), 1e-9); s = pd.Series(b - c, DD[act]); m = s.groupby(s.index.to_period("M")).sum(); y = s.groupby(s.index.year).sum(); top = m.nlargest(3).index; q = s.index.year; mb = pd.Series(b, DD[act]).groupby(DD[act].to_period("M")).sum()
    r = dict(dias=int((t > 0).sum()), ops_mes=round(n.sum() / (act.sum() / 30.4), 1), bruto_pb=round(b.sum() / T * 1e4, 1), funding_pb=round(f.sum() / T * 1e4, 2), costo_pb=round(c.sum() / T * 1e4, 1), neto_pb=round(s.sum() / T * 1e4, 1), sh_bruto=round(sh(b), 2), sh=round(sh(s), 2), t=round(sh(s, len(s)), 2), t_bruto=round(sh(b, len(b)), 2),
             sh_mes=round(sh(m, 12), 2), anios=f"{int((y > 0).sum())}/{len(y)}", sin3=round(sh(s[~s.index.to_period('M').isin(top)]), 2), neto_22_23=round(s[q <= 2023].sum() / max(t[q <= 2023].sum(), 1e-9) * 1e4, 1), neto_24_26=round(s[q >= 2024].sum() / max(t[q >= 2024].sum(), 1e-9) * 1e4, 1), neto_par=round(s[q % 2 == 0].sum() / max(t[q % 2 == 0].sum(), 1e-9) * 1e4, 1), neto_impar=round(s[q % 2 == 1].sum() / max(t[q % 2 == 1].sum(), 1e-9) * 1e4, 1), suma_pct=round(float(s.sum() * 100), 1), exposicion=round(float(t.mean()), 2))
    if B: p = placebo(W, V, act, B); r.update(plac_bruto_pb=round(float(p[:, 0].mean()), 1), p_plac=round(float((1 + (p[:, 0] >= r["bruto_pb"]).sum()) / (B + 1)), 4))
    return r, s
k0 = np.arange(ND)
def arma(rL, rS, hE, hX):
    """rL/rS: retorno de precio comprado / vendido (nan = no operó); hE, hX: hora de entrada y salida por lado."""
    Z = {}
    for q, r, l in (("L", rL, 1), ("S", rS, -1)): f = cortes(hE[q], hX[q]) * FUN; ok = np.isfinite(r); Z[q] = np.where(ok, r - l * f, 0.); Z["O" + q] = ok * 1.; Z["F" + q] = np.where(ok, -l * f, 0.)
    return Z
def rompe(a, b, ks):
    """Ruptura desde la hora a: al cierre de cada hora, |precio/ancla - 1| contra ks veces su media de 14 días a esa misma distancia. Entra al open siguiente; sale en b o al open siguiente a volver al ancla."""
    a, b = np.broadcast_to(a, ND), np.broadcast_to(b, ND); n = int((b - a).max()); an = O[k0, a]; X = {}; hE = {}; hX = {}
    mv = np.stack([np.where((a + j < b)[:, None], C[k0, np.minimum(a + j, 23)] / an - 1, np.nan) for j in range(n)], 1); nor = np.stack([pd.DataFrame(np.abs(mv[:, j])).rolling(14, min_periods=14).mean().shift(1).to_numpy() for j in range(n)], 1)
    for q, l in (("L", 1), ("S", -1)):
        z = l * mv > ks * nor; z[:, n - 1:] = False; hay = z.any(1); j = z.argmax(1); e = a[:, None] + j + 1; pe = np.take_along_axis(O, np.minimum(e, 23)[:, None, :], 1)[:, 0]; fin = np.broadcast_to(b[:, None], e.shape).copy(); px = np.broadcast_to(C[k0, b - 1], e.shape).copy()
        for i in range(n - 2, 0, -1): w = (l * mv[:, i] < 0) & (i > j); fin = np.where(w, a[:, None] + i + 1, fin); px = np.where(w, O[k0, np.minimum(a + i + 1, 23)], px)      # se queda con la primera vuelta al ancla
        X[q] = np.where(hay, l * (px / pe - 1), np.nan); hE[q] = e; hX[q] = fin
    return arma(X["L"], X["S"], hE, hX)
