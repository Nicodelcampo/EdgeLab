"""Recorte DESC para otra cuenta (tools/kaggle_recorte_desc_20261212.py): sólo quedan sesiones DESC hasta el 2026-09-30, mismo esquema."""
import importlib.util
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[2]


def _mod(nombre, archivo):
    s = importlib.util.spec_from_file_location(nombre, ROOT / "tools" / archivo)
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m


def test_recorte_deja_solo_desc_y_mismo_esquema(tmp_path):
    L6 = _mod("lote6_r", "kaggle_ideas_baratas_desc_20261212.py")
    sys.path.insert(0, str(ROOT / "tests" / "research"))
    import test_ideas_baratas_desc_lote6 as T
    ent = tmp_path / "ent"; ent.mkdir(); T._sintetico(ent)
    R = _mod("recorte", "kaggle_recorte_desc_20261212.py")
    scr = tmp_path / "r.py"; scr.write_text(R.armar(), encoding="utf-8")
    sal = tmp_path / "sal"; sal.mkdir()
    env = dict(os.environ, ENTRADA=str(ent), SALIDA=str(sal))
    out = subprocess.run([sys.executable, str(scr)], env=env, capture_output=True, text=True, check=True).stdout
    assert "RES_INICIO" in out
    g = {}
    exec(R.armar().split("\ndef recortar(")[0].replace("if __name__", "if False and __name__"), g)
    desc = g["sesiones_desc"]()
    for s in ("ES", "GC"):
        t = pq.read_table(sal / f"{s}_M1_nonadj_utc.parquet"); o = pq.read_table(ent / f"{s}_M1_nonadj_utc.parquet")
        assert t.schema.names == o.schema.names and 0 < t.num_rows < o.num_rows
        df = t.to_pandas(); col = "datetime" if "datetime" in df.columns else None
        import pandas as pd
        ti = pd.DatetimeIndex(df[col] if col else df.index)
        if ti.tz is not None: ti = ti.tz_convert("UTC").tz_localize(None)
        ny = ti.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None)
        f = g["CC"].fecha_operativa(ny)
        assert set(np.unique(f)) <= desc and f.max() <= 20260930
    assert (sal / "RECORTE_DESC.json").exists()
