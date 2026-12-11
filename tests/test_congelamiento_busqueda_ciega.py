import json
from edgelab.autopilot import generate as G


def test_congelamiento_activo_en_el_repo():
    assert G.busqueda_ciega_congelada()


def test_sin_archivo_no_congela(tmp_path):
    assert not G.busqueda_ciega_congelada(tmp_path)


def test_congelado_solo_campanas_fuera_de_ciega(monkeypatch):
    class C:
        def __init__(s, cid, cfg): s.cid, s.cfg, s.score = cid, cfg, 0
    monkeypatch.setattr(G, "busqueda_ciega_congelada", lambda repo=None: True)
    monkeypatch.setattr(G, "rules", lambda ev, lits: [C("regla", {})])
    monkeypatch.setattr(G, "campanas_grilla", lambda: [C("ciega", {}), C("banco", {"fuera_de_ciega": True, "motivo_fuera_de_ciega": "banco"})])
    monkeypatch.setattr(G, "score", lambda c, o, l: c)
    monkeypatch.setattr(G, "load_json", lambda p: {})
    assert [c.cid for c in G.generate([])] == ["banco"]
