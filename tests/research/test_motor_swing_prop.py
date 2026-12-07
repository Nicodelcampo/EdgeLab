import numpy as np
import pandas as pd

from edgelab.motor_swing_prop import (
    evaluar_activo_d1,
    seleccionar_cartera_swing_causal,
)


def _ohlc_sintetico(n: int = 450, drift: float = 0.0, seed: int = 11) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    rng = np.random.default_rng(seed)
    rets = drift + 0.012 * rng.standard_normal(n)
    c = 100.0 * np.exp(np.cumsum(rets))
    o = np.r_[100.0, c[:-1]] * (1.0 + 0.001 * rng.standard_normal(n))
    spread = np.abs(0.006 * rng.standard_normal(n)) + 0.002
    h = np.maximum(o, c) * (1.0 + spread)
    l = np.minimum(o, c) * (1.0 - spread)
    dates = pd.bdate_range("2020-01-01", periods=n)
    fechas = dates.strftime("%Y%m%d").astype(int).to_numpy(dtype=np.int64)
    return o, h, l, c, fechas


def test_causalidad_estricta_por_prefijo() -> None:
    o1, h1, l1, c1, fechas = _ohlc_sintetico(420, drift=0.0005, seed=7)
    o2, h2, l2, c2 = o1.copy(), h1.copy(), l1.copy(), c1.copy()
    cut = 300
    # Perturbar severamente todo el tramo futuro >= cut
    o2[cut:] *= 1.5
    h2[cut:] *= 1.6
    l2[cut:] *= 0.6
    c2[cut:] *= 1.4

    r1 = evaluar_activo_d1(o1, h1, l1, c1, fechas, "ES", fric_pts=0.10)
    r2 = evaluar_activo_d1(o2, h2, l2, c2, fechas, "ES", fric_pts=0.10)
    # Las reglas puras dependientes de precios (TSMOM, IBS, VOL_EXP) no pueden filtrar futuro al MTM < cut
    for mec in ("SWING_TSMOM_3H", "SWING_IBS_LONG_TREND", "SWING_VOL_EXP_CONT"):
        np.testing.assert_allclose(r1[mec]["mtm_net"][:cut], r2[mec]["mtm_net"][:cut], atol=1e-12)


def test_k40_hueco_y_telescopico_mtm() -> None:
    # Serie larga con gap bajista fuerte para validar hueco de apertura y conservacion telescopica MTM
    o, h, l, c, fechas = _ohlc_sintetico(350, drift=0.001, seed=21)
    # Inyectar tendencia alcista clara luego un gap bajista extremo en t=280
    for k in range(180, 275):
        c[k] = c[k - 1] * 1.004
        o[k] = c[k - 1]
        h[k] = max(o[k], c[k]) + 0.5
        l[k] = min(o[k], c[k]) - 0.5
    o[275] = c[274] * 0.70  # gap -30% que rompe cualquier stop
    l[275] = o[275] - 1.0
    c[275] = o[275]
    h[275] = o[275] + 0.5

    res = evaluar_activo_d1(o, h, l, c, fechas, "NQ", fric_pts=1.0)
    for mec, d in res.items():
        if mec == "SWING_TSMOM_3H":
            continue
        assert abs(float(d["mtm_net"].sum()) - float(d["tr_r_net"].sum())) < 1e-6


def test_selector_respeta_topes_y_friccion() -> None:
    idx = pd.bdate_range("2015-01-01", periods=600)
    rng = np.random.default_rng(42)
    data = {}
    meta = {}
    # 6 candidatos Equity (4 pasan fric, 2 fallan fric) + 2 Bonds
    for k in range(6):
        cid = f"M{k}__ES" if k < 3 else f"M{k}__NQ"
        s = 0.08 + 0.3 * rng.standard_normal(len(idx))
        data[cid] = s
        meta[cid] = {
            "celda": cid,
            "mecanismo": f"MEC_{k % 2}",
            "inst": "ES" if k < 3 else "NQ",
            "clase": "Equity",
            "fric_r_med": 0.08 if k == 5 else 0.02,
            "tr_dates_dr": idx[::5],
        }
    for k, inst in enumerate(("ZB", "ZN")):
        cid = f"MB_{k}__{inst}"
        data[cid] = 0.07 + 0.3 * rng.standard_normal(len(idx))
        meta[cid] = {
            "celda": cid,
            "mecanismo": f"MEC_B{k}",
            "inst": inst,
            "clase": "Bonds",
            "fric_r_med": 0.015,
            "tr_dates_dr": idx[::5],
        }

    panel = pd.DataFrame(data, index=idx)
    sel = seleccionar_cartera_swing_causal(panel, meta, pd.Timestamp("2020-01-01"))
    assert "M5__NQ" not in sel  # excede fric_r_med=0.05
    n_eq = sum(1 for cid in sel if meta[cid]["clase"] == "Equity")
    n_es = sum(1 for cid in sel if meta[cid]["inst"] == "ES")
    assert n_eq <= 3
    assert n_es <= 2
    assert abs(sum(sel.values()) - 1.0) < 1e-9


def test_caminata_aleatoria_d1_no_gana_neto() -> None:
    o, h, l, c, fechas = _ohlc_sintetico(1200, drift=0.0, seed=99)
    res = evaluar_activo_d1(o, h, l, c, fechas, "GC", fric_pts=0.605)
    for mec, d in res.items():
        if d["n_ops"] >= 10:
            assert float(d["mtm_net"].mean()) < 0.05, f"Random walk anomalo en {mec}"
