"""El registro de papers ya medidos apunta a papers y factores que existen."""
import json
from pathlib import Path
R = Path(__file__).resolve().parents[1]


def test_papers_y_factores_existen():
    P = json.loads((R / "config/papers_medidos.json").read_text(encoding="utf-8"))["papers"]; F = {json.loads(x)["id"] for x in (R / "docs/research/FACTORES.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()}
    assert P and all(v["factor"] in F and v["medido"] for v in P.values()) and all((R / f"corpus/ssrn/extraccion/completo/{int(k):04d}.json").exists() for k in P)
