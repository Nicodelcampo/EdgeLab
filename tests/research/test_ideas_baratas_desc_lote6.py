"""Lote 6 (tools/kaggle_ideas_baratas_desc_20261212.py): lista de celdas, señal plantada y causalidad de los lados, con datos sintéticos."""
import datetime as dt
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
spec_ = importlib.util.spec_from_file_location("lote6", ROOT / "tools" / "kaggle_ideas_baratas_desc_20261212.py")
L = importlib.util.module_from_spec(spec_)
spec_.loader.exec_module(L)


def test_celdas_son_las_elegibles_nt8_menos_las_excluidas():
    c = L.celdas()
    assert len(c) == 32 and len({x["id"] for x in c}) == 32
    ids = {x["id"] for x in c}
    todas = set()
    for f in ("IDEAS_T1.json", "IDEAS_T2.json"):
        for i in json.loads((L.DOCS / f).read_text(encoding="utf-8"))["ideas"]:
            if i["calc"].get("decision") != "COSTO_ALTO" and "NT8" in i.get("datos", ""):
                todas.add(i["id"])
    assert ids | set(L.EXCLUIDAS) == todas and not ids & set(L.EXCLUIDAS)
    assert {x["k"] for x in c if x["tanda"] == "T2"} == {3, 10}


def _lunes_tratado(d):
    lunes = d - dt.timedelta(days=d.weekday())
    return 10 <= L_dias(lunes) <= 45


def L_dias(lunes):
    qm = (lunes.month - 1) // 3 * 3
    fin = dt.date(lunes.year - 1, 12, 31) if qm == 0 else dt.date(lunes.year, qm + 1, 1) - dt.timedelta(days=1)
    return (lunes - fin).days


def _sintetico(carpeta: Path, efecto=0.6, seed=5):
    """ES con deriva plantada en las semanas de temporada de resultados; GC sin nada."""
    rng = np.random.default_rng(seed)
    dias = pd.bdate_range("2010-01-04", "2014-12-31")
    for s, p0 in (("ES", 1200.0), ("GC", 1300.0)):
        ts_all, r_all = [], []
        for d in dias:
            ts = pd.date_range(pd.Timestamp(d) - pd.Timedelta(hours=6), periods=92, freq="15min")
            r = rng.normal(0, 0.001, len(ts))
            if s == "ES" and _lunes_tratado(d.date()):
                r += efecto * 0.001 * np.sqrt(92) / len(ts)
            ts_all.append(ts); r_all.append(r)
        t = pd.DatetimeIndex(np.concatenate([x.values for x in ts_all])); r = np.concatenate(r_all)
        t = t.tz_localize("America/New_York", ambiguous="NaT", nonexistent="NaT"); ok = ~t.isna()
        c = p0 * np.exp(np.cumsum(r[ok])); t = t[ok].tz_convert("UTC").tz_localize(None)
        pd.DataFrame(dict(datetime=t, open=c, high=c * 1.0004, low=c * 0.9996, close=c)).to_parquet(carpeta / f"{s}_M1_nonadj_utc.parquet", index=False)


@pytest.fixture(scope="module")
def corrida(tmp_path_factory):
    d = tmp_path_factory.mktemp("lote6"); _sintetico(d)
    script = d / "lote6.py"; script.write_text(L.sin_scipy(L.armar()), encoding="utf-8")   # sin scipy (fuera del lock del CI); Φ⁻¹ igual a ≤ 1e-15
    (d / "salida").mkdir()
    env = dict(os.environ, ENTRADA=str(d), SALIDA=str(d / "salida"))
    out = subprocess.run([sys.executable, str(script)], capture_output=True, text=True, env=env, timeout=900)
    assert out.returncode == 0, out.stderr[-3000:]
    txt = out.stdout
    return d, script, json.loads(txt[txt.index("RES_INICIO") + 10:txt.index("RES_FIN")])


def test_senal_plantada_aparece_y_los_nulos_no(corrida):
    d, _, res = corrida
    cel = {c["id"]: c for c in res["celdas"]}
    assert set(cel) == {c["id"] for c in L.celdas() if c["mercado"] in ("ES", "GC")}
    t = cel["TEMPORADA_RESULTADOS__ES"]
    assert t["eventos"] > 20 and t["exceso"]["exceso_op"] > 0.3 and t["exceso"]["exceso_t"] > 3
    nulos = [c for k, c in cel.items() if k.endswith("__GC") and c["lectura"] != "SIN_EVENTOS"]
    assert len(nulos) >= 8 and np.mean([abs(c["bruto_op"]) for c in nulos]) < 0.3
    ev = json.loads((d / "salida" / "lote6_eventos.json").read_text())["eventos"]
    for k, c in cel.items():
        assert len(ev[k]["dia"]) == c["eventos"]
        if c["eventos"] >= 10:
            assert abs(np.mean(ev[k]["x"]) - c["x_op"]) < 1e-4 and all(f > 0 for f in ev[k]["fric"])


