"""K68: no aplica — operaciones DESC ya limpias de `mejorar_todas_20261227`. Qué cambia en una Lucid Flex 50K, 12 meses, si T opera más grande con siete causas o más. Sólo DESC desde 2018. Uso: cuenta.py CARPETA_LOCAL"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
from edgelab.sdk import en_cuenta as E


def main():
    T = pd.read_pickle(Path(sys.argv[1]) / "MEJORAR.pkl"); x = T[(T.regla == "T") & (T.fecha >= 20180101)].reset_index(drop=True).assign(clase="EVENTO"); h = (x.puntaje >= 7).to_numpy(); fechas, orb, bajo = E._orb(); F = []; b0 = E.cuenta(orb, bajo)
    for queda in (1.0, .75, .5):
        for r, a in ((1, 1), (2, 2), (1, 2), (1, 3), (0, 1), (0, 2)):
            k = np.where(h, a, r); z = x.assign(usd=x.usd * k, costo_usd=x.costo_usd * k)[k > 0]; d = E.por_dia(z).reindex(fechas); hay = d.bruto.notna().to_numpy(); b, c, lo = (d[j].fillna(0.0).to_numpy() for j in ("bruto", "costo", "peor")); q = np.where(hay, b[hay].mean() * (1 - queda), 0.0); p, m = b - c - q, lo - c - q; s, j = E.cuenta(p, m), E.cuenta(orb + p, bajo + m)
            F.append(dict(queda=queda, micros_resto=r, micros_7_o_mas=a, dias_mes=round(hay.mean() * 21, 1), usd_por_dia=round(p[hay].mean(), 1), desvio=round(p[hay].std()), sola_12m=round(s["neto"]), sola_pierde=round(s["pierde"], 2), con_orb_12m=round(j["neto"]), con_orb_pierde=round(j["pierde"], 2), orb_sola_12m=round(b0["neto"]), orb_sola_pierde=round(b0["pierde"], 2)))
    F = pd.DataFrame(F); F.to_csv(Path(__file__).parent / "CUENTA.csv", index=False); print(F.to_string())


if __name__ == "__main__": main()
