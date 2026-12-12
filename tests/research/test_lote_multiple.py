"""Lote múltiple (tools/kaggle_lote_multiple.py): validación, causalidad por prefijo y señal plantada con datos sintéticos."""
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
spec_ = importlib.util.spec_from_file_location("lote_multiple", ROOT / "tools" / "kaggle_lote_multiple.py")
L = importlib.util.module_from_spec(spec_)
spec_.loader.exec_module(L)
_s6 = importlib.util.spec_from_file_location("lote6_sin_scipy", ROOT / "tools" / "kaggle_ideas_baratas_desc_20261212.py")
L6 = importlib.util.module_from_spec(_s6)
_s6.loader.exec_module(L6)                             # sin_scipy: el CI no tiene scipy (fuera del lock); Φ⁻¹ igual a ≤ 1e-15

IDEAS = [
    dict(id="PLANT", mercado="ES", condicion="lunes", direccion=1, entrada="09:30", salida="16:00", dias=0, familia="T", mecanismo="plantada"),
    dict(id="NULO1", mercado="GC", condicion="miercoles", direccion=1, entrada="09:30", salida="16:00", dias=0, familia="T", mecanismo="nulo"),
    dict(id="NULO2", mercado="ES", condicion="cierre_extremo_alto", direccion=-1, entrada="18:00", salida="16:00", dias=0, familia="T", mecanismo="nulo"),
    dict(id="NULO3", mercado="GC", condicion="fin_de_mes", direccion=1, entrada="16:00", salida="16:00", dias=1, familia="T", mecanismo="nulo"),
    dict(id="NULO4", mercado="ES", condicion="gap_arriba", direccion=-1, entrada="09:30", salida="16:00", dias=0, familia="T", mecanismo="nulo"),
]
SPEC = dict(lote="TEST", preregistro="tests/research/test_lote_multiple.py (sintético)", ideas=IDEAS)


def _sintetico(carpeta: Path, efecto=0.3, seed=3):
    rng = np.random.default_rng(seed)
    dias = pd.bdate_range("2010-01-04", "2014-12-31")
    for s, p0 in (("ES", 1200.0), ("GC", 1300.0)):
        ts_all, r_all = [], []
        for d in dias:
            ts = pd.date_range(pd.Timestamp(d) - pd.Timedelta(hours=6), periods=92, freq="15min")
            r = rng.normal(0, 0.001, len(ts))
            if s == "ES" and d.weekday() == 0:
                ventana = (ts.hour * 60 + ts.minute > 570) & (ts.hour * 60 + ts.minute <= 960)
                r[ventana] += efecto * 0.001 * np.sqrt(92) / ventana.sum()
            ts_all.append(ts); r_all.append(r)
        t = pd.DatetimeIndex(np.concatenate([x.values for x in ts_all])); r = np.concatenate(r_all)
        t = t.tz_localize("America/New_York", ambiguous="NaT", nonexistent="NaT"); ok = ~t.isna()
        c = p0 * np.exp(np.cumsum(r[ok])); t = t[ok].tz_convert("UTC").tz_localize(None)
        pd.DataFrame(dict(datetime=t, open=c, high=c * 1.0004, low=c * 0.9996, close=c)).to_parquet(carpeta / f"{s}_M1_nonadj_utc.parquet", index=False)


def test_validar_rechaza_entrada_antes_de_la_condicion_y_duplicados():
    malo = dict(SPEC, ideas=[dict(IDEAS[4], entrada="08:00"), IDEAS[0], dict(IDEAS[0], id="DUP", direccion=-1)])
    e = L.validar(malo)
    assert any("causalidad" in x for x in e) and any("misma regla" in x for x in e)
    assert L.validar(SPEC) == []


def test_criba_aplica_encogimiento_y_costo():
    ideas = [dict(IDEAS[0], efecto_publicado=0.05), dict(IDEAS[1], id="X", efecto_publicado=1.0), dict(IDEAS[2], id="Y")]
    r = {x["id"]: x for x in L.criba(dict(SPEC, ideas=ideas))}
    assert r["PLANT"]["decision"] == "COSTO_ALTO" and r["X"]["decision"] == "ENTRA" and r["Y"]["decision"] == "SIN_EFECTO_DECLARADO"
    assert abs(r["X"]["bruto_encogido"] - 0.42) < 1e-9


@pytest.fixture(scope="module")
def corrida(tmp_path_factory):
    d = tmp_path_factory.mktemp("lote"); _sintetico(d)
    script = d / "lote.py"; script.write_text(L6.sin_scipy(L.armar(SPEC)), encoding="utf-8")
    env = dict(os.environ, ENTRADA=str(d), SALIDA=str(d / "salida"))
    out = subprocess.run([sys.executable, str(script)], capture_output=True, text=True, env=env, timeout=600)
    assert out.returncode == 0, out.stderr[-2000:]
    txt = out.stdout
    return d, script, json.loads(txt[txt.index("RES_INICIO") + 10:txt.index("RES_FIN")])


def test_senal_plantada_se_nomina_y_los_nulos_no(corrida):
    _, _, res = corrida
    ideas = {x["id"]: x for x in res["ideas"]}
    assert res["nominadas_bh"] == ["PLANT"], res["nominadas_bh"]
    assert ideas["PLANT"]["bruto_evento"] > 0.15 and ideas["PLANT"]["condicion_p_perm"] < 0.05
    assert all(ideas[k]["p_boot"] > 0.01 for k in ("NULO1", "NULO2", "NULO3", "NULO4"))
    assert res["mercados"]["ES"]["vol_mediana"] > 0
    ev = json.loads((corrida[0] / "salida" / "lote_eventos.json").read_text())["eventos"]["PLANT"]
    assert len(ev["dia"]) == ideas["PLANT"]["eventos"] and abs(np.mean(ev["neto"]) - ideas["PLANT"]["neto_evento"]) < 1e-4


def test_condiciones_causales_por_prefijo(corrida):
    """Cambiar los precios posteriores a las 09:30 de una sesión no cambia ninguna condición de esa sesión."""
    d, script, _ = corrida
    g = {}
    os.environ["LOTE_CORRER"] = "0"; os.environ["ENTRADA"] = str(d)
    try:
        exec(compile(script.read_text(encoding="utf-8"), "lote", "exec"), g)
    finally:
        os.environ.pop("LOTE_CORRER")
    desc = g["sesiones_desc"](); prev = g["siguiente_desc"](desc)
    M = g["leer"](str(d / "ES_M1_nonadj_utc.parquet"), desc)
    rel = ["18:00", "09:30", "16:00"]
    T = g["tabla_diaria"](M, rel); C = g["condiciones"](T, prev)
    f = g["fecha_operativa"](M.index); om = (M.index.hour * 60 + M.index.minute + 360) % 1440
    for i, dia in enumerate(sorted(set(f))[300:330]):
        M2 = M.copy()
        M2.loc[(f == dia) & (om > L.op_min("09:30")), ["o", "h", "l", "c"]] *= 1.15 if i % 2 else 0.85
        C2 = g["condiciones"](g["tabla_diaria"](M2, rel), prev)
        for k, desde in L.CONDICIONES.items():
            if L.op_min(desde) <= L.op_min("09:30"):
                assert C[k][dia] == C2[k][dia], (k, dia)
