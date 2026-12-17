"""Triage de propuestas externas: encaje con lo declarado y choques con NO_REPETIR que la idea no nombra."""
import json

from edgelab.research import triage_ideas as T


def test_estados(tmp_path):
    ideas = [dict(id="A", titulo="algo nuevo", cuenta="swing_prop", ops_mes=6, ops_rep=200),
             dict(id="B", titulo="poco", cuenta="swing_prop", ops_mes=1, ops_rep=20)]
    f = tmp_path / "p.json"; f.write_text(json.dumps(dict(ideas=ideas)), encoding="utf-8")
    est = {r["id"]: r["estado"] for r in T.triage(f)}
    assert est["B"] == "NO_ENCAJA" and est["A"] in ("LIMPIA", "VARIANTE_DECLARADA", "CHOCA_SIN_EXPLICAR")
    assert "| `B` | swing_prop | NO_ENCAJA |" in T.markdown(f, T.triage(f))
