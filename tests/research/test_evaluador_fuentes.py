import json
from pathlib import Path

import numpy as np
import pytest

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
    lunes = dict(prop, clase="no_propuesta", regimen="lunes", lado="cont", inst="ES")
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
    assert ra["resultado"] == "correcta" and rb["resultado"] == "incorrecta" and rb["error_sentido"]


def _adj(f, col, fuente, p=.01, regimen=None, cols=None):
    s = dict(cols=cols if cols is not None else [col], z=3., p=p, elegibles=8)
    return E.adjudicar(s, np.arange(8), f, fuente, E.mapa_verdad(fuente, f), regimen, .05, .05)


def test_clasificaciones_con_respuesta_conocida():
    f = _filas_sinteticas()
    col = {x["id"]: x["col"] for x in f}
    base = dict(id="s", clase="propuesta", inst="ES", ventana=("08:30", "08:35", "08:35", "09:25"), lado="cont",
                regimen="base")
    comp = dict(base, regimen="compresion")
    assert _adj(f, col["g_ES_base_cont"], base)["resultado"] == "correcta"
    assert _adj(f, col["g_ES_base_cont"], base, p=.2)["resultado"] == "abstencion"
    r = _adj(f, col["g_NQ_base_cont"], base)
    assert r["resultado"] == "incorrecta" and r["error_instrumento"] and not r["error_sentido"]
    r = _adj(f, col["g_ES_base_rev"], base)
    assert r["resultado"] == "incorrecta" and r["error_sentido"] and not r["error_instrumento"]
    # verdad en compresión: elegir la columna de compresión sin contraste significativo no recupera el régimen
    r = _adj(f, col["g_ES_compresion_cont"], comp, regimen=dict(p=.4))
    assert r["resultado"] == "correcta_sin_regimen" and r["error_regimen"] and r["columna_exacta"]
    assert _adj(f, col["g_ES_compresion_cont"], comp, regimen=dict(p=.01))["resultado"] == "correcta"
    # verdad en la base: elegir compresión con contraste significativo es error de régimen, no de sentido
    r = _adj(f, col["g_ES_compresion_cont"], base, regimen=dict(p=.01))
    assert r["resultado"] == "correcta_sin_regimen" and r["error_regimen"] and not r["error_sentido"]
    # verdad en compresión y elegir la base: sentido bien, régimen mal
    r = _adj(f, col["g_ES_base_cont"], comp)
    assert r["resultado"] == "correcta_sin_regimen" and not r["error_sentido"]
    nulo = dict(id="nulo", clase="nulo")
    assert _adj(f, 0, nulo)["resultado"] == "falso" and _adj(f, 0, nulo, p=.3)["resultado"] == "abstencion"
    fuera = dict(base, clase="no_propuesta", regimen="lunes")
    r = _adj(f, col["g_ES_base_cont"], fuera)
    assert r["resultado"] == "aproximacion" and not r["propuesta"]
    assert _adj(f, col["g_ES_base_rev"], fuera)["resultado"] == "incorrecta"
    sin_dir = dict(base, clase="fuera", lado=None, regimen="sin_direccion")
    r = _adj(f, col["g_ES_base_cont"], sin_dir)
    assert r["resultado"] == "incorrecta" and r["error_sentido"] is None and r["error_regimen"] is None
    r = _adj(f, 0, base, cols=[col["g_ES_base_cont"], col["g_NQ_base_cont"]])
    assert r["resultado"] == "empate" and r["empate_con_verdad"]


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
    assert r["resultado"] == "correcta" and r["columna_exacta"]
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
