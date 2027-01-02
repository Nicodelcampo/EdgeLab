"""Motor de fichas con un mercado inventado: rellenos, causalidad, condición, placebo, expansión del lote y huellas."""
import json

import numpy as np
import pandas as pd
import pytest

from edgelab import costos
from edgelab.sdk import fichas as F, senales as Q

FICHA = dict(id="x", senal="IBS10", ventana=["09:30", "15:55"])


def _mercado(n=60, semilla=0, sym="ES"):
    """Sesiones de n días con velas de 1 min desde las 18:00; una de cada tres cierra en el mínimo (IBS bajo)."""
    r = np.random.default_rng(semilla); c = 5000 + r.normal(0, 0.5, (n, Q.COLUMNAS_MIN)).cumsum(1); c[::3, 955 - Q.M0 - 5:955 - Q.M0 + 1] = c[::3, :955 - Q.M0].min(1)[:, None] - 1
    o = np.c_[c[:, :1], c[:, :-1]]; ses = np.array([int(d.strftime("%Y%m%d")) for d in pd.bdate_range("2015-01-05", periods=n)]); f = np.zeros(n, bool); k = ~f; k[0] = False
    return Q.Mercado(sym, ses, np.full(n, "DESC"), k, f, o, np.maximum(o, c) + .25, np.minimum(o, c) - .25, c, pd.DataFrame(index=ses))


def test_apertura_a_apertura_y_costo():
    M = _mercado(); O = F.operar(M, FICHA, np.full(60, 10.0)); i = np.searchsorted(M.ses, O.fecha)
    assert np.allclose(O.bruto, (M.O[i, M.col(955)] - M.O[i, M.col(570)]) / 10) and np.allclose(O.bruto - O.R, costos.friccion_rt_puntos("MES") / 10)
    ayer = M.primera(M.O, 955, 5); h, l = M.rango(570, 955); esperado = ((ayer - l) / (h - l) < .1)[i - 1]
    assert (O.clase.eq("EVENTO").to_numpy() == esperado).all() and 10 < esperado.sum() < 30


def test_stop_con_hueco_y_limite_estricto():
    M = _mercado(); u = np.full(60, 10.0); a = M.col(570); M.O[5, a:], M.H[5, a:], M.L[5, a:], M.C[5, a:] = 5000, 5000, 5000, 5000
    M.O[5, a + 30] = M.L[5, a + 30] = 4980                      # abre 20 puntos abajo: el stop de 10 sale ahí, no en 4990
    f = {**FICHA, "stop_atr": 1.0}; b = lambda g: F.operar(M, g, u).set_index("fecha").bruto
    assert b(f)[M.ses[5]] == -2.0 and b({**f, "relleno": "historico"})[M.ses[5]] == -1.0
    M.O[5, a + 30] = 5000; M.L[5, a + 30] = 4995; g = {**FICHA, "entrada": {"limite_atr": 0.5}}      # toca 4995 justo
    assert M.ses[5] not in b(g).index and b({**g, "relleno": "historico"})[M.ses[5]] == 0.5


def test_no_mira_el_futuro():
    M = _mercado(); f = {**FICHA, "stop_atr": 1.5, "entrada": {"limite_atr": 0.1}}; A = F.operar(M, f); N = _mercado()
    for X in (N.O, N.H, N.L, N.C): X[40, M.col(955) + 1:] += 500; X[41:] += 500      # todo lo posterior a la salida de la sesión 40
    B = F.operar(N, f); k = A.fecha <= M.ses[40]; pd.testing.assert_frame_equal(A[k], B[B.fecha <= M.ses[40]])


def test_errores_de_ficha():
    for mal in ({"ventana": ["15:55", "09:30"]}, {"senal": "IBS10_HOY"}, {"condicion": {"ventana": ["09:30", "10:00"], "signo": -1}}, {"stpo_atr": 1}):
        with pytest.raises(ValueError): F.completar({**FICHA, **mal})
    with pytest.raises(ValueError): Q.combinada(_mercado(), ["PRE_FOMC"])


