"""Las piezas con que se arman las corridas: ninguna mira el futuro, la revisión caza las que sí, y el catálogo, el armador y la comparación con NT8 funcionan."""
from dataclasses import replace
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from edgelab import costos
from edgelab.cli_workflow import construir_parser
from edgelab import cli_piezas as CP
from edgelab.sdk import disparadores as DI, estrategias as E, fichas as F, piezas as P, senales as Q
from tests.test_fichas import FICHA, _mercado


def _con_unidad(n=60, sym="ES"):
    M = _mercado(n, sym=sym); M.S["atr"] = 20.0; return M


@pytest.mark.parametrize("nombre", [*DI.DISPARADORES, *DI.DOS_LADOS])
def test_ningun_disparador_mira_el_futuro(nombre): assert P.revisar_disparador(nombre) == []


def test_la_revision_caza_una_senal_que_espia(monkeypatch):
    def espia(M): x = M.primera(M.O, 955, 5) - M.primera(M.O, 570, 5); return Q._r(x > 0, np.isfinite(x))      # usa el final del día
    monkeypatch.setitem(Q.SENALES, "ESPIA", Q.Senal(espia, ("ES",), Q.M0, "prueba")); monkeypatch.setitem(Q.SENALES, "HONESTA", Q.Senal(espia, ("ES",), 960, "prueba"))
    for k in P.SERIES: monkeypatch.setattr(Q, k, lambda: pd.DataFrame({"x": [1.0]}, index=pd.to_datetime(["2015-01-05"])))
    M = _mercado(); assert "mira el futuro" in P.revisar_senal(M, "ESPIA")[0] and P.revisar_senal(M, "HONESTA") == []


def test_datos_sanos_y_rotos():
    M = _mercado(); M.O[:], M.H[:], M.L[:], M.C[:] = (np.round(A * 4) / 4 for A in (M.O, M.H, M.L, M.C)); M.H[:] = np.maximum(M.H, np.maximum(M.O, M.C)); M.L[:] = np.minimum(M.L, np.minimum(M.O, M.C)); assert P.revisar_datos(M)["fallas"] == []
    M.C[20, 300] += 400; M.H[20, 300] = M.C[20, 300]; M.C[21, 40] = M.H[21, 40] + 1; r = P.revisar_datos(M)["fallas"]; assert any("saltan y vuelven" in x for x in r) and any("máximo" in x for x in r)


def test_verificar_rehace_y_caza_un_precio_cambiado():
    M = _mercado(); f = {**FICHA, "stop_atr": 0.3}; D = F.operar(M, f, detalle=True); assert D.stop.any() and P.verificar(M, D, f) == []
    X = D.copy(); X.loc[3, "p_sal"] += 1; assert len(P.verificar(M, X, f)) == 1


def test_tocar_el_stop_justo_cuenta_aunque_el_redondeo_no_quiera():
    M = _mercado(sym="6E"); a = M.col(570)
    for A in (M.O, M.H, M.L, M.C): A[5] = 1.3315
    u = np.full(60, 0.0157); assert 1.3158 > 1.3315 - 0.0157            # la resta da un pelo menos que el tick
    M.L[5, a + 30] = 1.3158; r = F.operar(M, {**FICHA, "mercados": ["6E"], "stop_atr": 1.0}, u).set_index("fecha").loc[M.ses[5]]; assert r.stop and r.bruto == pytest.approx(-1)


def _plano(n=1, w=60, p=100.0): return [np.full((n, w), p) for _ in range(4)]


def test_dos_lados_stop_salida_pedida_y_tope():
    O, H, L, C = _plano(); D, X = np.zeros((1, 60), np.int8), np.zeros((1, 60), np.int8); D[0, 5] = -1; D[0, 20] = 1; D[0, 40] = 1; H[0, 10] = 103; X[0, 30] = -1; O[0, 31] = 101
    c = lambda **k: DI.ejecutar_dos_lados(D, X, O, H, L, np.array([2.0]), 0, 60, np.array([59]), np.array([100.0]), np.array([True]), k.get("stop", 1.0), 0.0, k.get("tope", 3), k.get("espera", 0)); r = c()
    assert r[0, 1:8].tolist() == [6, 10, -1, 100, 102, 2, 1] and r[1, 1:8].tolist() == [21, 31, 1, 100, 101, 2, 0] and len(r) == 3 and len(c(tope=1)) == 1 and c(espera=2)[0, 1] == 8


