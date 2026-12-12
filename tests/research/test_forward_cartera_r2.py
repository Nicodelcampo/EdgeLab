"""Cartera débil v2 en el forward: ticks de NT8 → M1 y familia IBS de índices. Sólo ticks sintéticos (nunca el dataset sellado)."""
import datetime as dt
import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from edgelab.generador_prior import forward_cartera_r2 as R2
from edgelab.generador_prior import forward_ideas_baratas as FW
from edgelab.research.fuentes_ticks import _td

ROOT = Path(__file__).resolve().parents[2]
FRIC = {"base": 0.5, "adverso": 0.75}
V2 = ROOT / "docs/research/cartera_debil_20261212/cartera_provisional_r2_desc_rep.json"


def _m1(n_ses=170, semilla=7, cambio=90, tick=0.25, nombres=("ESZ6", "ESH7")):
    """Velas M1 sintéticas con marca de cierre en hora de NY, precios en la grilla del tick y un cambio de contrato."""
    rng = np.random.default_rng(semilla)
    dias, d = [], dt.date(2026, 10, 1)
    while len(dias) < n_ses:
        if d.weekday() < 5 and d != dt.date(2026, 11, 26):
            dias.append(d)
        d += dt.timedelta(days=1)
    horas = ["18:05", "22:00", "03:00", "09:00", "09:30"] + [f"{h:02d}:{m:02d}" for h in range(9, 16) for m in range(0, 60, 5)
                                                           if (h, m) > (9, 30)] + ["16:00", "16:30"]
    q = lambda x: round(x / tick) * tick
    filas, px = [], 6000.0
    for i, dia in enumerate(dias):
        k = nombres[0] if i < cambio else nombres[1]
        if i == cambio:
            px += 40.0
        for hh in horas:
            h, m = map(int, hh.split(":"))
            base = dia - dt.timedelta(days=1 if h >= 18 else 0)
            o = q(px); px += rng.normal(0, 3.0); c = q(px)
            filas.append((pd.Timestamp(dt.datetime(base.year, base.month, base.day, h, m)), o, q(max(o, c) + abs(rng.normal(0, 1))) + tick,
                          q(min(o, c) - abs(rng.normal(0, 1))) - tick, c, k))
    return pd.DataFrame(filas, columns=["t", "o", "h", "l", "c", "contrato"]).set_index("t")


def _a_ticks(M: pd.DataFrame, tick: float) -> pd.DataFrame:
    """Cuatro ticks por vela dentro de su minuto (o, h, l, c), con el esquema del registrador de NT8."""
    utc = pd.DatetimeIndex(M.index).tz_localize("America/New_York").tz_convert("UTC")
    fin = utc.as_unit("ns").asi8                                         # ns de la marca de cierre (pandas 3: sin as_unit son µs)
    partes = []
    for off, col in ((50, "o"), (40, "h"), (30, "l"), (10, "c")):
        partes.append(pd.DataFrame(dict(ts_utc_ns=fin - off * 10**9, price_ticks=np.round(M[col].to_numpy() / tick).astype(np.int64),
                                        volume=np.ones(len(M), np.int64), contract=M["contrato"].to_numpy())))
    t = pd.concat(partes, ignore_index=True).sort_values("ts_utc_ns", kind="stable")
    t["trade_date"] = _td(t.ts_utc_ns.to_numpy())
    t["bid_ticks"] = t.price_ticks - 1
    t["ask_ticks"] = t.price_ticks + 1
    return t[["ts_utc_ns", "price_ticks", "volume", "trade_date", "contract", "bid_ticks", "ask_ticks"]]


def _sin_excluidas(m: pd.DataFrame, sym: str) -> pd.DataFrame:
    """Lo que debe devolver el lector: sin las sesiones declaradas incompletas del holdout (`holdout.sesion_excluida`)."""
    from edgelab.holdout import sesion_excluida
    f = FW.CC.fecha_operativa(pd.DatetimeIndex(m.index))
    return m[~np.array([sesion_excluida(sym, int(d)) for d in f], bool)]


def _escribir(raiz: Path, sym: str, t: pd.DataFrame) -> None:
    (raiz / sym).mkdir(parents=True, exist_ok=True)
    for td, g in t.groupby("trade_date"):
        g.to_parquet(raiz / sym / f"{sym}_{int(td)}_ticks.parquet", index=False)


def _iguales(a: list, b: list) -> bool:
    """Mismas operaciones salvo el redondeo de punto flotante (precio = ticks × 0,1 en RTY)."""
    return len(a) == len(b) and all(x["dia"] == y["dia"] and x["lado"] == y["lado"] and
                                    all(abs(x[k] - y[k]) < 1e-9 for k in ("bruto", "x", "xa", "fric")) for x, y in zip(a, b))