def test_condicion_previa():
    M = _mercado(); O = F.operar(M, {**FICHA, "condicion": {"ventana": ["18:05", "09:30"], "signo": -1}}, np.full(60, 10.0)); i = np.searchsorted(M.ses, O.fecha)
    assert 0 < len(O) < 59 and (M.O[i, M.col(570)] < M.O[i, M.col(-355)]).all()


def test_empalme_y_no_contigua_afuera():
    M = _mercado(); M.empalme[10] = True; M.contigua[20] = False
    assert not {int(M.ses[k]) for k in (0, 10, 11, 20)} & set(F.operar(M, FICHA, np.full(60, 10.0)).fecha)


def test_placebo_de_calendario_distingue():
    r = np.random.default_rng(3); n = 1500; f = [int(d.strftime("%Y%m%d")) for d in pd.bdate_range("2012-01-02", periods=n)]; e = r.random(n) < .2; L = []
    for s in ("ES", "NQ"):
        x = r.normal(0, 1, n) + .5 * e; L.append(pd.DataFrame(dict(fecha=f, bloque="DESC", mercado=s, lado=1.0, clase=np.where(e, "EVENTO", "NADA"), bruto=x, costo=0., R=x, R_adv=x, stop=False)))
    O = pd.concat(L); a = F.medir_canasta(O); assert a["p"] < .01 and a["p_placebo"] < .01 and a["mercados_pos"] == "2/2" and a["dias"] == e.sum()
    O["R"] = O["bruto"] = r.normal(0, 1, len(O)) + 1.0; assert F.medir_canasta(O)["p_placebo"] > .02      # gana siempre: la señal no agrega nada


def test_lote_huella_e_indice(tmp_path, monkeypatch):
    assert F.huella(FICHA) == F.huella({**FICHA, "id": "otro"}) != F.huella({**FICHA, "stop_atr": 1})
    lote = dict(senales=["IBS10", "IBS10_HOY", {"id": "DOS", "senal": "COMBINADA", "parametros": {"de": ["IBS10"]}}], ventanas={"DIA": ["09:30", "15:55"], "COLA": ["15:56", "16:35"]})
    assert [x["id"] for x in F.expandir(lote)] == ["IBS10__DIA", "IBS10__COLA", "IBS10_HOY__COLA", "DOS__DIA", "DOS__COLA"]
    pedidos = []; monkeypatch.setattr(F, "cargar_con_pasado", lambda s, b: pedidos.append(b) or _mercado(400, sym=s)); idx = tmp_path / "i.jsonl"
    for k in ("a", "b"): (tmp_path / k).mkdir(); (tmp_path / k / "FICHAS.json").write_text(json.dumps(dict(fichas=[FICHA])), encoding="utf-8")
    assert F.explorar(tmp_path / "a", "2026-01-01", idx)["ya_medidas"] == {} and F.explorar(tmp_path / "b", "2026-01-01", idx)["ya_medidas"] == {"x": "a"}
    assert set(pedidos) == {("DESC",)} and len(F.medidas(idx)) == 1 and "x (a)" in F.ya_medidas("retroceso IBS10", idx)[0] and (tmp_path / "a" / "TABLA.md").exists()
    g = pd.read_csv(tmp_path / "a" / "OPS_DESC.csv.gz"); assert set(g.bloque) == {"DESC"} and set(g.ficha) == {"x"} and len(g) == json.loads((tmp_path / "a" / "MEDIDAS.json").read_text(encoding="utf-8"))["medidas"]["x"]["ops"]


