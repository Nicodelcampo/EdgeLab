from base import *
from vol import vix
P = Panel(); B = Libro(P); X = ibs_sesion(P); w, h, bru, cos, _ = B.ops(np.where(X < .1, 1., 0.), "18:30", "15:55", syms=IDX); B.ibs = I = (bru - cos).sum(1) / np.maximum(h.sum(1), 1)
V, R9 = vix(P); y = P.previo(P.r("15:55", "16:45")); z = y < -.12; W = lambda c: np.where(c, 1, 0)
for a, b in (("18:30", "09:25"), ("18:30", "12:00"), ("18:30", "15:55")): B.medir(f"BASE_{b}", W(z), a, b, syms=IDX, placebo=300, detalle=True, familia="J4"); B.medir(f"BASE_{b}_stop1", W(z), a, b, syms=IDX, stop=1.0, detalle=True, familia="J4"); B.medir(f"BASE_{b}_stop1.5", W(z), a, b, syms=IDX, stop=1.5, detalle=True, familia="J4")
B.medir("C1600_12:00", W(P.previo(P.r("16:00", "16:45")) < -.12), "18:30", "12:00", syms=IDX, placebo=300, detalle=True, familia="J4")
# en qué tramo se cobra
for a, b in (("18:30", "20:00"), ("20:00", "00:00"), ("00:00", "02:00"), ("02:00", "04:00"), ("04:00", "07:00"), ("07:00", "09:25"), ("09:35", "10:30"), ("10:30", "12:00"), ("12:00", "15:55")): B.medir(f"tramo_{a}-{b}", W(z), a, b, syms=IDX, familia="J4")
for a in ("20:00", "02:00", "03:00"):
    for b in ("09:25", "12:00"): B.medir(f"entra_{a}_{b}", W(z), a, b, syms=IDX, familia="J4")
for e in ("lun", "mar", "mie", "jue", "vie"): B.medir(f"dow_{e}", W(z & (P.t.dayofweek.to_numpy() == ["lun", "mar", "mie", "jue", "vie"].index(e))[:, None]), "18:30", "12:00", syms=IDX, familia="J4")
B.medir("NKD_transfer", W(np.repeat(y[:, :1] < -.12, 16, 1)), "18:30", "12:00", syms=["NKD"], familia="J4"); B.medir("EMD_transfer", W(np.repeat(np.nanmean(y[:, :4], 1)[:, None] < -.12, 16, 1)), "18:30", "12:00", syms=["EMD"], familia="J4")
T = B.cerrar("TANDA4.json", 60)
for k in ("BASE_09:25", "BASE_12:00", "BASE_15:55", "C1600_12:00", "BASE_12:00_stop1"): print(k, {q: B.F[k].get(q) for q in ("adverso", "p_placebo", "neto_placebo", "anios_pos", "por_mercado")})
# regresión: el resultado bruto de la noche contra lo que ya sabía la regla vieja
g = {}
for b in ("09:25", "12:00"):
    Y = P.r("18:30", b)[:, :4]; F = np.stack([np.clip(-y[:, :4], 0, 1), np.clip(y[:, :4], 0, 1), (X[:, :4] < .1) * 1., (X[:, :4] < .3) * 1., np.clip(P.previo(P.r("09:30", "15:55"))[:, :4], -2, 2), np.nan_to_num(V[:, :4] > 20) * 1.], 2)
    ok = np.isfinite(Y) & np.isfinite(F).all(2); d = np.repeat(np.arange(len(Y)), 4).reshape(Y.shape)[ok]; A = np.c_[np.ones(ok.sum()), F[ok]]; yy = Y[ok]; beta = np.linalg.lstsq(A, yy, rcond=None)[0]; e = yy - A @ beta
    S = pd.DataFrame(A * e[:, None]).groupby(d).sum().to_numpy(); iA = np.linalg.inv(A.T @ A); se = np.sqrt(np.diag(iA @ S.T @ S @ iA)); g[b] = dict(zip(["const", "caida_poscierre", "suba_poscierre", "ibs10", "ibs30", "ret_dia", "vix20"], [(round(float(u), 3), round(float(u / v), 1)) for u, v in zip(beta, se)])); print("reg", b, g[b])
def sh(x): return round(float(x.mean() / x.std(ddof=1) * 12 ** .5), 2)
M = pd.DataFrame({"ibs": I, **{k: B.D[k] for k in ("BASE_09:25", "BASE_12:00", "BASE_15:55", "C1600_12:00")}}).groupby(P.mes).sum(); M = M[M.index >= 200602]
for k in M.columns[1:]:
    c = M.ibs / M.ibs.std() + M[k] / M[k].std(); f = M.index >= 202201; e1 = M.index < 201601; print(k, "corr", round(M.ibs.corr(M[k]), 2), "ibs", sh(M.ibs), "combo", sh(c), "| 22+ ibs", sh(M.ibs[f]), "combo", sh(c[f]), "| <2016", sh(M[k][e1]), ">=2016", sh(M[k][~e1]), "pares", sh(M[k][(M.index // 100) % 2 == 0]), "impares", sh(M[k][(M.index // 100) % 2 == 1]))
D0 = pd.Series(B.D["BASE_12:00"]).groupby(P.ses // 10000).sum().round(2); print(D0.to_dict())
