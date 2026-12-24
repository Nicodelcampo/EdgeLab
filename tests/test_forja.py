"""Forja: lo que no puede romperse. Datos inventados, sin archivos externos."""
import json

import numpy as np
import pandas as pd
import pytest

from edgelab.forja import carrera, conjunto, datos, mando, panel


@pytest.fixture(scope="module")
def bases():
    dias = pd.bdate_range("2010-01-04", "2020-12-31").strftime("%Y%m%d").astype(int).to_numpy(); g = np.random.default_rng(0); out = {}
    for m in ("NQ", "ES", "ZN", "6E"):
        p = 1000 + np.cumsum(g.normal(0, 1, (len(dias), datos.NB)), 1); o = np.c_[p[:, :1], p[:, :-1]]; A = np.stack([o, np.maximum(o, p) + .3, np.minimum(o, p) - .3, p, g.integers(50, 500, p.shape)], 2).astype("float32")
        b = panel.Base.__new__(panel.Base); b.m, b.ses, b.A, b.n = m, dias, A, len(dias); b.P, b.ap = p, o[:, 0]; b.hi, b.lo = A[:, :, 1].max(1).astype(float), A[:, :, 2].min(1).astype(float)
        b.atr = pd.Series(b.hi - b.lo).rolling(20).mean().shift(1).to_numpy(); b.parte = np.where(np.isfinite(b.atr), datos.particion(dias), 0); b.r = (p[:, -1] - b.ap) / b.atr; out[m] = b
    return out