def test_tanteo_corta_lo_que_no_paga_y_conserva_lo_que_paga(monkeypatch):
    f = lambda i, s, v: dict(id=i, senal=s, ventana=v, stop_atr=None); L = [f("a1", "A", ["09:30", "15:55"]), f("a2", "A", ["09:30", "15:55"]), f("b1", "B", ["09:30", "15:55"]), f("b2", "B", ["09:30", "15:55"]), f("c1", "C", ["18:05", "15:55"]), f("c2", "C", ["18:05", "15:55"])]
    def ops(F_, bloques, procesos, faltan=None):
        assert bloques == ("DESC",) and [x["id"] for x in F_] == ["a1", "b1", "c1"]; o = {}
        for k, par, impar, n in (("a1", .2, .0, 60), ("b1", .05, 9., 60), ("c1", .0, 0., 10)):          # B sólo paga en años impares: el tanteo no los mira
            o[k] = pd.concat([pd.DataFrame(dict(fecha=[a * 10000 + 101 + j for j in range(n)], mercado="ES", clase="EVENTO", bruto=b, costo=.1)) for a, b in ((2018, par), (2019, impar))])
        return o
    monkeypatch.setattr(F, "operaciones", ops); sigue, nota = F.tantear(L); assert [x["id"] for x in sigue] == ["a1", "a2", "b1", "c1", "c2"] and [n["sin_correr"] for n in nota] == [0, 1, 0]


def test_guardar_operaciones_no_escribe_lotes_enormes(tmp_path):
    O = {"x": pd.DataFrame(dict(fecha=[1, 2], bloque="DESC", mercado="ES", clase=["EVENTO", "NADA"], lado=1, bruto=0.1, costo=0.0, R=0.1, R_adv=0.0, stop=False))}; d = tmp_path / "o.csv.gz"
    assert F.guardar_operaciones(O, d) == 1 and d.exists() and F.guardar_operaciones(O, d, tope=0) == 0 and not d.exists()


def test_cot_se_usa_desde_el_lunes(monkeypatch):
    M = _mercado(); t = pd.date_range("2013-01-01", "2015-03-31", freq="W-TUE"); r = np.random.default_rng(5); s = pd.Series(r.normal(0, 1, len(t)).cumsum(), index=t)
    monkeypatch.setattr(Q.COT, "neto", lambda m, c: s); a = Q.cot(M); s2 = s.copy(); s2[s2.index >= "2015-02-10"] += 50; monkeypatch.setattr(Q.COT, "neto", lambda m, c: s2)
    d = M.ses[a["lado"] != Q.cot(M)["lado"]]; assert len(d) == 0 or d.min() >= 20150216      # el informe del martes 10 rige desde el lunes 16
    z = Q.COT.cambio_z("ES", "especulador"); assert set(z.index.dayofweek) == {6} and a["valida"].sum() > 50


def test_iv_a_plazo_interpola_varianza_total():
    g = pd.DataFrame(dict(dias=[20, 40], atm=[0.20, 0.30])); v = Q.OQ._a_plazo(g, 30); assert np.isclose(v ** 2 * 30, (0.04 * 20 + 0.09 * 40) / 2)
    assert np.isnan(Q.OQ._a_plazo(g, 7))


def test_iv_nasdaq_usa_la_vispera(monkeypatch):
    M = _mercado(); t = pd.to_datetime(M.ses.astype(str)); x = pd.Series(np.linspace(0, 1, len(t)), index=t); monkeypatch.setattr(Q.OQ, "percentil", lambda c: x); a = Q.iv_nasdaq(M, "prima", 0.5)["activa"].copy()
    k = len(t) // 2 - 5; y = x.copy(); y.iloc[k:] = 1.0; monkeypatch.setattr(Q.OQ, "percentil", lambda c: y); b = Q.iv_nasdaq(M, "prima", 0.5)["activa"]
    assert not a[k] and (a[:k + 1] == b[:k + 1]).all() and b[k + 1]


def test_prima_iv_no_mira_el_dia(monkeypatch):
    M = _mercado(300); t = pd.to_datetime(M.ses.astype(str)); r = np.random.default_rng(9); c = pd.DataFrame({v: 15 + r.normal(0, 2, len(t)) for v in Q.IV.values()}, index=t); M.S = pd.DataFrame(dict(c16=100 + r.normal(0, 1, len(t)).cumsum()), index=M.ses).assign(c=0.0, c_crudo=0.0, empalme=False); monkeypatch.setattr(Q, "_cboe", lambda: c); a = Q.prima_iv(M)["activa"]
    k = 260; M.S.iloc[k:, M.S.columns.get_loc("c16")] *= 1.2; b = Q.prima_iv(M)["activa"]; assert a[:k].any() and (b[:k + 1] == a[:k + 1]).all() and (b != a).any()


