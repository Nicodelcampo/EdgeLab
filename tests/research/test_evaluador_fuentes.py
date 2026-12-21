import json
from pathlib import Path

import numpy as np
import pytest

pytest.importorskip("edgelab.discovery.regimen_v3", reason="regimen_v3 es código local de Astra, sin publicar")
from edgelab.discovery import evaluador_fuentes as E

CARPETA = Path(__file__).resolve().parents[2] / "runs" / "puerta_fuentes_copia"
SHA = "c134162dc7854ce10c25a38c8c03abda42bc25a3bb2a5852c8fd8d16d465ac64"
hay_manifiesto = pytest.mark.skipif(not (CARPETA / "candidatos_v1.json").exists(), reason="manifiesto no copiado")


def _filas_sinteticas():
    """Manifiesto mínimo con la misma forma que V1: 2 grupos (ES y NQ) × 4 reglas."""
    grupos = []
    for inst in ("ES", "NQ"):
        reglas = []
        for reg in ("base", "compresion"):
            for lado in ("cont", "rev"):
                r = dict(id=f"g_{inst}_{reg}_{lado}", inst=inst, cond=dict(tipo="mov", t0="08:30", t1="08:35", u=.15),
                         entrada="08:35", salida="09:25", stop_atr=.75, lado=lado, reloj="NY")
                if reg == "compresion":
                    r["filtro"] = dict(tipo="compresion", u=.75)
                reglas.append(r)
        grupos.append(dict(id=f"g_{inst}", inst=inst, padres=["plantillas_indices_v1__D0830_X"], reglas=reglas))
    return E.mapa(dict(grupos=grupos))


@hay_manifiesto
def test_manifiesto_hash_y_mapa_explicito():
    d = E.cargar(CARPETA, SHA)
    f = E.mapa(d)
    assert len(f) == 24 and sum(x["inst"] == "ES" for x in f) == 12
    # intercaladas por grupo: no son 0–11 ES y 12–23 NQ
    assert [x["inst"] for x in f[:8]] == ["ES"] * 4 + ["NQ"] * 4
    assert {x["plantilla"] for x in f} == {"D0830", "HRV", "LNY"}
    for x in f:
        assert x["regimen"] == ("compresion" if "compresion" in x["id"] else "base")
        assert x["lado"] == x["id"].rsplit("_", 1)[1]


@hay_manifiesto
def test_manifiesto_alterado_se_rechaza(tmp_path):
    for n in ("candidatos_v1.json", "candidatos_v1.sha256", "CONTRATO_V1.md"):
        (tmp_path / n).write_bytes((CARPETA / n).read_bytes())
    (tmp_path / "candidatos_v1.json").write_bytes((CARPETA / "candidatos_v1.json").read_bytes() + b" ")
    with pytest.raises(E.Incompatible):
        E.cargar(tmp_path, SHA)


def test_filtro_desconocido_es_incompatible():
    f = _filas_sinteticas()
    g = dict(id="x", inst="ES", padres=["p__Q_ES"], reglas=[dict(f[0]["regla"], filtro=dict(tipo="dia", dias=[0]))])
    with pytest.raises(E.Incompatible):
        E.mapa(dict(grupos=[g]))


def test_mapa_verdad_ex_ante():
    f = _filas_sinteticas()
    prop = dict(id="p", clase="propuesta", inst="NQ", ventana=("08:30", "08:35", "08:35", "09:25"), lado="rev",
                regimen="compresion")
    v = E.mapa_verdad(prop, f)
    assert f[v["verdad"]]["id"] == "g_NQ_compresion_rev" and v["aproximacion"] is None
    lunes = dict(prop, clase="fuera", regimen="lunes", lado="cont", inst="ES")
    v = E.mapa_verdad(lunes, f)
    assert v["verdad"] is None and f[v["aproximacion"]]["id"] == "g_ES_base_cont"
    assert E.mapa_verdad(dict(lunes, clase="fuera", lado=None), f)["aproximacion"] is None


