"""Descarga por contrato de NT8 (EdgeLab Minute History: `E:/DatosNT8/m1_history/<SYM>_MM-AA/AAAAMM.m1.utc.csv`) -> serie continua
del contrato líder en el formato canónico `data/m1nt8/<SYM>_M1_nonadj_utc.parquet` (índice `datetime` = apertura de la vela en UTC sin
zona, sin ajuste de roll). `python -m edgelab m1-a-parquet 6J NKD`.

El CSV trae la hora de CIERRE de la vela (verificado contra ES 2024-07-15: misma OHLCV un minuto después); se resta 60 s. Roll del
líder: 8 días corridos antes del tercer viernes del mes de vencimiento, hora de Chicago (igual que tools/regimen_escala_m1.py). Nada de la sesión
2026-10-01 en adelante (abre 17:00 CT del 30-sep) entra al parquet: lo sellado no se escribe.

K68: excluye — constructor del parquet M1 del contrato líder sin ajuste de roll; no calcula retornos ni PnL."""
from __future__ import annotations

import datetime as dt
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]


def _tercer_viernes(y: int, m: int) -> dt.date:
    d = dt.date(y, m, 15)
    return d + dt.timedelta(days=(4 - d.weekday()) % 7)


def _roll(y: int, m: int, dias: int) -> pd.Timestamp:
    return pd.Timestamp(_tercer_viernes(y, m) - dt.timedelta(days=dias), tz="America/Chicago")


def serie_lider(sym: str, origen: Path, dias_roll: int = 8) -> pd.DataFrame:
    """OHLCV M1 del contrato líder, contrato por contrato entre el roll anterior y el propio; índice = apertura UTC sin zona."""
    from edgelab import holdout
    partes = []
    for d in sorted(p for p in Path(origen).glob(f"{sym}_*") if p.is_dir()):
        mm, aa = d.name.rsplit("_", 1)[1].split("-")
        m, y = int(mm), 2000 + int(aa)
        pm, py = (m - 3, y) if m > 3 else (m + 9, y - 1)
        desde, hasta = _roll(py, pm, dias_roll), _roll(y, m, dias_roll)
        fs = sorted(d.glob("*.m1.utc.csv"))
        if not fs: continue
        x = pd.concat([pd.read_csv(f) for f in fs], ignore_index=True)
        t = pd.to_datetime(x.pop("time_utc"), utc=True); ct = t.dt.tz_convert("America/Chicago")
        x.index = (t - pd.Timedelta(seconds=60)).dt.tz_localize(None); x = x[((ct >= desde) & (ct < hasta)).to_numpy()]
        partes.append(x[["open", "high", "low", "close", "volume"]])
    if not partes: raise FileNotFoundError(f"sin carpetas {sym}_MM-AA con *.m1.utc.csv en {origen}")
    s = pd.concat(partes); s = s[~s.index.duplicated(keep="last")].sort_index()
    f = pd.Timestamp(str(holdout.HOLDOUT_PRIMERA_SESION_INT)).date() - dt.timedelta(days=1)          # la sesión sellada abre a las 17:00 CT del día anterior
    s = s[s.index < pd.Timestamp(f"{f} 17:00", tz="America/Chicago").tz_convert("UTC").tz_localize(None)]
    s.index.name = "datetime"
    return s


def a_parquet(sym: str, origen: Path, destino: Path | None = None, dias_roll: int = 8) -> dict:
    s = serie_lider(sym, origen, dias_roll)
    out = Path(destino or ROOT / "data/m1nt8") / f"{sym}_M1_nonadj_utc.parquet"
    s.to_parquet(out, row_group_size=1_000_000)
    return dict(archivo=out.as_posix(), velas=len(s), desde=str(s.index.min()), hasta=str(s.index.max()))