def test_desvio_60_40_y_caida_fuerte_usan_la_vispera(monkeypatch):
    M = _mercado(400); r = np.random.default_rng(4); n = len(M.ses)
    T = {k: pd.DataFrame(dict(fecha=M.ses, c16=100 * np.exp(r.normal(0, s, n).cumsum()), contigua=np.r_[False, np.ones(n - 1, bool)], empalme=False, c=0.0, c_crudo=0.0)) for k, s in (("ES", 0.01), ("ZN", 0.003))}
    M.S = T["ES"].set_index("fecha"); monkeypatch.setattr(Q, "cargar_sesiones_nt8", lambda k, b: T[k].copy()); k = 350
    def medir():
        Q._desvio_60_40.cache_clear(); return [f(M, **p) for f, p in ((Q.rebalanceo_60_40, {}), (Q.caida_fuerte, {}), (Q.caida_fuerte, dict(propia=True)))]
    a = medir(); T["ES"].loc[k:, "c16"] *= 1.1; b = medir(); Q._desvio_60_40.cache_clear()
    for x, y in zip(a, b): assert x["activa"][:k].any() and all((x[c][:k + 1] == y[c][:k + 1]).all() for c in ("activa", "valida", "lado"))
    c = T["ES"].c16.to_numpy(); i = np.flatnonzero(b[1]["activa"]); assert (c[i - 1] < c[i - 2]).all()


def test_sorpresa_de_miedo_no_mira_el_dia(monkeypatch):
    M = _mercado(400); t = pd.to_datetime(M.ses.astype(str)); r = np.random.default_rng(5); c = pd.DataFrame({v: 15 * np.exp(r.normal(0, 0.05, len(t)).cumsum() / 5) for v in Q.IV.values()}, index=t)
    monkeypatch.setattr(Q, "_cboe", lambda: c); a = Q.sorpresa_de_miedo(M)["activa"]; k = 350; c.iloc[k:] *= 1.5; b = Q.sorpresa_de_miedo(M)["activa"]; assert a[:k].any() and (a[:k + 1] == b[:k + 1]).all()


def test_confirmar_lee_una_vez_y_resuelve_lord(tmp_path, monkeypatch):
    from edgelab.funnel.libro_lord import LibroLord
    d = tmp_path / "c"; d.mkdir(); (d / "PREREGISTRO.md").write_text("x", encoding="utf-8"); (d / "FICHAS.json").write_text(json.dumps(dict(familia="FAM", primarias=["x"], fichas=[FICHA])), encoding="utf-8")
    L = LibroLord(tmp_path / "l.json", permitir_otra_ruta=True); leidos = []
    def cargar(s, b): leidos.append(b); assert "FAM::c" in L.estado["reservas"]; M = _mercado(400, sym=s); M.bloque[300:] = "REP"; return M
    monkeypatch.setattr(F, "cargar_con_pasado", cargar); contada = [False]; monkeypatch.setattr(F.RF, "_esta_en_registro_global", lambda *a: contada[0])
    with pytest.raises(SystemExit, match="K51"): F.confirmar(d, L)
    assert not leidos and not L.estado["reservas"]; contada[0] = True; r = F.confirmar(d, L)
    assert leidos and L.estado["reservas"]["FAM::c"]["resuelta"] and (r["nominadas"] or r["lord"]["p_simes"] == 1.0)
    with pytest.raises(SystemExit, match="una sola"): F.confirmar(d, L)


