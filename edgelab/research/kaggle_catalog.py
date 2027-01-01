"""Catálogo unificado y vivo de datasets privados en Kaggle (`config/kaggle_catalog.json`).

Permite que cualquier agente sepa al instante qué dataset usar, sus fechas reales y cómo coser
rangos partidos (p. ej. `USDJPY` `2016–2022` + `2023–2026-09`) sin duplicar días ni explorar a ciegas.
"""
from __future__ import annotations

import csv
import datetime as dt
import io
import json
import subprocess
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
CATALOG_PATH = "config/kaggle_catalog.json"

# Registro base de cosido (todos estrictamente < 2026-10-01 en uso operativo)
MAPA_SIMBOLOS: dict[str, dict[str, Any]] = {
    "EURUSD": {
        "clase": "FX",
        "m1": [["nicolasbuttaro/edgelab-dukascopy-m1-20261222", "EURUSD_m1_jforex.parquet", "2016-01..2026-09"]],
        "s1": [["nicolasbuttaro/edgelab-forex-s1-20261230", "EURUSD/s1_201801..202212.parquet", "2018-01..2022-12"]],
        "ticks": [
            ["nicolasbuttaro/edgelab-forex-eurusd-ticks-1822-20261230", "EURUSD/ticks_*.parquet", "2018-01..2022-12"],
            ["nicolasbuttaro/edgelab-dukascopy-6e-eurusd", "EURUSD_ticks.parquet", "2023-01..2026-09"],
        ],
        "futuro_equivalente": "6E",
    },
    "GBPUSD": {
        "clase": "FX",
        "m1": [["nicolasbuttaro/edgelab-dukascopy-m1-20261222", "GBPUSD_m1_jforex.parquet", "2016-01..2026-09"]],
        "s1": [["nicolasbuttaro/edgelab-forex-s1-20261230", "GBPUSD/s1_201801..202212.parquet", "2018-01..2022-12"]],
        "ticks": [
            ["nicolasbuttaro/edgelab-forex-ticks-20261230", "GBPUSD/ticks_*.parquet", "2018-01..2022-12"],
            ["nicolasbuttaro/edgelab-dukascopy-6b-gbpusd", "GBPUSD_ticks.parquet", "2023-01..2026-09"],
        ],
        "futuro_equivalente": "6B",
    },
    "USDJPY": {
        "clase": "FX",
        "m1": [
            ["nicolasbuttaro/edgelab-dukascopy-usdjpy-2016-2022", "USDJPY_m1.parquet", "2016-01..2022-12"],
            ["nicolasbuttaro/edgelab-dukascopy-m1-20261222", "USDJPY_m1.parquet", "2023-01..2026-09"],
        ],
        "s1": [],
        "ticks": [
            ["nicolasbuttaro/edgelab-dukascopy-usdjpy-2016-2022", "USDJPY_ticks_2016..2022.parquet", "2016-01..2022-12"],
            ["nicolasbuttaro/edgelab-dukascopy-6j-usdjpy", "USDJPY_ticks.parquet", "2023-01..2026-09"],
        ],
        "futuro_equivalente": "6J",
    },
    "XAUUSD": {
        "clase": "METAL",
        "m1": [["nicolasbuttaro/edgelab-dukascopy-m1-20261222", "XAUUSD_m1_jforex.parquet", "2016-01..2026-09"]],
        "s1": [["nicolasbuttaro/edgelab-forex-s1-20261230", "XAUUSD/s1_201801..202207.parquet", "2018-01..2022-06"]],
        "ticks": [
            ["nicolasbuttaro/edgelab-forex-xauusd-ticks-1822-20261230", "XAUUSD/ticks_*.parquet", "2018-01..2022-06"],
            ["nicolasbuttaro/edgelab-dukascopy-xauusd-ticks-m1", "XAUUSD_ticks.parquet", "2022-07..2026-09"],
        ],
        "futuro_equivalente": "GC",
    },
    "AUDUSD": {"clase": "FX", "m1": [["nicolasbuttaro/edgelab-dukascopy-m1-20261222", "AUDUSD_m1_jforex.parquet", "2016-01..2026-09"]], "s1": [], "ticks": [], "futuro_equivalente": "6A"},
    "NZDUSD": {"clase": "FX", "m1": [["nicolasbuttaro/edgelab-dukascopy-m1-20261222", "NZDUSD_m1_jforex.parquet", "2016-01..2026-09"]], "s1": [], "ticks": [], "futuro_equivalente": None},
    "USDCAD": {"clase": "FX", "m1": [["nicolasbuttaro/edgelab-dukascopy-m1-20261222", "USDCAD_m1_jforex.parquet", "2016-01..2026-09"]], "s1": [], "ticks": [], "futuro_equivalente": "6C"},
    "USDCHF": {"clase": "FX", "m1": [["nicolasbuttaro/edgelab-dukascopy-m1-20261222", "USDCHF_m1_jforex.parquet", "2016-01..2026-09"]], "s1": [], "ticks": [], "futuro_equivalente": None},
    "EURGBP": {"clase": "FX", "m1": [["nicolasbuttaro/edgelab-dukascopy-m1-20261222", "EURGBP_m1_jforex.parquet", "2016-01..2026-09"]], "s1": [], "ticks": [], "futuro_equivalente": None},
    "EURCHF": {"clase": "FX", "m1": [["nicolasbuttaro/edgelab-dukascopy-m1-20261222", "EURCHF_m1_jforex.parquet", "2016-01..2026-09"]], "s1": [], "ticks": [], "futuro_equivalente": None},
    "EURJPY": {
        "clase": "FX",
        "m1": [["nicolasbuttaro/edgelab-dukascopy-m1-20261222", "EURJPY_m1_jforex.parquet", "2016-01..2026-09"]],
        "s1": [["nicolasbuttaro/edgelab-forex-eurjpy-ticks-2326-20261231", "EURJPY/s1_*.parquet", "2023-01..2026-09"]],
        "ticks": [["nicolasbuttaro/edgelab-forex-eurjpy-ticks-2326-20261231", "EURJPY/ticks_*.parquet", "2023-01..2026-09"]],
        "futuro_equivalente": None,
    },
    "GBPJPY": {"clase": "FX", "m1": [["nicolasbuttaro/edgelab-dukascopy-m1-20261222", "GBPJPY_m1_jforex.parquet", "2016-01..2026-09"]], "s1": [], "ticks": [], "futuro_equivalente": None},
    "AUDJPY": {"clase": "FX", "m1": [["nicolasbuttaro/edgelab-dukascopy-m1-20261222", "AUDJPY_m1_jforex.parquet", "2016-01..2026-09"]], "s1": [], "ticks": [], "futuro_equivalente": None},
    "USDMXN": {"clase": "FX", "m1": [["nicolasbuttaro/edgelab-dukascopy-m1-20261222", "USDMXN_m1_jforex.parquet", "2016-01..2026-09"]], "s1": [], "ticks": [], "futuro_equivalente": None},
    "DXY": {"clase": "MACRO", "m1": [["nicolasbuttaro/edgelab-dukascopy-m1-20261222", "DOLLARIDXUSD_m1_jforex.parquet", "2018-01..2026-09"]], "s1": [], "ticks": [], "futuro_equivalente": None},
    "USTBOND": {"clase": "BONO", "m1": [["nicolasbuttaro/edgelab-dukascopy-m1-20261222", "USTBONDTRUSD_m1_jforex.parquet", "2019-01..2026-09"]], "s1": [], "ticks": [], "futuro_equivalente": "ZB"},
    "BUND": {"clase": "BONO", "m1": [["nicolasbuttaro/edgelab-dukascopy-m1-20261222", "BUNDTREUR_m1_jforex.parquet", "2018-05..2026-09"]], "s1": [], "ticks": [], "futuro_equivalente": None},
    "UKGILT": {"clase": "BONO", "m1": [["nicolasbuttaro/edgelab-dukascopy-m1-20261222", "UKGILTTRGBP_m1_jforex.parquet", "2018-01..2026-09"]], "s1": [], "ticks": [], "futuro_equivalente": None},
    "CBOE_VOL_11": {"clase": "VOL", "m1": [], "s1": [], "ticks": [], "diario": [["nicolasbuttaro/edgelab-cboe-vol-11-diario-20261228", "cboe_11_volatility_daily_dev_ext2006.parquet", "2006-01..2026-09"]], "futuro_equivalente": None},
    "BRENT": {"clase": "ENERGIA", "m1": [["nicolasbuttaro/edgelab-dukascopy-m1-20261222", "BRENTCMDUSD_m1_jforex.parquet", "2016-01..2026-09"]], "s1": [], "ticks": [], "futuro_equivalente": None},
    "COPPER": {"clase": "METAL", "m1": [["nicolasbuttaro/edgelab-dukascopy-m1-20261222", "COPPERCMDUSD_m1_jforex.parquet", "2016-01..2026-09"]], "s1": [], "ticks": [], "futuro_equivalente": "HG"},
    "COCOA": {"clase": "SOFT", "m1": [["nicolasbuttaro/edgelab-dukascopy-m1-20261222", "COCOACMDUSD_m1_jforex.parquet", "2016-01..2026-09"]], "s1": [], "ticks": [], "futuro_equivalente": None},
    "COFFEE": {"clase": "SOFT", "m1": [["nicolasbuttaro/edgelab-dukascopy-m1-20261222", "COFFEECMDUSX_m1_jforex.parquet", "2016-01..2026-09"]], "s1": [], "ticks": [], "futuro_equivalente": None},
    "COTTON": {"clase": "SOFT", "m1": [["nicolasbuttaro/edgelab-dukascopy-m1-20261222", "COTTONCMDUSX_m1_jforex.parquet", "2016-01..2026-09"]], "s1": [], "ticks": [], "futuro_equivalente": None},
    "SUGAR": {"clase": "SOFT", "m1": [["nicolasbuttaro/edgelab-dukascopy-m1-20261222", "SUGARCMDUSD_m1_jforex.parquet", "2016-01..2026-09"]], "s1": [], "ticks": [], "futuro_equivalente": None},
    "XPT": {"clase": "METAL", "m1": [["nicolasbuttaro/edgelab-dukascopy-m1-20261222", "XPTCMDUSD_m1_jforex.parquet", "2016-01..2026-09"]], "s1": [], "ticks": [], "futuro_equivalente": None},
    "XPD": {"clase": "METAL", "m1": [["nicolasbuttaro/edgelab-dukascopy-m1-20261222", "XPDCMDUSD_m1_jforex.parquet", "2016-01..2026-09"]], "s1": [], "ticks": [], "futuro_equivalente": None},
    "USA500": {
        "clase": "INDICE",
        "m1": [["nicolasbuttaro/edgelab-dukascopy-es-usa500", "USA500IDXUSD_m1.parquet", "2023-01..2026-09"]],
        "s1": [],
        "ticks": [["nicolasbuttaro/edgelab-dukascopy-es-usa500", "USA500IDXUSD_ticks.parquet", "2023-01..2026-09"]],
        "futuro_equivalente": "ES",
    },
    "USATECH": {
        "clase": "INDICE",
        "m1": [["nicolasbuttaro/edgelab-dukascopy-nq-usatech", "USATECHIDXUSD_m1.parquet", "2023-01..2026-09"]],
        "s1": [],
        "ticks": [["nicolasbuttaro/edgelab-dukascopy-nq-usatech", "USATECHIDXUSD_ticks.parquet", "2023-01..2026-09"]],
        "futuro_equivalente": "NQ",
    },
    "USA30": {
        "clase": "INDICE",
        "m1": [["nicolasbuttaro/edgelab-dukascopy-ym-usa30", "USA30IDXUSD_m1.parquet", "2023-01..2026-09"]],
        "s1": [],
        "ticks": [["nicolasbuttaro/edgelab-dukascopy-ym-usa30", "USA30IDXUSD_ticks.parquet", "2023-01..2026-09"]],
        "futuro_equivalente": "YM",
    },
    "USSC2000": {
        "clase": "INDICE",
        "m1": [["nicolasbuttaro/edgelab-dukascopy-rty-ussc2000", "USSC2000IDXUSD_m1.parquet", "2018-01..2026-09"]],
        "s1": [],
        "ticks": [["nicolasbuttaro/edgelab-dukascopy-rty-ussc2000", "USSC2000IDXUSD_ticks_2018..2026.parquet", "2018-01..2026-09"]],
        "futuro_equivalente": "RTY",
    },
    "DEUIDXEUR": {
        "clase": "INDICE",
        "m1": [["nicolasbuttaro/edgelab-dukascopy-deuidxeur", "DEUIDXEUR_m1.parquet", "2016-01..2026-09"]],
        "s1": [],
        "ticks": [["nicolasbuttaro/edgelab-dukascopy-deuidxeur", "DEUIDXEUR_ticks_2016..2026.parquet", "2016-01..2026-09"]],
        "futuro_equivalente": "FDAX",
    },
}


