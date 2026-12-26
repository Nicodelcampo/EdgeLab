"""Cara a cara entre horizontes y controles, sin operaciones repetidas y desde 2020. Uso: ataque.py <carpeta T_*> <carpeta X_*>"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from edgelab.sdk import filtros as FI

AQUI = Path(__file__).resolve().parent


def t_dia(v, dia) -> float: s = pd.Series(v).groupby(np.asarray(dia)).sum(); return float(s.sum() / np.sqrt((s ** 2).sum()))


if __name__ == "__main__":
    c, x = Path(sys.argv[1]), Path(sys.argv[2]); syms = sorted(f.stem[2:] for f in c.glob("T_*.parquet")); une = lambda d, p: pd.concat([pd.read_parquet(d / f"{p}_{s}.parquet") for s in syms], ignore_index=True); T, X = une(c, "T"), une(x, "X"); T["neto"] = T.bruto - T.costo
    ok = X[[f"{k}_{w}:centro" for k in ("volumen", "tiempo", "rango") for w in (1, 5, 20)]].notna().all(axis=1) & T.tipo.ne("generica") & T.familia.eq("noche o varios días"); d = T[ok].copy(); X = X[ok]; print("noche o varios días:", len(d))
    k = ~d.duplicated(["mercado", "ses", "m_ent", "lado"]); d, X = d[k].reset_index(drop=True), X[k].reset_index(drop=True); print("sin repetir:", len(d), "sesiones", d.ses.nunique()); P = pd.DataFrame(FI.puestos(X, d.mercado), columns=X.columns); y = d.bruto.clip(-2, 2); y = (y - y.groupby(d.mercado).transform("mean")).to_numpy(); r20 = (d.ses >= 20200101).to_numpy(); m2 = d.ses.to_numpy() >= np.median(d.ses.unique())
    cs = [f"{a}_{w}:centro" for a in ("volumen", "tiempo", "rango") for w in (1, 5, 20)]; print("correlación con volumen_1:", P[cs].corr().iloc[0].round(2).to_dict()); f = []
    for a in cs:
        p = P[a].to_numpy(); b = p < 0; fila = dict(rasgo=a, t=t_dia(p * y, d.ses), mitad1=t_dia((p * y)[~m2], d.ses[~m2]), mitad2=t_dia((p * y)[m2], d.ses[m2]), desde_2020=t_dia((p * y)[r20], d.ses[r20]), neto_abajo=d.neto[b].mean(), neto_arriba=d.neto[~b].mean(), neto_abajo_2020=d.neto[b & r20].mean(), neto_arriba_2020=d.neto[~b & r20].mean())
        for o in ("volumen_1:centro", "rango_1:centro"): q = P[o].to_numpy(); fila["t_sin_" + o.split(":")[0]] = np.nan if o == a else t_dia((p - q * (p @ q) / (q @ q)) * y, d.ses)
        f.append(fila)
    R = pd.DataFrame(f); R.to_csv(AQUI / "cara_a_cara.csv", index=False, float_format="%.4f"); print(R.round(3).to_string(index=False))
    G = pd.read_csv(AQUI / "celdas.csv.gz"); G = G[G.medida.isin(("centro", "falta_al_borde", "afuera"))]; rng = np.random.default_rng(0); gs = G.grupo.unique()
    def media(H, o): h = H[H.origen == o]; a, b = np.r_[h.t_mitad1, h.t_mitad2], np.r_[h.t_mitad2, h.t_mitad1]; q = np.abs(a) > 1.5; return (b[q] * np.sign(a[q])).mean() if q.any() else np.nan
    partes = {g: H for g, H in G.groupby("grupo")}
    B = [pd.concat([partes[g] for g in rng.choice(gs, len(gs))]) for _ in range(400)]
    for a, b in (("volumen_5", "volumen_1"), ("volumen_20", "volumen_1"), ("volumen_1", "rango_1"), ("volumen_5", "rango_5"), ("volumen_20", "rango_20")): v = np.array([media(h, a) - media(h, b) for h in B]); print(f"{a} menos {b}: {media(G, a) - media(G, b):+.2f} en t fuera de su mitad; entre {np.nanquantile(v, .05):+.2f} y {np.nanquantile(v, .95):+.2f} sorteando reglas")
