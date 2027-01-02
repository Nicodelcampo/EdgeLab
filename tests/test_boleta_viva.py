"""La lectura en vivo sólo sirve para la señal de hoy y no afloja el sellado del resto."""
import datetime as dt
import re
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

import edgelab.cripto_builder_4h as B4
import edgelab.cripto_builder_v2 as B1
from edgelab.live_swing import vivo
from edgelab.live_swing.senales import estado_senales_fecha
from edgelab.live_swing.sizing_boleta import construir_boleta_nucleo3p, formatear_boleta_md

HOY = dt.date(2026, 12, 23)
ROOT = Path(__file__).resolve().parents[1]


def test_solo_estos_dias():
    vivo.exigir_vivo(HOY, HOY); vivo.exigir_vivo(HOY - dt.timedelta(days=4), HOY)
    for d in (dt.date(2026, 10, 15), HOY - dt.timedelta(days=5), HOY + dt.timedelta(days=1)):
        with pytest.raises(ValueError): vivo.exigir_vivo(d, HOY)


def test_el_resto_sigue_sellado():
    with pytest.raises(ValueError): estado_senales_fecha("2026-12-23")
    idx = pd.DatetimeIndex(["2026-12-20"]); a, b = B1._assert_sin_terminal, B4._assert_sin_terminal
    with pytest.raises(RuntimeError, match="corte"):                       # la guarda vuelve aunque el cálculo falle
        with vivo._guarda_viva(HOY, HOY):
            B1._assert_sin_terminal(idx)
            with pytest.raises(AssertionError): B4._assert_sin_terminal(pd.DatetimeIndex(["2026-12-24"]))
            raise RuntimeError("corte")
    assert (B1._assert_sin_terminal, B4._assert_sin_terminal) == (a, b)
    with pytest.raises(AssertionError): B1._assert_sin_terminal(idx)
    with pytest.raises(ValueError):
        with vivo._guarda_viva(dt.date(2026, 10, 15), HOY): pass


def test_solo_la_boleta_usa_la_puerta():
    usan = {f.relative_to(ROOT).as_posix() for d in ("edgelab", "tools") for f in (ROOT / d).rglob("*.py") if re.search(r"live_swing(\.vivo| import [^\n]*\bvivo\b)", f.read_text(encoding="utf-8", errors="ignore"))}
    assert usan == {"tools/boleta_diaria_nucleo3p.py", "tools/boleta_t.py"}


def test_sesion_cme_y_vela_vieja():
    t = pd.DatetimeIndex(["2026-08-06 18:00", "2026-08-07 16:00", "2026-08-09 18:00", "2026-08-10 16:00"]); M = pd.DataFrame(dict(o=1.0, h=[3, 4, 5, 9], l=[1, 2, 2, 3], c=[2, 3, 4, 8]), index=t, dtype=float)
    S = vivo.sesiones_de_velas(M); assert S.fecha.tolist() == [20260807, 20260810] and S[["h", "l", "c"]].iloc[1].tolist() == [9.0, 2.0, 8.0]      # la noche del domingo es del lunes
    q = dict(fecha=20261222, h=10.0, l=0.0, c=0.5, atr=1.0); assert vivo.senal_ibs(q, HOY, None) == ("SIN_DATO", None)
    q["fecha"] = 20261223; assert vivo.senal_ibs(q, HOY, None) == ("COMPRAR", 0.05)
    assert vivo.senal_ibs(q, HOY, "2026-12-21")[0] == "MANTENER" and vivo.senal_ibs(q, HOY, "2026-12-09")[0] == "CERRAR"                         # 10 sesiones
    q["c"] = 6.0; assert vivo.senal_ibs(q, HOY, "2026-12-21")[0] == "CERRAR"


def test_tokenizadas_por_fin_de_semana():
    i = pd.date_range("2026-07-01", periods=70); f = i.dayofweek >= 5; x = lambda r: pd.DataFrame(dict(qvol=np.where(f, r, 1.0)), index=i)
    assert vivo.tokenizadas({"ACCION": x(0.2), "MONEDA": x(0.6)}) == ["ACCION"]


def _sen(fecha, accion, abiertas):
    q = dict(etf="DIA", micro="MYM", fecha_sesion=20261223, precio_ref=100.0, atr20=1.0, ibs=0.05, accion=accion)
    return dict(fecha=fecha, ibs_us2={"YM": q}, temporada_intl4={}, ventana_temporada=dict(activa=False), avisos=["ojo"], ibs_abiertas_antes=abiertas, cripto_combo=dict(cierre=fecha, pesos={"AUSDT": 0.1, "BUSDT": -0.1}))


