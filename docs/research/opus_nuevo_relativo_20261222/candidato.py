"""La mejor pista (bono de 30 anios->CL) con vecinos y detalle, velas M1 y el motor de fichas (entrada en la primera vela, stop, costo base): bonos->CL y cierre del S&P->6E/6B. Correlacion mensual con IBS10."""
import json, numpy as np, pandas as pd
from base import AQUI, SES, N, leer, previo, desvio, g
from edgelab import costos
from edgelab.sdk import fichas as FI, senales as SE
A = {s: leer(s) for s in ("ES", "YM", "ZN", "ZB")}
def dia(s): m = A[s]; c = m.L[:, g("15:45")]; d = np.where(m.limpia, c - previo(m, c), np.nan); return previo(m, d / desvio(d))
Z = {s: pd.Series(dia(s), index=SES) for s in A}; Z["BONO"] = Z["ZN"].where(Z["ZB"].isna(), (Z["ZN"] + Z["ZB"]) / 2)
def f(M, fuente="BONO", um=1.0, lado=1):
    z = Z[fuente].reindex(M.ses).to_numpy(); v = np.isfinite(z) & (z != 0); return dict(activa=v & (np.abs(z) > um), valida=v, lado=np.where(z > 0, 1.0, -1.0) * lado)
SE.SENALES["CRUZ"] = SE.Senal(f, ("CL",), SE.M0, "exploracion"); F = []
def add(i, src, um, lado, me, v, **k): F.append(dict(id=i, senal="CRUZ", parametros=dict(fuente=src, um=um, lado=lado), mercados=me, ventana=v, **k))
for um in (.6, .75, .9):
    add(f"CL_ZB_{um}", "ZB", um, -1, ["CL"], ["09:30", "12:00"])
for st in (1.0, 1.5): add(f"CL_ZB_0.75_stop{st}", "ZB", .75, -1, ["CL"], ["09:30", "12:00"], stop_atr=st)
for v in (("09:31", "12:00"), ("09:45", "12:00"), ("09:30", "11:30"), ("09:30", "13:00")): add(f"CL_ZB_0.75_{v[0]}-{v[1]}", "ZB", .75, -1, ["CL"], list(v))
F.append(dict(id="IBS10_ref", senal="IBS10", ventana=["18:30", "15:55"])); O = FI.operaciones(F); me = np.unique(SES // 100); S = {}; R = {}
for k, d in O.items():
    x = FI.medir_canasta(d); e = d[d.clase == "EVENTO"]; s = e.groupby(e.fecha // 100).R.sum().reindex(me).fillna(0) / d.mercado.nunique(); S[k] = s; o = np.sort(s)[:-3]; x["sin3"] = round(o.mean() / o.std(ddof=1) * 12 ** .5, 2); y = s[me >= 202201]; x["sh22"] = round(y.mean() / y.std(ddof=1) * 12 ** .5, 2)
    if k.startswith("CL"): a = e.R - (costos.friccion_rt_puntos("MCL") - costos.friccion_rt_puntos("CL")) / e.unidad / (1 if "stop" not in k else float(k.split("stop")[1])); x["neto_MCL"] = round(float(a.mean()), 4)
    R[k] = x
S = pd.DataFrame(S); c = S.corr()["IBS10_ref"]
for k in R: R[k]["corr_ibs"] = round(float(c[k]), 2)
json.dump(R, open(AQUI / "candidato.json", "w"), indent=0); T = pd.DataFrame(R).T; pd.set_option("display.width", 260); print(len(R)); print(T[["ops", "dias_mes", "bruto", "costo", "neto", "neto_adverso", "neto_MCL", "sin_senal", "sharpe", "sh22", "sin3", "p", "p_placebo", "anios_pos", "corr_ibs"]].to_string())
x = O["CL_ZB_0.75"]; x = x[x.clase == "EVENTO"].copy(); x["anio"] = x.fecha // 10000; x["dow"] = pd.to_datetime(x.fecha.astype(str)).dt.dayofweek
print("por anio", x.groupby("anio").R.agg(["size", "mean"]).round(3).T.to_string()); print("dia semana", x.groupby("dow").R.mean().round(3).to_dict(), "lado", x.groupby("lado").R.mean().round(3).to_dict(), "peor op", x.R.min().round(2), "peor mae", x.mae.max().round(2)); s = S["CL_ZB_0.75"]; print("MDD R", round(float((s.cumsum().cummax() - s.cumsum()).max()), 2), "sin abril 2020", round(s[~s.index.isin([202003, 202004])].mean() / s[~s.index.isin([202003, 202004])].std() * 12 ** .5, 2))
