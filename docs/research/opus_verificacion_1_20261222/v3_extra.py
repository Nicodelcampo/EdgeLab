"""Extras: por que CL da 732 y no 567 operaciones; YEN contra la reversion de la bolsa; p por fechas al azar en bloques."""
import sys, io, contextlib, numpy as np, pandas as pd, json
sys.argv = ["x", sys.argv[1]]
with contextlib.redirect_stdout(io.StringIO()): exec(open("docs/research/opus_verificacion_1_20261222/v2_fut.py", encoding="utf8").read().split("# choque medido")[0])
exec("def senal" + open("docs/research/opus_verificacion_1_20261222/v2_fut.py", encoding="utf8").read().split("def senal")[1].split("s, zc, (G, c) = cl()")[0])
R = {}
E = cargar("ES"); zE = np.nan_to_num(asesion(E, F, zspy())); sE = np.where(np.abs(zE) >= 2, np.sign(zE), 0); GE, cE = operar(E, -sE, "18:30", "15:55", 1.5, inst="MES"); x = res(E, GE, cE, ini=200801); print("ES revierte choque", x[0]); R["ES_revierte"] = x[0]
a = pd.Series(G - c, J["ses"]).dropna(); b = pd.Series(GE - cE, E["ses"]).dropna(); k = a.index.intersection(b.index); A = np.column_stack([np.ones(len(k)), b[k]]); co = np.linalg.lstsq(A, a[k], rcond=None)[0]; u = a[k] - A @ co; se = np.sqrt(np.diag(np.linalg.inv(A.T @ A)) * (u @ u) / (len(k) - 2)); print("yen ~ reversion ES: alfa", co[0], "t", co[0] / se[0], "beta", co[1], "corr", np.corrcoef(a[k], b[k])[0, 1]); R["yen_alfa_sobre_ES"] = dict(alfa=co[0], t=co[0] / se[0], corr=np.corrcoef(a[k], b[k])[0, 1])
Gp, _ = operar(J, np.ones(len(s)), "18:30", "15:55", 1.5); Gn, _ = operar(J, -np.ones(len(s)), "18:30", "15:55", 1.5); w = J["ses"] >= 20080101; Gp, Gn, sw = Gp[w], Gn[w], s[w]; ob = np.nanmean(G); P = []
for q in range(30, len(sw) - 30): t = np.roll(sw, q); v = np.where(t > 0, Gp, np.where(t < 0, Gn, np.nan)); P.append(np.nanmean(v))
P = np.array(P); R["yen_corrido_todos"] = dict(n=len(P), media=P.mean(), sd=P.std(), max=P.max(), z=(ob - P.mean()) / P.std(), p=(1 + (P >= ob).sum()) / (len(P) + 1)); print(R["yen_corrido_todos"])
# reversion o continuacion: que hizo el yen durante el choque
c15 = np.log(px(J, "15:55", 5)[0]); d0 = np.r_[np.nan, np.nan, np.diff(c15)[:-1]]; m_ = (s != 0) & np.isfinite(G) & np.isfinite(d0); ref = np.sign(d0) == -s; print("yen acompano como refugio:", ref[m_].mean(), "neto si acompano", (G - c)[m_ & ref].mean(), (m_ & ref).sum(), "si no", (G - c)[m_ & ~ref].mean()); R["yen_refugio"] = dict(si=(G - c)[m_ & ref].mean(), n=int((m_ & ref).sum()), no=(G - c)[m_ & ~ref].mean())
C = cargar("CL"); s2, zc, (G2, c2) = cl(); mio = pd.Series(G2, C["ses"]).dropna()
from edgelab.sdk import fichas as FI, senales as SE
sys.path.insert(0, "docs/research/opus_nuevo_relativo_20261222"); import base as BA
m = BA.leer("ZB"); L = m.L[:, BA.g("15:45")]; d = np.where(m.limpia, L - BA.previo(m, L) if hasattr(BA, "previo") else np.nan, np.nan); zz = pd.Series(BA.previo(m, d / BA.desvio(d)), BA.SES); cm = BA.leer("CL"); act = pd.Series((np.abs(zz.to_numpy()) > .75) & cm.limpia, BA.SES); th = act.index[act.to_numpy()]
ext = mio.index.difference(th); com = mio.index.intersection(th); cc = pd.Series(c2, C["ses"]); print("mias", len(mio), "suyas", len(th), "comunes", len(com), "neto comunes", (mio - cc)[com].mean(), "neto solo mias", (mio - cc)[ext].mean(), len(ext), "dia de semana extra", pd.to_datetime(ext.astype(str)).dayofweek.value_counts().to_dict()); y = (mio - cc)[com]; print("comunes 2019+", y[y.index >= 20190101].mean(), "por anio", y.groupby(y.index // 10000).sum().round(1).to_dict())
f = pd.Series(C["roll"], C["ses"]); print("extra ejemplos", list(ext[:12]), "CL limpia segun panel en extra", pd.Series(cm.limpia, BA.SES).reindex(ext).mean(), "ZB z existe", zz.reindex(ext).notna().mean())
R["cl"] = dict(mias=len(mio), suyas=len(th), comunes=len(com), neto_comunes=(mio - cc)[com].mean(), neto_extra=(mio - cc)[ext].mean()); json.dump(R, open("docs/research/opus_verificacion_1_20261222/v3_extra.json", "w"), indent=0, default=float)
