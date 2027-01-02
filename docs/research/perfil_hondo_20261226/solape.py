"""Solape de PRIMA_QQQ y SKEW25 (bajo la mitad de ayer) entre sí y con las reglas de miedo, y cortes vecinos. Uso: solape.py <carpeta T_*> <carpeta X_*>"""
from __future__ import annotations

import sys

import numpy as np
import pandas as pd

if __name__ == "__main__":
    T = pd.concat([pd.concat([pd.read_parquet(f"{sys.argv[1]}/T_{s}.parquet"), pd.read_parquet(f"{sys.argv[2]}/X_{s}.parquet", columns=["rango_1:centro", "rango_1:ancho_area"])], axis=1) for s in ("ES", "NQ", "YM", "RTY", "EMD")]); T["neto"] = T.bruto - T.costo; T["lugar"] = T["rango_1:centro"] / (T["rango_1:ancho_area"] / 0.7); T = T[T.lugar.notna()]
    def ver(n, d):
        s = d.groupby("ses").neto.mean(); r = s[s.index >= 20200101]; k = s.sort_values().iloc[:-5]; print(f"{n:44s} noches {len(s):4d} neto {s.mean():+.3f} t {s.mean() / s.std() * np.sqrt(len(s)):+.1f} | desde 2020 {len(r):3d} {r.mean():+.3f} t {r.mean() / r.std() * np.sqrt(len(r)):+.1f} | desde 2022 {s[s.index >= 20220101].mean():+.3f} | sin 5 mejores {k.mean():+.3f} | gana {(s > 0).mean():.0%} | peor {s.min():+.2f}"); return set(s.index)
    print("lugar: 0 = mitad del rango de ayer, −0,5 = mínimo")
    for r in ("PRIMA_QQQ", "SKEW25"):
        for k in (-0.5, -0.25, -0.1, 0, 0.1, 0.25, 9): ver(f"{r} lugar < {k}", T[T.regla.eq(r) & (T.lugar < k)])
    b = T[T.lugar < 0]; N = {r: set(b.ses[b.regla == r]) for r in ("PRIMA_QQQ", "SKEW25", "PANICO", "IBS_CON_MIEDO", "NOCHE_ARRIBA", "IBS_US2")}; print("noches en común\n" + pd.DataFrame({x: {y: len(N[x] & N[y]) for y in N} for x in N}).to_string())
    o = b[b.regla.isin(("PRIMA_QQQ", "SKEW25"))]; miedo = N["PANICO"] | N["IBS_CON_MIEDO"] | N["NOCHE_ARRIBA"]; ver("las dos juntas", o); ver("las dos, sin noches de reglas de miedo", o[~o.ses.isin(miedo)]); ver("las dos, en noches de reglas de miedo", o[o.ses.isin(miedo)]); ver("las dos avisan la misma noche", o[o.ses.isin(N["PRIMA_QQQ"] & N["SKEW25"])])
    print(o.assign(año=o.ses // 10000).groupby(["año", "ses"]).neto.mean().groupby("año").agg(["size", "mean"]).round(3).T.to_string())
