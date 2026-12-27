"""¿Lo nuevo explica al doble pico del oro? Y parecido con reglas vigentes. Uso: cierre.py <sis.parquet> <base.parquet> <matrices>."""
# K68: ajusta — matrices con el salto de contrato quitado; no se opera la sesión del empalme ni la siguiente.
import sys
from pathlib import Path
import numpy as np, pandas as pd
AQ = Path(__file__).resolve().parent; sys.path.append(str(AQ.parent / "oro_picos_versiones_20261227"))
import fenomeno as E, versiones as V, prueba as Z
if __name__ == "__main__":
    T = V.uno(("GC", sys.argv[3])); T = T[(T.mom == "Asia") & (T.sigue == 1)].sort_values("dia").reset_index(drop=True); T["neto"] = (T.bruto - T.costo).astype(float); T["dos"] = (Z.mitad(T["giro 15m k8|0.25"]) == 1) & (Z.mitad(T["de 6 a 15 sesiones|0.25"]) == 1); Q = pd.read_parquet(sys.argv[1]); q = Q[(Q.sym == "GC") & (Q.h == 2)].set_index("dia")[["trabp", "amp"]]; T = T.join(q, on="dia"); print("ORO_MADRUGADA", len(T), "con dato", T.trabp.notna().sum(), T.neto.mean().round(3)); T = T.dropna(subset=["trabp"]); T["trabado"] = T.trabp <= .5; T["muchos"] = T.amp >= .5
    for k in (["trabado"], ["muchos"], ["trabado", "muchos"], ["dos"], ["dos", "trabado"]): print(T.groupby(k).neto.agg(["size", "mean", E.t]).round(3).to_string())
    Y = pd.read_parquet(sys.argv[2]); Y["R"] = Y["stop 0,5"]; Y["pr"] = Y.trabp - Y.mov - Y.amp; s = Y.sort_values(["dia", "hora", "pr"]).groupby("dia").head(2).groupby("dia").R.sum(); d = pd.concat([s, T.set_index("dia").neto, T[T.dos].set_index("dia").neto], axis=1, keys=["nuevo", "ORO_MADRUGADA", "doble pico"]).fillna(0); print(d.corr().round(2).to_string())
    for f in ("canasta_4p_rep_20261222/OPS.csv.gz", "noche_arriba_con_miedo_rep_holdout_20261226/OPS_LECTURA.csv.gz"):
        o = pd.read_csv(AQ.parent / f); o = o[(o.bloque == "DESC") & (o.clase == "EVENTO")]
        for n, x in (o.groupby("regla") if "regla" in o else [("NOCHE_ARRIBA_CON_MIEDO", o)]):
            r = x.assign(fecha=x.fecha.astype(str).str.replace("-", "").astype(int)).groupby("fecha").R.sum(); j = pd.concat([s, r], axis=1).fillna(0); print(n, len(r), "correlación", j.corr().iloc[0, 1].round(2))