@pytest.fixture(scope="module")
def mercado(tmp_path_factory):
    raiz = tmp_path_factory.mktemp("ticks_nt8")
    M = {"ES": _m1(semilla=7, tick=0.25), "YM": _m1(semilla=11, tick=1.0, nombres=("YMZ6", "YMH7")),
         "RTY": _m1(semilla=13, tick=0.1, nombres=("RTYZ6", "RTYH7"))}
    for s, m in M.items():
        _escribir(raiz, s, _a_ticks(m, R2.TICK[s]))
    return raiz, M


def test_m1_de_ticks_reproduce_las_velas(mercado):
    raiz, M = mercado
    for s, m in M.items():
        L = R2.m1_de_ticks(raiz, s)
        m = _sin_excluidas(m, s)
        assert list(L.columns) == ["o", "h", "l", "c", "contrato"]
        assert L.index.equals(m.index)
        for k in ("o", "h", "l", "c"):
            np.testing.assert_allclose(L[k].to_numpy(), m[k].to_numpy(), atol=1e-9)
        assert (L["contrato"].to_numpy() == m["contrato"].to_numpy()).all()


def test_m1_de_ticks_filtra(tmp_path, mercado):
    _, M = mercado
    t = _a_ticks(M["ES"], 0.25)
    otro = t[t.trade_date == t.trade_date.max()].copy()
    otro["contract"] = "ESM7"; otro["volume"] = 0                     # contrato con menos volumen en la misma sesión: no entra
    viejo = t[t.trade_date == t.trade_date.min()].copy()
    viejo["trade_date"] = 20260930                                    # desarrollo: nunca entra al forward
    _escribir(tmp_path, "ES", pd.concat([t, otro]))
    viejo.to_parquet(tmp_path / "ES" / "ES_20260930_ticks.parquet", index=False)
    (tmp_path / "ES" / "ES_ticks_viejo.parquet").write_bytes(b"no es parquet")    # nombre ajeno: no se abre
    L = R2.m1_de_ticks(tmp_path, "ES")
    assert set(L["contrato"]) == {"ESZ6", "ESH7"}
    assert L.index.min() == M["ES"].index.min()
    assert R2.m1_de_ticks(tmp_path, "EMD") is None
    corto = R2.m1_de_ticks(tmp_path, "ES", hasta=20261015)
    assert FW.CC.fecha_operativa(corto.index).max() <= 20261015


def test_mismas_operaciones_que_forward_ideas_baratas(mercado):
    """Por el camino de los ticks, IBS__ES y TEMPORADA__RTY dan las mismas operaciones que el módulo del PR 211 sobre las velas."""
    raiz, M = mercado
    F = SimpleNamespace(m1_futuro=R2.lector_m1(raiz))
    hasta = int(FW.CC.fecha_operativa(M["ES"].index).max())
    a = FW.operaciones("IBS__ES", _sin_excluidas(M["ES"], "ES"), 20261001, hasta, FRIC)
    b = FW.operaciones("IBS__ES", F.m1_futuro("ES"), 20261001, hasta, FRIC)
    assert _iguales(a, b) and len(a) > 3
    t1 = FW.operaciones("TEMPORADA_RESULTADOS__RTY", _sin_excluidas(M["RTY"], "RTY"), 20261001, hasta, FRIC)
    t2 = FW.operaciones("TEMPORADA_RESULTADOS__RTY", F.m1_futuro("RTY"), 20261001, hasta, FRIC)
    assert _iguales(t1, t2) and len(t1) > 0


def test_familia_junta_los_contratos(mercado):
    raiz, M = mercado
    F = SimpleNamespace(m1_futuro=R2.lector_m1(raiz))
    fric = {s: FRIC for s in R2.FAMILIA_IBS}
    hasta = int(FW.CC.fecha_operativa(M["ES"].index).max())
    ops, leidos = R2.ops_familia(F, 20261001, hasta, fric=fric)
    assert leidos == ["ES", "YM", "RTY"]                              # EMD no está en el dataset: entra cuando aparezca
    assert [(o["dia"], o["orden"]) for o in ops] == sorted((o["dia"], o["orden"]) for o in ops)
    for s in leidos:
        propias = [o for o in ops if o["sim"] == s]
        ref = FW.operaciones(f"IBS__{s}" if s in ("ES", "RTY") else "IBS__ES", F.m1_futuro(s), 20261001, hasta, FRIC)
        assert [o["x"] for o in propias] == [o["x"] for o in ref[:len(propias)]]
        assert len(propias) > 0


def test_una_fila_publicada_no_cambia(mercado):
    raiz, M = mercado
    F = SimpleNamespace(m1_futuro=R2.lector_m1(raiz))
    fric = {s: FRIC for s in R2.FAMILIA_IBS}
    dias = sorted(set(FW.CC.fecha_operativa(M["ES"].index)))
    previo = None
    for h in dias[40::7]:
        ops = [(o["dia"], o["sim"], round(o["x"], 10)) for o in R2.ops_familia(F, 20261001, int(h), fric=fric)[0]]
        if previo is not None:
            assert ops[:len(previo)] == previo
        previo = ops


