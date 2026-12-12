"""Multiplicidad del proyecto (2026-12-11): con seis ramas en paralelo cada una contaba sólo sus pruebas. `vista_proyecto` suma, sin
escribir, las campañas que sólo existen en otras ramas abiertas, una vez cada una. Sin red, devuelve la de la rama y lo dice."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import registro_global as RG  # noqa: E402


def _fila(c, fam, n):
    return {"campaign_id": c, "family_id": fam, "n_trials": n, "note": f"docs/research/{c.lower()}/PREREGISTRO.md"}


def test_suma_otras_ramas_una_vez_por_campania(tmp_path):
    reg = tmp_path / "g.jsonl"
    reg.write_text("".join(json.dumps(r) + "\n" for r in [_fila("A", "FA", 3), _fila("B", "FB", 2)]))
    prs = [{"pr": 211, "rama": "r2", "filas": [_fila("A", "FA", 3), _fila("SUB", "SUBASTAS", 2)]},
           {"pr": 207, "rama": "fw", "filas": [_fila("SUB", "SUBASTAS", 2), _fila("FW", "FORWARD", 4)]}]
    before = reg.read_text()
    v = RG.vista_proyecto(fuente=lambda: prs, registro=reg)
    assert v["rama_propia"] == {"campanias": 2, "pruebas": 5}
    assert v["pruebas_proyecto"] == 5 + 2 + 4 and v["campanias_proyecto"] == 4
    assert [(r["pr"], r["pruebas"]) for r in v["ramas"]] == [(211, 2), (207, 4)]
    assert reg.read_text() == before                       # no escribe
    assert "PR 211 +2 (SUBASTAS)" in RG.linea_proyecto(v)


def test_sin_red_devuelve_la_rama_y_lo_dice(tmp_path):
    reg = tmp_path / "g.jsonl"; reg.write_text(json.dumps(_fila("A", "FA", 3)) + "\n")

    def caida():
        raise RuntimeError("sin gh")
    v = RG.vista_proyecto(fuente=caida, registro=reg)
    assert not v["ramas_consultadas"] and v["pruebas_proyecto"] == 3
    assert "sin consultar" in RG.linea_proyecto(v)
