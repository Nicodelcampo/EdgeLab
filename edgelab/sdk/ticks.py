"""Ticks crudos ya saneados: única puerta para leer `data/ticks_crudos/<SYM>_ticks.parquet` (release `edgelab-liquid-ticks-20261014`, privado).

- Contrato y sesiones salen de `docs/data_catalog/RESOLVER.json`: el líder se decide con el volumen hasta la víspera y sólo valen las sesiones aprobadas.
- El roll no se ajusta: se excluyen la sesión en que cambia el contrato y la siguiente (K68), así ninguna memoria mezcla dos contratos.
- El sellado se mira en los metadatos: los grupos de filas de otras sesiones ni se abren.
- Limpieza: sólo horario regular, un contrato, orden por hora, puntas inválidas (≤ 0 o cruzadas) a nulo, sin precio ni volumen ≤ 0. Lo que se saca queda contado."""
from __future__ import annotations

import json
from collections.abc import Iterator
from pathlib import Path

import numpy as np
import pandas as pd

from edgelab.holdout import a5_bloque

RAIZ = Path(__file__).resolve().parents[2]
COLUMNAS = ["ts_utc_ns", "price_ticks", "bid_ticks", "ask_ticks", "volume", "aggressor", "contract", "trade_date", "outside_regular"]


def sesiones(sym: str, bloques: tuple[str, ...] = ("DESC",), resolver: dict | None = None) -> pd.DataFrame:
    """Sesiones del catálogo con su contrato. `roll`: el contrato cambió contra la última sesión aprobada; `usable`: aprobada, del bloque pedido y lejos del roll."""
    R = resolver or json.loads((RAIZ / "docs/data_catalog/RESOLVER.json").read_text(encoding="utf-8")); s = pd.DataFrame(R["instruments"][sym]["sessions"]); s["ses"] = s.date.str.replace("-", "").astype(int); s = s.sort_values("ses").reset_index(drop=True)
    s["bloque"] = [a5_bloque(int(x)) for x in s.ses]; a = s[s.approved.astype(bool)]; r = a.contract.ne(a.contract.shift(1)) & a.contract.shift(1).notna(); s["roll"] = r.reindex(s.index, fill_value=False); s["tras_roll"] = r.shift(1, fill_value=False).reindex(s.index, fill_value=False)
    s["usable"] = s.approved.astype(bool) & s.bloque.isin(bloques) & ~s.roll & ~s.tras_roll & (s.ses < 20261001); s["contract"] = s.contract.str.replace("_", " "); return s[["ses", "contract", "approved", "reason", "rows", "bloque", "roll", "tras_roll", "usable"]]


def limpiar(d: pd.DataFrame, contrato: str) -> tuple[dict[str, np.ndarray], dict[str, int]]:
    """Una sesión: arreglos listos para medir y el recuento de lo que se sacó."""
    n = len(d); fuera = d.outside_regular.to_numpy(bool); otro = d.contract.astype(str).str.replace("_", " ").to_numpy() != contrato; malo = (d.price_ticks.to_numpy() <= 0) | (d.volume.to_numpy() <= 0); d = d[~fuera & ~otro & ~malo]; t = d.ts_utc_ns.to_numpy(np.int64); atras = int((np.diff(t) < 0).sum())
    if atras: d = d.sort_values("ts_utc_ns", kind="stable"); t = d.ts_utc_ns.to_numpy(np.int64)
    b, a = d.bid_ticks.to_numpy(float).copy(), d.ask_ticks.to_numpy(float).copy(); q = ~((b > 0) & (a > 0) & (a >= b)); b[q] = np.nan; a[q] = np.nan; g = d.aggressor.to_numpy(np.int8)
    return dict(t=t, p=d.price_ticks.to_numpy(np.int64), b=b, a=a, v=d.volume.to_numpy(np.int64), g=g), dict(filas=n, fuera_de_horario=int(fuera.sum()), otro_contrato=int(otro.sum()), precio_o_volumen_malo=int(malo.sum()), hora_atras=atras, puntas_invalidas=int(q.sum()), sin_agresor=int((g == 0).sum()))


def leer(sym: str, bloques: tuple[str, ...] = ("DESC",), carpeta: Path | None = None) -> Iterator[tuple[int, dict[str, np.ndarray], dict[str, int]]]:
    """(sesión, ticks, recuento) de cada sesión usable, en orden. Falla si las filas no son las que declara el catálogo."""
    import pyarrow.parquet as pq
    f = pq.ParquetFile((carpeta or RAIZ / "data" / "ticks_crudos") / f"{sym}_ticks.parquet"); k = f.schema_arrow.get_field_index("trade_date"); st = [f.metadata.row_group(g).column(k).statistics for g in range(f.num_row_groups)]
    if any(x is None or not x.has_min_max for x in st): raise ValueError(f"{sym}: grupos de filas sin fecha en los metadatos; no se puede respetar el sellado sin abrirlos")
    for r in sesiones(sym, bloques).query("usable").itertuples():
        gs = [g for g, x in enumerate(st) if x.min <= r.ses <= x.max]; ajenos = [g for g in gs if st[g].max >= 20261001]
        if ajenos: raise ValueError(f"{sym} {r.ses}: el grupo de filas mezcla sesiones selladas")
        if not gs: raise ValueError(f"{sym} {r.ses}: aprobada en el catálogo y ausente en el archivo")
        d = f.read_row_groups(gs, columns=COLUMNAS).to_pandas(); d = d[d.trade_date == r.ses]; X, c = limpiar(d, r.contract)
        if len(d) - c["otro_contrato"] != r.rows: raise ValueError(f"{sym} {r.ses}: {len(d) - c['otro_contrato']} filas contra {r.rows} del catálogo")
        yield int(r.ses), X, c