def test_registro_en_papel_y_boleta(tmp_path):
    r = tmp_path / "p.jsonl"; a = vivo.fila_papel(_sen("2026-12-22", "COMPRAR", {})); assert a["ibs_abiertas"] == {"YM": "2026-12-22"} and vivo.registrar(r, a)
    assert not vivo.registrar(r, a) and vivo.leer_papel(r) == [a]                                                                              # un día se anota una vez
    b = vivo.fila_papel(_sen("2026-12-23", "CERRAR", a["ibs_abiertas"])); assert vivo.registrar(r, b) and vivo.leer_papel(r)[-1]["ibs_abiertas"] == {}
    B = construir_boleta_nucleo3p(100_000, "etf", _sen("2026-12-23", "SIN_DATO", {})); o = {x["instrumento"]: x for x in B["ordenes"]}
    assert o["DIA"]["nocional_usd"] == 0 and o["AUSDT"]["nocional_usd"] == 2500 and o["BUSDT"]["accion"] == "CORTO" and "ojo" in B["advertencias"]


def _velas15(dias=17, salto=None, vuelve=False):
    """Días de 15 minutos con un movimiento chico y parejo; `salto` sube 5 % desde las 11:00 NY del último día."""
    t = pd.date_range("2026-07-01 00:00", periods=96 * dias, freq="15min"); ny = t.tz_localize("UTC").tz_convert("America/New_York"); m = ny.hour * 60 + ny.minute; p = np.where((m >= 600) & (m < 1020), 100.5, 100.0)
    ult = (ny.day == ny[-60].day) & (ny.month == ny[-60].month)
    if salto: p = np.where(ult & (m >= 660) & (m < 1020), 105.0, p)
    if vuelve: p = np.where(ult & (m >= 780) & (m < 1020), 99.0, p)
    return pd.DataFrame(dict(open=p, close=p), index=t)


def test_ruptura_ny_regla():
    from edgelab.live_swing import ruptura_ny as R
    o = R.operaciones(_velas15()); assert len(o) == 3 and set(o.estado) == {"SIN_ENTRADA"}                                      # 14 días de base antes del primero
    u = R.umbrales(_velas15()); assert u["sesion"] == "2026-07-18" and u["suba_pct"]["10:30"] == 1.0 and list(u["suba_pct"])[-1] == "16:00"
    r = R.operaciones(_velas15(salto=True)).iloc[-1]; assert (r.entrada, r.precio_entrada, r.salida, r.precio_salida, r.motivo) == ("11:30", 105.0, "17:00", 100.0, "17:00")
    r = R.operaciones(_velas15(salto=True, vuelve=True)).iloc[-1]; assert (r.salida, r.precio_salida, r.motivo) == ("13:15", 99.0, "VOLVIO_AL_ANCLA")
    a, b = _velas15(salto=True), _velas15(); assert R.operaciones(a).iloc[:-1][["dia", "estado"]].equals(R.operaciones(b).iloc[:-1])             # el último día no cambia lo anterior
    assert R.umbrales(_velas15(dias=10)) is None


def test_ruptura_ny_en_la_boleta_sin_dinero(monkeypatch, tmp_path):
    V = _velas15(dias=20, salto=True); hoy = dt.date(2026, 7, 21); monkeypatch.setattr(vivo, "exigir_vivo", lambda f, h=None: None)
    monkeypatch.setattr(vivo, "_velas", lambda s, iv, d, c: V[V.index.strftime("%Y-%m-%d") == d] if (V.index.strftime("%Y-%m-%d") == d).any() else None)
    x = vivo.ruptura(hoy, None, tmp_path); assert min(r["dia"] for r in x["cerrados"]) >= "2026-07-17" and "bruto" not in str(x) and "neto" not in str(x)
    assert not vivo.ruptura(hoy, max(r["dia"] for r in x["cerrados"]), tmp_path)["cerrados"]                                       # lo anotado no se repite
    s = dict(_sen("2026-12-23", "PLANO", {}), ruptura_ny=x); B = construir_boleta_nucleo3p(100_000, "etf", s); assert [q["nocional_usd"] for q in B["ordenes"] if q["pata"] == "RUPTURA_NY"] == [0.0, 0.0]
    assert "## Ruptura de Nueva York (sólo papel)" in formatear_boleta_md(B) and vivo.fila_papel(s)["ruptura_ny"] == x["cerrados"]