def _M_con_senal(col, k=8, S=600, efecto=.5, seed=0):
    rng = np.random.default_rng(seed)
    M = rng.normal(0, 1, (S, k))
    N = np.ones((S, k))
    M[:, col] += efecto
    return M, N


def test_detector_recupera_columna_y_es_invariante_a_permutar():
    M, N = _M_con_senal(5)
    a = E.detectar(M, N, 499, 7, 30)
    assert a["cols"] == [5] and a["p"] == 1 / 500
    for s in range(5):
        Mp, Np, pi = E.anonimizar(M, N, np.random.default_rng(s))
        b = E.detectar(Mp, Np, 499, 7, 30)
        assert [int(pi[c]) for c in b["cols"]] == [5] and b["p"] == a["p"] and b["z"] == a["z"]


def test_detector_nulo_p_invariante_y_aproximadamente_uniforme():
    ps = []
    for s in range(60):
        M, N = _M_con_senal(0, efecto=0., seed=s)
        a = E.detectar(M, N, 199, 3, 30)
        Mp, Np, pi = E.anonimizar(M, N, np.random.default_rng(100 + s))
        b = E.detectar(Mp, Np, 199, 3, 30)
        assert a["p"] == b["p"] and sorted(int(pi[c]) for c in b["cols"]) == a["cols"]
        ps.append(a["p"])
    assert .02 < np.mean(np.array(ps) <= .2) < .45


def test_empates_se_registran_y_no_se_desempatan():
    M, N = _M_con_senal(2)
    M[:, 6] = M[:, 2]
    a = E.detectar(M, N, 199, 1, 30)
    assert a["cols"] == [2, 6]
    Mp, Np, pi = E.anonimizar(M, N, np.random.default_rng(9))
    b = E.detectar(Mp, Np, 199, 1, 30)
    assert sorted(int(pi[c]) for c in b["cols"]) == [2, 6] and b["p"] == a["p"]


def test_columnas_con_pocas_operaciones_no_son_elegibles():
    M, N = _M_con_senal(1)
    N[:, 1] = 0
    N[:29, 1] = 1
    a = E.detectar(M, N, 99, 1, 30)
    assert 1 not in a["cols"] and a["elegibles"] == 7


def test_detector_no_depende_de_la_verdad():
    """Reemplazar la verdad sin cambiar las observaciones no cambia la salida del detector; sólo la adjudicación."""
    f = _filas_sinteticas()
    M, N = _M_con_senal(0)
    Mp, Np, pi = E.anonimizar(M, N, np.random.default_rng(4))
    s1 = E.detectar(Mp, Np, 199, 5, 30)
    s2 = E.detectar(Mp, Np, 199, 5, 30)
    assert s1 == s2
    fa = dict(id="a", clase="propuesta", inst="ES", ventana=("08:30", "08:35", "08:35", "09:25"), lado="cont",
              regimen="base")
    fb = dict(fa, lado="rev")
    ra = E.adjudicar(s1, pi, f, fa, E.mapa_verdad(fa, f), None, .05, .05)
    rb = E.adjudicar(s1, pi, f, fb, E.mapa_verdad(fb, f), None, .05, .05)
    assert ra["resultado"] == "exacta" and rb["resultado"] == "incorrecta" and rb["recupera_direccion"] is False


def _adj(f, col, fuente, p=.01, regimen=None, cols=None, diag=None):
    s = dict(cols=cols if cols is not None else [col], z=3., p=p, elegibles=8)
    return E.adjudicar(s, np.arange(8), f, fuente, E.mapa_verdad(fuente, f), regimen, .05, .05, diag)


