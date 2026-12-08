"""Catálogo v5 de mecanismos D1 (tools/mecanismos_v5.py): los envoltorios reproducen sus fuentes, las compuertas de tasa y paridad, los
contextos (direccionales donde corresponde), la deduplicación declarada y que un dato faltante corte en vez de dar señal vacía."""
import importlib.util
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
_spec = importlib.util.spec_from_file_location("mecanismos_v5", ROOT / "tools/mecanismos_v5.py")
M = importlib.util.module_from_spec(_spec); sys.modules["mecanismos_v5"] = M; _spec.loader.exec_module(M)


def _barras(n=700, semilla=3):
    r = np.random.default_rng(semilla)
    d = pd.bdate_range("2015-01-01", periods=n)
    c = 100 * np.exp(np.cumsum(r.normal(0, 0.012, n)))
    o = c * np.exp(r.normal(0, 0.004, n)); h = np.maximum(o, c) * (1 + r.uniform(0, 0.01, n)); l = np.minimum(o, c) * (1 - r.uniform(0, 0.01, n))
    return pd.DataFrame(dict(o=o, h=h, l=l, c=c, v=1.0, fecha=d.strftime("%Y%m%d").astype(int), dow=d.dayofweek, fric_rt_pct=1e-4))


def _ctx(B, inst="ES"):
    n = len(B); return dict(inst=inst, vix_ok=(np.arange(n) % 3 == 0), es_sobre_sma200=np.ones(n, bool), fric_pts=0.01)


def _lados(sig):
    return {k: np.nan_to_num(np.asarray(sig[k], float)) for k in ("lado", "lado_l", "lado_s") if k in sig}


def test_carril2_l1_reproduce_la_fuente():
    import carril2
    B = _barras(); ctx = _ctx(B)
    S = M._carril2_l1(B, ctx); F = carril2._senales(B, ctx["vix_ok"])
    assert S and not any(k.endswith("N") for k in S)
    for k, sig in S.items():
        for lk, v in _lados(sig).items(): np.testing.assert_array_equal(v, np.nan_to_num(np.asarray(F[k][lk], float)))


def test_sqx_reproduce_la_fuente_y_respeta_su_universo():
    from edgelab.research import sqx_catalogo as Q
    B = _barras(); ctx = _ctx(B, "ES")
    S = M._sqx(B, ctx)
    assert set(S) == {k for k in M.SQX_D1 if "ES" in Q.ESTRATEGIAS[k][2]}
    c = {"fric": ctx["fric_pts"], "filtro_mercado": ctx["es_sobre_sma200"]}
    for k, sig in S.items():
        for lk, v in _lados(sig).items(): np.testing.assert_array_equal(v, np.nan_to_num(np.asarray(Q.ESTRATEGIAS[k][0](B, c)[lk], float)))
    assert "TURTLE_55_20" not in S and "TURTLE_55_20" in M._sqx(B, _ctx(B, "GC"))


def test_metasimu_entra_en_cada_transicion_de_posicion():
    from edgelab.metasimu import generador as G
    B = _barras(); S = M._metasimu(B, _ctx(B))
    reglas = {nm: pos for nm, *_r, pos in G._rules_cme_d1(B[["o", "h", "l", "c", "fecha", "dow"]].copy())}
    assert S and not any(k.endswith("_PLAC") for k in S)
    for k, sig in S.items():
        p = np.sign(np.nan_to_num(np.asarray(reglas[k], float))); prev = np.r_[0, p[:-1]]
        np.testing.assert_array_equal(sig["lado"], p)                                   # señal continua = la posición
        np.testing.assert_array_equal(M.entradas(sig), (p != prev) & (p != 0))          # entradas = transiciones


def test_metasimu_etf_trae_solo_las_exclusivas():
    B = _barras(); S = M._metasimu_etf(B, _ctx(B))
    assert set(S) == set(M.ETF_SOLO)
    ids = {m.id for m in M.CATALOGO if m.familia == "METASIMU"}
    assert not ids & set(M.ETF_SOLO)


