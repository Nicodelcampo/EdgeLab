"""Posiciones semanales de la CFTC por clase de operador (futuros solos): financieros (TFF) y materias primas (desagregado).

El informe es del martes y se publica el viernes a las 15:30 NY; acá queda disponible recién para la sesión del lunes siguiente. Los informes
que salieron con atraso por cierres del gobierno se descartan. Datos públicos: `config/datasets_locales.json`, id `cot_cftc_publico`."""
from __future__ import annotations

import io
import json
import zipfile
from functools import lru_cache
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
CODIGOS = {"tff": {"ES": ("13874A",), "NQ": ("209742",), "YM": ("124603",), "RTY": ("23977A", "239742"), "EMD": ("33874A",), "6E": ("099741",), "6B": ("096742",),
                   "6J": ("097741",), "ZN": ("043602",), "ZB": ("020601",)},
           "disagg": {"GC": ("088691",), "SI": ("084691",), "HG": ("085692",), "CL": ("067651",), "NG": ("023651",)}}
CLASES = {"especulador": {"tff": "lev_money", "disagg": "m_money"}, "institucional": {"tff": "asset_mgr", "disagg": "prod_merc"}}
CON_ATRASO = (("2013-09-24", "2013-11-12"), ("2018-12-18", "2019-03-05"), ("2025-09-23", "2026-01-06"))      # cierres del gobierno
ARCHIVOS = {"tff": ("fut_fin_txt_*.zip", "tff_fut_2026_01_09.csv"), "disagg": ("fut_disagg_txt_*.zip", "disagg_fut_2026_01_09.csv")}


def carpeta() -> Path:
    D = json.loads((ROOT / "config" / "datasets_locales.json").read_text(encoding="utf-8"))["datasets"]; return Path(next(d["ruta"] for d in D if d["id"] == "cot_cftc_publico"))


def informe_de(mercado: str) -> str: return next(k for k, v in CODIGOS.items() if mercado in v)


@lru_cache(maxsize=2)
def _tabla(informe: str) -> pd.DataFrame:
    cod = {c for v in CODIGOS[informe].values() for c in v}; pref = tuple(v[informe] for v in CLASES.values()); anual, ultimo = ARCHIVOS[informe]; L = []
    for f in [*sorted(carpeta().glob(anual)), carpeta() / "2026_ene_sep" / ultimo]:
        if f.suffix == ".zip":
            with zipfile.ZipFile(f) as z: d = pd.read_csv(io.BytesIO(z.read(z.namelist()[0])), dtype=str, encoding="latin-1")
        else: d = pd.read_csv(f, dtype=str, encoding="latin-1")
        d.columns = [c.strip().lower().replace("-", "_").removesuffix("_all") for c in d.columns]; d = d.loc[:, ~d.columns.duplicated()]      # hasta 2012 la fecha se llama MM_DD_YYYY pero viene en ISO
        d["codigo"] = d["cftc_contract_market_code"].str.strip(); d = d[d.codigo.isin(cod)]; col = [f"{p}_positions_{k}" for p in pref for k in ("long", "short")]
        L.append(d.assign(fecha=pd.to_datetime(d.filter(like="report_date_as").iloc[:, 0].str[:10]))[["fecha", "codigo", "open_interest", *col]])
    T = pd.concat(L, ignore_index=True); n = T.columns[2:]; T[n] = T[n].apply(lambda x: pd.to_numeric(x.str.replace(",", "").str.strip(), errors="coerce")); return T


def neto(mercado: str, clase: str) -> pd.Series:
    """Posición neta de la clase / interés abierto por fecha de informe; con dos códigos, el de mayor interés abierto de esa semana."""
    k = informe_de(mercado); T = _tabla(k); T = T[T.codigo.isin(CODIGOS[k][mercado])].sort_values("open_interest").drop_duplicates("fecha", keep="last").set_index("fecha").sort_index()
    p = CLASES[clase][k]; return (T[f"{p}_positions_long"] - T[f"{p}_positions_short"]) / T["open_interest"]


def cambio_z(mercado: str, clase: str, semanas: int = 52) -> pd.Series:
    """Cambio semanal de la posición neta en desvíos de sus `semanas` previas; índice = domingo en que ya es público (martes + 5 días)."""
    x = neto(mercado, clase); d = x.diff().where(x.index.to_series().diff().dt.days <= 8); z = d / d.rolling(semanas, min_periods=semanas // 2).std().shift(1)
    for a, b in CON_ATRASO: z = z[(z.index < a) | (z.index > b)]
    z.index = z.index + pd.to_timedelta(6 - z.index.dayofweek, unit="D"); return z.dropna()