def _listar_kaggle_cli() -> list[dict[str, Any]]:
    """Consulta `kaggle datasets list --mine` vía CLI. Devuelve lista vacía si no hay acceso."""
    items: list[dict[str, Any]] = []
    seen: set[str] = set()
    for page in range(1, 15):
        try:
            r = subprocess.run(
                ["kaggle", "datasets", "list", "--mine", "--page-size", "100", "--page", str(page), "-v"],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=30,
            )
            if r.returncode != 0:
                break
            lines = [ln for ln in r.stdout.splitlines() if ln.strip() and not ln.startswith("Warning:")]
            if not lines or len(lines) <= 1:
                break
            reader = csv.DictReader(io.StringIO("\n".join(lines)))
            batch = list(reader)
            if not batch:
                break
            added = 0
            for row in batch:
                ref = (row.get("ref") or "").strip()
                if not ref or ref in seen:
                    continue
                seen.add(ref)
                added += 1
                size_raw = row.get("size") or "0"
                items.append(
                    {
                        "ref": ref,
                        "title": (row.get("title") or "").strip(),
                        "bytes": int(size_raw) if size_raw.isdigit() else 0,
                        "last_updated": (row.get("lastUpdated") or "").strip(),
                    }
                )
            if added == 0:
                break
        except (OSError, subprocess.TimeoutExpired):
            break
    return sorted(items, key=lambda x: x["ref"])