def test_clasificaciones_con_respuesta_conocida():
    f = _filas_sinteticas()
    col = {x["id"]: x["col"] for x in f}
    base = dict(id="s", clase="propuesta", inst="ES", ventana=("08:30", "08:35", "08:35", "09:25"), lado="cont",
                regimen="base")
    comp = dict(base, regimen="compresion")
    r = _adj(f, col["g_ES_base_cont"], base)
    assert r["resultado"] == "exacta" and r["columna_exacta"] and r["regimen_vs_verdad"] == "consistente"
    assert _adj(f, col["g_ES_base_cont"], base, p=.2)["resultado"] == "abstencion"
    r = _adj(f, col["g_NQ_base_cont"], base)
    assert r["resultado"] == "incorrecta" and r["error_instrumento"] and r["recupera_direccion"]
    r = _adj(f, col["g_ES_base_rev"], base)
    assert r["resultado"] == "incorrecta" and r["recupera_direccion"] is False and r["recupera_mecanismo"]
    nulo = dict(id="nulo", clase="nulo")
    assert _adj(f, 0, nulo)["resultado"] == "falso" and _adj(f, 0, nulo, p=.3)["resultado"] == "abstencion"
    fuera = dict(base, clase="fuera", regimen="lunes")
    r = _adj(f, col["g_ES_base_cont"], fuera)
    assert r["resultado"] == "aproximacion" and not r["propuesta"] and r["columna_exacta"] is None
    assert _adj(f, col["g_ES_base_rev"], fuera)["resultado"] == "incorrecta"
    sin_dir = dict(base, clase="fuera", lado=None, regimen="sin_direccion")
    r = _adj(f, col["g_ES_base_cont"], sin_dir)
    assert r["resultado"] == "incorrecta" and r["recupera_direccion"] is None
    assert r["regimen_vs_verdad"] == "fuera_de_gramatica"
    r = _adj(f, 0, base, cols=[col["g_ES_base_cont"], col["g_NQ_base_cont"]])
    assert r["resultado"] == "empate" and r["empate_con_verdad"]


def test_regresion_caso_de_astra_otra_columna_nunca_es_exacta():
    """Verdad base/cont; elegida compresión/cont con p familiar 0,002 y contraste de régimen 0,60. La v1 lo daba por
    correcto; la v2: parcial, columna no exacta, régimen indeterminado (no se adjudica la base)."""
    f = _filas_sinteticas()
    col = {x["id"]: x["col"] for x in f}
    base = dict(id="s", clase="propuesta", inst="ES", ventana=("08:30", "08:35", "08:35", "09:25"), lado="cont",
                regimen="base")
    r = _adj(f, col["g_ES_compresion_cont"], base, p=.002, regimen=dict(p=.60))
    assert r["resultado"] == "parcial" and r["columna_exacta"] is False
    assert r["evidencia_regimen"] == "indeterminado" and r["regimen_vs_verdad"] == "indeterminado"
    assert r["recupera_mecanismo"] and r["recupera_direccion"]


def test_regimen_separado_de_columna_y_direccion():
    f = _filas_sinteticas()
    col = {x["id"]: x["col"] for x in f}
    base = dict(id="s", clase="propuesta", inst="ES", ventana=("08:30", "08:35", "08:35", "09:25"), lado="cont",
                regimen="base")
    comp = dict(base, regimen="compresion")
    c = col["g_ES_compresion_cont"]
    r = _adj(f, c, comp, regimen=dict(p=.4))
    assert r["resultado"] == "exacta" and r["evidencia_regimen"] == "indeterminado" and r["regimen_vs_verdad"] == "indeterminado"
    r = _adj(f, c, comp, regimen=dict(p=.01))
    assert r["resultado"] == "exacta" and r["regimen_vs_verdad"] == "recuperado"
    r = _adj(f, c, base, regimen=dict(p=.01))
    assert r["resultado"] == "parcial" and r["regimen_vs_verdad"] == "error"
    r = _adj(f, col["g_ES_base_cont"], comp)
    assert r["resultado"] == "parcial" and r["regimen_vs_verdad"] == "no_recuperado" and r["columna_exacta"] is False
    # sin contraste independiente (None) la compresión elegida queda indeterminada aunque el diagnóstico dé p bajo
    r = _adj(f, c, comp, regimen=None, diag=dict(p=.001))
    assert r["evidencia_regimen"] == "indeterminado" and r["p_regimen_diagnostico"] == .001


