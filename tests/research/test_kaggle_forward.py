"""Subida única del caché de desarrollo y helpers de Kaggle del forward (2026-12-11). Datos sintéticos; nada real."""
import importlib
import json
import sys
import tarfile
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
S = importlib.import_module("subir_desarrollo_kaggle")
KD = importlib.import_module("kaggle_forward_desarrollo")
KS = importlib.import_module("kaggle_forward_semanal")


def _raiz(tmp: Path, npz_hasta: int = 20260930) -> Path:
    r = tmp / "repo"
    (r / "data/metasimu_cache/barras_v2").mkdir(parents=True)
    (r / "data/macro_risk_premia").mkdir(parents=True)
    (r / "data/fabrica_primas_prop").mkdir(parents=True)
    pd.DataFrame({"strat_id": ["a", "b"]}).to_parquet(r / "data/metasimu_cache/catalogo_v2.parquet")
    np.savez(r / "data/metasimu_cache/universo_v2.npz", fechas_int=np.array([20050103, npz_hasta]))
    pd.DataFrame({"fecha": [20260929, 20260930, 20261001, 20261002], "c": [1.0, 2, 3, 4]}).to_parquet(
        r / "data/metasimu_cache/barras_v2/SPY.parquet")
    idx = pd.DatetimeIndex(["2026-09-29 16:00", "2026-09-30 16:00", "2026-10-01 16:00"], tz="America/New_York")
    pd.DataFrame({"val": [1.0, 2, 3]}, index=idx).to_parquet(r / "data/macro_risk_premia/IDX_IRX.parquet")
    pd.DataFrame({"c": [1.0, 2]}, index=pd.DatetimeIndex(["2026-09-30", "2026-10-05"])).to_parquet(
        r / "data/fabrica_primas_prop/TLT.parquet")
    return r


def test_subida_recorta_terminal_y_escribe_manifiesto(tmp_path):
    r = _raiz(tmp_path)
    man = S.armar(tmp_path / "dest", root=r)
    a = man["archivos"]
    assert a["data/metasimu_cache/barras_v2/SPY.parquet"]["recortadas"] == 2
    assert a["data/macro_risk_premia/IDX_IRX.parquet"]["ultima"] == 20260930
    assert a["data/fabrica_primas_prop/TLT.parquet"]["recortadas"] == 1
    assert max(v.get("ultima", 0) for v in a.values()) < S.CORTE
    assert pd.read_parquet(tmp_path / "dest/data/metasimu_cache/barras_v2/SPY.parquet")["fecha"].max() == 20260930
    assert (tmp_path / "dest/MANIFIESTO.json").exists()
    assert "sellado" not in json.loads(S.metadatos(tmp_path / "dest", "u").read_text())["id"]


def test_subida_se_niega_si_el_universo_trae_terminal(tmp_path):
    r = _raiz(tmp_path, npz_hasta=20261002)
    with pytest.raises(S.SubidaError):
        S.armar(tmp_path / "dest", root=r)


@pytest.mark.parametrize("comprimido", [False, True])
def test_kaggle_encuentra_y_enlaza_los_datos(tmp_path, comprimido):
    r = _raiz(tmp_path)
    S.armar(tmp_path / "dest", root=r)
    entrada = tmp_path / "input/edgelab-desarrollo-forward"
    entrada.mkdir(parents=True)
    (entrada / "MANIFIESTO.json").write_text((tmp_path / "dest/MANIFIESTO.json").read_text())
    if comprimido:
        with tarfile.open(entrada / "data.tar", "w") as t:
            t.add(tmp_path / "dest/data", arcname="data")
    else:
        import shutil
        shutil.copytree(tmp_path / "dest/data", entrada / "data")
    data = KD.encontrar_datos(tmp_path / "input", tmp_path / "working")
    clon = tmp_path / "clon"
    clon.mkdir()
    hechos = KD.enlazar(data, clon)
    assert set(hechos) == {"metasimu_cache", "macro_risk_premia", "fabrica_primas_prop"}
    assert (clon / "data/metasimu_cache/universo_v2.npz").exists()
    with pytest.raises(SystemExit):
        KD.enlazar(data, clon)                      # no pisa un clon que ya tiene data


def test_kaggle_no_toma_un_dataset_sellado(tmp_path):
    e = tmp_path / "input/edgelab-diario-sellado"
    e.mkdir(parents=True)
    (e / "MANIFIESTO.json").write_text("{}")
    with pytest.raises(SystemExit):
        KD.encontrar_datos(tmp_path / "input", tmp_path / "working")


def test_semanal_detecta_una_fila_reescrita():
    viejo = pd.DataFrame({"fecha": [20260930, 20261001], "c": [1.0, 2.0]})
    bien = pd.concat([viejo, pd.DataFrame({"fecha": [20261002], "c": [3.0]})], ignore_index=True)
    KS.verificar_append_only({"SPY": viejo}, {"SPY": bien})
    mal = bien.copy()
    mal.loc[1, "c"] = 2.5
    with pytest.raises(SystemExit):
        KS.verificar_append_only({"SPY": viejo}, {"SPY": mal})
    with pytest.raises(SystemExit):
        KS.verificar_append_only({"SPY": viejo}, {})


def test_armado_en_kaggle_recorta_cboe_y_no_pide_cache(tmp_path, monkeypatch):
    import kaggle_armar_desarrollo as KA
    ent, root = tmp_path / "input", tmp_path / "repo"
    (ent / "edgelab-nt8-m1-futuros").mkdir(parents=True)
    idx = pd.date_range("2026-09-28", "2026-10-03", tz="America/New_York")
    pd.DataFrame({"risk_free_dtb3_prev": np.arange(len(idx), dtype=float)}, index=idx).to_parquet(
        ent / "edgelab-nt8-m1-futuros/cboe_volatility_daily.parquet")
    dst = KA.cboe(ent, root)
    d = pd.read_parquet(dst)
    assert d.index.max() < pd.Timestamp("2026-10-01", tz="America/New_York") and len(d) == 3
    f = pd.DataFrame({"fecha": [20260929, 20260930, 20261001], "c": [1.0, 2, 3]})
    f.to_parquet(tmp_path / "f.parquet", index=False)
    assert KA.leer_antes_del_corte(tmp_path / "f.parquet")["fecha"].max() == 20260930
    for sub, nombre in (("macro_risk_premia", "SPY"), ("fabrica_primas_prop", "EURUSD")):
        (root / "data" / sub).mkdir(parents=True)
        pd.DataFrame({"val": [1.0, 2.0]}, index=pd.to_datetime(["2026-09-29", "2026-09-30"])).to_parquet(root / f"data/{sub}/{nombre}.parquet")
    man = KA.armar(tmp_path / "out", root)
    assert "data/m1nt8/cboe_volatility_daily.parquet" in man["archivos"] and man["origen"].startswith("reconstruido")
    assert not any("metasimu_cache" in k for k in man["archivos"])
    sellado = ent / "x-sellado"
    sellado.mkdir()
    (ent / "edgelab-nt8-m1-futuros/cboe_volatility_daily.parquet").rename(sellado / "cboe_volatility_daily.parquet")
    assert KA.cboe(ent, tmp_path / "repo2") is None
