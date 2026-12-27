"""Lote 8 (DAX de Dukascopy): el script de Kaggle sólo deja pasar sesiones DESC anteriores al 2026-10-01, usa la sesión de Xetra
y el precio de las 17:25 para IBS, y no cambia el script de los lotes 6 y 7."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]


def _tool(nombre):
    spec = importlib.util.spec_from_file_location(f"_t_{nombre}", ROOT / "tools" / f"{nombre}.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def _fixture(path: Path, desde="2016-01-04", hasta="2016-12-30", extra=("2026-10-05",)):
    rng = np.random.default_rng(5)
    dias = list(pd.bdate_range(desde, hasta)) + [pd.Timestamp(x) for x in extra]
    filas, p = [], 10000.0
    for d in dias:
        ts = pd.Timestamp(d.date()).tz_localize("Europe/Berlin") + pd.Timedelta(hours=8) + pd.to_timedelta(np.arange(600), "m")
        r = rng.normal(0, 2, 600).cumsum() + p; p = r[-1]
        bc = r + rng.normal(0, 0.5, 600)
        bh, bl = np.maximum(r, bc) + 0.5, np.minimum(r, bc) - 0.5
        filas.append(pd.DataFrame(dict(time_utc_ns=ts.tz_convert("UTC").as_unit("ns").asi8, bid_open=r, bid_high=bh, bid_low=bl,
                                       bid_close=bc, ask_open=r + 1, ask_high=bh + 1, ask_low=bl + 1, ask_close=bc + 1)))
    pd.concat(filas).to_parquet(path, index=False)


def test_lotes_6_y_7_no_cambian():
    L6 = _tool("kaggle_ideas_baratas_desc_20261212")
    h = lambda s: hashlib.sha256(s.encode()).hexdigest()
    # 2026-12-15: el catálogo embebido sumó condiciones_perfil_y_rvol (fff6e34e2), que estos lotes no llaman. Con el catálogo de
    # f724d8285 el script da los hashes anteriores (c1e5ed98…, fb017caa…): las reglas y los resultados publicados no cambian.
    # 2026-12-17: el calendario de rolls embebido (metasimu/roll_nt8.py) sumó NKD, que estos lotes no usan; sin ese cambio da 038b8a9c…/86673756….
    # 2026-12-27: fecha_operativa y resumen_sesiones del catálogo embebido se hicieron más rápidas; dan lo mismo (test_fecha_y_minuto_rapidos_dan_lo_mismo).
    # Con el catálogo de 7aed5ea43 siguen dando 2ff03452… y 34a27bea….
    assert h(L6.armar("DESC")) == "e958d84312ccdd59db458ddf28617bfe4b04cc3a63985c5381e980cbef6fed6e"
    assert h(L6.armar("REP")) == "a3cff6e317603cd0d6c938f5f1e872aee6f4acdb4e7a6b7437e84a5fd4624800"


def test_celdas_y_friccion_declaradas():
    T = _tool("kaggle_ideas_baratas_dax_desc_20261212")
    assert [c["id"] for c in T.celdas()] == list(T.IDS)
    assert T.friccion() == {"DAX": {"base": 1.5, "adverso": 3.0}}


def test_solo_desc_y_sesion_de_xetra(tmp_path):
    T = _tool("kaggle_ideas_baratas_dax_desc_20261212")
    (tmp_path / "in").mkdir(); (tmp_path / "out").mkdir()
    _fixture(tmp_path / "in" / "DEUIDXEUR_m1.parquet")
    (tmp_path / "lote8.py").write_text(T.kernel(), encoding="utf-8")   # lo que corre Kaggle (sin scipy)
    env = dict(os.environ, ENTRADA=str(tmp_path / "in"), SALIDA=str(tmp_path / "out"))
    r = subprocess.run([sys.executable, "-I", "lote8.py"], cwd=tmp_path, env=env, capture_output=True, text=True, timeout=600)
    assert r.returncode == 0, r.stderr[-2000:]
    ev = json.loads((tmp_path / "out" / "lote8_eventos.json").read_text())["eventos"]
    from edgelab.holdout import a5_bloque
    dias = {d for e in ev.values() for d in e["dia"]}
    assert dias and all(d < 20261001 and a5_bloque(d) == "DESC" for d in dias)
    res = json.loads((tmp_path / "out" / "lote8_resultado.json").read_text())
    cob = res["cobertura"]["DAX"]
    assert cob["descartadas"] == 0 and cob["spread"]["ibs_1724"]["mediana"] == 1.0
    # IBS: el precio de entrada y salida es el cierre de la vela de 17:24 (las 17:25), no el de 17:30
    ns: dict = {}
    os.environ["LOTE_CORRER"] = "0"
    try:
        exec(compile(T.kernel(), "lote8", "exec"), ns)
    finally:
        os.environ.pop("LOTE_CORRER")
    M = ns["leer_dax"](str(tmp_path / "in" / "DEUIDXEUR_m1.parquet"), ns["sesiones_desc"]())
    S, _ = ns["sesiones_dax"](M)
    Tb = ns["con_ibs_dax"](M, S)
    f0 = int(S.index[0]); d0 = M[M["f"] == f0]
    assert Tb.loc[f0, "p1555"] == d0.loc[d0["m"] == 17 * 60 + 24, "c"].iloc[0]
    assert S.loc[f0, "c16"] == d0.loc[d0["m"] == 17 * 60 + 29, "c"].iloc[0] and S.loc[f0, "o"] == d0.loc[d0["m"] == 9 * 60, "o"].iloc[0]
    assert d0["m"].min() == 9 * 60 and d0["m"].max() == 17 * 60 + 29


def test_kernel_commiteado_al_dia():
    T = _tool("kaggle_ideas_baratas_dax_desc_20261212")
    assert T.KERNEL.read_text(encoding="utf-8") == T.kernel(), "python tools/kaggle_ideas_baratas_dax_desc_20261212.py kernel --write"
    c = T.cargador("abc123")
    assert "abc123/tools/kaggle_grilla/ideas_baratas_lote8_dax_main.py" in c and len(c) < 1000


def test_fecha_y_minuto_rapidos_dan_lo_mismo():
    from edgelab.research import catalogo_condiciones as C
    i = pd.date_range("2019-12-28 16:03", periods=60_000, freq="7min"); i = i[np.random.default_rng(1).random(len(i)) < .7]
    for x in (i, i.as_unit("us"), i[::-1]): assert len(x) > 5000 and np.array_equal(C.fecha_operativa(x), ((x + pd.Timedelta(hours=6)).strftime("%Y%m%d")).astype(int)) and np.array_equal(C.minuto_del_dia(x), x.hour * 60 + x.minute)
    assert np.array_equal(C.fecha_operativa(i[:50]), C.fecha_operativa(i)[:50])
