"""Lote 9 (variantes operables de IBS y temporada de resultados, sólo DESC): celdas declaradas, kernel commiteado y una corrida
sintética de punta a punta (sólo DESC, stops que acotan la pérdida, madres recalculadas y comparación pareada)."""
from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("_t_l9", ROOT / "tools" / "kaggle_ideas_baratas_variantes_desc_20261212.py")
V = importlib.util.module_from_spec(spec); spec.loader.exec_module(V)


def test_celdas_declaradas():
    cs = V.celdas()
    nuevas = [c for c in cs if c["nueva"]]
    assert len(nuevas) == 34 and len(cs) == 41
    assert {c["madre"] for c in nuevas} <= {c["id"] for c in cs if not c["nueva"]}


def test_kernel_commiteado_al_dia():
    assert V.KERNEL.read_text(encoding="utf-8") == V.kernel(), "python tools/kaggle_ideas_baratas_variantes_desc_20261212.py kernel --write"
    c = V.cargador("abc123")
    assert "abc123/tools/kaggle_grilla/ideas_baratas_lote9_variantes_main.py" in c and len(c) < 1000


def _sintetico(carpeta: Path, seed=7):
    rng = np.random.default_rng(seed)
    dias = list(pd.bdate_range("2016-01-04", "2016-12-30")) + [pd.Timestamp("2026-10-05")]
    for s, p0 in (("ES", 2000.0), ("NQ", 4000.0)):
        ts_all, r_all = [], []
        for d in dias:
            ts = pd.date_range(pd.Timestamp(d) - pd.Timedelta(hours=6), periods=92, freq="15min")
            ts_all.append(ts); r_all.append(rng.normal(0, 0.0015, len(ts)))
        t = pd.DatetimeIndex(np.concatenate([x.values for x in ts_all])); r = np.concatenate(r_all)
        t = t.tz_localize("America/New_York", ambiguous="NaT", nonexistent="NaT"); ok = ~t.isna()
        c = p0 * np.exp(np.cumsum(r[ok])); t = t[ok].tz_convert("UTC").tz_localize(None)
        pd.DataFrame(dict(datetime=t, open=c, high=c * 1.0006, low=c * 0.9994, close=c)).to_parquet(carpeta / f"{s}_M1_nonadj_utc.parquet", index=False)


@pytest.fixture(scope="module")
def corrida(tmp_path_factory):
    d = tmp_path_factory.mktemp("lote9"); _sintetico(d)
    script = d / "lote9.py"; script.write_text(V.kernel(), encoding="utf-8"); (d / "salida").mkdir()   # lo que corre Kaggle (sin scipy)
    out = subprocess.run([sys.executable, str(script)], capture_output=True, text=True, timeout=900,
                         env=dict(os.environ, ENTRADA=str(d), SALIDA=str(d / "salida")))
    assert out.returncode == 0, out.stderr[-3000:]
    res = json.loads((d / "salida" / "lote9_resultado.json").read_text())
    ev = json.loads((d / "salida" / "lote9_eventos.json").read_text())["eventos"]
    return res, ev


def test_solo_desc_y_celdas_de_es_y_nq(corrida):
    res, ev = corrida
    ids = {c["id"] for c in res["celdas"]}
    assert {"IBS__ES", "IBS_GLOBEX__ES", "IBS_STOP15__NQ", "TR_GLOBEX__ES", "TR_STOP20__ES", "TR_HERMANO__NQ"} <= ids
    dias = [x for e in ev.values() for x in e["dia"]]
    assert dias and max(dias) < 20261001


def test_stops_acotan_la_perdida_y_comparacion_pareada(corrida):
    res, ev = corrida
    fr = {c["id"]: c for c in res["celdas"]}
    for cid, k in (("IBS_STOP15__ES", 1.5), ("TR_STOP20__ES", 2.0)):
        bruto = np.array(ev[cid]["x"]) + np.array(ev[cid]["fric"])
        assert len(bruto) and bruto.min() >= -k - 0.5        # el hueco de apertura puede pasar algo del stop, no mucho
    assert fr["IBS_U20__ES"]["eventos"] >= fr["IBS__ES"]["eventos"]
    assert fr["IBS_VOLALTA__ES"]["eventos"] + fr["IBS_SIN_VOLALTA__ES"]["eventos"] <= fr["IBS__ES"]["eventos"] + 5
    assert fr["IBS_STOP15__ES"]["vs_madre"] is not None and fr["IBS__ES"]["vs_madre"] is None


def test_leer_escribe_resultado_y_decide_por_prioridad(corrida, tmp_path):
    res, ev = corrida
    (tmp_path / "r.json").write_text(json.dumps(res)); (tmp_path / "e.json").write_text(json.dumps(dict(eventos=ev)))
    out = V.leer(tmp_path / "r.json", tmp_path / "e.json", tmp_path)
    md = (tmp_path / "RESULTADO_LOTE9_VARIANTES_DESC.md").read_text(encoding="utf-8")
    for linea in ("Estado:", "Frecuencia:", "Lectura en dos preguntas:", "Diagnóstico de grilla:"):
        assert linea in md
    assert out["variantes"] == sum(1 for c in res["celdas"] if c["nueva"])


def test_decidir_prioridad_fija_y_exigencias():
    def c(i, lect="GANA", ic=None, nueva=1, madre="IBS__ES"):
        r, s = i.split("__")
        return dict(id=i, regla=r, mercado=s, nueva=nueva, madre=madre, lectura=lect, vs_madre=dict(media=0, ic95=ic) if ic else None)
    cel = [c("IBS_STOP15__ES", ic=[0.01, 0.2]), c("IBS_GLOBEX__ES"), c("IBS_U20__NQ", ic=[-0.1, 0.2], madre="IBS__NQ"),
           c("TR_HERMANO__YM", madre="TEMPORADA_RESULTADOS__ES")]
    cel[-1]["regla"] = "TEMPORADA_RESULTADOS"
    e = {x["id"] for x in V.decidir(cel, ["IBS_STOP15__ES", "IBS_GLOBEX__ES", "IBS_U20__NQ", "TR_HERMANO__YM"])}
    assert e == {"IBS_GLOBEX__ES", "TR_HERMANO__YM"}          # GLOBEX va primero; U20 de NQ no mejora a la madre
    assert V.decidir(cel, []) == []                           # sin BH no entra nada
