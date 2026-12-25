"""Volatilidad implícita propia del Nasdaq a partir de opciones de QQQ (foto diaria de las 16:00, 2011-03 → 2025-12).

`serie()` da por día: iv7 e iv30 (en el dinero, interpoladas en varianza total), asimetría (put 25 delta − call 25 delta, sobre iv30) y prima (iv30² menos
la varianza realizada de 20 días). La foto del día D sirve desde la sesión que abre a las 18:00 de D. Se guarda al lado de los datos."""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[2]
COLUMNAS = ["date", "expiration", "type", "implied_volatility", "delta", "bid", "ask"]


def carpeta() -> Path:
    D = json.loads((ROOT / "config" / "datasets_locales.json").read_text(encoding="utf-8"))["datasets"]; return Path(next(d["ruta"] for d in D if d["id"] == "opciones_qqq_publico"))


def _iv_en(g: pd.DataFrame, delta: float) -> pd.Series:
    """IV del contrato con delta más cercano al pedido (a no más de 0,10) por día y vencimiento."""
    x = g.assign(d=(g.delta - delta).abs()); x = x[x.d <= 0.10].sort_values("d").drop_duplicates(["date", "expiration"]); return x.set_index(["date", "expiration"]).implied_volatility


def _por_vencimiento(t: pd.DataFrame) -> pd.DataFrame:
    t = t[(t.bid > 0) & (t.ask >= t.bid) & t.implied_volatility.between(0.03, 3.0)]; c, p = t[t.type.str.lower().str[0] == "c"], t[t.type.str.lower().str[0] == "p"]
    r = pd.DataFrame(dict(c50=_iv_en(c, 0.5), p50=_iv_en(p, -0.5), c25=_iv_en(c, 0.25), p25=_iv_en(p, -0.25))).reset_index()
    r["dias"] = (pd.to_datetime(r.expiration) - pd.to_datetime(r.date)).dt.days; r["atm"] = r[["c50", "p50"]].mean(axis=1, skipna=False); return r


def _a_plazo(g: pd.DataFrame, plazo: int, valor: str = "atm") -> float:
    """Interpola la varianza total entre los vencimientos que rodean el plazo (o el único a no más de un tercio de distancia)."""
    g = g.dropna(subset=[valor]).sort_values("dias"); d = g.dias.to_numpy(float)
    if not len(d) or not ((d[0] <= plazo <= d[-1]) or np.abs(d - plazo).min() <= plazo / 3): return np.nan
    return float(np.sqrt(np.interp(plazo, d, g[valor].to_numpy() ** 2 * d) / np.clip(plazo, d[0], d[-1])))


def construir() -> pd.DataFrame:
    L = []
    for f in sorted(carpeta().glob("options_*.parquet")):
        pf = pq.ParquetFile(f); T = []
        for t in pf.iter_batches(batch_size=500_000, columns=COLUMNAS):
            t = t.to_pandas(); d = (pd.to_datetime(t.expiration) - pd.to_datetime(t.date)).dt.days; T.append(t[d.between(2, 70)])
        L.append(_por_vencimiento(pd.concat(T, ignore_index=True)))
    if not L: raise FileNotFoundError(2, "faltan las opciones de QQQ", str(carpeta()))
    V = pd.concat(L, ignore_index=True)
    s = pd.DataFrame({k: dict(iv7=_a_plazo(g, 7), iv30=_a_plazo(g, 30), p25=_a_plazo(g, 30, "p25"), c25=_a_plazo(g, 30, "c25")) for k, g in V.groupby("date")}).T
    s.index = pd.to_datetime(s.index); u = pq.read_table(carpeta() / "underlying_prices.parquet", columns=["date", "close"]).to_pandas(); u = pd.Series(u.close.to_numpy(float), index=pd.to_datetime(u.date)).sort_index()
    r = np.log(u).diff(); r = r.where(r.abs() < 0.25); s["pendiente"] = s.iv7 / s.iv30; s["asimetria"] = (s.p25 - s.c25) / s.iv30; s["prima"] = s.iv30 ** 2 - (r ** 2).rolling(20).mean().reindex(s.index) * 252
    return s.sort_index()


@lru_cache(maxsize=1)
def serie() -> pd.DataFrame:
    f = carpeta().parent / "derivado_iv_qqq_diario.parquet"
    if not f.exists(): construir().to_parquet(f)
    return pd.read_parquet(f)


def percentil(columna: str, dias: int = 252) -> pd.Series:
    """Percentil del valor de hoy dentro de los `dias` anteriores (incluido hoy)."""
    return serie()[columna].dropna().rolling(dias, min_periods=dias // 2).rank(pct=True)