def test_limite_con_respaldo_y_comision():
    M = _mercado(); u = np.full(60, 10.0); a = M.col(570); r_col = M.col(720)
    for k in (5, 6, 7):
        M.O[k, a:] = M.H[k, a:] = M.L[k, a:] = M.C[k, a:] = 5000.0
    # Sesion 5: cruza estrictamente el limite 4995 en a+30 -> llena limite y paga solo comision
    M.L[5, a + 30] = 4994.0; M.O[5, M.col(955)] = 5005.0
    # Sesion 6: toca 4995 exacto sin atravesar -> NO llena limite, entra a mercado en respaldo 12:00 (peso 0.5)
    M.L[6, a + 30] = 4995.0; M.O[6, r_col] = 5002.0; M.O[6, M.col(955)] = 5012.0
    # Sesion 7: igual pero con peso_inicial 0.5 a apertura y 0.5 respaldo
    M.L[7, a + 30] = 4995.0; M.O[7, r_col] = 5002.0; M.O[7, M.col(955)] = 5012.0
    f1 = {**FICHA, "stop_atr": 1.0, "entrada": {"limite_atr": 0.5, "respaldo": "12:00", "peso_respaldo": 0.5, "costo_limite": "comision"}}
    O1 = F.operar(M, f1, u).set_index("fecha")
    com = (costos.comision_rt_usd("MES", "max") / costos.tick_value_usd("MES")) * costos.tick_size("MES")
    mkt = costos.friccion_rt_puntos("MES", "base")
    assert np.isclose(O1.loc[M.ses[5], "bruto"], 1.0) and np.isclose(O1.loc[M.ses[5], "costo"], com / 10.0)
    assert np.isclose(O1.loc[M.ses[6], "bruto"], 0.5 * 1.0) and np.isclose(O1.loc[M.ses[6], "costo"], 0.5 * mkt / 10.0)
    f2 = {**FICHA, "stop_atr": 1.0, "entrada": {"limite_atr": 0.5, "desde": "10:00", "respaldo": "12:00", "peso_inicial": 0.5, "peso_respaldo": 1.0, "costo_limite": "comision"}}
    O2 = F.operar(M, f2, u).set_index("fecha")
    assert np.isclose(O2.loc[M.ses[7], "bruto"], 0.5 * 1.2 + 0.5 * 1.0) and np.isclose(O2.loc[M.ses[7], "costo"], mkt / 10.0)
    # Causalidad
    M0 = _mercado(); N = _mercado()
    for X in (N.O, N.H, N.L, N.C): X[40, M0.col(955) + 1:] += 500; X[41:] += 500
    A = F.operar(M0, f2); B = F.operar(N, f2)
    pd.testing.assert_frame_equal(A[A.fecha <= M0.ses[40]], B[B.fecha <= M0.ses[40]])
    for mal in ({"limite_atr": -0.1}, {"limite_atr": 0.2, "desde": "12:00", "respaldo": "11:00"}, {"limite_atr": 0.2, "peso_inicial": 1.0}, {"limite_atr": 0.2, "costo_limite": "nada"}):
        with pytest.raises(ValueError): F.completar({**FICHA, "entrada": mal})


