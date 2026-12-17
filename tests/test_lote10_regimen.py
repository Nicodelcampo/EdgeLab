"""tools/lote10_regimen.py: ventana de régimen fija, piezas y curvas sólo dentro de ella, criterio de estabilidad (datos sintéticos)."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "tools"))

import lote10_regimen as G  # noqa: E402


def _ses(n, semilla):
    meses = [m for m in G.meses_ventana()] + [200901, 201001, 201101]
    rng = np.random.default_rng(semilla)
    return np.array([int(rng.choice(meses)) * 100 + int(rng.integers(1, 28)) for _ in range(n)])


def test_ventana_declarada():
    assert G.VENTANA == (20200101, 20260930)
    assert set(G.PIEZAS_REG) == {"R", "Z", "SOM", "FRANKLIN"} and "FILTRO" not in G.PRUEBAS_REG
    m = G.meses_ventana(); assert m[0] >= 202001 and m[-1] <= 202609


def test_curva_solo_en_ventana_y_estable():
    rng = np.random.default_rng(1); s = _ses(3000, 2)
    O = pd.DataFrame(dict(ses=s, bruto=np.where(G.en_ventana(s), 0.5, -0.5) + rng.normal(0, 0.3, len(s)), costo=0.05))
    O["R"] = O.bruto - O.costo
    r = G._curvas({"X": O}, G.meses_ventana())
    c = r["por"]["X"]
    assert c["curva"]["R_op"] > 0.3 and c["explicacion"]["antes"]["bruto"] < 0 and c["explicacion"]["regimen"]["bruto"] > 0
    assert c["nominada_bh"] and c["estable_regimen"]


def test_piezas_regimen():
    rng = np.random.default_rng(4); s = _ses(1500, 5)
    P = pd.DataFrame(dict(estrategia="R", ses=s, f=s, FAB=rng.normal(0.2, 1, len(s)), CIERRE=rng.normal(0, 1, len(s)),
                          SINSTOP=rng.normal(0, 1, len(s)), LARGO=rng.normal(0, 1, len(s)), OTRO_DIA=rng.normal(0, 1, len(s))))
    r = G.leer_piezas(P)
    assert r["estrategias"]["R"]["n"] == int(G.en_ventana(s).sum())
    assert set(r["p"]) == {f"R__{k}" for k in G.PRUEBAS_REG}
