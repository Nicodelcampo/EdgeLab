"""Corrida de CATALOGO_MECANISMOS_V5 (tools/corrida_mecanismos_v5.py): ninguna operación cruza el borde de un bloque DESC (aun si entra en
la última sesión), el selector respeta K, los topes y |ρ|, el placebo de momento sólo lee sesiones del mismo bloque DESC, y el bootstrap
pareado es determinista."""
import importlib.util
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
_spec = importlib.util.spec_from_file_location("corrida_mecanismos_v5", ROOT / "tools/corrida_mecanismos_v5.py")
C = importlib.util.module_from_spec(_spec); sys.modules["corrida_mecanismos_v5"] = C; _spec.loader.exec_module(C)


def _barras(desde="2012-01-02", hasta="2012-12-31", semilla=1):
    r = np.random.default_rng(semilla); d = pd.bdate_range(desde, hasta); n = len(d)
    c = 100 * np.exp(np.cumsum(r.normal(0, 0.01, n)))
    o = np.r_[c[0], c[:-1]]; h = np.maximum(o, c) * 1.004; l = np.minimum(o, c) * 0.996
    return pd.DataFrame(dict(o=o, h=h, l=l, c=c, v=1.0, fecha=d.strftime("%Y%m%d").astype(int), dow=d.dayofweek, fric_rt_pct=1e-4))


def test_bloques_y_salida_forzada_sin_cruzar():
    B = _barras(); f = B.fecha.to_numpy(); val, fin, bid = C.bloques_desc(f)
    assert val[f // 100 == 201201].all() and not val[f // 100 == 201202].any()        # enero DESC, febrero REP (A5 de 2012)
    n = len(B); sig = dict(lado=np.ones(n, int), tipo="mkt", sl=np.full(n, 5.0), tp=np.nan, salida=lambda i, ld: False)
    op = C.ops_celda(B, sig, val, fin, bid, None)                                      # señal siempre: entra en cada sesión que puede
    assert len(op) and val[op.i0].all() and val[op.i_sal].all() and (bid[op.i0] == bid[op.i_sal]).all()
    # la señal de la penúltima sesión del bloque llena en la última y sale al cierre de esa misma sesión
    ult = np.flatnonzero(fin); assert (op.i_sal.isin(ult)).sum() >= 1
    s = C.preparar_sig(sig, val, fin); assert (s["lado"][~val | fin] == 0).all()


def test_entrada_en_la_ultima_sesion_sale_al_cierre():
    B = _barras(); f = B.fecha.to_numpy(); val, fin, bid = C.bloques_desc(f); n = len(B)
    i_fin = int(np.flatnonzero(fin)[0]); lado = np.zeros(n, int); lado[i_fin - 1] = 1
    sig = dict(lado=lado, tipo="mkt", sl=np.full(n, 50.0), tp=np.nan, salida=lambda i, ld: False)
    op = C.ops_celda(B, sig, val, fin, bid, None)
    assert len(op) == 1 and op.i0.iloc[0] == i_fin and op.i_sal.iloc[0] == i_fin and op.motivo.iloc[0] == "VIERNES"
    assert op.salida_px.iloc[0] == B.c.iloc[i_fin]


class _U:
    def __init__(self, nombres, N):
        self.inst_de = np.array(["CARTERA" if k.startswith("CARTERA") else k.split("|")[0] for k in nombres])
        self.mec_de = np.array([k.split("|")[1] for k in nombres]); self.N_cum = np.cumsum(N, axis=1)


def test_selector_topes_correlacion_y_minimo():
    r = np.random.default_rng(0); nM = 60
    base = r.normal(0, 1, nM)
    nombres = ["ES|A|SIN_FILTRO", "ES|B|SIN_FILTRO", "ES|C|SIN_FILTRO", "NQ|A|SIN_FILTRO", "GC|A|SIN_FILTRO", "GC|D|SIN_FILTRO",
               "ZN|E|SIN_FILTRO", "CL|F|SIN_FILTRO", "6E|G|SIN_FILTRO"]
    X = np.vstack([r.normal(0.5 - 0.05 * j, 1, nM) for j in range(len(nombres))])
    X[5] = base + 2.0; X[6] = base + 1.9                                               # dos series casi idénticas: entra sólo una
    N = np.full((len(nombres), nM), 1.0); N[8] = 0.0                                   # la última sin operaciones: no es elegible
    U = _U(nombres, N); sel = C.elegir(U, X, nM, k=10)
    elegidos = [nombres[j] for j in sel]
    assert sum(e.startswith("ES|") for e in elegidos) <= 2 and sum("|A|" in e for e in elegidos) <= 2
    assert not ({"GC|D|SIN_FILTRO", "ZN|E|SIN_FILTRO"} <= set(elegidos)) and "6E|G|SIN_FILTRO" not in elegidos
    Z = X[sel]; c = np.corrcoef(Z); assert (np.abs(c[~np.eye(len(sel), dtype=bool)]) <= C.RHO_MAX).all()


def test_momento_solo_lee_el_mismo_bloque_desc():
    B = _barras(); f = B.fecha.to_numpy(); val, fin, bid = C.bloques_desc(f)
    cier = pd.DataFrame(dict(fecha=f[val], i=np.flatnonzero(val), c=B.c.to_numpy()[val], bloque=bid[val], inst="ES"))
    i0 = np.flatnonzero(val & ~fin)[::7][:20]
    ops = pd.DataFrame(dict(inst="ES", i0=i0, barras=3, lado=1, dist=1.0, fric_R=0.0, fecha_ent=f[i0]))

    class _UU: pass
    U = _UU(); U.ops = ops
    mo = C.Momento(U, cier); R = mo.R(5)
    assert mo.casos["ninguno"] == 0 and np.isfinite(R).all()
    # todo movimiento posible del placebo es c[j+3] − c[j] con j y j+3 en el mismo bloque DESC
    pos = cier.reset_index(drop=True); posibles = set()
    for j in range(len(pos) - 3):
        if pos.bloque[j] == pos.bloque[j + 3]: posibles.add(round(pos.c[j + 3] - pos.c[j], 9))
    assert {round(x, 9) for x in R} <= posibles
    np.testing.assert_array_equal(R, mo.R(5))


def test_p3_determinista_y_sharpe():
    r = np.random.default_rng(1); a = r.normal(0.3, 1, 100); b = r.normal(0.1, 1, 100)
    x, y = C.p3_bootstrap(a, b), C.p3_bootstrap(a, b)
    assert x == y and 0 < x["p"] <= 1 and x["ic90"][0] < x["dif_sharpe"] < x["ic90"][1]
    assert abs(C.sharpe(np.r_[1.0, -1.0, 1.0, -1.0])) < 1e-12
    assert C.bh([0.001, 0.02, 0.5]) == [True, True, False]