def test_corte_igual_a_ops_ibs(mercado):
    """`_corte_ibs` corta en la misma señal que `ops_ibs(..., forward=True)`: las cerradas con y sin corte coinciden hasta ahí."""
    _, M = mercado
    for h in sorted(set(FW.CC.fecha_operativa(M["ES"].index)))[30::5]:
        m = _sin_excluidas(M["ES"], "ES"); m = m[FW.CC.fecha_operativa(m.index) <= h]
        S, T = FW.sesiones(m, FW.saltos_por_contrato(m))
        c = R2._corte_ibs(S, T)
        fw = FW.ops_ibs(S, T, FRIC, forward=True)
        todo = FW.ops_ibs(S, T, FRIC, forward=False)
        if c is None:
            assert fw == todo
        else:
            assert fw == [o for o in todo if o["dia"] < c]


def test_sin_fuente_o_sin_datos():
    with pytest.raises(LookupError, match="FALTA_FUENTE_FUTUROS"):
        R2.ibs_indices(SimpleNamespace(), 20261001, 20261231)
    with pytest.raises(LookupError, match="SIN_DATOS_IBS_INDICES"):
        R2.ibs_indices(SimpleNamespace(m1_futuro=lambda s: None), 20261001, 20261231)


def test_filas_y_congelado(tmp_path, mercado):
    from edgelab.generador_prior.cartera_debil_uso import congelar
    despues = json.loads(V2.read_text(encoding="utf-8"))["despues"]
    filas = R2.filas_congelar(despues)
    por = {f["id"]: f for f in filas}
    assert por["IBS__INDICES"]["opera"] and por["TEMPORADA_RESULTADOS__RTY"]["opera"]
    assert not por["ROLO_INDICES__HG"]["opera"] and not por["ROLO_INDICES__CL"]["opera"]
    assert abs(por["IBS__INDICES"]["peso"] - 0.167) < 0.001 and abs(por["TEMPORADA_RESULTADOS__RTY"]["peso"] - 0.050) < 0.001
    out = congelar(filas, R2.CELDAS, tmp_path / "CARTERA_DEBIL.json", creada="2026-12-12")
    assert [c["id"] for c in out["celdas"]] == ["TEMPORADA_RESULTADOS__RTY", "IBS__INDICES"]
    raiz, M = mercado
    import importlib
    F = SimpleNamespace(m1_futuro=R2.lector_m1(raiz))
    for c in out["celdas"]:
        x = getattr(importlib.import_module(c["modulo"]), c["funcion"])(F, 20261001, 20270601)
        assert np.isfinite(x).all()


def test_ibs_umbral_con_el_de_la_madre_es_la_madre(mercado):
    """`_ibs_umbral` con el umbral de la madre da las mismas operaciones y el mismo corte que `ops_ibs` y `_corte_ibs`."""
    _, M = mercado
    for h in sorted(set(FW.CC.fecha_operativa(M["YM"].index)))[30::5]:
        m = _sin_excluidas(M["YM"], "YM"); m = m[FW.CC.fecha_operativa(m.index) <= h]
        S, T = FW.sesiones(m, FW.saltos_por_contrato(m))
        ops, c = R2._ibs_umbral(S, T, FRIC, FW.UMBRAL_ENTRA)
        assert ops == FW.ops_ibs(S, T, FRIC, forward=True)
        assert c == R2._corte_ibs(S, T)


def test_linea_de_papel_u20_ym(mercado):
    """IBS_U20__YM: sólo YM, umbral 0,20, opera y no cambia la celda congelada."""
    raiz, M = mercado
    F = SimpleNamespace(m1_futuro=R2.lector_m1(raiz))
    fric = {s: FRIC for s in R2.FAMILIA_IBS}
    hasta = int(FW.CC.fecha_operativa(M["YM"].index).max())
    u20, leidos = R2.ops_familia(F, 20261001, hasta, simbolos=("YM",), fric=fric, umbral=R2.UMBRAL_U20)
    madre, _ = R2.ops_familia(F, 20261001, hasta, simbolos=("YM",), fric=fric)
    assert leidos == ["YM"] and {o["sim"] for o in u20} == {"YM"}
    assert len(u20) > 0 and len(madre) > 0 and u20 != madre
    antes = R2.ops_familia(F, 20261001, hasta, fric=fric)[0]
    R2.ops_familia(F, 20261001, hasta, simbolos=("YM",), fric=fric, umbral=0.20)
    assert R2.ops_familia(F, 20261001, hasta, fric=fric)[0] == antes
    assert R2.PAPEL["IBS_U20__YM"]["funcion"] == "ibs_u20_ym" and R2.UMBRAL_U20 == 0.20
    j = json.loads((ROOT / "docs/research/cartera_debil_20261212/PAPEL_PROXIMA_CONGELACION.json").read_text(encoding="utf-8"))
    linea = j["lineas_papel"][0]
    assert linea["id"] == "IBS_U20__YM" and linea["peso"] == 0.0 and linea["cambio_sobre_la_madre"]["umbral_entrada"] == R2.UMBRAL_U20
