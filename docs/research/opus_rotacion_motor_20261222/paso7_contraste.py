"""Contraste final: (1) yen tras choque de 2 desvíos: vecinos, costo adverso, choque medido con ES; (2) IBS con miedo macro: ¿agrega algo sobre la caída de la bolsa?"""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); from paso2_grilla import *
from edgelab import costos
F = []; pd.set_option("display.width", 220)
for vent in (20, 40, 60, 120):
    zz = np.nan_to_num(MA.a_sesion(MA.z(R.SPY, vent), SES))
    for u in (1.75, 1.9, 2.0, 2.1, 2.25, 2.5):
        r_ = medir(f"YEN|sd{vent}|{u}", np.where(abs(zz) >= u, np.sign(zz), 0), "NOCHE_DIA", 1.5, ["6J"]); F += [r_] if r_ else []
G = pd.DataFrame(F); G.to_csv(AQ / "yen_vecinos.csv", index=False); print(G.drop(columns=["ventana", "stop"]).to_string())
z60 = np.nan_to_num(MA.a_sesion(Z.SPY, SES)); s = np.where(abs(z60) >= 2, np.sign(z60), 0); d = D[(D.mercado == "6J") & (D.ventana == "NOCHE_DIA") & (D.stop == 1.5)]
k = d.merge(pd.DataFrame(dict(fecha=SES, s=s)), on="fecha"); k = k[(k.s == k.lado) & (k.s != 0)]
print("6J n", len(k), "bruto", k.bruto.mean().round(3), "costo", k.costo.mean().round(3), "aguanta costo x", round(k.bruto.mean() / k.costo.mean(), 1), "neto con costo doble", (k.bruto - 2 * k.costo).mean().round(3), "mae medio", k.mae.mean().round(2), "stops", (k.bruto <= -.99).mean().round(2))
with costos.estimados_permitidos("x"): print("6J tick", costos.tick_size("6J"), "USD", costos.tick_value_usd("6J"), "friccion USD", costos.friccion_rt_usd("6J"))
m = np.bincount(gm, dia(s, "NOCHE_DIA", 1.5, ["6J"])[0], len(MES)); from edgelab.sdk.stats import bootstrap_p_mensual, sharpe_ic90_bloques; print("p bootstrap", bootstrap_p_mensual(m, seed=1), "Sharpe/IC90", sharpe_ic90_bloques(m, seed=1), "peor mes", m.min().round(2), "MDD R", (np.cumsum(m) - np.maximum.accumulate(np.cumsum(m))).min().round(2)); print("suma con IBS10 (igual R): Sharpe", round(sharpe(m + IBSm), 2), "sola IBS", round(sharpe(IBSm), 2), "igual riesgo", round(sharpe(m / m.std() + IBSm / IBSm.std()), 2))
for a, b in ((2008, 2012), (2013, 2017), (2018, 2021), (2022, 2026)): q = (anio >= a) & (anio <= b); print(a, b, round(sharpe(m[q]), 2), end=" | ")
# IBS x miedo
lr = res("NOCHE_DIA", 0.0, IDX)[0]; act = (ibs == 1) & np.isfinite(lr); y = np.where(act, lr, np.nan); dd = np.nanmean(np.where(act.any(1)[:, None], y, np.nan), 1) if True else 0; ok = act.any(1)
X = pd.DataFrame({c: MA.a_sesion(E[c], SES) for c in ("HYGIEF_21", "HYGIEF_5", "TLT_21", "TLT_63", "SPY_21", "SPY_5", "CURVA_21")})[ok]; Y = dd[ok]; print("\nIBS días", ok.sum())
for c in X:
    v = X[c].to_numpy(); q = np.isfinite(v); g1, g0 = Y[q & (v < 0)], Y[q & (v >= 0)]; print(c, "<0:", g1.mean().round(3), len(g1), " >=0:", g0.mean().round(3), len(g0), "t dif", round((g1.mean() - g0.mean()) / math.sqrt(g1.var() / len(g1) + g0.var() / len(g0)), 2))
q = X[["HYGIEF_21", "SPY_21"]].notna().all(axis=1).to_numpy(); t = pd.DataFrame(dict(y=Y[q], credito=np.where(X.HYGIEF_21[q] < 0, "miedo", "calma"), bolsa=np.where(X.SPY_21[q] < 0, "baja", "sube"), era=np.where(SES[ok][q] >= 20220101, "2022+", "antes"))); g = t.groupby(["era", "credito", "bolsa"]).y.agg(["mean", "size"]).round(3); print(g.to_string())
f = np.zeros(ibs.shape); h = MA.a_sesion(E["HYGIEF_21"], SES); hv = np.isfinite(h); print("IBS con señal de crédito disponible: todo / miedo / calma (Sharpe, R por mes)", [(round(sharpe(q_), 2), round(q_.mean(), 3)) for q_ in (np.bincount(gm, dia(np.where((ibs == 1) & k_[:, None], 1.0, 0.0), "NOCHE_DIA", 0.0, IDX)[0], len(MES)) for k_ in (hv, hv & (h < 0), hv & (h >= 0)))])
