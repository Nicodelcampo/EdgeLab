"""Calibración de tools/vias_rentabilidad.py: el posterior de grilla coincide con la fórmula conjugada, la selección no entra a la
verosimilitud y la cartera de patas independientes suma información como sqrt(sum mu^2)."""
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

import vias_rentabilidad as V  # noqa: E402


def _cand(mu0=0.0, tau=0.5, evs=()):
    return dict(id="X", prior=dict(mu0=mu0, tau=tau), evidencias=list(evs))


def test_sin_evidencia_es_el_prior():
    p = V.posterior(_cand(0.2, 0.3))
    assert abs(p["media"] - 0.2) < 1e-3 and abs(p["sd"] - 0.3) < 1e-3 and p["peso_dato"] < 1e-6


def test_conjugado_normal():
    e = dict(fuente="h", tipo="holdout", sharpe=1.0, meses=48, h=0.1)
    p = V.posterior(_cand(0.0, 0.5, [e]))
    v = 12 / 48 + 0.01
    prec = 1 / 0.25 + 1 / v
    assert abs(p["media"] - (1.0 / v) / prec) < 2e-3
    assert abs(p["sd"] - math.sqrt(1 / prec)) < 2e-3
    assert abs(p["p_pos"] - V.phi(p["media"] / p["sd"])) < 2e-3


def test_seleccion_no_entra():
    sel = dict(fuente="dev", tipo="seleccion", sharpe=3.0, meses=200)
    assert abs(V.posterior(_cand(0.0, 0.5, [sel]))["media"]) < 1e-3


def test_mezcla_media():
    c = dict(id="M", prior=dict(mezcla=[dict(p=0.3, mu0=1.0, tau=0.2), dict(p=0.7, mu0=0.0, tau=0.1)]), evidencias=[])
    assert abs(V.posterior(c)["media"] - 0.3) < 2e-3


def test_cartera_independiente_suma_informacion():
    post = {k: dict(media=0.5, sd=0.0001) for k in ("A", "B")}
    r = V.cartera(["A", "B"], post, {}, rho_err=0.0, vol_max=0.10)
    assert abs(r["sharpe"] - 0.5 * math.sqrt(2)) < 1e-6
    assert abs(r["pesos"]["A"] - 0.5) < 1e-6 and r["vol_objetivo"] == 0.10


def test_cartera_descarta_media_negativa():
    post = dict(A=dict(media=0.5, sd=0.1), B=dict(media=-0.2, sd=0.1))
    r = V.cartera(["A", "B"], post, {"A|B": {"r": 0.0}})
    assert set(r["pesos"]) == {"A"}


def test_libro_vigente_corre():
    import json
    libro = json.loads(V.LIBRO.read_text(encoding="utf-8"))
    r = V.evaluar(libro)
    assert set(r["vias"]) == {v["id"] for v in libro["vias"]}
    assert all(0.0 <= p["p_pos"] <= 1.0 for p in r["post"].values())