def test_solo_se_mide_en_meses_desc_y_nunca_despues_de_la_frontera():
    from edgelab.holdout import a5_bloque
    s = pd.bdate_range("2008-01-01", "2026-12-20").strftime("%Y%m%d").astype(int).to_numpy(); p = datos.particion(s); assert set(np.unique(p)) == {0, 1, 2}
    assert all(a5_bloque(d) == "DESC" for d in s[p > 0]); assert not p[s >= 20261001].any(); assert not set(s[p == 1] // 100) & set(s[p == 2] // 100)


def test_ningun_disparo_ni_factor_mira_el_futuro(bases):
    """Cambiar todo lo que pasa después de la vela k no cambia señales ni factores hasta k."""
    import copy
    z = panel.Panel(bases["NQ"], 186, bases); k = 30; B2 = {m: copy.copy(b) for m, b in bases.items()}; d = 1700
    for b in B2.values():
        b.A, b.P = b.A.copy(), b.P.copy(); b.A[d, 186 + k + 1:] *= 1.05; b.P[d, 186 + k + 1:] *= 1.05; b.A[d + 1:] *= 1.02; b.P[d + 1:] *= 1.02; b.r = b.r.copy(); b.r[d:] += 1; b.hi, b.lo = b.hi.copy(), b.lo.copy(); b.hi[d:] *= 1.05
    y = panel.Panel(B2["NQ"], 186, B2); np.testing.assert_array_equal(z.Q[:, d, :k + 1], y.Q[:, d, :k + 1]); g = np.random.default_rng(1)
    for fam in panel.FAMILIAS:
        for _ in range(6): q = panel.sortear(fam, g); np.testing.assert_array_equal(panel.senales(z, q)[d, :k + 1], panel.senales(y, q)[d, :k + 1], err_msg=str(q))


def test_operar_entra_en_la_vela_siguiente_y_respeta_el_freno():
    A = np.full((1, 12, 5), 100., "float32"); A[0, 5, :4] = 100, 101, 100, 101; A[0, 6, :4] = 101, 101, 97, 98; S = np.zeros((1, 12), "int8"); S[0, 3] = 1; X = np.zeros_like(S); usa = np.ones(1, bool); atr = np.full(1, 10.)
    d, k, s, g = panel.operar(A, S, X, usa, atr, 0, 12, .2, 99, 0., 1); assert (list(d), list(k), list(s)) == ([0], [3], [1]); assert g[0] == pytest.approx(-.2)
    assert panel.operar(A, S, X, usa, atr, 0, 12, .4, 99, 0., 1)[3][0] == pytest.approx(0.)


def test_encuentra_una_ventaja_plantada_y_no_inventa_sin_ella(bases):
    j = 1 + list(panel.FACTORES).index("toques_ayer"); r = {}
    for val in (0., .25):
        P = carrera.Pista(panel.Panel(bases["NQ"], 186, bases), .1, 3, planta=(j, val) if val else None); g = np.random.default_rng(5); r[val] = sum("final" in P.correr(panel.sortear(panel.FAMILIAS[i % 15], g)) for i in range(45))
    assert r[0.] <= 3 and r[.25] >= 15


def test_el_doble_falso_solo_usa_sesiones_que_se_pueden_mirar(bases):
    P = carrera.Pista(panel.Panel(bases["NQ"], 186, bases), .1); f = P.fuente(47); assert P.fuente(0) is None; assert (P.P.B.parte[f[P.desc]] > 0).all() and (f[P.desc] != P.desc).all()


def test_el_examen_no_entra_en_la_memoria_de_los_brazos(tmp_path, monkeypatch):
    monkeypatch.setenv("EDGELAB_FORJA", str(tmp_path)); x = dict(m="NQ", v="NY", fam="orb", falso=0, libre=False, paso=True, etapa=3, tB=1.5, seg=.1, q={}, final=dict(t=3.2, ops_mes=5), examen=dict(neto=9., bruto=9., t=9.), serie=[[20180102], [1.]])
    mando.anotar([x, {**x, "falso": 47, "examen": dict(neto=-9., bruto=-9., t=-9.)}]); b = json.loads((tmp_path / "brazos.json").read_text())["NQ|NY|orb"]; assert b["r"] == b["f"] == [1, 1.5, 2.25]
    assert mando.evidencia(b)[0] == 0.


def test_un_brazo_sin_ventaja_se_cierra_y_uno_con_ventaja_sigue():
    assert not carrera.veredicto([0.] * 40, [0.] * 40, 36)[0]; assert carrera.veredicto([1., 2.] * 20, [0.] * 40, 36)[0]; assert carrera.veredicto([0.] * 10, [0.] * 10, 36)[0]


def test_una_estrategia_repetida_no_cuenta_dos_veces(bases, tmp_path, monkeypatch):
    P = carrera.Pista(panel.Panel(bases["NQ"], 186, bases), .1); q = panel.sortear("orb", np.random.default_rng(1)); otra = {**q, "maxn": 99}; P.correr({**q, "maxn": 98}, unica=True); assert P.correr(otra, unica=True).get("repetida"); assert "repetida" not in P.correr(q, 47, unica=True)
    monkeypatch.setenv("EDGELAB_FORJA", str(tmp_path)); x = dict(m="NQ", v="NY", fam="orb", falso=0, libre=False, paso=True, etapa=3, ops=9, t1=2., tB=1.5, seg=.1, q={}, final=dict(t=3.2, ops_mes=5), examen=dict(neto=9., bruto=9., t=9.), serie=[[20180102], [1.]])
    mando.anotar([x, x]); mando.anotar([x, {**x, "t1": 2.5, "hija": True}]); b = json.loads((tmp_path / "brazos.json").read_text())["NQ|NY|orb"]; assert b["r"][0] == 1; assert len(mando._lineas(tmp_path / "terminadas.jsonl.gz")) == 2


def test_dos_ventanas_no_hacen_la_vuelta_a_la_vez(tmp_path, monkeypatch):
    monkeypatch.setenv("EDGELAB_FORJA", str(tmp_path)); dentro = []; monkeypatch.setattr(mando, "_vuelta", lambda: dentro.append(mando.vuelta()) or dict(ok=1))
    assert mando.vuelta() == dict(ok=1); assert "ocupado" in dentro[0]; assert not (tmp_path / "vuelta.candado").exists()


def test_un_deposito_incompleto_corta_enseguida_y_no_se_elige_lo_que_falta(tmp_path, monkeypatch):
    from edgelab.forja import kernel
    monkeypatch.setenv("EDGELAB_FORJA", str(tmp_path)); (tmp_path / "NQ_M1_nonadj_utc.parquet").touch(); assert datos.presentes(tmp_path) == ("NQ",)
    ped = tmp_path / "pedido.json"; ped.write_text(json.dumps(dict(inicio=0, minutos=1, tareas=[dict(m="6J", v="LON")])))
    with pytest.raises(FileNotFoundError, match="6J"): kernel.main(ped, 0, tmp_path, tmp_path / "sal")
    t = mando.elegir(mando.config(), 3, ("NQ",))["tareas"]; assert t and {x["m"] for x in t} == {"NQ"}


def _mesa(bases):
    z = conjunto.Mesa.__new__(conjunto.Mesa); z.B = bases; z.hay = tuple(bases); z.Z = {m: carrera.Pista(panel.Panel(b, panel.VENTANAS[conjunto.HOGAR[datos.CLASE[m]]], bases), 0.) for m, b in bases.items()}
    ms = lambda p: np.unique(np.concatenate([b.ses[b.parte == p] // 100 for b in bases.values()])); z.taller = ms(1); z.Y = np.union1d(z.taller, ms(2)); z.et = np.isin(z.Y, z.taller); return z


def test_el_puntaje_conjunto_no_usa_el_examen_para_elegir(bases):
    """Romper los precios de los meses de examen cambia la nota del examen, nunca la regla elegida ni su puntaje."""
    z = _mesa(bases); jugar = conjunto.jugar; g = np.random.default_rng(4); Q = [panel.sortear(f, g) for f in ("orb", "vwap", "canal")]; a = [z.puntuar(q, minimo=1.) for q in Q]
    def raro(P, q, usa, S, f=None): d, k, s, x, p = jugar(P, q, usa, S, f); return d, k, s, np.where(P.B.parte[d] == 2, 5. - x, x), p
    conjunto.jugar = raro
    try: b = [z.puntuar(q, minimo=1.) for q in Q]
    finally: conjunto.jugar = jugar
    assert [(x["j"], x["s"], x["t"]) for x in a] == [(x["j"], x["s"], x["t"]) for x in b]; assert [x["examen"] for x in a] != [x["examen"] for x in b]


def test_el_voto_de_una_vela_se_conoce_antes_de_que_empiece(bases):
    import copy
    k = 30; d = int(np.flatnonzero(bases["NQ"].parte > 0)[-5]); g = np.random.default_rng(2); R = [dict(q=panel.sortear(f, g), j=0, s=1, giro=0) for f in panel.FAMILIAS for _ in range(2)]; b2 = copy.copy(bases["NQ"]); b2.A, b2.P = b2.A.copy(), b2.P.copy(); b2.A[d, 186 + k + 1:] *= 1.05; b2.P[d, 186 + k + 1:] *= 1.05
    f = lambda b: conjunto.abiertas(carrera.Pista(panel.Panel(b, 186, {**bases, "NQ": b}), 0.), R)[d, :k + 2]; a = f(bases["NQ"]); assert np.abs(a).sum() > 0; np.testing.assert_array_equal(a, f(b2))


def test_dos_reglas_que_operan_igual_votan_una_vez():
    w = dict(giro=0, huella=7, j=3, t=3.2, examen=1., q={}); r = conjunto.distintas([w, {**w, "t": 3.1}, {**w, "j": 4}, {**w, "giro": 47}, {**w, "huella": 8, "t": 2.9}], 3.); assert (len(r["real"]), len(r["falso"])) == (2, 1)
    assert conjunto.resumen([w])["3.0"]["real"] == dict(n=1, examen=1., positivas=1.)


def test_velas_respetan_la_hora_de_inicio_del_parquet(tmp_path):
    """m1nt8 rotula por INICIO: la vela de 09:30 a 09:35 empieza con el minuto 09:30. Restar un minuto mete futuro (2026-12-24)."""
    t = pd.date_range("2020-01-06 23:00", periods=1380, freq="min"); x = np.arange(1380.0)     # 18:00 a 16:59 de Nueva York
    pd.DataFrame(dict(open=x, high=x, low=x, close=x, volume=np.ones(1380)), index=t.rename("datetime")).to_parquet(tmp_path / "NQ_M1_nonadj_utc.parquet")
    ses, A = datos.velas("NQ", tmp_path, tmp_path / "cache"); assert ses.tolist() == [20200107]
    assert A[0, 0, 0] == 0 and A[0, 186, 0] == 930 and A[0, 186, 3] == 934 and A[0, 275, 3] == 1379 and (A[0, :, 4] == 5).all()
