"""La vara de las ideas con motivo y el lector de posiciones de la CFTC."""
import numpy as np
import pandas as pd
import pytest

from edgelab.sdk import causa as K, cot


def _ops(ventaja: float, n: int = 1200, semilla: int = 7) -> pd.DataFrame:
    g = np.random.default_rng(semilla); c = g.integers(0, 2, n); f = 20120000 + 10000 * (np.arange(n) * 12 // n) + 101 + np.arange(n) % 28
    return pd.DataFrame(dict(fecha=f, clase=c, bruto=g.normal(0, .3, n) + ventaja * c, costo=.02, u=30., tam=g.random(n)))


def test_p_causa_ve_la_causa_y_no_la_inventa():
    az = np.random.default_rng(1); assert np.median([K.p_causa(_ops(.08, 600, k), az, 200) for k in range(15)]) < .02
    falsas = np.mean([K.p_causa(_ops(0., 400, k), az, 200) < .05 for k in range(120)]); assert .01 <= falsas <= .11          # sin ventaja tiene que avisar cerca de 5 de cada 100 veces


def test_k78_p_causa_con_tamanos_iguales_ve_la_causa():
    """Casos arriba y controles abajo en la tabla, todos con el mismo tamaño: así la arma `con_control`."""
    x = _ops(.08, 600).sort_values("clase", ascending=False, kind="stable"); x["tam"] = 1.; assert K.p_causa(x, np.random.default_rng(1), 400) < .02


def test_p_causa_no_confunde_la_causa_con_el_anio():
    """La causa sólo aparece en años buenos: a igual año no separa nada."""
    x = _ops(0.); y = x.fecha // 10000; x["bruto"] += .2 * (y >= 2018); g = np.random.default_rng(3); x["clase"] = (g.random(len(x)) < np.where(y >= 2018, .8, .2)).astype(int)
    d = x.groupby("clase").bruto.mean(); assert d[1] - d[0] > .08; assert K.p_causa(x, np.random.default_rng(1), 600) > .05


def test_tope_azar_sube_con_la_cantidad_de_ideas():
    g = np.random.default_rng(2); L = [g.normal(0, 1, 200) for _ in range(10)]; a, b = (K.tope_azar(L[:k], np.random.default_rng(1), 1500) for k in (1, 10)); assert 1.4 < a < 1.9 < 2.2 < b < 3.0


def test_alcanza_no_deja_medir_lo_que_casi_no_opera(monkeypatch):
    monkeypatch.setattr(K.EC, "movimiento", lambda *_: (166., 2.88)); s = np.array([y * 10000 + m * 100 + d for y in range(2020, 2026) for m in range(1, 13) for d in range(1, 22)])
    poco, mucho = K.alcanza(s[::90], s, "RTY", "10:01-15:55"), K.alcanza(s[::3], s, "RTY", "10:01-15:55"); assert poco["dias_mes"] < .3 < 6 < mucho["dias_mes"]; assert poco["pide_usd"] > mucho["pide_usd"]; assert poco["veredicto"] == "EN VANO" != mucho["veredicto"]; assert K.alcanza([], s, "RTY", "10:01-15:55")["veredicto"] == "EN VANO"


def test_cot_fechas_mezcladas_y_sin_adelantar_el_informe():
    """Los archivos de la CFTC traen la fecha en tres formatos; leerlos con uno solo rompía o corría el informe."""
    f = cot._fecha(pd.Series(["2013-01-08", "1/8/2013 ", "1/8/2013 12:00:00 AM"])); assert (f == pd.Timestamp("2013-01-08")).all()
    x = pd.Series([1., 2.], pd.to_datetime(["2022-09-13", "2018-12-24"])); r = cot.publica_desde(x); assert list(r.index) == [pd.Timestamp("2022-09-18")]          # martes -> domingo; el atrasado por cierre del gobierno no se usa


def test_cot_sin_datos_dice_como_bajarlos(monkeypatch, tmp_path):
    monkeypatch.setattr(cot, "PUBLICO", tmp_path); monkeypatch.setattr(cot.json, "loads", lambda _: dict(datasets=[dict(id="cot_cftc_publico", ruta=str(tmp_path / "no"))]))
    with pytest.raises(FileNotFoundError, match="edgelab.sdk.cot"): cot.carpeta()


def test_p_corrida_no_se_deja_enganar_por_una_causa_lenta():
    """Con causa y ganancia lentas e independientes, repartir al azar da falsas alarmas; correr la serie no."""
    corrida = simple = 0
    for s in range(60):
        az = np.random.default_rng(s); n = 300; w, g = (np.repeat(az.random(n // 15), 15) for _ in range(2)); k = np.arange(n); mide = lambda v: g[v > .5].mean() - g[v <= .5].mean() if 0 < (v > .5).sum() < n else np.nan
        o, p = K.p_corrida(w, k, mide); corrida += p <= .05; simple += np.mean([mide(az.permutation(w)) >= o for _ in range(200)]) <= .05
    assert corrida <= 8 and simple >= 12


def test_p_corrida_ve_una_causa_de_verdad():
    az = np.random.default_rng(3); w = np.repeat(az.random(40), 10); g = w + az.normal(0, .3, 400); assert K.p_corrida(w, np.arange(400), lambda v: np.corrcoef(v, g)[0, 1])[1] < .02


def test_lados_barajados_ve_la_ventaja_no_inventa_y_rechaza_vacios():
    az = np.random.default_rng(4); d = az.normal(.0, 1., 400); g = np.repeat(np.arange(4), 100); azar = np.where(az.random(400) < .5, 1., -1.); sabe = np.where(az.random(400) < .7, np.sign(d), -np.sign(d))
    assert K.lados_barajados(sabe, sabe * d, -sabe * d, g, az, n=400)[1] < .01 < .05 < K.lados_barajados(azar, azar * d, -azar * d, g, az, n=400)[1]
    otro = -sabe * d; otro[7] = np.nan
    with pytest.raises(ValueError, match="algún lado"): K.lados_barajados(sabe, sabe * d, otro, g, az, n=10)


def test_pruebas_distintas_no_cuenta_dos_veces_lo_mismo():
    az = np.random.default_rng(5); x = az.normal(0, 1, (500, 9)); comun = az.normal(0, 1, (500, 1)); assert K.pruebas_distintas(pd.DataFrame(x)) > 7 and K.pruebas_distintas(pd.DataFrame(comun + .2 * x)) < 1.3