def test_cruza_dias_sale_por_ibs_o_por_tope_y_no_cruza_huecos():
    M = _con_unidad(); f = dict(id="x", senal="IBS_CIERRE", parametros=dict(hora="15:55"), ventana=["15:56", "15:56"], unidad="tr20", salida_dias=dict(ibs=.5, tope=3)); D = F.operar(M, f, detalle=True); x = D[D.clase == "EVENTO"]
    ib = Q.ibs_al(M, 956, "sesion"); pos = {s: i for i, s in enumerate(M.ses)}; assert len(x) > 5 and P.verificar(M, x, f) == []
    for r in x.itertuples(): a, b = pos[r.fecha], pos[r.fecha_sal]; assert b - a <= 3 and not (ib[a + 1:b] > .5).any() and (ib[b] > .5 or b - a == 3)
    M.contigua[pos[x.fecha.iloc[2]] + 1] = False; assert x.fecha.iloc[2] not in set(F.operar(M, f, detalle=True).fecha)


def test_costo_por_hora_zona_y_huellas_viejas():
    assert F.costo_puntos("SIL", "base", -355, 120) > costos.friccion_rt_puntos("SIL", "base") * .5 and F.costo_puntos("MES", "base", 600, 700) == pytest.approx(costos.friccion_rt_puntos("MES", "base"))
    M = _mercado(400, sym="GC"); m = Q.minuto_en_zona(M, "15:05", "Asia/Shanghai"); assert set(m) == {125, 185}                                  # 02:05 en invierno, 03:05 en verano
    with pytest.raises(ValueError, match="antes de que se conozca"): F.operar(M, dict(id="x", senal="SIGUE_ASIA", ventana=["14:00", "16:30"], zona="Asia/Shanghai"))
    assert F.huella(FICHA) == "20039d464e93" and F.huella(dict(id="y", senal="C2_VZ", ventana=["18:05", "09:25"], stop_atr=.5, entrada=dict(disparador="barrida", disparos=2), objetivo_r=2)) == "a03ea10264ca"


def test_invertir_da_vuelta_el_bruto():
    M = _mercado(); u = np.full(60, 10.0); a, b = F.operar(M, FICHA, u), F.operar(M, {**FICHA, "invertir": True}, u); assert np.allclose(a.bruto, -b.bruto) and np.allclose(a.costo, b.costo)


def test_catalogo_completo_y_con_regla_escrita():
    C = E.catalogo(); assert len(C) >= 20
    for k, e in C.items(): t = E.regla_escrita(e); assert "**Entrada:**" in t and "**Salida:**" in t and e["evidencia"] and e["idea"], k
    A = json.loads((E.SALIDA / "AUDITORIA.json").read_text(encoding="utf-8")); assert set(A) == set(C) and not [k for k, x in A.items() if x["construccion"] == "CON FALLA"]
    for k in C: assert E.regla_escrita(C[k]) in (E.SALIDA / f"{k}.md").read_text(encoding="utf-8"), f"{k}: la hoja quedó vieja, correr `python -m edgelab estrategias {k} --write`"


def test_comparar_con_nt8():
    M = _mercado(); e = dict(id="x", ficha=F.completar({**FICHA, "mercados": ["ES"]})); V = E.vectores(e, F.operar(M, e["ficha"], detalle=True)); assert E.comparar(V, V)["coincide"] == 1.0
    N = V.copy(); N.loc[N.index[1], "precio_entrada"] += 5; r = E.comparar(V, N.drop(N.index[3])); assert r["distintas"] == 1 and r["faltan_en_nt8"] == 1
    with pytest.raises(ValueError): E.comparar(V, V.drop(columns="lado"))