def _minutos(dias, sube=()):
    """1 minuto de 09:30 a 15:59 a precio 100; los días en `sube` cierran 1 punto arriba desde las 15:40."""
    t = pd.DatetimeIndex([x for d in dias for x in pd.date_range(f"{d} 09:30", f"{d} 15:59", freq="1min")]); m = t.hour * 60 + t.minute
    p = 100.0 + (np.isin(t.strftime("%Y-%m-%d"), list(sube)) & (m >= 940)); return pd.DataFrame(dict(o=p, h=p, l=p, c=p), index=t)


def test_devuelve_cierre_regla():
    from edgelab.live_swing import devuelve_cierre as R
    D = ["2026-07-06", "2026-07-07", "2026-07-08"]; M = _minutos(D, D[:1]); d = R.dias_de_velas(M); assert d.movimiento.tolist() == [1.0, 0.0, 0.0]
    S = pd.DataFrame(dict(atr=5.0), index=d.index); pan = pd.Series([True, False, False], d.index, dtype=object); o = R.operaciones(d, S, pan)
    assert o == [dict(dia=D[1], estado="OPERO", lado="CORTO", precio_entrada=100.0, precio_salida=100.0, panico=True), dict(dia=D[2], estado="SIN_ENTRADA", panico=False)]
    assert R.operaciones(d, S * 2, pan)[0]["estado"] == "SIN_ENTRADA" and [R.lado(x) for x in (.15, -.15, .14, np.nan)] == [-1, 1, 0, 0]
    corto = M[(M.index.strftime("%Y-%m-%d") != D[1]) | (M.index.hour < 13)]; d = R.dias_de_velas(corto); assert np.isnan(d.movimiento.iloc[1])                    # cierre anticipado: ni se opera ni da señal
    assert [x["estado"] for x in R.operaciones(d, S, pan)] == ["SIN_DATO", "SIN_ENTRADA"]
    futuro = M.copy(); futuro.loc[futuro.index >= "2026-07-07 09:31"] += 7; assert R.dias_de_velas(futuro).movimiento.iloc[0] == 1.0                              # lo posterior no cambia la señal


def test_devuelve_cierre_en_la_boleta_sin_dinero(monkeypatch):
    D = [x.strftime("%Y-%m-%d") for x in pd.bdate_range("2026-06-01", "2026-07-21")]; M = _minutos(D, ["2026-07-17", "2026-07-21"]); H = M.resample("1h").agg(dict(o="first", h="max", l="min", c="last")).dropna(); H["h"] += 1
    monkeypatch.setattr(vivo, "exigir_vivo", lambda f, h=None: None); dia = pd.DataFrame(dict(o=20.0, h=22.0, l=18.0, c=20.0), index=pd.bdate_range("2025-01-01", "2026-07-21"))
    monkeypatch.setattr(vivo, "_yahoo", lambda s, iv, r: dict(zip(("1m", "60m", "1d"), (M, H, dia)))[iv]); hoy = dt.date(2026, 7, 21); x = vivo.devuelve(hoy)
    assert {q["accion"] for q in x["senal"].values()} == {"VENDER"} and {q["panico"] for q in x["senal"].values()} == {False}
    assert {(r["dia"], r["estado"]) for r in x["cerrados"]} == {("2026-07-17", "SIN_ENTRADA"), ("2026-07-20", "OPERO")}                                        # el 21 sigue abierto: todavía no pasó de las 16:00
    assert not vivo.devuelve(hoy, "2026-07-20")["cerrados"] and "neto" not in str(x) and "bruto" not in str(x)
    s = dict(_sen("2026-12-23", "PLANO", {}), devuelve_cierre=x); B = construir_boleta_nucleo3p(100_000, "etf", s); assert [q["nocional_usd"] for q in B["ordenes"] if q["pata"] == "DEVUELVE_CIERRE"] == [0.0] * 4
    f = vivo.fila_papel(s); assert "## Devolución del cierre (sólo papel)" in formatear_boleta_md(B) and f["devuelve_cierre"] == x["cerrados"] and f["devuelve_senal"] == x["senal"]
