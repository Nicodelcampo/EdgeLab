"""Sinapsis: mide en bruto, no mira el futuro, encuentra una conexión plantada y rechaza el ruido."""
import numpy as np
import pandas as pd

from edgelab.sinapsis import memoria as ME, neuronas as NE, red as RE


def _mundo(efecto: float, semilla: int = 0) -> tuple[ME.Memoria, np.ndarray]:
    rng = np.random.default_rng(semilla); d = pd.bdate_range("2008-01-01", "2023-12-29"); ses = d.strftime("%Y%m%d").astype(int).to_numpy(); Z = np.repeat((rng.random((len(ses) // 5 + 1, 24)) < .25).astype(float), 5, 0)[:len(ses)]
    w = np.zeros(24); w[:4] = efecto; Y = (rng.normal(size=(48, len(ses))) + (Z @ w)[None] + .03).astype(np.float32); Y[rng.random(Y.shape) < .4] = np.nan
    a = lambda f: np.array([f(i) for i in range(48)]); return ME.Memoria(Y, ses, a(lambda i: f"c{i // 6}"), a(lambda i: f"r{i % 6}"), a(lambda i: "ES"), a(lambda i: "INDICES")), Z


def test_encuentra_lo_plantado_y_rechaza_el_ruido():
    M, Z = _mundo(.25); x = RE.examen(M, Z, 6, 2); assert x["aprueba"] and x["mezcla"]["correlacion"] > x["propia"]["correlacion"]
    c = RE.examen_clima(M, Z, 6, 2); assert c["aprueba"] and c["bueno"] > c["malo"]
    M, Z = _mundo(0.); x = RE.examen(M, Z, 6, 2); assert abs(x["mezcla"]["correlacion"]) < .05 and abs(x["resumida"]["correlacion"]) < .06


def test_la_prediccion_no_toca_los_dias_de_prueba():
    M, Z = _mundo(.25); m = M.ses // 10000 < 2016; a = RE.predecir(M, Z, m); Y = M.Y.copy(); Y[:, ~m] = 99.; X = Z.copy(); X[~m] = 1 - X[~m]
    b = RE.predecir(ME.Memoria(Y, M.ses, M.campana, M.regla, M.mercado, M.clase), X, m)
    for k in a: np.testing.assert_array_equal(a[k], b[k])
    z = RE.medir(M.Y[:, m], Z[m]); np.testing.assert_array_equal(RE.clima(z, M.campana, Z, m)[m], RE.clima(z, M.campana, X, m)[m])


def test_aprende_en_bruto():
    d = pd.DataFrame(dict(bruto=[1., -1.], costo=[.1, .1], R=[.9, -1.1])); assert ME.en_bruto(d, "NQ").tolist() == [1., -1.]
    assert ME.en_bruto(pd.DataFrame(dict(R=[.9, -1.1])), "NQ") is None          # sólo neto: no entra
    from edgelab import costos
    c = costos.friccion_rt_puntos("NQ"); assert np.isclose(ME.en_bruto(pd.DataFrame(dict(neto=[10 - c], riesgo=[5.])), "NQ")[0], 2.)


def test_no_entra_nada_fuera_de_desc(tmp_path):
    from edgelab.holdout import a5_bloque
    p = tmp_path / "research" / "x_20260101" / "OPS_ES.csv"; p.parent.mkdir(parents=True); d = pd.bdate_range("2006-01-02", "2026-12-20").strftime("%Y%m%d").astype(int); pd.DataFrame(dict(fecha=d, bruto=np.random.default_rng(0).normal(size=len(d)), R=0.)).to_csv(p, index=False)
    (q, s), = ME.leer(str(p)); assert q["mercado"] == "ES" and s.index.max() < 20261001 and all(a5_bloque(int(i)) == "DESC" for i in s.index)


def test_puesto_solo_mira_atras():
    x = pd.Series(np.random.default_rng(1).normal(size=400)); y = x.copy(); y[300:] = 50.; pd.testing.assert_series_equal(NE.puesto(x)[:300], NE.puesto(y)[:300])


def test_sabe_de_la_familia_plantada_y_examina_aparte_las_de_afuera():
    M, Z = _mundo(.25); af = np.arange(48) >= 42; x = RE.examen(M, Z, 6, 2, af, ["si"] * 4 + ["no"] * 20); assert x["familias"]["si"]["correlacion"] > .2 and "curadas" in x and x["resumida"]["correlacion"] > x["mezcla"]["correlacion"]


def test_el_motivo_de_cierre_no_separa_reglas():
    """`salida` es cómo terminó la operación: agrupar por ella elige con el resultado en la mano."""
    assert "salida" not in ME.REGLA