def test_armar_sin_codigo():
    a = construir_parser().parse_args(["armar", "x", "--senal", "IBS10:tope=0.2", "SIEMPRE", "--ventana", "18:05-15:55", "09:31-15:55", "--mercados", "ES", "NQ", "--stop", "no", "1.5", "--entrada", "mercado", "limite:0.2"]); L = CP.armar(a)
    assert len(L) == 16 and len({f["id"] for f in L}) == 16 and L[0]["parametros"] == {"tope": 0.2} and any(f.get("entrada") == {"limite_atr": .2} for f in L)
    with pytest.raises(ValueError, match="no existe la señal"): CP.armar(construir_parser().parse_args(["armar", "x", "--senal", "NADA", "--ventana", "18:05-15:55"]))
    assert {x["nombre"] for x in P.listar()} >= {*Q.SENALES, *DI.DISPARADORES, *DI.DOS_LADOS}


def test_la_frecuencia_no_cuenta_los_dias_sin_atr():
    """Diez sesiones, cuatro sin ATR: 3 operaciones en 6 días útiles, no en 10."""
    from types import SimpleNamespace

    import pandas as pd
    from edgelab.sdk import estrategias as E

    M = SimpleNamespace(pedidas=lambda: np.ones(10, bool), ses=np.arange(20200101, 20200111), S=pd.DataFrame(dict(atr=[np.nan] * 4 + [1.0] * 6)))
    assert E.sesiones_utiles(pd.DataFrame(dict(fecha=[20200101, 20200110])), dict(ficha=dict(mercados=["NQ"])), {"NQ": M}) == 6


def test_ruptura_con_rango_previo_y_rearme():
    """El rango puede armarse antes de la ventana: opera desde que abre, y `veces` exige una ruptura nueva."""
    w, i0 = 120, 30; C = np.full((1, w), 10.0); C[0, 25:40] = 12.0; C[0, 40:60] = 10.0; C[0, 60:80] = 8.0; H, L = C + 0.5, C - 0.5
    s = DI.Sesion(C.copy(), H, L, C, np.ones((1, w)), i0, np.array([5.0])); D = lambda **k: DI.ruptura_rango(s, (15,), 15, 90, 0, **k)[0][0]
    una, dos = D(antes=30), D(antes=30, veces=2)
    assert np.flatnonzero(una).tolist() == [30] and una[30] == 1                    # ya había roto al abrir: entra con la primera vela
    assert np.flatnonzero(dos).tolist() == [30, 74] and dos[74] == -1
    assert not D(antes=30)[:30].any()
    with pytest.raises(ValueError): D(antes=7)


def test_filtro_prende_y_apaga_sin_tocar_el_resto(monkeypatch):
    """El filtro saca días de la señal, no cambia lo que hace cada operación, y con `no` deja justo los otros."""
    M = _mercado(); u = np.full(60, 10.0); vix = pd.DataFrame(dict(vix_close=np.where(np.arange(200) % 2, 30.0, 15.0)), index=pd.bdate_range("2014-12-01", periods=200)); monkeypatch.setattr(Q, "_cboe", lambda: vix)
    f = dict(id="x", senal="SIEMPRE", ventana=["09:31", "15:55"], mercados=["ES"]); ev = lambda **k: F.operar(M, {**f, **k}, u).query("clase == 'EVENTO'").set_index("fecha").R
    todo, si, no = ev(), ev(filtro={"senal": "MIEDO"}), ev(filtro={"senal": "MIEDO", "no": True})
    assert len(si) and len(no) and not set(si.index) & set(no.index) and set(si.index) | set(no.index) == set(todo.index) and np.allclose(todo[si.index], si)
    assert ev(filtro={"senal": "MIEDO", "parametros": {"desde": 40}}).empty and F.huella({**f, "filtro": None}) == F.huella(f) != F.huella({**f, "filtro": {"senal": "MIEDO"}})
    q = F._filtrar(M, dict(activa=np.ones(60, bool), valida=np.ones(60, bool), lado=np.ones(60), lados=np.ones((60, 2), bool)), {"senal": "MIEDO"}); assert np.array_equal(q["lados"], np.c_[q["activa"], q["activa"]]) and 0 < q["activa"].sum() < 60
    for malo, dice in (({"senal": "NO_EXISTE"}, "filtro lleva"), ({"senal": "MIEDO", "otro": 1}, "filtro lleva"), ({"senal": "IBS10_HOY"}, "se conoce después"), ({"senal": "PRE_FOMC"}, "no sirve de filtro")):
        with pytest.raises(ValueError, match=dice): F.completar({**f, "filtro": malo})
    L = CP.armar(construir_parser().parse_args(["armar", "x", "--senal", "SIEMPRE", "--ventana", "09:31-15:55", "--filtro", "no", "MIEDO:desde=25", "!MIEDO"])); assert [x.get("filtro") for x in L] == [None, {"senal": "MIEDO", "parametros": {"desde": 25}}, {"senal": "MIEDO", "no": True}]


