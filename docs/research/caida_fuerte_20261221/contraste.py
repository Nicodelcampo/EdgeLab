"""Estado: EXPLORACION (sólo DESC). Cómo se juntan la caída fuerte, IBS, C2_VZ y la prima del Nasdaq: solape, correlación mensual y canastas."""
import numpy as np
import pandas as pd
from edgelab.sdk import fichas as F
from edgelab.sdk.stats import bootstrap_p_mensual, sharpe_ic90_bloques

SEN = {"IBS": dict(senal="IBS10"), "C2VZ": dict(senal="C2_VZ"), "PRIMA": dict(senal="IV_NASDAQ", parametros=dict(medida="prima", percentil=0.8)),
       "CAIDA_ES67": dict(senal="CAIDA_FUERTE", parametros=dict(percentil=0.67)), "CAIDA_PROPIA80": dict(senal="CAIDA_FUERTE", parametros=dict(propia=True))}
CANASTAS = {"IBS+C2VZ+PRIMA": ["IBS", "C2VZ", "PRIMA"], "CAIDA_ES67+C2VZ+PRIMA": ["CAIDA_ES67", "C2VZ", "PRIMA"], "CAIDA_PROPIA80+C2VZ+PRIMA": ["CAIDA_PROPIA80", "C2VZ", "PRIMA"],
            "IBS+CAIDA_ES67": ["IBS", "CAIDA_ES67"], "las cuatro (ES67)": ["IBS", "CAIDA_ES67", "C2VZ", "PRIMA"], "las cuatro (PROPIA80)": ["IBS", "CAIDA_PROPIA80", "C2VZ", "PRIMA"]}


def main():
    for st in (None, 1.5):
        O = F.operaciones([dict(v, id=k, ventana=["18:05", "16:35"], stop_atr=st) for k, v in SEN.items()], ("DESC",), 2)
        base = O["IBS"].set_index(["fecha", "mercado"]).R; E = pd.DataFrame({k: (x.set_index(["fecha", "mercado"]).clase == "EVENTO") for k, x in O.items()}).fillna(False).astype(float)
        R = pd.concat([x.set_index(["fecha", "mercado"]).R for x in O.values()]).groupby(level=[0, 1]).first(); E = E.reindex(R.index).fillna(0.0); mes = pd.Index(R.index.get_level_values(0) // 100)
        meses = np.unique(mes); M = pd.DataFrame({k: (E[k] * R / 4).groupby(mes).sum().reindex(meses) for k in E}); print("\nstop", st, "| correlación mensual"); print(M.corr().round(2).to_string()); print("solape de días-mercado con CAIDA_ES67:", {k: round(float(E.CAIDA_ES67[E[k] > 0].mean()), 2) for k in E})
        for n, c in CANASTAS.items():
            for modo, w in (("1 R por día", (E[c].sum(axis=1) > 0).astype(float)), ("1 R por señal", E[c].sum(axis=1))):
                d = w * R / 4; m = d.groupby(mes).sum().reindex(meses).to_numpy(); sh, ic = sharpe_ic90_bloques(m, seed=1); f = d.index.get_level_values(0); dia = d.groupby(f).sum(); eq = dia.cumsum(); act = dia[w.groupby(f).sum() > 0]
                a = m[meses >= 202201]; print(f"{n:28}{modo:14} días/mes {len(act) / len(meses):5.2f} R/mes {m.mean():+.3f} Sharpe {sh:.2f} [{ic[0]:.2f}, {ic[1]:.2f}] p {bootstrap_p_mensual(m, seed=1):.4f} | desde 2022 {a.mean():+.3f} Sh {a.mean() / a.std(ddof=1) * 12 ** .5:.2f} | peor día {dia.min():.2f} caída máx {(eq - eq.cummax()).min():.1f} R/caída {eq.iloc[-1] / -(eq - eq.cummax()).min():.1f}")


if __name__ == "__main__": main()