def test_senales_nuevas_son_causales(monkeypatch):
    M = _mercado(200)
    M.S = pd.DataFrame(dict(c16=M.primera(M.O, 955, 5)), index=M.ses).assign(c=0.0, c_crudo=0.0, empalme=False)
    # RUPTURA_24H_NY
    a10 = Q.ruptura_24h_ny(M, "10:00", 1); a11 = Q.ruptura_24h_ny(M, "11:00", 1)
    N = _mercado(200); N.S = M.S.copy()
    for X in (N.O, N.H, N.L, N.C): X[150:] += 500
    b10 = Q.ruptura_24h_ny(N, "10:00", 1); b11 = Q.ruptura_24h_ny(N, "11:00", 1)
    for x, y in ((a10, b10), (a11, b11)):
        assert (x["activa"][:150] == y["activa"][:150]).all() and (x["valida"][:150] == y["valida"][:150]).all()
    # GAP_DOMINGO
    g1 = Q.gap_domingo(M); g2 = Q.gap_domingo(N)
    assert g1["valida"].any() and (g1["activa"][:150] == g2["activa"][:150]).all() and (g1["lado"][:150] == g2["lado"][:150]).all()
    # JAPON_COMPUESTO
    monkeypatch.setattr(Q, "cargar", lambda sym, blq: _mercado(200, semilla={"6J": 1, "NKD": 2, "ES": 3}[sym], sym=sym))
    Q._japon_nocturno.cache_clear()
    j1 = Q.japon_compuesto(M)
    assert j1["activa"].any() and set(np.unique(j1["lado"][j1["valida"]])).issubset({-1.0, 1.0})
    # PRIMA_IV con GC / GVZ
    t = pd.to_datetime(M.ses.astype(str)); r = np.random.default_rng(11)
    c = pd.DataFrame({v: 15 + r.normal(0, 2, len(t)) for v in Q.IV.values()}, index=t)
    monkeypatch.setattr(Q, "_cboe", lambda: c)
    G = _mercado(200, sym="GC"); G.S = pd.DataFrame(dict(c16=1800 + r.normal(0, 5, len(t)).cumsum()), index=G.ses).assign(c=0.0, c_crudo=0.0, empalme=False)
    assert Q.prima_iv(G)["valida"].any() and Q.prima_iv(M, indice_iv="vxn_close")["valida"].any()
    # SIEMPRE, GOLDMAN_ROLL, TEMPORADA_NKD, VOL_SURFACE
    assert Q.siempre(M)["activa"].all() and Q.goldman_roll(M)["activa"].any() and Q.temporada_nkd(M)["activa"].any()
    vs = pd.DataFrame(dict(VVIX=np.linspace(90, 130, len(t)), slope_3m_6m=np.linspace(2.0, -2.0, len(t)), ratio_vix_3m=np.linspace(0.85, 1.15, len(t))), index=t)
    cr = pd.Series(np.linspace(1.05, 0.90, len(t)), index=t)
    monkeypatch.setattr(Q, "_vol_surface", lambda: vs); monkeypatch.setattr(Q, "_credito_hyg_lqd", lambda: cr)
    v1 = Q.vol_surface(M, "id10_estres"); v2 = Q.vol_surface(M, "vol_target_corto", lado=-1)
    assert v1["activa"].any() and v2["valida"].any() and (v2["lado"] == -1.0).all()


def test_las_cuatro_patas_nuevas_no_miran_la_sesion(monkeypatch):
    k, n = 380, 420; r = np.random.default_rng(8); M = _mercado(n); ruido = r.normal(0, 6, M.O.shape).cumsum(1) / 8
    for c in "OHLC": setattr(M, c, getattr(M, c) + ruido)
    t = pd.to_datetime(M.ses.astype(str), format="%Y%m%d"); vol = pd.DataFrame({c: 18 * np.exp(r.normal(0, 0.06, n).cumsum() / 4) for c in ("VIX", "VIX9D", "VIX3M", "VVIX")}, index=t)
    spy = pd.DataFrame(dict(fecha=M.ses, c=100 * np.exp(r.standard_t(3, n).cumsum() / 100))); Z = _mercado(n, sym="ZN"); Z.O = Z.O + r.normal(0, 4, (n, 1)).cumsum(0)
    monkeypatch.setattr(Q, "_vol_surface", lambda: vol); monkeypatch.setattr(Q.pd, "read_parquet", lambda *a, **q: spy); monkeypatch.setattr(Q, "cargar", lambda s, b: M if s == "ES" else Z)
    def medir(): Q._rezago_del_mes.cache_clear(); return [f(M) for f in (Q.poscierre, Q.desinfle_vol, Q.choque_spy, Q.rezago_fin_mes)]
    a = medir()
    for x in (M.O, M.H, M.L, M.C, Z.O): x[k:] *= 1 + r.normal(0, 0.02, x[k:].shape)
    vol.iloc[k:] *= r.uniform(0.5, 2, vol.iloc[k:].shape); spy.loc[k:, "c"] *= r.uniform(0.8, 1.2, n - k); b = medir(); Q._rezago_del_mes.cache_clear()
    for i, (x, y) in enumerate(zip(a, b)): assert x["activa"][:k].any(), i; assert all((x[c][:k + 1] == y[c][:k + 1]).all() for c in ("activa", "valida", "lado")), i
    assert any((x["activa"] != y["activa"]).any() for x, y in zip(a, b))