def test_posicion_a_sig_sintetico():
    B = _barras(8); pos = np.array([0, 1, 1, 0, -1, -1, 1, 0])
    s = M.posicion_a_sig(pos, B)
    np.testing.assert_array_equal(s["lado"], pos) and s["continua"]
    np.testing.assert_array_equal(M.entradas(s), [0, 1, 0, 0, 1, 0, 1, 0])
    assert s["salida"](3, 1) and not s["salida"](2, 1) and s["salida"](6, -1)


def test_posicion_continua_reentra_tras_el_stop():
    """Tendencia larga sostenida: un stop de catástrofe a mitad de camino no deja la posición plana hasta el próximo cambio de signo."""
    from edgelab.research import sqx_catalogo as Q
    n = 120; c = np.r_[np.linspace(100, 130, 60), [110.0], np.linspace(111, 140, 59)]        # una caída de un día que toca el stop
    d = pd.bdate_range("2020-01-01", periods=n)
    B = pd.DataFrame(dict(o=c, h=c + 0.5, l=c - 0.5, c=c, v=1.0, fecha=d.strftime("%Y%m%d").astype(int), dow=d.dayofweek))
    B.loc[60, "l"] = 100.0
    s = M.posicion_a_sig(np.r_[np.zeros(25), np.ones(n - 25)], B)
    ops = Q.simular(B, s, viernes=False)
    assert len(ops) >= 2 and ops.iloc[-1]["fecha"] > B.fecha.iloc[60]                   # volvió a entrar después del stop


def test_contextos_de_vix_solo_en_indices_k61():
    assert M.contexto_aplica("VIX_ALTO", "ES") and not M.contexto_aplica("VIX_ALTO", "GC")
    assert not M.contexto_aplica("VIX_INVERTIDO", "NKD") and M.contexto_aplica("TEND_SMA200", "ZN")


def test_tesoros_fin_de_mes_antepenultimo_a_ultimo():
    B = _barras(60); s = M.tesoros_fin_de_mes(B); f = B.fecha.to_numpy(); mes = f // 100
    for m in np.unique(mes)[:-1]:
        ix = np.flatnonzero(mes == m)
        assert s["lado"][ix].tolist() == [0] * (len(ix) - 3) + [1, 0, 0]
        assert s["salida"](ix[-1], 1) and not s["salida"](ix[-2], 1)
    assert s["tope"] == 3


def test_contexto_tendencia_es_direccional():
    B = _barras(); ml, ms = M.contexto("TEND_SMA200", B, {})
    assert not (ml & ms).any() and ml.any() and ms.any() and not (ml | ms)[:199].any()
    sig = dict(lado=np.where(np.arange(len(B)) % 2 == 0, 1, -1))
    x = M.con_contexto(sig, (ml, ms))["lado"]
    np.testing.assert_array_equal(x != 0, (sig["lado"] > 0) & ml | (sig["lado"] < 0) & ms)


def test_compuertas_tasa_y_paridad():
    n = 1000
    assert M.compuerta_tasa(dict(lado=np.zeros(n)))[0] is False                         # muerto
    assert M.compuerta_tasa(dict(lado=np.ones(n)))[0] is False                          # trivial
    assert M.compuerta_tasa(dict(lado_l=(np.arange(n) % 20 == 0).astype(int)))[0] is True
    a = np.arange(n) % 10 == 0
    assert M.paridad(a, a)["mismo"] is True
    p = M.paridad(a, a | (np.arange(n) % 7 == 0))
    assert p["precision"] == 1.0 and p["recall"] < M.PARIDAD_MIN and p["mismo"] is False


def test_deduplicacion_declarada():
    for d, keep in M.DUPLICADOS.items():
        for inst in M.UNIVERSO_INST:
            if M.aplica(M.POR_ID[keep], inst): assert not M.aplica(M.POR_ID[d], inst)
    assert M.aplica(M.POR_ID["TURN_TUE_L"], "GC") and not M.aplica(M.POR_ID["TURN_TUE_L"], "ES")


def test_dato_faltante_corta():
    B = _barras(); ctx = _ctx(B); ctx.pop("vix_ok")
    with pytest.raises(M.DatoFaltante): M.senales("ES", B, ctx)
    with pytest.raises(M.DatoFaltante): M.contexto("VIX_ALTO", B, {})


