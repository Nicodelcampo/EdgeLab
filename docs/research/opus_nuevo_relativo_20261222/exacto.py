"""Las dos pistas con velas M1 y el motor de fichas (entrada en la primera vela, stop, costo base): bonos->CL y cierre del S&P->6E/6B. Correlacion mensual con IBS10."""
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
for src in ("ZB", "ZN", "BONO"):
    for um in (.75, 1.0, 1.25): add(f"CL_{src}_{um}_0930-1200", src, um, -1, ["CL"], ["09:30", "12:00"])
for v in (("09:31", "12:00"), ("09:35", "12:00"), ("09:45", "12:00"), ("10:00", "12:00"), ("09:00", "12:00"), ("09:30", "10:25"), ("09:30", "11:30"), ("09:30", "13:00"), ("09:30", "14:25")): add(f"CL_BONO_1.0_{v[0]}-{v[1]}", "BONO", 1.0, -1, ["CL"], list(v))
for st in (.5, 1.0, 1.5): add(f"CL_BONO_1.0_stop{st}", "BONO", 1.0, -1, ["CL"], ["09:30", "12:00"], stop_atr=st)
for src in ("ES", "YM"):
    for me in (["6E"], ["6B"], ["6E", "6B"]): add(f"FX_{src}_{'+'.join(me)}_1.0", src, 1.0, 1, me, ["09:30", "11:00"])
for um in (.75, 1.25): add(f"FX_ES_6E+6B_{um}", "ES", um, 1, ["6E", "6B"], ["09:30", "11:00"])
for v in (("09:31", "11:00"), ("09:45", "11:00"), ("09:00", "11:00"), ("08:00", "11:00"), ("09:30", "11:15"), ("09:30", "12:00")): add(f"FX_ES_6E+6B_1.0_{v[0]}-{v[1]}", "ES", 1.0, 1, ["6E", "6B"], list(v))
add("FX_ES_6E+6B_1.0_stop1", "ES", 1.0, 1, ["6E", "6B"], ["09:30", "11:00"], stop_atr=1.0)
F.append(dict(id="IBS10_ref", senal="IBS10", ventana=["18:30", "15:55"])); O = FI.operaciones(F); me = np.unique(SES // 100); S = {}; R = {}
for k, d in O.items():
    x = FI.medir_canasta(d); e = d[d.clase == "EVENTO"]; s = e.groupby(e.fecha // 100).R.sum().reindex(me).fillna(0) / d.mercado.nunique(); S[k] = s; o = np.sort(s)[:-3]; x["sin3"] = round(o.mean() / o.std(ddof=1) * 12 ** .5, 2); y = s[me >= 202201]; x["sh22"] = round(y.mean() / y.std(ddof=1) * 12 ** .5, 2)
    if k.startswith("CL"): a = e.R - (costos.friccion_rt_puntos("MCL") - costos.friccion_rt_puntos("CL")) / e.unidad / (1 if "stop" not in k else float(k.split("stop")[1])); x["neto_MCL"] = round(float(a.mean()), 4)
    R[k] = x
S = pd.DataFrame(S); c = S.corr()["IBS10_ref"]
for k in R: R[k]["corr_ibs"] = round(float(c[k]), 2)
json.dump(R, open(AQUI / "exacto.json", "w"), indent=0); T = pd.DataFrame(R).T; pd.set_option("display.width", 260); print(len(R)); print(T[["ops", "dias_mes", "bruto", "costo", "neto", "neto_adverso", "neto_MCL", "sin_senal", "sharpe", "sh22", "sin3", "p", "p_placebo", "anios_pos", "corr_ibs"]].to_string())
u = S["CL_BONO_1.0_0930-1200"], S["FX_ES_6E+6B_1.0"]; print("corr CL-FX", round(u[0].corr(u[1]), 2)); m = u[0] / u[0].std() + u[1] / u[1].std(); print("mezcla Sh", round(m.mean() / m.std() * 12 ** .5, 2))