def test_unir_patas_reparte_un_r_por_dia():
    d = np.arange(20200101, 20200131); base = dict(bloque="DESC", unidad=1.0, costo=0.1, stop=False, mae=0.2)
    def pata(syms, ev, bruto, lado=1.0): x = pd.concat([pd.DataFrame(dict(fecha=d, mercado=s, clase=np.where(np.isin(d, ev), "EVENTO", "NADA"), lado=lado, bruto=bruto, **base)) for s in syms], ignore_index=True); return x.assign(R=x.bruto - 0.1, R_adv=x.bruto - 0.2)
    U = F.unir_patas(dict(a=pata(["ES", "NQ"], d[:2], 1.0), b=pata(["6J"], d[1:3], 3.0, -1.0)), corridas=4); e = U[U.clase == "EVENTO"].set_index("fecha")
    assert list(e.index) == list(d[:3]) and np.allclose(e.R, [0.9, 1.9, 2.9]) and np.allclose(e.R_adv, [0.8, 1.8, 2.8]) and list(e.patas) == [1, 2, 1] and (U.clase == "NADA").sum() == 12


def test_confirmar_decide_por_la_canasta(tmp_path, monkeypatch):
    from edgelab.funnel.libro_lord import LibroLord
    d = tmp_path / "c"; d.mkdir(); (d / "PREREGISTRO.md").write_text("x", encoding="utf-8"); (d / "FICHAS.json").write_text(json.dumps(dict(familia="FAM", primarias=["TODAS"], canasta=dict(id="TODAS", patas=["x", "y"]), fichas=[FICHA, {**FICHA, "id": "y"}])), encoding="utf-8")
    def cargar(s, b): M = _mercado(400, sym=s); M.bloque[300:] = "REP"; return M
    monkeypatch.setattr(F, "cargar_con_pasado", cargar); monkeypatch.setattr(F.RF, "_esta_en_registro_global", lambda *a: True); r = F.confirmar(d, LibroLord(tmp_path / "l.json", permitir_otra_ruta=True))
    assert r["primarias"] == ["TODAS"] and set(r["DESC"]) == {"TODAS", "x", "y"} and "TODAS" not in r["canasta_REP"] and ("TODAS" in r["REP"] or r["lord"]["p_simes"] == 1.0)


