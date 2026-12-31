"""K28: calibración del evaluador único de cuentas por saldo con resultados conocidos a mano y contra el de CRIPTO_PROP_HYRO_20261215."""
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
pytest.importorskip("numba")
from edgelab.propfirm import cuenta as C  # noqa: E402


def test_igual_al_simulador_de_hyro():
    import cripto_prop_hyro_20261215 as H
    p = np.random.default_rng(5).normal(0.0012, 0.011, 900); lo = np.minimum(p, 0) - 0.004
    for viejo, nuevo in (("DOS_PASOS", "HYRO_DOS_PASOS"), ("UN_PASO", "HYRO_UN_PASO"), ("CORE", "HYRO_CORE")):
        r = H.PLANES[viejo]
        a = H._sim_hyro(p, lo, 300, 730, 10, r["obj"][0], r["obj"][1], r["dia"], r["total"], r["min_dias"], r["precio"], r["devuelve"], 0.001, 11)
        b = C.correr(p, lo, C.planes()[nuevo], caminos=300, costo_plano=0.001)
        assert a[:, 4].sum() > 0
        np.testing.assert_allclose(a, b[:, :6])


def test_ftmo_dos_pasos_a_mano():
    f = C.planes()["FTMO_DOS_PASOS"]
    x = C.correr(np.full(50, 0.0101), np.zeros(50), f, caminos=5, dias=100)      # fase 1 en 10 días, fase 2 en 5, un retiro cada 10 ruedas
    assert (x[:, 5] == 25).all() and (x[:, 4] == 8).all()
    assert x[0, 1] == pytest.approx(8 * 0.80 * 0.101 * 100_000)                  # el precio vuelve con el primero
    y = C.correr(np.full(50, 0.01), np.full(50, -0.051), f, caminos=5, dias=100)  # el mínimo del día toca el 5 %
    assert (y[:, 2] == 101).all()


def test_dias_sin_operar_no_cuentan_para_el_minimo():
    f = dict(C.planes()["FTMO_DOS_PASOS"], objetivos=[0.01])
    p = np.tile([0.02, 0.0], 25)                                                  # opera día por medio: 4 días operados = 7 u 8 corridos
    x = C.correr(p, np.zeros(50), f, caminos=200, dias=40, bloque=40)
    assert set(np.unique(x[:, 5])) <= {17.0, 18.0}                                # + 10 ruedas hasta el primer retiro


def test_piso_movil_y_consistencia():
    f = C.planes()["FTMO_UN_PASO"]
    p = np.r_[np.full(4, 0.02), np.full(5, -0.0201), np.zeros(41)]                # sube 8 % y cae 10,05 %: con piso móvil rompe, con fijo no
    mov = C.correr(p, np.minimum(p, 0), dict(f, objetivos=[0.5]), caminos=400, dias=50, bloque=50)
    fijo = C.correr(p, np.minimum(p, 0), dict(f, objetivos=[0.5], movil=False), caminos=400, dias=50, bloque=50)
    assert mov[:, 2].mean() > fijo[:, 2].mean()
    q = np.r_[0.09, np.full(49, 0.001)]                                           # un día hace casi todo: sin 50 % no pasa hasta juntar 18 %
    assert C.correr(q, np.zeros(50), f, caminos=50, dias=40, bloque=40)[:, 3].sum() == 0


def test_ruina_simetrica():
    z = np.random.default_rng(3).choice([-0.0025, 0.0025], 400_000)               # P(+10 % antes que -10 %) = 1/2
    f = dict(C.planes()["FTMO_DOS_PASOS"], objetivos=[0.10], retiro_min=9.0)
    x = C.correr(z, np.minimum(z, 0), f, caminos=1500, dias=40_000, bloque=1)
    fond, rotas = x[:, 3].sum(), (x[:, 2] - 1).sum()
    # rotas = evaluaciones rotas + fondeadas rotas; de las fondeadas queda viva como mucho una por camino: la P de pasar queda entre dos cotas
    assert fond / (rotas + len(x)) < 0.5 < fond / rotas and fond / rotas - fond / (rotas + len(x)) < 0.10


def test_evaluar_exige_serie_completa():
    with pytest.raises(ValueError): C.evaluar(np.r_[np.nan, np.zeros(300)], None, ["FTMO_DOS_PASOS"])
    with pytest.raises(ValueError): C.evaluar(np.zeros(50), None, ["FTMO_DOS_PASOS"])


