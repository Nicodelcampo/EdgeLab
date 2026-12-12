"""Forward con e-proceso: empalme, patas, paridad con el caché y estados, todo con datos sintéticos (nunca lee el forward real)."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

import forward_diario_sellado as FD  # noqa: E402
import forward_eproceso as FE  # noqa: E402

HASTA = 20261215
DIAS = pd.bdate_range("2004-06-01", "2027-01-15")
DEV = DIAS[DIAS < pd.Timestamp("2026-10-01")]
FWD = DIAS[DIAS >= pd.Timestamp("2026-09-30")]


def _precio(sym: str, deriva: float = 0.0003) -> pd.Series:
    rng = np.random.default_rng(abs(hash(sym)) % 2**32)
    r = rng.normal(deriva, 0.01, len(DIAS))
    return pd.Series(100 * np.exp(np.cumsum(r)), index=DIAS)


def _fw_crudo(sym: str) -> pd.DataFrame:
    """Diario sellado sintético: el mismo camino que el desarrollo, en otra escala y con un dividendo (el retorno total no cambia)."""
    p = _precio(sym).loc[FWD] * 0.37
    d = pd.DataFrame({"fecha": FD._fecha_int([], 0)}) if False else None
    f = np.asarray(FWD.strftime("%Y%m%d"), dtype=np.int64)
    c = p.to_numpy().copy()
    div = np.zeros(len(c))
    div[10] = 0.2
    c[10:] -= 0.2 * c[10:] / c[10]          # el día ex-dividendo el precio crudo cae lo que paga
    return pd.DataFrame({"fecha": f, "o": c, "h": c, "l": c, "c": c, "div": div, "split": 1.0, "descarga": 20261216})


def fuentes(con_forward=True):
    def dev_motor(sym):
        s = _precio(sym).loc[DEV]
        return pd.Series(s.to_numpy(), index=np.asarray(DEV.strftime("%Y%m%d"), dtype=np.int64))

    def dev_fab(sym):
        s = _precio(sym).loc[DEV[DEV >= pd.Timestamp("2010-01-01")]]
        return pd.DataFrame({"o": s, "h": s * 1.01, "l": s * 0.99, "c": s, "v": 0.0})

    irx = pd.Series(4.0, index=np.asarray(DEV.strftime("%Y%m%d"), dtype=np.int64))
    fw_irx = pd.DataFrame({"fecha": np.asarray(FWD.strftime("%Y%m%d"), dtype=np.int64), "c": 3.9})
    return FE.Fuentes(dev_motor, dev_fab, lambda: irx, lambda: None,
                      (lambda s: fw_irx if s == "IRX" else _fw_crudo(s)) if con_forward else (lambda s: None))


CARTERA = [dict(strat_id="TSMOM126_LS__GLD", rule_name="TSMOM126_LS", asset_key="GLD", archetype="TREND_BO"),
           dict(strat_id="TOM_L__TIP", rule_name="TOM_L", asset_key="TIP", archetype="CALENDAR_SESS")]


def test_empalme_encadena_el_retorno_total():
    F = fuentes()
    c = FE.empalmar(F.dev_motor("SPY"), F.forward("SPY"), HASTA)
    assert c.index.is_monotonic_increasing and int(c.index.max()) == HASTA
    r = c.pct_change()
    r_dev = _precio("SPY").pct_change()
    fw = r[r.index >= FE.INICIO]
    ref = pd.Series(r_dev.loc[FWD].to_numpy(), index=np.asarray(FWD.strftime("%Y%m%d"), dtype=np.int64)).reindex(fw.index)
    assert np.abs(fw - ref).max() < 1e-12            # el dividendo del crudo no rompe el retorno total


def test_empalme_exige_ancla():
    F = fuentes()
    fw = F.forward("SPY").iloc[1:]
    with pytest.raises(FE.EmpalmeError, match="ancla"):
        FE.empalmar(F.dev_motor("SPY"), fw)


def test_pata_motor_y_falta_de_cartera_2027():
    F = fuentes()
    piezas = {}
    s = FE.pata_motor(F, {2026: CARTERA}, FE.INICIO, HASTA, piezas)
    assert int(s.index.min()) >= FE.INICIO and int(s.index.max()) == HASTA and np.isfinite(s).all()
    assert set(piezas) == {"TSMOM126_LS__GLD", "TOM_L__TIP"}
    with pytest.raises(FE.EmpalmeError, match="FALTA_CARTERA_2027"):
        FE.pata_motor(F, {2026: CARTERA}, FE.INICIO, 20270110)


def test_pieza_igual_al_desarrollo_en_los_dias_de_desarrollo():
    """Lo que vale la pieza antes de 2026-10-01 no depende del forward (todo es causal): base de la paridad con el caché."""
    a, b = {}, {}
    FE.pata_motor(fuentes(True), {2026: CARTERA}, FE.INICIO, HASTA, a)
    FE.pata_motor(fuentes(False), {2026: CARTERA}, 20260101, None, b)
    for k in a:
        x, y = a[k], b[k]
        comun = y.index[y.index < FE.INICIO]
        assert np.abs(x.reindex(comun) - y.reindex(comun)).max() < 1e-12


def test_tesoros_solo_ultimos_dos_dias_de_meses_cerrados():
    s = FE.pata_tesoros(fuentes(), FE.INICIO, HASTA)
    assert int(s.index.max()) < 20261201                 # diciembre todavía abierto
    activos = s[s != 0]
    # octubre: 30 y 31 (exposición), noviembre: 27 y 30 (exposición) y el 2 de noviembre sólo el costo de salida
    assert {20261030, 20261102, 20261127, 20261130} <= set(activos.index)
    assert set(activos.index) <= {20261029, 20261030, 20261102, 20261126, 20261127, 20261130}


def test_familias_corren_sin_cme_o_informan_el_error():
    S = FE.series_patas(fuentes(), FE.INICIO, HASTA, carteras={2026: CARTERA})
    assert set(S) == set(FE.PATAS)
    for k in ("FAM_GLOBAL_DUAL_MOM", "FAM_CREDITO_FTQ_ROTACION", "FAM_BONOS_METALES_MOM_ACTIVO"):
        assert not isinstance(S[k], str), S[k]
        assert int(S[k].index.min()) >= FE.INICIO


def test_vigilancia_estados():
    cal = dict(sigma_diaria=0.01, cota=8.0, dd_corte=-60.0, mu_util=0.30 / np.sqrt(252))
    rng = np.random.default_rng(0)
    idx = np.arange(20261001, 20261001 + 3000)
    assert FE.vigilar_pata(pd.Series(rng.normal(0.004, 0.01, 3000), index=idx), cal)["estado"] == "EDGE"
    assert FE.vigilar_pata(pd.Series(rng.normal(-0.002, 0.01, 3000), index=idx), cal)["estado"] == "SUSPENDER_FUTILIDAD"
    r = FE.vigilar_pata(pd.Series([0.001, 0.5], index=idx[:2]), cal)
    assert r["estado"] == "LIMITE_VIOLADO" and "valor" not in r
    assert FE.vigilar_pata(pd.Series(rng.normal(0.0, 0.01, 20), index=idx[:20]), cal)["estado"] == "SIN_DECIDIR"


def test_calibracion_solo_desarrollo():
    c = FE.calibrar_serie(pd.Series(np.random.default_rng(1).normal(0, 0.01, 2000)))
    assert c["cota"] >= FE.COTA_MIN and c["dd_corte"] < 0 and c["mu_util"] == pytest.approx(0.30 / np.sqrt(252), rel=1e-4)
    from edgelab.holdout import a5_bloque
    assert a5_bloque(20260915) not in ("DESC", "REP")        # septiembre de 2026 es HOLDOUT A5: no entra en la calibración


def _cache_de(piezas, ruido=0.0):
    ids = sorted(piezas)
    f = np.asarray(DEV.strftime("%Y%m%d"), dtype=np.int64)
    from edgelab.metasimu.datos_v2 import mascara_dr_fechas_v2
    dr = mascara_dr_fechas_v2(f)
    irx = fuentes().dev_irx()
    rf = FE.rf_diaria(irx, f)
    # r1 = x + p·rf con p = 0: el caché guarda r1 y p_daily; acá p = 0 y r1 = x
    R1 = np.column_stack([piezas[k].reindex(f).fillna(0.0).to_numpy() + ruido for k in ids])
    z = {"r1": R1.astype(np.float64), "p_daily": np.zeros_like(R1)}
    cat = pd.DataFrame({"strat_id": ids})
    return lambda: (cat, z, f, dr, None), (lambda ff: rf * 0 if False else FE.rf_diaria(irx, ff))


def test_paridad_y_correr_de_punta_a_punta(tmp_path, monkeypatch):
    F = fuentes()
    piezas = {}
    FE.pata_motor(F, {2026: CARTERA}, FE.INICIO, HASTA, piezas)
    cache_ok, rf_fn = _cache_de(piezas)
    assert FE.paridad_motor(piezas, cache_ok, lambda ff: np.zeros(len(ff)))["estado"] == "OK"
    cache_mal, _ = _cache_de(piezas, ruido=1e-3)
    assert FE.paridad_motor(piezas, cache_mal, lambda ff: np.zeros(len(ff)))["estado"] == "FALLA"
    monkeypatch.setattr(FE, "carteras_motor", lambda: {2026: CARTERA})
    cal = {"patas": {k: dict(sigma_diaria=0.01, cota=8.0, dd_corte=-60.0, mu_util=0.0189) for k in FE.PATAS}}
    out = FE.correr(HASTA, espejo=None, F=F, calib=cal, escribir=False, exigir=False, cache=cache_mal)
    assert out["resultado"]["MOTOR_V3C"]["estado"] == "PARIDAD_FALLA"
    assert out["resultado"]["TESOROS_FIN_MES_LARGO"]["estado"] in ("SIN_DECIDIR", "EDGE", "SUSPENDER_FUTILIDAD", "SUSPENDER_DRAWDOWN")


def test_correr_exige_preregistro_contado(tmp_path, monkeypatch):
    import registro_global as RG
    vacio = tmp_path / "TRIAL_REGISTRY_GLOBAL.jsonl"
    vacio.write_text("", encoding="utf-8")
    monkeypatch.setattr(RG, "GLOBAL", vacio)      # el pre-registro real ya está contado: se prueba contra un registro vacío
    with pytest.raises(SystemExit, match="K51"):
        FE.correr(HASTA, espejo=None, F=fuentes(), calib={"patas": {}}, escribir=False)


def test_ohlc_incoherente_se_cuenta_y_no_cambia_ninguna_pata(monkeypatch):
    """Decisión del chequeo de ingesta: el OHLC incoherente del FX de Yahoo se informa, no se corrige, porque ninguna pata medida usa o/h/l."""
    d = pd.DataFrame({"o": [1.0, 1.0, 1.0, np.nan], "h": [1.1, 0.9, 1.1, 1.0], "l": [0.9, 0.9, 1.05, 1.0], "c": [1.0, 1.0, 1.0, 1.0]})
    assert FD.ohlc_incoherente(d) == 2
    assert FD.ohlc_incoherente(pd.DataFrame({"fecha": [1]})) == 0
    base = fuentes()

    def roto(s):
        fw = base.forward(s)
        if s == "IRX":
            return fw
        fw = fw.copy()
        fw["h"] = fw["c"] * 0.5            # máximo por debajo del cierre todos los días
        fw["l"] = fw["c"] * 2.0
        fw["o"] = fw["c"] * 3.0
        return fw

    F2 = FE.Fuentes(base.dev_motor, base.dev_fabrica, base.dev_irx, base.dev_cboe, roto)
    A = FE.series_patas(base, FE.INICIO, HASTA, carteras={2026: CARTERA})
    B = FE.series_patas(F2, FE.INICIO, HASTA, carteras={2026: CARTERA})
    for k in FE.PATAS:
        if isinstance(A[k], str):
            continue
        pd.testing.assert_series_equal(A[k], B[k], check_names=False)
    monkeypatch.setattr(FE, "carteras_motor", lambda: {2026: CARTERA})
    cal = {"patas": {k: dict(sigma_diaria=0.01, cota=8.0, dd_corte=-60.0, mu_util=0.0189) for k in FE.PATAS}}
    out = FE.correr(HASTA, espejo=None, F=F2, calib=cal, escribir=False, exigir=False, cache=lambda: (_ for _ in ()).throw(RuntimeError()))
    assert out["ohlc_incoherente_forward"]["SPY"] > 0 and "IRX" not in out["ohlc_incoherente_forward"]


def test_reversion_indices_sin_mirar_adelante_y_plana_el_fin_de_semana():
    """Pata de la hipótesis aparte (F-CONNORS-INDICES-SQX): la posición de un día no depende de cierres posteriores y nunca cruza un
    fin de semana."""
    c = _precio("SPY", deriva=0.0).iloc[:900]
    d = pd.to_datetime(c.index)
    sem = d.isocalendar().year.to_numpy() * 100 + d.isocalendar().week.to_numpy()
    ult = np.r_[sem[1:] != sem[:-1], True]
    for var in ("DOBLE7", "RSI2"):
        p = FE.senal_reversion(c, var, ult)
        assert set(np.unique(p)) <= {0.0, 1.0} and p.sum() > 0
        assert not p[ult].any()                    # al cierre del último día de la semana siempre plano
        c2 = c.copy()
        c2.iloc[600:] *= 1.7                       # cambiar el futuro no cambia el pasado
        assert np.array_equal(FE.senal_reversion(c2, var, ult)[:600], p[:600])
    F = fuentes()
    s = FE.pata_reversion_indices(F, FE.INICIO, HASTA)
    assert s.index.min() >= FE.INICIO and s.index.max() <= HASTA and np.isfinite(s).all()
    dev = FE.pata_reversion_indices(F, 20120101, FE.INICIO - 1)
    assert (dev != 0).mean() > 0.05                # opera en desarrollo


def test_pata_de_otro_preregistro_no_se_calcula_si_no_esta_contado(monkeypatch):
    import registro_global as RG
    monkeypatch.setattr(RG, "exigir_contada", lambda pre: (_ for _ in ()).throw(SystemExit("K51")) if pre == FE.PRE_IDX else None)
    monkeypatch.setattr(FE, "carteras_motor", lambda: {2026: CARTERA})
    llamadas = []
    orig = FE.pata_reversion_indices
    monkeypatch.setattr(FE, "pata_reversion_indices", lambda *a: llamadas.append(1) or orig(*a))
    cal = {"patas": {k: dict(sigma_diaria=0.01, cota=8.0, dd_corte=-60.0, mu_util=0.0189) for k in FE.PATAS}}
    out = FE.correr(HASTA, espejo=None, F=fuentes(), calib=cal, escribir=False, exigir=True,
                    cache=lambda: (_ for _ in ()).throw(RuntimeError()))
    assert out["resultado"]["IDX_REVERSION_CORTA"]["estado"] == "NO_REGISTRADA" and not llamadas
    assert out["resultado"]["TESOROS_FIN_MES_LARGO"]["estado"] != "NO_REGISTRADA"
