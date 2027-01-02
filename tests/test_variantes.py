"""Los errores del 2026-12-28, uno por uno, tienen que rebotar; y ningún estudio nuevo puede recorrer velas por su cuenta sin pasar por `edgelab.sdk.variantes`."""
import re
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from edgelab.sdk import variantes as V

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def azar():
    M = V.mercado_al_azar(300); return M, V.operaciones_al_azar(M)


def test_tabla_sana_pasa_y_la_columna_original_no_cambia(azar):
    M, x = azar; x = V.preparar(M, x); assert np.allclose(V.con_salidas(M, x, [(0.0, 0.0, 0)], 395)[:, 0], x.b)


def test_minuto_de_entrada_corrido_rebota(azar):
    M, x = azar
    with pytest.raises(V.VarianteInvalida, match="corrido"): V.preparar(M, x.assign(m0=x.m0 + 1, y0=np.maximum(x.y0, x.m0 + 1)))


def test_salida_marcada_al_cierre_rebota(azar):
    M, x = azar
    with pytest.raises(V.VarianteInvalida, match="hora de salida"): V.preparar(M, x.assign(y0=395))


def test_anios_sellados_rebotan(azar):
    M, x = azar
    with pytest.raises(V.VarianteInvalida, match="DESC"): V.preparar(M, x.assign(fecha=20261102))


def test_sostener_sin_stop_rebota(azar):
    M, x = azar
    with pytest.raises(V.VarianteInvalida, match="stop"): V.con_salidas(M, x, [(0.0, 0.0, -1)], 395)


@pytest.mark.parametrize("f", [lambda M, x: V.con_confirmacion(M, x, .05), lambda M, x: V.con_demora(M, x, 15), lambda M, x: V.con_salidas(M, x, [(.2, .5, 0), (.4, 0.0, -1), (0.0, .25, 60)], 395), lambda M, x: V.con_vuelta(M, x, .05, np.zeros(len(x)), .25, 300, 330, 395)])
def test_las_variantes_del_sdk_no_ganan_en_un_mercado_al_azar(f): V.prueba_neutra(f)


def test_la_red_atrapa_los_errores_que_ya_pasaron():
    def olvida_las_que_salen_rapido(M, x): return np.where(x.y0 - x.m0 < 90, np.nan, V.con_confirmacion(M, x, .05))          # casi todas son pérdidas
    def objetivo_despues_del_stop(M, x): return V.con_salidas(M, x.assign(y0=395), [(0.0, .25, 0)], 395)
    for f in (olvida_las_que_salen_rapido, objetivo_despues_del_stop):
        with pytest.raises(V.VarianteInvalida, match="futuro"): V.prueba_neutra(f)


def test_la_orden_se_llena_en_un_tick_que_existe(azar):
    M, x = azar; r = (x.b - V.con_confirmacion(M, x, .031)).dropna() * x.a[0] / .25; assert np.allclose(r, r.round()) and (r >= .031 * x.a[0] / .25 - 1e-6).all()


def test_ubicar_salida_encuentra_el_stop(azar):
    M, x = azar; y = V.ubicar_salida(M, x.assign(y0=395), stop=.3 * x.a.to_numpy()); assert (np.abs(y - x.y0) <= 1).mean() > .95; V.preparar(M, x.assign(y0=y))


def test_la_cuenta_rechaza_el_peor_momento_con_el_signo_cambiado():
    from edgelab.sdk import en_cuenta as E
    p = np.array([100.0, -50.0] * 40)
    with pytest.raises(ValueError, match="signo"): E.cuenta(p, np.full(80, 200.0))


def test_pocas_operaciones_no_dan_t():
    d = np.arange(200); X = np.c_[np.random.default_rng(0).normal(0, 1, 200), np.r_[np.full(20, 1.0) + np.arange(20) / 100, np.full(180, np.nan)]]; assert V.t_suma(X, d)[1] == -np.inf


def test_elegir_afuera_no_inventa_mejoras():
    d = np.array([a * 10000 + 101 + k for a in range(2018, 2027) for k in range(28)]); R = [V.elegir_afuera(np.random.default_rng(q).normal(0, 1, (len(d), 30)), d, [[j] for j in range(30)])[0] for q in range(20)]; dentro, afuera = (np.mean([r[k] for r in R]) for k in ("dentro", "afuera")); assert dentro > 20 and afuera < dentro / 4


def test_estudios_nuevos_no_recorren_velas_a_mano():
    """Desde el 2026-12-28, un estudio de `docs/research` que busca toques en M.H o M.L importa `edgelab.sdk.variantes` o declara «RECORRIDO: motivo» (por ejemplo, que genera la señal y no cambia una operación)."""
    toca = re.compile(r"\bM\w*(\[\w+\])?\.[HL]\b.*(<=|>=|nanmin|nanmax)|(<=|>=|nanmin|nanmax).*\bM\w*(\[\w+\])?\.[HL]\b"); mal = []
    for p in ROOT.glob("docs/research/*/*.py"):
        f = re.search(r"_(\d{8})$", p.parent.name)
        if not f or int(f[1]) < 20261228: continue
        s = p.read_text(encoding="utf-8")
        if toca.search(s) and not re.search(r"sdk import .*\bvariantes\b|sdk\.variantes|RECORRIDO: \S", s): mal.append(p.relative_to(ROOT).as_posix())
    assert not mal, "recorren velas sin los controles comunes:\n" + "\n".join(mal)
