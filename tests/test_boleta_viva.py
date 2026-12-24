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
from edgelab.live_swing.sizing_boleta import construir_boleta_nucleo3p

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
    usan = {f.relative_to(ROOT).as_posix() for d in ("edgelab", "tools") for f in (ROOT / d).rglob("*.py") if re.search(r"live_swing(\.vivo| import vivo)", f.read_text(encoding="utf-8", errors="ignore"))}
    assert usan == {"tools/boleta_diaria_nucleo3p.py"}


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