def test_catalogo_sin_ids_repetidos_y_con_fuente():
    ids = [m.id for m in M.CATALOGO]
    assert len(ids) == len(set(ids))
    for m in M.CATALOGO: assert (ROOT / m.fuente.split("::")[0]).exists() and m.lado in ("L", "S", "LS")


def test_posicion_mensual_y_tsmom():
    B = _barras(400); f = B.fecha.to_numpy(); mes = f // 100
    pm = pd.Series({m: (1.0 if i % 2 else -1.0) for i, m in enumerate(np.unique(mes))})
    p = M.posicion_mensual(B, pm); ult = M._ultimo_del_mes(f)
    for i in range(len(f)):
        prev = mes[i] - 89 if mes[i] % 100 == 1 else mes[i] - 1
        assert p[i] == (pm.get(mes[i], 0) if ult[i] else pm.get(prev, 0))
    t = M.tsmom_mensual(B, 12); cm = B.assign(m=mes).groupby("m").c.last()
    assert t.iloc[12] == np.sign(cm.iloc[12] / cm.iloc[0] - 1) and np.isnan(t.iloc[11])


def test_xsmom_panel_extremos_y_causalidad():
    P = {f"A{k}": _barras(500, semilla=k) for k in range(12)}
    X = M.xsmom_panel(P, extremos=3, minimo=10)
    df = pd.DataFrame(X)
    ok = df.abs().sum(axis=1) > 0
    assert ((df[ok] == 1).sum(axis=1) == 3).all() and ((df[ok] == -1).sum(axis=1) == 3).all()
    # cambiar el último mes de un activo no cambia la posición decidida antes de ese mes
    P2 = dict(P); b = P2["A0"].copy(); m_ult = b.fecha.iloc[-1] // 100; b.loc[b.fecha // 100 == m_ult, "c"] *= 3; P2["A0"] = b
    pd.testing.assert_frame_equal(df.iloc[:-1], pd.DataFrame(M.xsmom_panel(P2, extremos=3, minimo=10)).iloc[:-1])


def test_eventos_entran_la_sesion_previa_y_salen_el_dia():
    B = _barras(120); d = pd.to_datetime(B.fecha.astype(str))
    ev = pd.DataFrame(dict(is_fomc_statement_day=False, is_monthly_opex=False), index=d)
    ev.iloc[30, 0] = True; ev.iloc[50, 1] = True
    ev = ev.drop(index=d[70])                                   # un feriado de día hábil: la sesión 69 es previa a feriado
    B = B[B.fecha != int(d[70].strftime("%Y%m%d"))].reset_index(drop=True)
    E = M.eventos(B, ev)
    assert np.flatnonzero(E["PRE_FOMC_D1"]["lado"]).tolist() == [29] and E["PRE_FOMC_D1"]["salida"](30, 1)
    assert 68 in np.flatnonzero(E["PRE_FERIADO"]["lado"]) and E["PRE_FERIADO"]["salida"](69, 1)
    i_opex = 50; ini = np.flatnonzero(E["OPEX_SEMANA"]["lado"]) + 1
    assert any(i <= i_opex < i + 5 for i in ini) and E["OPEX_SEMANA"]["salida"](i_opex, 1)


def test_compuerta_friccion():
    B = _barras(100); sig = dict(lado=(np.arange(100) % 10 == 0).astype(int), sl=np.full(100, 1.0))
    B = B.assign(c=100.0, fric_rt_pct=0.0005)                  # 0,05 puntos de fricción contra 1 punto de stop
    assert M.compuerta_friccion(sig, B) == (True, pytest.approx(0.05))
    assert M.compuerta_friccion(dict(sig, sl=np.full(100, 0.5)), B)[0] is False


def test_contexto_vix_invertido_exige_dato():
    B = _barras(50)
    with pytest.raises(M.DatoFaltante): M.contexto("VIX_INVERTIDO", B, {})
    ml, ms = M.contexto("VIX_INVERTIDO", B, {"vix_inv": np.arange(50) % 2 == 0})
    assert (ml == ms).all() and ml.sum() == 25
