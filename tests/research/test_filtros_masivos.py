import datetime as dt

import numpy as np
import pandas as pd
import pytest

from edgelab.holdout import a5_bloque
from edgelab.research import filtros_masivos as FM


def _sesiones_desc(desde=20150101, hasta=20201231, n=None):
    d, out = dt.date(desde // 10000, desde // 100 % 100, desde % 100), []
    fin = dt.date(hasta // 10000, hasta // 100 % 100, hasta % 100)
    while d <= fin:
        f = d.year * 10000 + d.month * 100 + d.day
        if d.weekday() < 5 and a5_bloque(f) == "DESC": out.append(f)
        d += dt.timedelta(days=1)
    return out[:n] if n else out


def _ops(sesiones, hora=10, r=None, seed=0, mercado="ES"):
    rng = np.random.default_rng(seed)
    ts = [pd.Timestamp(str(s)) + pd.Timedelta(hours=hora, minutes=5) for s in sesiones]
    r = rng.normal(0, 1, len(sesiones)) if r is None else r
    return FM.validar_operaciones(pd.DataFrame(dict(mercado=mercado, sesion=sesiones, ts_entrada=ts, r_neto=r)))


def test_rechaza_filas_fuera_de_desc():
    dias = [dt.date(2015, 1, 5) + dt.timedelta(days=i) for i in range(360)]
    no_desc = next(d.year * 10000 + d.month * 100 + d.day for d in dias
                   if d.weekday() < 5 and a5_bloque(d.year * 10000 + d.month * 100 + d.day) != "DESC")
    with pytest.raises(ValueError, match="fuera de DESC"):
        _ops([no_desc])


def test_apertura_ny_no_vale_antes_de_las_0931():
    ses = _sesiones_desc(n=10)
    temprano, tarde = _ops(ses, hora=3), _ops(ses, hora=10)
    C = pd.DataFrame(dict(mercado="ES", fecha=ses, gap_arriba=1.0))
    assert np.isnan(FM.condicion_por_operacion(temprano, C, "gap_arriba", "apertura_ny")).all()
    assert (FM.condicion_por_operacion(tarde, C, "gap_arriba", "apertura_ny") == 1).all()
    assert (FM.condicion_por_operacion(temprano, C, "gap_arriba", "cierre_previo") == 1).all()


def test_filtro_que_no_se_conoce_a_tiempo_se_marca_no_causal():
    ses = _sesiones_desc(n=300); ops = _ops(ses, hora=3)
    C = pd.DataFrame(dict(mercado="ES", fecha=ses, f=np.tile([0.0, 1.0], 150)))
    x = FM.condicion_por_operacion(ops, C, "f", "apertura_ny")
    assert FM.evaluar_celda(ops, x)["estado"] == "NO_CAUSAL_O_SIN_DATO"


def test_degenerado_y_pocas_operaciones():
    ses = _sesiones_desc(n=400); ops = _ops(ses)
    assert FM.evaluar_celda(ops, np.ones(len(ops)))["estado"] == "DEGENERADO"
    x = np.zeros(len(ops)); x[:30] = 1
    r = FM.evaluar_celda(ops, x)
    assert r["estado"] == "MEDIBLE" and r["medibles"] == ["sin"]


def test_horarios():
    ts = pd.Series(pd.to_datetime(["2016-01-04 18:30", "2016-01-05 02:59", "2016-01-05 03:00", "2016-01-05 09:30", "2016-01-05 15:10"]))
    assert list(FM.filtro_horario("ses_asia", ts)) == [1, 1, 0, 0, 0]
    assert list(FM.filtro_horario("ses_europa", ts)) == [0, 0, 1, 0, 0]
    assert list(FM.filtro_horario("hora_15", ts)) == [0, 0, 0, 0, 1]


def test_calendario_extra_feriados_por_regla():
    X = FM.condiciones_calendario_extra([20240328, 20240327, 20230616, 20210618, 20241105, 20160131])
    assert X.loc[20240328, "pre_feriado"] == 1          # Viernes Santo 2024-03-29
    assert X.loc[20240327, "pre_feriado"] == 0
    assert X.loc[20230616, "pre_feriado"] == 1          # Juneteenth observado 2023-06-19 (lunes)
    assert X.loc[20210618, "pre_feriado"] == 0          # Juneteenth no era feriado de NYSE en 2021
    assert X.loc[20241105, "semana_eleccion_us"] == 1


def test_sesion_extra_causal_por_prefijo():
    rng = np.random.default_rng(1); n = 80
    idx = pd.Index(_sesiones_desc(n=n), name="fecha")
    c = 100 + np.cumsum(rng.normal(0, 1, n))
    S = pd.DataFrame(dict(o=c, h=c + 1, l=c - 1, c=c, p930=c + 0.2, c16=c, contigua=True), index=idx)
    a = FM.condiciones_sesion_extra(S)
    S2 = S.copy(); S2.iloc[60:, :4] += 50; S2.iloc[60:, 4:6] += 50          # cambiar el futuro desde la sesión 60
    b = FM.condiciones_sesion_extra(S2)
    pd.testing.assert_frame_equal(a.iloc[:60], b.iloc[:60])


def test_placebo_conserva_cobertura():
    ses = _sesiones_desc(n=500)
    s = pd.Series((np.arange(500) % 5 == 0).astype(float), index=ses)
    p = FM.placebo_meses(s, np.random.default_rng(0))
    assert abs(p.mean() - s.mean()) < 0.03 and not np.array_equal(p.to_numpy(), s.to_numpy())


def test_detecta_filtro_plantado_y_no_el_falso():
    ses = _sesiones_desc(); rng = np.random.default_rng(3)
    f = (rng.random(len(ses)) < 0.3).astype(float)
    r = rng.normal(0, 1, len(ses)) + 0.35 * f                   # el filtro sí importa
    ops = _ops(ses, r=r)
    C = pd.DataFrame(dict(mercado="ES", fecha=ses, real=f, falso=(rng.random(len(ses)) < 0.3).astype(float)))
    _, p_real = FM.p_placebo(ops, C, "real", "cierre_previo", "con", n=200)
    _, p_falso = FM.p_placebo(ops, C, "falso", "cierre_previo", "con", n=200)
    assert p_real < 0.02 and p_falso > 0.02


def test_falsos_bajo_el_nulo_cerca_de_alfa():
    ses = _sesiones_desc(); rng = np.random.default_rng(7); ps = []
    for k in range(40):
        ops = _ops(ses, r=rng.normal(0, 1, len(ses)), seed=k)
        C = pd.DataFrame(dict(mercado="ES", fecha=ses, f=(rng.random(len(ses)) < 0.3).astype(float)))
        ps.append(FM.p_placebo(ops, C, "f", "cierre_previo", "con", n=99, semilla=k)[1])
    assert np.mean(np.array(ps) < 0.10) <= 0.25                 # 40 réplicas: tolerancia amplia alrededor de 0,10
    assert FM.bh(ps).sum() <= 1


def test_rotacion_rapida_igual_a_placebo_meses():
    ses = _sesiones_desc(n=500); s = pd.Series(np.random.default_rng(3).random(len(ses)), index=ses)
    nm = len(np.unique(np.asarray(ses) // 100))
    for semilla in range(5):
        k = int(np.random.default_rng(semilla).integers(1, nm))
        lento = FM.placebo_meses(s, np.random.default_rng(semilla)).to_numpy()
        rapido = s.to_numpy()[FM.rotacion_indices(np.asarray(ses), k)]
        assert np.allclose(lento, rapido)


def test_placebo_rapido_detecta_plantado_y_controla_el_nulo():
    ses = _sesiones_desc(); rng = np.random.default_rng(1)
    f = (rng.random(len(ses)) < 0.4).astype(float)
    C = pd.DataFrame(dict(mercado="ES", fecha=ses, f=f))
    rot = FM.RotacionesMercado({"ES": ses}, semilla=2)
    r = rng.normal(0, 1, len(ses)) + 0.35 * f
    ops = _ops(ses, r=r)
    x = FM.condicion_por_operacion(ops, C, "f", "cierre_previo")
    assert FM.p_placebo_rapido(ops, x, C, "f", "cierre_previo", rot)["con"][1] < 0.02
    falsos = 0
    for i in range(30):
        ops0 = _ops(ses, seed=100 + i); x0 = FM.condicion_por_operacion(ops0, C, "f", "cierre_previo")
        falsos += FM.p_placebo_rapido(ops0, x0, C, "f", "cierre_previo", rot)["con"][1] < 0.10
    assert falsos <= 8


def test_placebo_horario_permuta_dentro_del_mes():
    ses = _sesiones_desc(n=600); rng = np.random.default_rng(5)
    horas = rng.choice([3, 10, 14], len(ses))
    ts = [pd.Timestamp(str(s)) + pd.Timedelta(hours=int(h), minutes=5) for s, h in zip(ses, horas)]
    r = rng.normal(0, 1, len(ses)) + 0.4 * (horas == 10)
    ops = FM.validar_operaciones(pd.DataFrame(dict(mercado="ES", sesion=ses, ts_entrada=ts, r_neto=r)))
    x = FM.condicion_por_operacion(ops, None, "ses_ny_apertura", "entrada")
    res = FM.p_placebo_rapido(ops, x, None, "ses_ny_apertura", "entrada", None)
    assert res["con"][1] < 0.02 and res["sin"][1] > 0.5


def test_estado_separa_no_causal_de_sin_dato():
    ses = _sesiones_desc(); ops = _ops(ses, hora=3)
    C = pd.DataFrame(dict(mercado="ES", fecha=ses, f=np.tile([0.0, 1.0], len(ses))[:len(ses)]))
    assert FM.estado_celda(ops, FM.condicion_por_operacion(ops, C, "f", "apertura_ny"), "apertura_ny")["estado"] == "NO_CAUSAL"
    g = C.copy(); g.loc[g.index[: int(len(g) * 0.6)], "f"] = np.nan          # dato que empieza tarde: 40 % definido
    e = FM.estado_celda(ops, FM.condicion_por_operacion(ops, g, "f", "cierre_previo"), "cierre_previo")
    assert e["estado"] == "MEDIBLE" and e["no_causal"] == 0
    g.loc[g.index[: int(len(g) * 0.8)], "f"] = np.nan
    assert FM.estado_celda(ops, FM.condicion_por_operacion(ops, g, "f", "cierre_previo"), "cierre_previo")["estado"] == "SIN_DATO"


def test_permutacion_de_bloques_conserva_cobertura_y_resuelve_p_chicos():
    ses = _sesiones_desc(20080101, 20201231); rng = np.random.default_rng(9)
    f = (rng.random(len(ses)) < 0.3).astype(float)
    B = FM.bloques_de_meses(np.asarray(ses))
    idx = FM.permutacion_indices(B, np.random.default_rng(1), len(ses))
    assert abs(f[idx].mean() - f.mean()) < 0.03
    C = pd.DataFrame(dict(mercado="ES", fecha=ses, f=f))
    perm = FM.PermutacionesMercado({"ES": ses}, n=500, semilla=2)
    ops = _ops(ses, r=rng.normal(0, 1, len(ses)) + 0.5 * f)
    x = FM.condicion_por_operacion(ops, C, "f", "cierre_previo")
    res = FM.p_permutacion(ops, x, C, "f", "cierre_previo", perm)
    assert res["con"][1] < 1e-3 and res["con"][2] > 10000          # refinado: p por debajo del piso de la rotación


def test_rango_inicial_solo_desde_las_1031():
    ses = _sesiones_desc(n=5)
    C = pd.DataFrame(dict(mercado="ES", fecha=ses, d=1.0))
    assert np.isnan(FM.condicion_por_operacion(_ops(ses, hora=10), C, "d", "rango_inicial")).all()     # 10:05
    assert (FM.condicion_por_operacion(_ops(ses, hora=11), C, "d", "rango_inicial") == 1).all()


def test_validar_bloque_rep_permitido_holdout_nunca():
    import pytest
    ops = _ops(_sesiones_desc(n=3), hora=11)
    with pytest.raises(ValueError): FM.validar_operaciones(ops, bloque="HOLDOUT")
    with pytest.raises(ValueError): FM.validar_operaciones(ops, bloque="REP")      # sesiones DESC no pasan como REP