def test_ftmo_swing_paises_corta_al_3_por_ciento():
    p = C.planes(); lo = np.full(50, -0.031)
    rotas = lambda n: C.correr(np.full(50, 0.01), lo, p[n], caminos=5, dias=100)[:, 2]
    assert (rotas("FTMO_SWING_PAISES") == 101).all() and (rotas("FTMO_DOS_PASOS") == 1).all()
    assert p["FTMO_SWING_PAISES"]["objetivos"] == [0.1, 0.06]


def test_bruto_cero_y_una_sola_evaluacion():
    p = np.random.default_rng(8).normal(0.0006, 0.01, 800); r = C.evaluar(p, None, ["FTMO_DOS_PASOS"], vols=(0.12,), caminos=1500, bruto=p + 0.0004)["tabla"]
    cero, nada = r["FTMO_DOS_PASOS|vol12|cero"], r["FTMO_DOS_PASOS|vol12|bruto_cero"]
    assert nada["p_retiro12"] < cero["p_retiro12"] and nada["neto12"] < cero["neto12"]      # pierde el costo: peor que neto cero
    assert all(0 < x["p_una12"] < x["p_retiro12"] for x in r.values())                       # sin recompra se cobra menos
    igual = C.evaluar(p, None, ["FTMO_DOS_PASOS"], vols=(0.12,), caminos=300, bruto=p)["tabla"]
    assert igual["FTMO_DOS_PASOS|vol12|bruto_cero"] == igual["FTMO_DOS_PASOS|vol12|cero"]     # sin costos, bruto cero es neto cero
    with pytest.raises(ValueError): C.evaluar(p, None, ["FTMO_DOS_PASOS"], bruto=p - 0.001)


def test_estres_ejecucion_detecta_breach_por_noticia_en_stop():
    p = np.full(250, 0.0025)
    lo = np.full(250, -0.005)
    # 10 días con caída intradía -2,6%: seguros en BASE_05X (< 5%), breach (-5,2%) bajo choque 2× de noticia
    p[::25] = -0.015
    lo[::25] = -0.026
    r = C.estres_ejecucion(p, lo, C.planes()["FTMO_DOS_PASOS"], caminos=1500, seed=11)
    assert r["es_guia"] is True
    assert r["veredicto_estres"] == "VULNERABLE_A_BREACH_NOTICIA"
    assert r["factor_tamano_seguro_x2"] < 1.0
    assert r["dll_broker_sugerido"] == pytest.approx(0.70 * 0.05)
    assert r["escenarios"]["SLIP_NOTICIA_X2"]["evals24"] > r["escenarios"]["BASE_05X"]["evals24"]
    assert r["escenarios"]["SLIP_Y_LATENCIA"]["neto12"] < r["escenarios"]["SLIP_NOTICIA_X2"]["neto12"]
    assert r["escenarios"]["GAP_EXTREMO_X3_DECAIMIENTO"]["neto12"] < r["escenarios"]["BASE_05X"]["neto12"]


def test_estres_ejecucion_robusta_con_riesgo_acotado():
    p = np.full(250, 0.0020)
    lo = np.full(250, -0.008)
    r = C.estres_ejecucion(p, lo, C.planes()["FTMO_DOS_PASOS"], caminos=1000, seed=11)
    assert r["factor_tamano_seguro_x2"] == 1.0
    assert r["dll_broker_sugerido"] == pytest.approx(0.70 * 0.05)
    assert r["veredicto_estres"] == "ROBUSTA_A_COLAS"


def test_estres_capital_propio_cisne_negro_y_preservacion():
    rng = np.random.default_rng(7)
    p = rng.normal(0.0005, 0.008, 300)
    lo = np.minimum(p, 0.0) - 0.002
    r = C.estres_capital_propio(p, lo, capital=100_000.0, caminos=1500, shock_cisne_pct=0.15, seed=11)
    assert r["es_guia"] is True
    assert r["capital"] == 100_000
    assert r["perdida_cisne_usd"] == 15_000
    assert r["freno_mitad_usd"] == 10_000 and r["freno_pausa_usd"] == 18_000
    assert r["escenarios"]["CISNE_NEGRO_UNICO"]["max_dd_mediano_pct"] >= 0.15
    assert r["escenarios"]["GAP_OVER_X25"]["max_dd_p95_pct"] >= r["escenarios"]["BASE_05X"]["max_dd_p95_pct"]
    assert 0.0 < r["factor_tamano_max_dd20"] <= 1.0
