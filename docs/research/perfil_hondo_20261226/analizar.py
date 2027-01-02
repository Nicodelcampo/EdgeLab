"""Compara horizontes (1, 5, 20) y controles sin volumen con la vara de filtros_indicadores_20261226. Uso: analizar.py <carpeta T_*> <carpeta X_* de medir.py>"""
from __future__ import annotations

import sys
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

import numpy as np
import pandas as pd

from edgelab.sdk import filtros as FI

AQUI = Path(__file__).resolve().parent; _s = spec_from_file_location("previo", AQUI.parent / "filtros_indicadores_20261226" / "analizar.py"); PREVIO = module_from_spec(_s); _s.loader.exec_module(PREVIO)
COMUNES = ("centro", "falta_al_borde", "afuera")


def sostiene(G: pd.DataFrame, corte: float) -> dict:
    """Elegido en una mitad (|t| > corte), t en la otra con el mismo signo; se hace en los dos sentidos."""
    a = np.r_[G.t_mitad1, G.t_mitad2]; b = np.r_[G.t_mitad2, G.t_mitad1]; q = np.abs(a) > corte; o = b[q] * np.sign(a[q]); return dict(elegidas=int(q.sum()), t_donde_se_eligio=np.abs(a[q]).mean() if q.any() else np.nan, t_en_la_otra=o.mean() if q.any() else np.nan, mismo_signo=(o > 0).mean() if q.any() else np.nan)


if __name__ == "__main__":
    c, x = Path(sys.argv[1]), Path(sys.argv[2]); syms = sorted(f.stem[2:] for f in c.glob("T_*.parquet")); une = lambda d, p: pd.concat([pd.read_parquet(d / f"{p}_{s}.parquet") for s in syms], ignore_index=True); T, X = une(c, "T"), une(x, "X"); assert len(T) == len(X); pd.set_option("display.width", 250, "display.max_columns", 40, "display.max_colwidth", 60)
    ok = X[[f"{k}_{w}:centro" for k in ("volumen", "tiempo", "rango") for w in (1, 5, 20)]].notna().all(axis=1).to_numpy(); T, X = T[ok].reset_index(drop=True), X[ok].reset_index(drop=True); print("operaciones con los tres horizontes:", len(T), "de", len(ok))      # las mismas operaciones para todos
    G, _ = FI.comparar_filtros(T, X, [pd.DataFrame(index=T.index)], PREVIO.grupos(T, 60)); G["origen"], G["medida"] = G.rasgo.str.split(":").str[0], G.rasgo.str.split(":").str[1]; G.to_csv(AQUI / "celdas.csv.gz", index=False, float_format="%.4f")
    print(len(G), "celdas,", G.grupo.nunique(), "grupos,", G.rasgo.nunique(), "rasgos; superan el azar:", int((G.t.abs() > G.limite_azar).sum())); f = [dict(origen=o, **sostiene(H, k), corte=k) for k in (1.5, 2.0) for o, H in G[G.medida.isin(COMUNES)].groupby("origen")]; R = pd.DataFrame(f); R.to_csv(AQUI / "horizontes.csv", index=False, float_format="%.4f"); print(R.round(2).to_string(index=False))
    print(pd.DataFrame([dict(rasgo=o, **sostiene(H, 1.5)) for o, H in G[~G.medida.isin(COMUNES) | G.origen.str.contains("migra|hoy|intactos|nodo|acuerdo")].groupby("rasgo")]).round(2).to_string(index=False))
    Z = G[(G.t.abs() > G.limite_azar) | ((G.t_mitad1.abs() > 1.5) & (G.t_mitad2 * np.sign(G.t_mitad1) > 1.5))]; print(Z.sort_values("t", key=np.abs, ascending=False)[["grupo", "rasgo", "conviene", "n", "dias", "t", "limite_azar", "t_mitad1", "t_mitad2", "efecto", "base_bruto", "costo", "neto_filtrado"]].head(40).round(3).to_string(index=False))