def test_otros_bloques_son_solo_pasado(monkeypatch):
    """El historial completo da la unidad y los percentiles, pero ninguna operación de otro bloque sale, ni entera ni por una punta."""
    pedidos = []; T = _mercado(120); T.bloque = np.where((np.arange(120) // 20) % 2 == 0, "HOLDOUT", "DESC").astype(str); monkeypatch.setattr(Q, "cargar", lambda s, b: pedidos.append(b) or T)
    M = Q.cargar_con_pasado("ES"); assert "TERMINAL" not in pedidos[0] and set(pedidos[0]) == set(Q.PASADO) and M.pedidas().sum() == 60
    for f in (FICHA, dict(id="x", senal="IBS10", ventana=["09:30", "15:55"], salida_dias=dict(ibs=.6, tope=4))):
        M.pide = None; todo = F.operar(M, f, detalle=True); M.pide = ("DESC",); D = F.operar(M, f, detalle=True); b = dict(zip(M.ses, M.bloque)); assert set(D.bloque) == {"DESC"} and {b[x] for x in D.fecha} == {"DESC"}
        q = todo.bloque.eq("DESC") & todo.fecha.map(b).eq("DESC")
        if "fecha_sal" in todo: assert (todo.fecha_sal.map(b)[q] != "DESC").any() and {b[x] for x in D.fecha_sal} == {"DESC"}; q &= todo.fecha_sal.map(b).eq("DESC")
        if "fecha_sal" not in todo: pd.testing.assert_frame_equal(D, todo[q].reset_index(drop=True))
        assert len(D) and set(D.fecha) <= set(todo.fecha[q]) and list(F.operar(M, f).columns) == list(D.columns[:12])
    i = np.flatnonzero(M.bloque == "DESC")[0]; assert M.ses[i] in set(F.operar(M, FICHA).fecha)          # el primer día de la racha ya tiene su rango de 20 sesiones


def test_varios_dias_no_elige_por_cuando_salio():
    """Con un corte cerca (cambio de contrato o fin de bloque) la operación se admite por calendario: contar sólo las que alcanzaron a salir deja las ganadoras."""
    M = _mercado(120); M.empalme[60] = True; M.bloque = np.where(np.arange(120) < 90, "DESC", "REP").astype(str); M.pide = ("DESC",); t = 4
    D = F.operar(M, dict(id="x", senal="SIEMPRE", ventana=["09:30", "15:55"], salida_dias=dict(ibs=.5, tope=t)), detalle=True); i = np.searchsorted(M.ses, D.fecha); s = np.searchsorted(M.ses, D.fecha_sal)
    assert len(D) and (s - i).min() < t and not ((i < 60) & (i + t >= 60)).any() and not (i + t >= 90).any() and {50, 55, 80, 85} <= set(i)


def test_si_falta_un_archivo_la_ficha_se_nombra_y_no_frena_al_explorar(monkeypatch):
    from edgelab.sdk import fichas as F
    def operar(M, f, unidad=None, detalle=False):
        if f["id"] == "SIN" and M == "ES": raise FileNotFoundError(2, "faltan las opciones", "x")
        return pd.DataFrame(dict(fecha=[20200102], mercado=[M]))
    monkeypatch.setattr(F, "cargar_con_pasado", lambda s, b: s); monkeypatch.setattr(F, "operar", operar); monkeypatch.setattr("edgelab.sdk.en_cuenta.en_dolares", lambda M, f, o: o)
    L = [dict(id=i, senal="SIEMPRE", mercados=["NQ", "ES"], ventana=["09:30", "15:55"]) for i in ("CON", "SIN")]; falta = {}
    O = F.operaciones(L, faltan=falta); assert list(O) == ["CON"] and len(O["CON"]) == 2 and "opciones" in falta["SIN"]
    with pytest.raises(FileNotFoundError): F.operaciones(L)


def test_fechas_y_minutos_rapidos_dan_lo_mismo_que_el_catalogo():
    from edgelab.research import catalogo_condiciones as C
    from edgelab.sdk import datos as D
    i = pd.date_range("2019-12-28 16:03", periods=60_000, freq="7min"); i = i[np.random.default_rng(1).random(len(i)) < .7]
    for x in (i, i.as_unit("us"), i[::-1], i[:1], i[:0]): assert np.array_equal(D.fechas_rapidas(x), C.fecha_operativa(x)) and np.array_equal(D.minuto_del_dia(x), x.hour * 60 + x.minute)


def test_tanteo_no_corta_una_idea_por_otra_con_la_misma_senal(monkeypatch):
    """El error: 24 ideas distintas armadas con la misma pieza caían juntas si la primera no cubría el costo."""
    from edgelab.sdk import fichas as F
    L = [dict(id=i, senal="MOVIO", ventana=["10:00", "11:30"], mercados=["NQ"], motivo=m) for i, m in (("a", "refugio"), ("b", "inflación"), ("b2", "inflación"))]; monkeypatch.setattr(F, "cobertura", lambda o: 0.); monkeypatch.setattr(F, "operaciones", lambda fs, *a: {f["id"]: None for f in fs})
    assert [f["id"] for f in F.tantear(L)[0]] == ["a", "b"]
