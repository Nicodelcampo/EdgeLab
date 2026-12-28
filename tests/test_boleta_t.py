"""La boleta de T: contratos, puntaje y nada de futuro en las causas."""
import datetime as dt

import numpy as np
import pandas as pd

from edgelab.live_swing import boleta_t as T


def test_contrato_y_dia_de_cambio():
    assert [T.dia_de_cambio(2026, m) for m in (3, 6, 9, 12)] == [dt.date(2026, 3, 16), dt.date(2026, 6, 15), dt.date(2026, 9, 14), dt.date(2026, 12, 14)]
    assert [T.contrato(d) for d in (dt.date(2026, 12, 11), dt.date(2026, 12, 14), dt.date(2027, 3, 12), dt.date(2027, 3, 15))] == ["Z26", "H27", "H27", "M27"]


def test_puntaje_y_micros():
    c = dict.fromkeys(T.CAUSAS, True); assert T.puntaje(c) == 10 and T.micros(10) == 2 and T.micros(7) == 2 and T.micros(6.9) == 1 and T.micros(np.nan) == 1
    k = list(c); assert T.puntaje(c | {k[0]: None, k[1]: False}) == round(80 / 9, 2) and np.isnan(T.puntaje(c | dict.fromkeys(k[:4])))


def _velas(semilla: int) -> pd.DataFrame:
    g = np.random.default_rng(semilla); t = pd.date_range("2025-01-05 18:00", "2025-07-18 16:59", freq="min"); t = t[(t.hour != 17) & ((t + pd.Timedelta(hours=6)).dayofweek < 5)]; c = 20000 + g.normal(0, 3, len(t)).cumsum(); return pd.DataFrame(dict(o=c, h=c + 2, l=c - 2, c=c + g.normal(0, 1, len(t)), v=g.integers(1, 99, len(t)).astype(float)), index=t)


def test_las_causas_no_miran_adelante():
    X = {s: _velas(i) for i, s in enumerate(("NQ", "ES", "RTY", "YM"))}; i = pd.bdate_range("2024-01-01", "2025-07-18"); v, s = (pd.Series(np.random.default_rng(k).normal(20, 3, len(i)), i) for k in (8, 9)); f = pd.Timestamp("2025-07-16"); m = 615
    a = T.causas(X, v, s, 20250716, m, 1, set()); assert set(a) == set(T.CAUSAS) and None not in a.values()
    Y = {k: x.copy() for k, x in X.items()}
    for x in Y.values(): x.loc[x.index >= f + pd.Timedelta(minutes=m)] *= 3
    v2, s2 = v.copy(), s.copy(); v2[v2.index >= f] *= 5; s2[s2.index >= f] *= -5; assert T.causas(Y, v2, s2, 20250716, m, 1, set()) == a
    b = T.causas(X, v, s, 20250716, m, -1, set()); assert all(a[k] != b[k] for k in ("tendencia", "cierre_ayer", "proteccion", "abrio_a_favor", "ultimos_45")) and all(a[k] == b[k] for k in ("ida_y_vuelta", "vix_alto", "volumen", "recorrido"))
    assert set(T.causas(X, v, s, 20250716, 570, 1, set())) == set(T.ANTES)


def test_texto_no_invita_a_entrar_tarde():
    r = dict(contrato="MNQ H27", fecha="2026-12-28", hora_ny="10:12", lado=1, hora="10:00", precio=100.0, puntaje=8.0, micros=2, tarde_min=12.0, stop=90.0, stop_movido=False, objetivo=130.0, ultimo=101.0, demora_min=10.0, riesgo_puntos=10.0, avisar_en=112.5, mover_a=100.0, un_riesgo=110.0, causas=dict.fromkeys(T.CAUSAS, True))
    assert "2 micros (uno solo" in T.texto(r | dict(estado="ENTRAR")) and "40 USD" in T.texto(r | dict(estado="ENTRAR"))
    for e in ("TARDE", "TERMINADA"): assert "no entrar" in T.texto(r | dict(estado=e))