def test_ayer_al_reves_y_volatilidad_propia_solo_miran_ayer():
    """Van al revés del día anterior y no cambian si se borra o se altera la sesión de hoy."""
    M = _mercado(); a, v = Q.ayer_al_reves(M, umbral=0.1), Q.volatilidad_propia(M); q = np.flatnonzero(a["activa"] & a["valida"]); assert len(q)
    ayer = M.ultimo(955) - M.primera(M.O, 571, 5); assert all(a["lado"][i] == -np.sign(ayer[i - 1]) for i in q)
    M.O[-1:], M.H[-1:], M.L[-1:], M.C[-1:] = 1.0, 2.0, 0.5, 1.0; a2, v2 = Q.ayer_al_reves(M, umbral=0.1), Q.volatilidad_propia(M)
    for x, y in ((a, a2), (v, v2)): assert all(np.array_equal(x[k][-1:], y[k][-1:]) for k in ("activa", "valida", "lado"))


def test_bce_sigue_solo_los_dias_del_bce_y_sin_mirar_despues():
    """Va para el lado de la mañana, sólo en días de conferencia, y lo que pasa desde las 09:30 no lo cambia."""
    M = _mercado(); M.S["atr"] = 10.0; dias = json.loads((Path(Q.__file__).parents[2] / "config/calendarios/bce.json").read_text(encoding="utf-8"))["conferencias"]
    a = Q.bce_sigue(M, umbral=0.0); q = np.flatnonzero(a["activa"] & a["valida"]); assert len(q) and set(M.ses[q]) <= set(dias)
    mov = M.ultimo(570) - M.ultimo(460); assert np.array_equal(a["lado"][q], np.sign(mov[q])) and not Q.bce_sigue(M, umbral=1e9)["activa"].any()
    M.C[:, M.col(570):] = 1.0; b = Q.bce_sigue(M, umbral=0.0); assert all(np.array_equal(a[k], b[k]) for k in a)


def test_indice_debil_no_mira_la_sesion_que_opera():
    """El puesto del índice sale de la víspera en las dos fuentes; un salto de contrato no lo mueve."""
    M = _mercado(); M.S["atr"] = 10.0; a = [Q.puesto_indice(M, f, memoria=20) for f in ("precio", "gamma")]
    assert np.isfinite(a[0]).any() and np.nanmin(a[0]) >= 0 and np.nanmax(a[0]) <= 1
    M.O[-1:], M.H[-1:], M.L[-1:], M.C[-1:] = 1.0, 2.0, 0.5, 1.0
    for x, f in zip(a, ("precio", "gamma")): assert np.array_equal(x, Q.puesto_indice(M, f, memoria=20), equal_nan=True)
    with pytest.raises(ValueError): Q.puesto_indice(M, "otra")


