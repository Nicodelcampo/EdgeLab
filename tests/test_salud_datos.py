"""Datos sanos: el cambio de contrato escondido se caza, las sesiones fantasma no entran y cada ficha sabe cuándo pisa una noticia."""
import json

import numpy as np
import pandas as pd
import pytest

from edgelab.research.m1_intradia import leer_m1nt8
from edgelab.sdk import fichas as F
from edgelab.sdk import noticias_en_regla as NE
from edgelab.sdk import salud_datos as S
from edgelab.sdk import senales as Q
from tests.test_fichas import FICHA, _mercado


def _mundo(salto_en=None, anios=8):
    """Un ES inventado; con `salto_en`, el contrato nuevo aparece a esa hora de una sesión de cada semana de cambio."""
    ses = pd.bdate_range("2012-01-02", periods=anios * 260); g = np.random.default_rng(4); n = len(ses); C = 5000 + g.normal(0, .5, (n, Q.COLUMNAS_MIN)).cumsum(1); O = np.c_[C[:, :1], C[:, :-1]].copy()
    if salto_en is not None:
        meses, (d0, _) = S.CALENDARIO["ES"]
        for c in {(a, m) for a in ses.year.unique() for m in meses}: k = int(np.flatnonzero((ses.year == c[0]) & (ses.month == c[1]) & (ses.day >= d0))[0]); C[k, salto_en - Q.M0:] += 40; O[k, salto_en - Q.M0:] += 40
    si = np.ones(n, bool); return Q.Mercado("ES", ses.strftime("%Y%m%d").astype(int).to_numpy(), np.full(n, "DESC"), si, ~si, O, np.maximum(O, C) + .2, np.minimum(O, C) - .2, C, pd.DataFrame(index=range(n)))


def test_caza_el_cambio_de_contrato_adentro_de_la_sesion():
    """El de 6J y NKD estuvo años sin verse: ningún control miraba adentro de la sesión."""
    x = S.cambio_escondido(_mundo(61)); assert x["escondido"] and x["hora"] in ("00:59", "01:00", "01:01", "01:02", "01:03") and x["parte"] > .9 and not S.cambio_escondido(_mundo())["escondido"]


def test_ni_fines_de_semana_ni_velas_en_cero(tmp_path):
    """K84: 350 sesiones de sábado y domingo en 6J y NKD, casi todas de una vela, achicaban el rango medio y eran el «ayer» del lunes."""
    ny = pd.DatetimeIndex(["2024-01-19 10:00", "2024-01-19 18:30", "2024-01-20 07:56", "2024-01-21 10:45", "2024-01-21 18:01", "2024-01-22 10:00"], tz="America/New_York"); p = np.array([1., 2, 3, 4, 5, 0]); d = pd.DataFrame(dict(open=p, high=p, low=p, close=p, volume=1.), index=ny.tz_convert("UTC").tz_localize(None))
    d.to_parquet(tmp_path / "x.parquet"); r = leer_m1nt8(tmp_path / "x.parquet"); assert list(r.c) == [1., 5.] and str(r.index[1]) == "2024-01-21 18:01:00"


def test_una_serie_con_huecos_o_repetidos_se_nota():
    i = pd.to_datetime(["2020-01-02", "2020-01-03", "2020-01-03", "2020-02-20"]); x = S.serie("x", lambda: pd.DataFrame(dict(a=1.), index=i), 6)["fallas"]; assert any("repetidas" in f for f in x) and any("hueco de 48" in f for f in x)
    def falta(): raise FileNotFoundError("no está")
    assert "falta" in S.serie("x", falta, 6) and not S.serie("x", lambda: pd.DataFrame(dict(a=1.), index=i[:2]), 6)["fallas"]


def test_el_ultimo_control_guardado_no_tiene_fallas():
    R = json.loads(S.RUTA.read_text(encoding="utf-8")); assert {x["que"] for x in R["futuros"]} == set(Q.FUTUROS_16) and not [x for x in R["futuros"] + R["series"] if x["fallas"]]


def test_minutos_de_noticias_y_quien_los_pisa(monkeypatch):
    m = NE.minutos(); assert 510 in m[20240112 - 1] and 840 in m[20240131]          # inflación del 11 de enero a las 08:30; Fed del 31 a las 14:00
    monkeypatch.setattr(NE, "minutos", lambda: {20200102: (600,), 20200103: (840,)}); ses = [20200102, 20200103, 20200106]; f = dict(ventana=["10:04", "15:55"])
    assert NE.saltea({**f, "noticias": "evitar"}, ses).tolist() == [True, False, False] and NE.saltea({**f, "noticias": "afuera"}, ses).tolist() == [False, True, False] and not NE.saltea(f, ses).any()
    assert NE.saltea({"ventana": ["09:59", "15:55"], "noticias": "evitar"}, ses)[0] and not NE.saltea({"ventana": ["09:58", "15:55"], "noticias": "evitar"}, ses)[0]
    x = NE.pisa(f, ses, ("MNQ",)); assert x["libro_fino"] == round(1 / 3, 3) and x["recargo_usd"] > 0 and "libro fino" in NE.frase(x) and "obligan a estar afuera" in NE.frase(x) and NE.pisa(f, [20050103]) == {}


def test_la_ficha_que_evita_noticias_pierde_solo_esos_dias(monkeypatch):
    M = _mercado(60); M.S["atr"] = 20.0; f = {k: v for k, v in FICHA.items()}; o = F.operar(M, f); malo = int(o.fecha.iloc[3]); a = NE.previstas(F.completar(f))[0] or NE.previstas(F.completar(f))[1]
    monkeypatch.setattr(NE, "minutos", lambda: {malo: (NE.previstas(F.completar(f))[2],)}); r = F.operar(M, {**f, "noticias": "evitar"}); assert set(o.fecha) - set(r.fecha) == {malo} and a is not None
    pd.testing.assert_frame_equal(r, o[o.fecha != malo].reset_index(drop=True)); assert F.huella({**f, "noticias": None}) == F.huella(f) != F.huella({**f, "noticias": "evitar"})
    with pytest.raises(ValueError, match="noticias"): F.completar({**f, "noticias": "siempre"})


def test_la_media_de_dias_no_inventa_ventaja():
    """K85: ir contra el movimiento hasta que se da vuelta, en un precio al azar. Los días que se dan vuelta rápido tienen pocas señales y pesan de más."""
    from edgelab.sdk.causa import por_operacion
    g = np.random.default_rng(3); v, d = [], []
    for i in range(3000):
        for _ in range(12):
            x = g.normal(); v.append(x); d.append(i)
            if x > 1: break
    m, t = por_operacion(v, d); s = pd.Series(v).groupby(np.array(d)).mean(); assert abs(t) < 2.5 and abs(m) < .03 and s.mean() / s.std() * len(s) ** .5 > 10