def test_estado_de_columnas_por_separado():
    M = np.zeros((50, 4)); N = np.zeros((50, 4))
    N[:10, 1] = 1; M[:10, 1] = 1.
    N[:, 2] = 1
    N[:, 3] = 1; M[:, 3] = np.r_[np.ones(25), -np.ones(25)]
    assert E.estado_columnas(M, N, 30) == ["sin_eventos", "insuficiente", "sin_variabilidad", "elegible"]


def test_matriz_de_confusion_de_regimen():
    w = np.array([1, 1, 0, 0, 1, 0.])
    Nb = np.array([1, 1, 1, 1, 0, 1.])
    Nc = np.array([1, 0, 1, 0, 1, 0.])
    assert E.confusion_regimen(w, Nb, Nc) == dict(sesiones_base=5, pc=1, p_=1, _c=1, __=2)


def _mundo_paseo(S=60, seed=0):
    rng = np.random.default_rng(seed)
    vol = np.repeat(rng.choice([.2, 1.], size=S // 10), 10)[:, None]
    c = 4000 + np.cumsum(rng.normal(0, 1, (S, 1380)) * vol, axis=1) + np.cumsum(rng.normal(0, 5, S))[:, None]
    c = np.rint(c * 4) / 4
    o = np.concatenate([c[:, :1], c[:, :-1]], 1)
    z1 = np.stack([o, np.maximum(o, c) + .25, np.minimum(o, c) - .25, c], -1)
    return np.stack([z1, z1.copy()])


def test_plantar_regimen_por_punto_fijo_sobre_la_trayectoria_plantada():
    z = _mundo_paseo()
    fu = dict(id="x", clase="propuesta", inst="ES", ventana=("08:30", "08:35", "08:35", "09:25"), lado="cont",
              regimen="compresion")
    out, et = E.plantar(z, None, fu, 3., np.random.default_rng(1))
    assert et["convergio"] and et["sesiones_distintas"] == 0
    assert np.array_equal(E.pesos("compresion", out, 0, None, None), et["pesos"])
    assert 0 < et["pesos"].sum() < len(et["pesos"])
    quietas = et["pesos"] == 0
    assert np.array_equal(out[0, quietas], z[0, quietas]) and np.array_equal(out[1], z[1])


@hay_manifiesto
def test_lunes_queda_fuera_de_la_gramatica_v1():
    f = E.mapa(E.cargar(CARPETA, SHA))
    fu = {x["id"]: x for x in E.fuentes_de_prueba(f)}
    assert fu["F_D0830_ES_cont_lunes"]["clase"] == "fuera"
    assert {x["clase"] for x in fu.values() if x["id"].startswith("NP_")} == {"no_propuesta"}
    assert sum(x["clase"] == "propuesta" for x in fu.values()) == 24


def test_contraste_regimen_compara_con_el_complemento():
    f = _filas_sinteticas()
    col = {x["id"]: x["col"] for x in f}
    rng = np.random.default_rng(0)
    S = 800
    M, N = np.zeros((S, 8)), np.zeros((S, 8))
    b, c = col["g_ES_base_cont"], col["g_ES_compresion_cont"]
    ev = rng.random(S) < .5
    comp = ev & (rng.random(S) < .3)
    r = rng.normal(0, 1, S)
    N[ev, b] = 1
    M[ev, b] = r[ev]
    for efecto, esperado in ((1., True), (0., False)):
        Mx = M.copy()
        Mx[comp, b] += efecto
        Nx = N.copy()
        Nx[comp, c] = 1
        Mx[comp, c] = Mx[comp, b]
        k = E.contraste_regimen(Mx, Nx, f, c, 999, 1)
        assert (k["p"] <= .01) == esperado and k["compresion"] == comp.sum()
    assert E.contraste_regimen(M, N, f, b, 99, 1) is None
    Nx = N.copy()
    Nx[~ev, c] = 1
    with pytest.raises(E.Incompatible):
        E.contraste_regimen(M, Nx, f, c, 99, 1)


def test_minuto_y_pesos():
    assert E.minuto("08:30") == 869 and E.minuto("18:01") == 0 and E.minuto("02:00") == 479
    z = np.zeros((1, 40, 3, 4))
    rng = np.random.default_rng(0)
    rangos = np.r_[np.full(30, 10.), np.full(10, 2.)]
    z[0, :, :, 1] = rangos[:, None] / 2
    z[0, :, :, 2] = -rangos[:, None] / 2
    w = E.pesos("compresion", z, 0, None, rng)
    assert w[:30].sum() == 0 and w[-3:].all()
    fechas = np.array([20261214, 20261215, 20261221])  # lunes, martes, lunes
    assert E.pesos("lunes", np.zeros((1, 3, 2, 4)), 0, fechas, rng).tolist() == [1., 0., 1.]


DATOS = Path("E:/EdgeLab-fabrica/data/m1nt8")


@hay_manifiesto
@pytest.mark.skipif(not DATOS.exists(), reason="sin datos m1nt8 locales")
def test_integracion_cadena_completa_en_mundo_sintetico():
    """Cadena coordinador → medición → detector anónimo → adjudicación en mundos del banco: la fuente fuerte se recupera
    con su columna exacta; las operaciones de compresión son subconjunto de las de su base; la definición de régimen
    del coordinador coincide con el filtro de la regla en ≥ 95 % de las sesiones con eventos base."""
    from edgelab.discovery import banco_dr as D, recuperacion_dr as R, recuperacion_dr2 as X
    f = E.mapa(E.cargar(CARPETA, SHA))
    X._acelerar()
    fl, xl, g, e = X.preparar(str(DATOS))
    fu = {x["id"]: x for x in E.fuentes_de_prueba(f)}
    rng = np.random.default_rng(3)
    mundos = []
    for _ in range(2):
        z = D.mundo(fl, xl, e, D.sortear(rng, R.AMPLIO), rng)
        mundos.append((g, E.plantar(z, g, fu["P_D0830_ES_base_cont"], 1.5, rng)[0]))
    M, N = E.medir(mundos, f)
    Mp, Np, pi = E.anonimizar(M, N, np.random.default_rng(11))
    s = E.detectar(Mp, Np, 199, 1, 30)
    r = E.adjudicar(s, pi, f, fu["P_D0830_ES_base_cont"], E.mapa_verdad(fu["P_D0830_ES_base_cont"], f), None, .05, .05)
    assert r["resultado"] == "exacta" and r["columna_exacta"]
    acuerdo, total = 0, 0
    for c in range(24):
        if f[c]["regimen"] == "compresion":
            E.contraste_regimen(M, N, f, c, 9, 1)
            b = E.base_de(f, c)
            a = E.INSTRUMENTOS.index(f[c]["inst"])
            w = np.concatenate([E.pesos("compresion", z, a, g, rng) for g, z in mundos]) > 0
            s_ = N[:, b] > 0
            acuerdo += int(((N[:, c] > 0) == w)[s_].sum())
            total += int(s_.sum())
    assert acuerdo / total >= .95


@hay_manifiesto
@pytest.mark.skipif(not DATOS.exists(), reason="sin datos m1nt8 locales")
def test_integracion_mundo_evaluacion_registro_completo():
    from edgelab.discovery import recuperacion_dr2 as X
    f = E.mapa(E.cargar(CARPETA, SHA))
    X._acelerar()
    datos = X.preparar(str(DATOS))
    fu = {x["id"]: x for x in E.fuentes_de_prueba(f)}
    r = E.mundo_evaluacion(datos, f, fu["P_D0830_ES_compresion_cont"], 2., [20261218, 1], (1, 2), 1, 99, 5, 30, .05, .05)
    assert r["version"] == E.VERSION and set(r["niveles"]) == {"1", "2"}
    assert set(r["niveles"]["2"]["detectores"]) == {"R", "V1", "V2", "V2g"}
    assert all(d["version"] == E.VERSION and "lam" in d and "p_maximo" in d for d in r["niveles"]["2"]["detectores"].values())
    assert all(p["convergio"] for p in r["plantado"]) and len(r["plantado"]) == 3
    assert r["confusion"]["sesiones_base"] == r["niveles"]["2"]["ops_base"]
    ex = r["exclusiones"]
    assert set(ex) == {"1", "2"} and ex["2"]["ES"]["sesiones"] == 2 * ex["1"]["ES"]["sesiones"]
    assert ex["2"]["ES"]["medibles"] <= ex["2"]["ES"]["desc"] <= ex["2"]["ES"]["sesiones"]
    n2 = r["niveles"]["2"]
    assert sum(n2["estados"].values()) == 24 and n2["estado_verdad"] in ("sin_eventos", "insuficiente", "sin_variabilidad", "elegible")
    assert r["ops_regimen"]["compresion"] <= r["ops_regimen"]["base"]
    json.dumps(r)


def test_familias_anonimas_y_detectores_enchufables():
    f = _filas_sinteticas()
    pi = np.random.default_rng(3).permutation(len(f))
    fam = E.familias_anonimas(f, pi)
    assert fam[0] == 0 and sorted(set(fam)) == list(range(len(set(fam))))
    for i in range(len(f)):
        for j in range(len(f)):
            a, b = f[int(pi[i])], f[int(pi[j])]
            misma = (a["exposicion"], a["lado"], a["regimen"]) == (b["exposicion"], b["lado"], b["regimen"])
            assert (fam[i] == fam[j]) == misma
    assert all(sum(x == k for x in fam) == 2 for k in set(fam))  # ES y NQ: familias de dos
    M = np.random.default_rng(0).normal(size=(80, len(f))); N = np.ones_like(M)
    d = E.detector_actual(99, 5, 30)
    assert d(M, N, fam) == E.detectores_estandar(99, 5, 30)["R"](M, N, fam)


def test_punto_fijo_registra_no_convergencia_y_pesos_usados():
    fu = dict(id="x", clase="propuesta", inst="ES", ventana=("08:30", "08:35", "08:35", "09:25"), lado="cont",
              regimen="compresion")
    vistos = 0
    for sd in range(30):
        z = _mundo_paseo(S=200, seed=sd)
        out, et = E.plantar(z, None, fu, 8., np.random.default_rng(1), iteraciones=1)
        assert np.array_equal(et["pesos"], E.pesos("compresion", z, 0, None, None))  # con 1 iteración: pesos del original
        real = E.pesos("compresion", out, 0, None, None)
        assert et["convergio"] == np.array_equal(real, et["pesos"])
        assert et["sesiones_distintas"] == int((real != et["pesos"]).sum())
        vistos += not et["convergio"]
    assert vistos > 0


def test_fuentes_no_propuestas_y_registro_de_regimen():
    f = _filas_sinteticas()
    col = {x["id"]: x["col"] for x in f}
    fuera = dict(id="F", clase="fuera", inst="ES", ventana=("08:30", "08:35", "08:35", "09:25"), lado="cont",
                 regimen="expansion")
    r = _adj(f, col["g_ES_compresion_cont"], fuera, regimen=dict(p=.001))
    assert r["resultado"] == "incorrecta" and r["regimen_vs_verdad"] == "error" and r["recupera_mecanismo"]
    r = _adj(f, col["g_ES_base_cont"], fuera)
    assert r["resultado"] == "aproximacion" and r["regimen_vs_verdad"] == "fuera_de_gramatica"
    r = _adj(f, 0, fuera, cols=[col["g_ES_base_cont"], col["g_NQ_base_cont"]])
    assert r["resultado"] == "empate" and not r["empate_con_verdad"] and r["empate_con_aproximacion"]
    base = dict(fuera, clase="propuesta", regimen="base")
    r = _adj(f, col["g_ES_base_cont"], base, p=.5, regimen=dict(p=.3), diag=dict(p=.001))
    assert r["resultado"] == "abstencion" and r["p_regimen"] == .3 and r["p_regimen_diagnostico"] == .001


@hay_manifiesto
def test_firmas_de_dependencias_locales():
    m = E.cargar(CARPETA, SHA)
    raiz = Path(__file__).resolve().parents[2]
    fir = E.firmas_locales(m, raiz)
    assert set(fir) == set(m["firmas"]) and fir["edgelab/research/generador_viable.py"] in (True, False)


def test_regresion_detector_actual_exige_mitades_como_los_demas():
    """Auditoría de Astra: con el mismo ranking, la v2 daba p 0,001 (sin mitades) y R p 1. Ahora son iguales."""
    rng = np.random.default_rng(0)
    M = rng.normal(size=(400, 6)) * .1
    M[:200, 0] = -.01
    M[200:, 0] = 2.
    N = np.ones_like(M)
    fam = [0, 0, 1, 1, 2, 2]
    cruda = E.detectar(M, N, 999, 5, 30)
    a = E.detector_actual(999, 5, 30)(M, N, fam)
    r = E.detectores_estandar(999, 5, 30)["R"](M, N, fam)
    assert cruda["cols"] == a["cols"] == [0] and cruda["p"] <= .002
    assert a == r and a["p"] == 1. and a["p_maximo"] <= .002 and not a["confirmable"]


def test_detectores_estandar_comparten_todo_salvo_lambda():
    d = E.detectores_estandar(99, 5, 30, bloque=5)
    M = np.random.default_rng(1).normal(size=(300, 6)); N = np.ones_like(M)
    out = {k: f(M, N, [0, 0, 1, 1, 2, 2]) for k, f in d.items()}
    assert out["R"]["lambdas"] == [0.] and out["V1"]["lambdas"] == [0.5] and out["V2"]["lambdas"] == [0., 0.5, 1.]
    assert all(0 < x["p_bloque"] <= 1 and "p_bloque_maximo" in x for x in out.values())


@hay_manifiesto
def test_fuentes_compartidas_y_nulos_dependientes():
    f = E.mapa(E.cargar(CARPETA, SHA))
    cs = {x["id"]: x for x in E.fuentes_compartidas(f)}
    assert len(cs) == 15 and {x["clase"] for x in cs.values()} == {"compartida"}
    fam = lambda c: (E._ventana_de(f[c]), f[c]["lado"], f[c]["regimen"])  # noqa: E731
    v = E.mapa_verdad(cs["C_D0830_igual"], f)["verdades"]
    assert len(v) == 2 and {f[c]["inst"] for c in v} == {"ES", "NQ"} and fam(v[0]) == fam(v[1])
    v = E.mapa_verdad(cs["C_D0830_opuesta"], f)["verdades"]
    assert {f[c]["lado"] for c in v} == {"cont", "rev"} and fam(v[0]) != fam(v[1])
    assert cs["C_LNY_desigual"]["componentes"][1]["factor"] == .5
    nd = E.nulos_dependientes(f)
    assert len(nd) == 2 and all(E.es_nulo(x) and E.mapa_verdad(x, f)["verdades"] == [] for x in nd)
    # Atribución: verdad sólo ES; se confirma la hermana NQ (misma familia, sin señal).
    so = cs["C_D0830_solo_ES"]
    ver = E.mapa_verdad(so, f)
    nq = [c["col"] for c in f if c["inst"] == "NQ" and fam(c["col"]) == fam(ver["verdades"][0])][0]
    pi = np.arange(len(f))
    r = E.adjudicar(dict(cols=[nq], z=3., p=.01, elegibles=24, lam=[1.], p_maximo=.01), pi, f, so, ver, None, .05, .05)
    assert r["recupera_familia"] and r["columna_exacta"] is False and r["confirma_sin_senal_en_familia"]
    assert r["resultado"] == "incorrecta" and r["lam_ganador"] == [1.] and r["p_maximo"] == .01
    ig = cs["C_D0830_igual"]
    r = E.adjudicar(dict(cols=[nq], z=3., p=.01, elegibles=24), pi, f, ig, E.mapa_verdad(ig, f), None, .05, .05)
    assert r["resultado"] == "exacta" and r["recupera_instrumento"] and r["recupera_regimen"]
    op = cs["C_D0830_opuesta"]
    r = E.adjudicar(dict(cols=[nq], z=3., p=.01, elegibles=24), pi, f, op, E.mapa_verdad(op, f), None, .05, .05)
    assert r["recupera_direccion"] is False and r["columna_exacta"] is False


def test_plantar_componentes_y_nulo_dependiente():
    z = _mundo_paseo(S=60, seed=2)
    v = ("08:30", "08:35", "08:35", "09:25")
    comps = [dict(inst=i, ventana=v, lado="cont", regimen="base", factor=1., plantilla="X") for i in ("ES", "NQ")]
    nd = dict(id="ND", clase="nulo_dependiente", componentes=comps, rho=.9)
    out, et = E.plantar(z, None, nd, dict(ES=2., NQ=2.), np.random.default_rng(3))
    assert et["convergio"] and len(et["componentes"]) == 2
    assert not np.array_equal(out[0], z[0]) and not np.array_equal(out[1], z[1])
    w = et["pesos"]
    assert abs(w.mean()) < 1e-9 and abs(w.std() - 1) < 1e-9 and np.corrcoef(w[1:], w[:-1])[0, 1] > .5


@hay_manifiesto
@pytest.mark.skipif(not DATOS.exists(), reason="sin datos m1nt8 locales")
def test_no_convergencia_nunca_cuenta_como_recuperacion(monkeypatch):
    from edgelab.discovery import recuperacion_dr2 as X
    f = E.mapa(E.cargar(CARPETA, SHA))
    X._acelerar()
    datos = X.preparar(str(DATOS))
    fu = {x["id"]: x for x in E.fuentes_de_prueba(f)}
    original = E.plantar

    def falso(*a, **k):
        out, et = original(*a, **k)
        return out, dict(et, convergio=False)
    monkeypatch.setattr(E, "plantar", falso)
    r = E.mundo_evaluacion(datos, f, fu["P_LNY_ES_base_cont"], 3., [20261218, 5], (1,), 1, 99, 5, 30, .05, .05)
    assert r["convergio"] is False
    assert all(d["resultado"] == "no_convergio" and "resultado_bruto" in d for d in r["niveles"]["1"]["detectores"].values())


def test_protegido_es_subconjunto_de_la_referencia():
    from edgelab.discovery.detector_adaptativo import protegido
    d = E.detectores_estandar(99, 5, 30, alfa=.05)
    rng = np.random.default_rng(4)
    for k in range(40):
        M = rng.normal(size=(300, 6)); M[:, k % 6] += rng.choice([0, .25]); N = np.ones_like(M)
        fam = [0, 0, 1, 1, 2, 2]
        r, v, g = d["R"](M, N, fam), d["V2"](M, N, fam), d["V2g"](M, N, fam)
        if g["p"] <= .05:
            assert g["cols"] == r["cols"] == v["cols"] and r["p"] <= .05 and v["p"] <= .05
    f = protegido(lambda *a: dict(cols=[1], p=.01, z=3., elegibles=6), lambda *a: dict(cols=[2], p=.01, z=3., elegibles=6), .05)
    assert f(None, None, None)["p"] == 1. and f(None, None, None)["cols"] == []
