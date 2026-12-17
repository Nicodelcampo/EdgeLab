"""Tests de contrato, causalidad, paradas estructurales, fricción y plantillas SQX para ORB-V2."""
from __future__ import annotations

import csv
import importlib.util
import json
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

from edgelab.holdout import HOLDOUT_PRIMERA_SESION_INT
from edgelab.research import analizar_tabla as AT
from edgelab.research import orb_v2_multiclase as ORB2
from edgelab.research.ib_madonna import minuto_ny

ROOT = Path(__file__).resolve().parents[2]


def _cargar_tools(nombre: str):
    p = ROOT / "tools" / f"{nombre}.py"
    spec = importlib.util.spec_from_file_location(f"tools_{nombre}", p)
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    return mod


def _crear_serie_m1(
    sesiones: list[int],
    hora_ini_ny: int = 3,
    hora_fin_ny: int = 17,
    open_mo_ny: int = 570,
    amp_diaria: float = 40.0,
    precio_base: float = 15000.0,
    tick: float = 0.25,
    impulso_modo: str = "breakout",
) -> dict:
    """Construye barras M1 determinísticas con zona horaria NY real (sin huecos)."""
    t_list, o_list, h_list, l_list, c_list, s_list = [], [], [], [], [], []
    base = precio_base
    for idx_s, ses_int in enumerate(sesiones):
        y, m, d = ses_int // 10000, (ses_int // 100) % 100, ses_int % 100
        ts = pd.date_range(
            f"{y:04d}-{m:02d}-{d:02d} {hora_ini_ny:02d}:00:00",
            f"{y:04d}-{m:02d}-{d:02d} {hora_fin_ny:02d}:00:00",
            freq="1min",
            tz="America/New_York",
        )[:-1]
        ts_utc = ts.tz_convert("UTC")
        ep = ((ts_utc - pd.Timestamp("1970-01-01", tz="UTC")) // pd.Timedelta("1s") + 45).to_numpy(dtype=np.int64)
        mo = ts.hour.to_numpy() * 60 + ts.minute.to_numpy()
        signo = 1.0 if (impulso_modo != "breakout" or idx_s % 5 != 0) else -1.0
        if impulso_modo == "exhausto":
            signo = 1.0 if idx_s % 2 == 0 else -1.0
        mult = 3.0 if idx_s == len(sesiones) - 3 else 1.0
        gap = (0.50 * amp_diaria) * signo * mult
        cur = base + gap
        for i in range(len(ep)):
            mi = int(mo[i])
            if mi < open_mo_ny:
                delta = 0.02 * np.sin(i)
            elif mi <= open_mo_ny + 4:
                delta = 0.15
            elif mi <= open_mo_ny + 29:
                delta = (1.4 if impulso_modo == "exhausto" else 0.90) * signo * mult
            else:
                delta = (-0.1 if impulso_modo == "exhausto" else 0.18 * signo * mult)
            op = cur
            cl = op + delta
            hi = max(op, cl) + tick
            lo = min(op, cl) - tick
            t_list.append(int(ep[i]))
            o_list.append(op)
            h_list.append(hi)
            l_list.append(lo)
            c_list.append(cl)
            s_list.append(ses_int)
            cur = cl
        base = cur
    return {
        "o": np.asarray(o_list, float),
        "h": np.asarray(h_list, float),
        "l": np.asarray(l_list, float),
        "c": np.asarray(c_list, float),
        "v": np.ones(len(t_list), float),
        "t": np.asarray(t_list, np.int64),
        "ses": np.asarray(s_list, np.int64),
        "tick": float(tick),
    }


def _dias_habiles(n: int, inicio: str = "2024-01-02") -> list[int]:
    bd = pd.bdate_range(inicio, periods=n)
    return [int(d.year * 10000 + d.month * 100 + d.day) for d in bd]


def test_contrato_y_sl_estructural():
    assert ORB2.NOMBRE == "ORB-V2-MC"
    assert ORB2.EJECUCIONES == [("PRECIOS", "obj", "stop", "fin_t")]
    assert len(ORB2.DEFINICIONES) == 6
    assert "V1_ORB5_ATR" in ORB2.CONTROL and "V4_DRIVE30_NEUTRO" in ORB2.CONTROL
    assert ORB2.ACEPTA_SPREAD_ESTIMADO

    sesiones = _dias_habiles(35, "2024-02-01")
    ctx = _crear_serie_m1(sesiones, open_mo_ny=570, impulso_modo="breakout")
    ctx["fuente"] = "M1NT8:NQ"
    df = ORB2.eventos(ctx)
    assert len(df) > 0
    for col in ("V1_ORB5_ATR", "V1_CTRL", "V3_DUAL_THRUST_EOD", "V5_ORB30_GAP"):
        assert df[col].any(), f"se esperaba emisión en {col}"
    assert np.all(df["fin_t"].to_numpy() > np.asarray(ctx["t"])[df["k"].to_numpy()])
    assert np.all(df["rg"].to_numpy() > 5.0), "el piso estructural >= 0.65 ATR debe impedir stops micro"

    ctx_ext = _crear_serie_m1(sesiones, open_mo_ny=570, impulso_modo="exhausto")
    ctx_ext["fuente"] = "M1NT8:NQ"
    df_ext = ORB2.eventos(ctx_ext)
    assert df_ext["V6_ORB30_FADE"].any()


def test_aperturas_nativas_y_cierre():
    sesiones = _dias_habiles(30, "2024-03-01")
    esperados = [
        ("M1NT8:NQ", 570, 955),
        ("M1NT8:GC", 500, 990),
        ("M1DK:LIGHTCMDUSD", 540, 990),
        ("M1DK:EURUSD_M1_dukas", 180, 990),
    ]
    for fuente, open_mo, fin_mo in esperados:
        ctx = _crear_serie_m1(sesiones, hora_ini_ny=2, hora_fin_ny=17, open_mo_ny=open_mo, precio_base=100.0 if "FX" not in fuente else 1.10)
        ctx["fuente"] = fuente
        df = ORB2.eventos(ctx)
        assert len(df) > 0, f"sin eventos en {fuente}"
        mo_ent = minuto_ny(np.asarray(ctx["t"])[df["k"].to_numpy()])
        assert np.all(mo_ent > open_mo + 4), f"{fuente} disparó antes de cerrar 5m"
        mo_fin = minuto_ny(df["fin_t"].to_numpy())
        assert np.all(mo_fin == fin_mo), f"{fuente}: fin_mo esperado {fin_mo}, observado {set(mo_fin)}"


def test_causalidad_estricta_k48():
    sesiones = _dias_habiles(32, "2024-04-01")
    ctx1 = _crear_serie_m1(sesiones, open_mo_ny=570)
    ctx1["fuente"] = "M1NT8:NQ"
    ctx2 = {k: (v.copy() if isinstance(v, np.ndarray) else v) for k, v in ctx1.items()}
    corte = sesiones[27]
    mask_fut = ctx2["ses"] > corte
    ctx2["o"][mask_fut] *= 1.8
    ctx2["h"][mask_fut] *= 1.8
    ctx2["l"][mask_fut] *= 1.8
    ctx2["c"][mask_fut] *= 1.8

    df1 = ORB2.eventos(ctx1)
    df2 = ORB2.eventos(ctx2)
    s1 = ctx1["ses"][df1["k"].to_numpy()] <= corte
    s2 = ctx2["ses"][df2["k"].to_numpy()] <= corte
    pd.testing.assert_frame_equal(df1.loc[s1].reset_index(drop=True), df2.loc[s2].reset_index(drop=True))


def test_custodia_a5_holdout(monkeypatch):
    monkeypatch.delenv("A5_MODO", raising=False)
    inicio_ho = (pd.to_datetime(str(HOLDOUT_PRIMERA_SESION_INT), format="%Y%m%d") - pd.tseries.offsets.BDay(25)).strftime("%Y-%m-%d")
    sesiones = _dias_habiles(32, inicio_ho)
    assert any(s >= HOLDOUT_PRIMERA_SESION_INT for s in sesiones)
    ctx = _crear_serie_m1(sesiones, open_mo_ny=570)
    ctx["fuente"] = "M1NT8:NQ"
    df = ORB2.eventos(ctx)
    if len(df):
        s_emit = ctx["ses"][df["k"].to_numpy()]
        assert np.all(s_emit < HOLDOUT_PRIMERA_SESION_INT)


def test_friccion_k33_y_usdjpy_escala():
    from edgelab import costos
    T = pd.DataFrame({
        "fuente": ["M1DK:LIGHTCMDUSD", "M1DK:USDJPY_M1_dukas", "M1DK:EURUSD_M1_dukas"],
        "ref": [75.0, 145.0, 1.08],
    })
    fr = AT.friccion_filas(ORB2, T)
    assert np.isclose(fr[0], costos.friccion_rt_puntos("CL"), rtol=0.02)                    # CL con spread medido (2026-12-17)
    # 6J (~1.91e-6 USD/JPY) * 145^2 ≈ 0.04015 JPY (no ~1.9e-6)
    assert 0.02 < fr[1] < 0.08
    assert np.isclose(fr[2], 0.00020796, rtol=1e-3)


def test_slugs_unicos_ocho_fuentes():
    TB_TOOL = _cargar_tools("tablas")
    fuentes = [
        ("M1NT8:NQ", 20080102),
        ("M1NT8:GC", 20080102),
        ("M1DK:LIGHTCMDUSD", 20110103),
        ("M1DK:EURUSD_M1_dukas", 20080102),
        ("M1DK:USDJPY_M1_dukas", 20080102),
        ("M1NT8:ES", 20080102),
        ("M1NT8:YM", 20080102),
        ("M1NT8:RTY", 20170710),
    ]
    slugs = [TB_TOOL.slug("edgelab.research.orb_v2_multiclase", f, d0, 20250731, "nicolasbuttaro") for f, d0 in fuentes]
    assert len(set(slugs)) == len(fuentes)
    for s in slugs:
        assert len(s) <= 49


def test_perfiles_m1nt8_expansion_y_sint():
    from edgelab.research import fuentes_ticks as FT

    dummy = np.array([100.0])
    assert ORB2._perfil_fuente("M1NT8:SI", dummy) == ORB2._VENTANAS["GC"]
    assert ORB2._perfil_fuente("M1NT8:HG", dummy) == ORB2._VENTANAS["GC"]
    assert ORB2._perfil_fuente("M1NT8:NG", dummy) == ORB2._VENTANAS["CL"]
    assert ORB2._perfil_fuente("M1NT8:6B", dummy) == ORB2._VENTANAS["FX"]
    assert ORB2._perfil_fuente("M1NT8:ZB", dummy) == ORB2._VENTANAS["BONO"]
    assert ORB2._perfil_fuente("M1NT8:ZN", dummy) == ORB2._VENTANAS["BONO"]
    assert ORB2._perfil_fuente("SINT", dummy) == ORB2._VENTANAS["EQ"]
    for sym in ("CL", "NG", "SI", "HG", "6E", "6B", "ZB", "ZN"):
        assert f"M1NT8:{sym}" in ORB2.FUENTE_COSTO
        _, tk = FT.resolver(f"M1NT8:{sym}")
        assert tk > 0.0


def test_sqx_orb_v2_genera_48_xml_validos(tmp_path):
    tools_dir = str(ROOT / "tools")
    if tools_dir not in sys.path:
        sys.path.insert(0, tools_dir)
    PL = _cargar_tools("sqx_plantillas_orb_v2")

    plan_path = ROOT / "docs/research/fabrica_sqx_20261130/PLAN_ORB_V2.csv"
    filas = list(csv.DictReader(open(plan_path, encoding="utf-8")))
    assert len(filas) == 48

    assert PL.main(["TODAS", str(tmp_path)]) == 0
    assert PL.main(["TODAS", str(tmp_path), "NULO_"]) == 0

    for r in filas:
        for pre in ("", "NULO_"):
            p = tmp_path / r["familia"] / f"{pre}{r['estrategia']}.sqx"
            assert p.exists(), f"falta {p}"
            with zipfile.ZipFile(p, "r") as z:
                xml_bytes = z.read("strategy_Portfolio.xml")
            root = ET.fromstring(xml_bytes)
            assert root.tag == "StrategyFile"
            xml_txt = xml_bytes.decode("utf-8")
            # Nunca se lee D1 en formación (Chart 1 Shift0)
            assert '<Param key="#Chart#" name="Chart" type="data" controlType="dataVar" defaultValue="0">1</Param><Param key="#Shift#" name="Shift" type="int" defaultValue="1" controlType="jspinnerVar" minValue="0" maxValue="1000" paramType="shift" step="1" builderStep="1" variable="true">Shift0</Param>' not in xml_txt
            vars_map = {v.findtext("name"): v.findtext("value") for v in root.findall("./Strategy/Variables/variable")}
            assert float(vars_map["MultStopORB"]) >= 0.70
            assert len(set(vars_map.keys())) == len(root.findall("./Strategy/Variables/variable"))