def sincronizar_catalogo(*, write: bool = False, root: Path | None = None, datasets_override: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    base = Path(root) if root else ROOT
    live = datasets_override if datasets_override is not None else _listar_kaggle_cli()
    cat = {
        "_doc": "Catálogo unificado y vivo de datasets privados Kaggle (GENERADO por `python -m edgelab sync-kaggle-catalog --write`). Corte operativo < 2026-10-01.",
        "actualizado_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "corte_operativo": "2026-09-30T22:00:00Z",
        "total_datasets_kaggle": len(live),
        "datasets": live,
        "simbolos": MAPA_SIMBOLOS,
    }
    if write:
        out_p = base / CATALOG_PATH
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(json.dumps(cat, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    return cat


def cargar_catalogo(root: Path | None = None) -> dict[str, Any]:
    base = Path(root) if root else ROOT
    p = base / CATALOG_PATH
    if p.exists():
        return json.loads(p.read_text(encoding="utf-8"))
    return {"datasets": [], "simbolos": MAPA_SIMBOLOS}


def consultar_simbolo(simbolo: str, root: Path | None = None) -> dict[str, Any]:
    k = simbolo.upper()
    cat = cargar_catalogo(root)
    info = cat.get("simbolos", {}).get(k)
    if info is None:
        return {"simbolo": k, "encontrado": False, "fuentes": {}}
    return {"simbolo": k, "encontrado": True, **info}