def test_filtro_indice_encuentra_lo_plantado_y_no_inventa():
    """Con ganancia sólo en días débiles la rescata; con ruido, la mejora no se separa de los filtros corridos. El tipo sale de años distintos a los medidos."""
    from edgelab.sdk import filtro_estado as FE
    d = pd.bdate_range("2008-01-01", "2023-12-29").strftime("%Y%m%d").astype(int).to_numpy(); d = d[[FE.a5_bloque(int(i)) == "DESC" for i in d]]; r = np.random.default_rng(3); x = np.repeat(r.random(len(d) // 10 + 1), 10)[:len(d)]; sigue = r.normal(size=len(d))
    E = {"ES": pd.DataFrame(dict(precio=x, gamma=x, sigue=sigue), index=d)}
    def mundo(ef): return FE.tabla([("ficha", f"f{i}", f"r{i}", "ES", pd.Series(y - .1, d), pd.Series(y, d)) for i in range(6) for y in [r.normal(size=len(d)) + .4 * sigue + np.where(x < 2 / 3, ef, -ef)]])
    T = mundo(.2); _, v, S = FE.cruzar(T, E); assert v.any() and FE.aplicar(T, v, S["precio"], 2 / 3, 40)[2]["p_familias"] < .06
    T = mundo(0.); _, v, S = FE.cruzar(T, E); assert abs(FE.aplicar(T, v, S["precio"], 2 / 3, 40)[2]["mejora_familias"]) < .08
    q = d // 10000 == 2010; b = T.B.copy(); T.B[:, q] += 50 * sigue[q]; w = FE.cruzar(T, E)[1]; assert np.array_equal(w[:, q], v[:, q]) and FE.caida(np.array([1., -2., 1.])) == 2.          # tocar 2010 no cambia qué se mide en 2010


def _cruzado(sym, n=700, semilla=3):
    ses = pd.bdate_range("2016-01-04", periods=n).strftime("%Y%m%d").astype(int).to_numpy(); C = 100 + np.random.default_rng(semilla).normal(0, .02, (n, Q.COLUMNAS_MIN)).cumsum(1); si = np.ones(n, bool)
    return Q.Mercado(sym, ses, np.full(n, "DESC"), si, ~si, C, C, C, C, pd.DataFrame(index=ses))


def test_movio_sigue_a_otro_mercado_pide_acuerdo_y_no_ve_despues(monkeypatch):
    M = _cruzado("NQ", semilla=1); mundo = {"ZN": _cruzado("ZN", semilla=2), "GC": _cruzado("GC", semilla=3)}; monkeypatch.setattr(Q, "cargar", lambda s, b: replace(mundo[s])); limpiar = lambda: (Q._otro_mercado.cache_clear(), Q._tramo_ajeno.cache_clear()); limpiar()
    par = dict(de="ZN", desde="08:20", hasta="10:00", lado=-1, acompanan={"GC": -1}); q = Q.movio(M, **par); z = Q.corrido(mundo["ZN"], 500, 600); g = Q.corrido(mundo["GC"], 500, 600); k = q["activa"]
    assert 20 < k.sum() < 200 and (q["lado"][k] == -np.sign(z[k])).all() and (np.sign(g[k]) == -np.sign(z[k])).all() and np.abs(z[k]).mean() > np.abs(z).mean()
    for m in mundo.values(): m.O = m.C = np.where(np.arange(Q.COLUMNAS_MIN) >= 600 - Q.M0, m.C * 1.5, m.C)          # todo lo que pasa desde las 10:00 cambia y nada se mueve
    limpiar(); r = Q.movio(M, **par); assert all(np.array_equal(q[c], r[c]) for c in q); limpiar()
    u, v = (Q.movio(M, **par, solo=k)["activa"] for k in (1, -1)); assert np.array_equal(u, q["activa"] & (q["lado"] > 0)) and np.array_equal(v, q["activa"] & (q["lado"] < 0)); limpiar()
    ayer = Q.movio(M, desde="09:30", hasta="16:00", ayer=True); hoy = Q.movio(M, desde="09:30", hasta="16:00"); i = np.flatnonzero(ayer["activa"]); assert len(i) and (ayer["lado"][i] == hoy["lado"][i - 1]).all()
    s = Q.SENALES["MOVIO"]; assert s.minuto_conocida(dict(hasta="10:00")) == 600 and s.minuto_conocida(dict(hasta="16:00", ayer=True)) == Q.M0