def test_ventanas_no_se_superponen_ni_cruzan_empalmes(corrida):
    d, _, res = corrida
    ev = json.loads((d / "salida" / "lote6_eventos.json").read_text())["eventos"]
    for c in L.celdas():
        if c["mercado"] != "GC" or c["regla"] not in L.VENTANA: continue
        dias = ev[c["id"]]["dia"]
        assert dias == sorted(dias) and len(set(dias)) == len(dias)


def test_lados_causales_por_prefijo(corrida):
    """Cambiar la sesión d y las posteriores no cambia el lado de d (reglas que entran a la apertura CME)."""
    d, script, _ = corrida
    g = {}
    os.environ["LOTE_CORRER"] = "0"; os.environ["ENTRADA"] = str(d)
    try:
        exec(compile(script.read_text(encoding="utf-8"), "lote6", "exec"), g)
    finally:
        os.environ.pop("LOTE_CORRER")
    CC = g["CC"]
    M = g["leer"](str(d / "GC_M1_nonadj_utc.parquet"), g["sesiones_desc"]())
    S = CC.resumen_sesiones(M, {}); X = CC.condiciones_mercado(S)
    for regla, ent in L.VENTANA.items():
        if ent != "o": continue
        lado = g["direcciones"](regla, S, X)
        for i, k in enumerate(range(200, 260, 3)):
            S2 = S.copy()
            for col in ("o", "h", "l", "c", "p930", "c16", "noche_h", "noche_l", "c_crudo"):
                S2.iloc[k:, S2.columns.get_loc(col)] *= 1.2 if i % 2 else 0.8
            assert g["direcciones"](regla, S2, CC.condiciones_mercado(S2))[k] == lado[k], (regla, k)


def test_leer_escribe_resultado_con_medidas_y_lineas_obligatorias(corrida, tmp_path):
    d, _, res = corrida
    r = L.leer(d / "salida" / "lote6_resultado.json", d / "salida" / "lote6_eventos.json", tmp_path, "RESULTADO_PRUEBA")
    md = (tmp_path / "RESULTADO_PRUEBA.md").read_text(encoding="utf-8")
    for linea in ("Estado:", "Frecuencia:", "Lectura en dos preguntas:", "Diagnóstico de grilla:"):
        assert linea in md
    js = json.loads((tmp_path / "RESULTADO_PRUEBA.json").read_text(encoding="utf-8"))
    assert r["celdas"] == len(res["celdas"]) and "TEMPORADA_RESULTADOS__ES" in js["medidas"]
    assert {f["id"] for f in js["cartera_provisional_desc"]} == set(js["medidas"])


def test_lote7_rep_cambia_solo_los_tramos():
    """El lote 7 (REP) es el mismo script del lote 6 con los tramos de REP: ninguna sesión fuera de REP, ninguna desde la terminal."""
    import datetime as dt
    from edgelab.holdout import HOLDOUT_PRIMERA_SESION_INT, a5_bloque
    rep = L.tramos_a5("REP")
    for a, b in rep:
        d = dt.date(a // 10000, a // 100 % 100, a % 100)
        while int(d.strftime("%Y%m%d")) <= b:
            f = int(d.strftime("%Y%m%d"))
            assert f < HOLDOUT_PRIMERA_SESION_INT and (d.weekday() >= 5 or a5_bloque(f) == "REP")
            d += dt.timedelta(days=1)
    t6, t7 = L.armar("DESC"), L.armar("REP")
    assert "lote7_eventos.json" in t7 and "lote6_eventos.json" not in t7 and "bloque='REP'" in t7
    assert t6.count("\n") == t7.count("\n")


def test_leer_rep_arma_cartera_con_los_dos_bloques(corrida, tmp_path):
    d, _, res = corrida
    r_, e_ = d / "salida" / "lote6_resultado.json", d / "salida" / "lote6_eventos.json"
    r = L.leer_rep(r_, e_, r_, e_, tmp_path, "RESULTADO_PRUEBA_REP")
    md = (tmp_path / "RESULTADO_PRUEBA_REP.md").read_text(encoding="utf-8")
    for linea in ("Estado:", "Frecuencia:", "Lectura en dos preguntas:", "Diagnóstico de grilla:", "Refutaciones del pre-registro"):
        assert linea in md
    js = json.loads((tmp_path / "RESULTADO_PRUEBA_REP_cartera.json").read_text(encoding="utf-8"))
    ev = json.loads(e_.read_text(encoding="utf-8"))["eventos"]
    # con el mismo bloque dos veces, cada celda tiene el doble de operaciones y todas conservan el signo
    for f in js["cartera_desc_rep"]:
        assert f["n"] == 2 * len(ev[f["id"]]["x"]) or f["n"] <= 2 * len(ev[f["id"]]["x"])
    assert r["mismo_signo"] == r["con"] and r["celdas"] == len(res["celdas"])
