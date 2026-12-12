from pathlib import Path

import numpy as np
import pandas as pd

from edgelab.generador_prior import literatura as L


def test_rachas_cerca_y_fin_de_mes():
    assert L.rachas([20150210, 20150211, 20150212, 20150224, 20150227, 20150302]) == [(20150210, 20150212), (20150224, 20150224),
                                                                                        (20150227, 20150302)]
    c = L.cerca_de_subasta([20150211], lejos=2)
    assert {20150209, 20150213} <= c and 20150216 not in c and 20150206 not in c
    assert L.fin_de_mes(20150225) and not L.fin_de_mes(20150224) and L.fin_de_mes(20150227)


def test_calendario_del_repo_solo_cupon_nominal():
    cal = pd.read_csv(Path(__file__).resolve().parents[2] / L.CALENDARIO)
    assert set(cal["plazo_anios"]) == {2, 3, 5, 7, 10, 20, 30} and cal["auction_date"].max() <= "2026-09-30"
    r = L.rachas(cal["auction_date"])
    assert 2.0 < len(r) / 256 < 3.0                       # ≈ 2,4 rachas por mes entre 2005-06 y 2026-09


def _panel(n=500, subastas=(), salto=0.003):
    f = [int(d.strftime("%Y%m%d")) for d in pd.bdate_range("2012-01-02", periods=n)]
    r = np.random.default_rng(3).normal(0, 0.0008, n); pos = {d: k for k, d in enumerate(f)}
    for a, b in L.rachas(subastas):
        r[pos[a]] -= salto; r[pos[b] + 1] += salto           # baja en las 24 h previas a la racha, sube en las 24 h posteriores
    px = 120 * np.exp(np.cumsum(r))
    P = pd.DataFrame(dict(fecha=f, px_1300=px, cierre=px, bloque="DESC", consec=True, roll=False)); P.loc[0, "consec"] = False
    return P


def test_piernas_cobran_el_descuento_y_el_placebo_queda_lejos():
    base = _panel(); f = base.fecha.tolist()
    subastas = {f[k + j] for k in range(30, 480, 10) for j in (0, 1, 2)}       # rachas de 3 días cada 10 sesiones
    P = _panel(subastas=subastas); cerca = L.cerca_de_subasta(subastas)
    for pierna in L.PIERNAS:
        E = L.eventos_subasta(P, subastas, pierna, fric_pts=0.0)
        ev, pl = E[E.tipo == "evento"], E[E.tipo == "placebo"]
        assert len(ev) == len(L.rachas(subastas)) and (ev.r_bruto > 0).all()
        assert len(pl) > 20 and not set(pl.fecha) & cerca and abs(pl.r_bruto.mean()) < ev.r_bruto.mean() / 5
    E = L.eventos_subasta(P, subastas, "SUBASTA_POST_LARGO", fric_pts=0.05)
    assert (E.r_neto < E.r_bruto).all()
