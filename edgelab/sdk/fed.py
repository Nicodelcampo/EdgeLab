"""Compras de deuda del Tesoro que hace la Reserva Federal de Nueva York (desde 2009): día, minuto NY en que cierra cada operación y monto.

Es un flujo obligado y anunciado de antemano. El monto se conoce al cerrar la operación, así que acá se usa recién `ESPERA` minutos después.
Dato público: `python -m edgelab.sdk.fed` lo baja a data/fed_compras (fuera del repo). Los ejercicios de prueba, de pocos millones, no cuentan."""
# K68: no aplica — no lee precios.
from __future__ import annotations

import json
import urllib.request
from functools import lru_cache
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
PUBLICO = ROOT / "data" / "fed_compras"
ORIGEN = "https://markets.newyorkfed.org/api/tsy/all/results/summary/search.json?startDate={}&endDate={}"
FIN = "2026-10-01"                               # TERMINAL no se lee
MINIMO = 5e8                                     # USD: por debajo son ejercicios de prueba
ESPERA = 5                                       # minutos entre el cierre de la operación y el primer uso


def bajar(anios: range = range(2009, 2027)) -> list[str]:
    """Baja un archivo por año; lo que ya está no se repite."""
    PUBLICO.mkdir(parents=True, exist_ok=True); hechos = []
    for a in anios:
        f = PUBLICO / f"{a}.json"
        if f.exists(): continue
        u = ORIGEN.format(f"{a}-01-01", "2026-09-30" if a == 2026 else f"{a}-12-31")
        with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 research-client"}), timeout=60) as r: b = r.read()
        json.loads(b)["treasury"]["auctions"]; f.write_bytes(b); hechos.append(f.name)
    return hechos


def ordenar(filas: list[dict]) -> pd.DataFrame:
    """fecha (AAAAMMDD), cierre (minuto NY) y monto (USD) de cada compra de verdad, sin ventas, deuda de agencias ni pruebas."""
    T = pd.DataFrame(filas); T = T[T.operationType.str.startswith("Outright") & T.operationType.str.endswith("Purchase") & ~T.operationType.str.contains("Agency") & (T.operationDate < FIN)]
    h = T.closeTime.str.split(":", expand=True).astype(int); R = pd.DataFrame(dict(fecha=T.operationDate.str.replace("-", "").astype(int), cierre=h[0] * 60 + h[1], monto=pd.to_numeric(T.totalParAmtAccepted, errors="coerce")))
    return R[R.monto >= MINIMO].sort_values(["fecha", "cierre"]).reset_index(drop=True)


@lru_cache(maxsize=1)
def compras() -> pd.DataFrame:
    F = sorted(PUBLICO.glob("20*.json"))
    if not F: raise FileNotFoundError("Compras de la Fed: no están en esta máquina. Son públicas: python -m edgelab.sdk.fed las baja a data/fed_compras")
    return ordenar([r for f in F for r in json.loads(f.read_text(encoding="utf-8"))["treasury"]["auctions"]])


def por_dia(T: pd.DataFrame | None = None, dias_programa: int = 8) -> pd.DataFrame:
    """Índice fecha: `desde` (minuto en que ya se puede usar la primera compra del día), `monto` total y `programa` (mes con al menos `dias_programa` días de compra)."""
    T = compras() if T is None else T; G = T.groupby("fecha").agg(desde=("cierre", "min"), monto=("monto", "sum")); G["desde"] += ESPERA
    G["programa"] = pd.Series(G.index // 100, G.index).map(pd.Series(G.index // 100).value_counts()) >= dias_programa; return G


if __name__ == "__main__": print("bajado:", bajar() or "ya estaba"); print(por_dia().groupby(lambda f: f // 10000).agg(dias=("monto", "size"), miles_de_millones=("monto", lambda x: round(x.sum() / 1e9))))
