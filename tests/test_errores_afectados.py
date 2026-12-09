"""Un error registrado con resultados afectados (config/errores_afectados.json) no puede seguir sosteniendo evidencia ni ejecución.

Caso que lo motiva (2026-12-09): K68 y K69 decían en texto que el motor V2/V3 estaba afectado y dejaban un «Pendiente (Nico)», pero el
libro de evidencia siguió contando el 0,84 del HOLDOUT A5 y EDGES_PROBABLES y el forward siguieron apuntando a la cartera V3-T."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AF = json.loads((ROOT / "config/errores_afectados.json").read_text(encoding="utf-8"))
AFECTADOS = sorted({Path(d).name for k, v in AF.items() if not k.startswith("_") for d in v["afecta"]})


def test_directorios_afectados_existen():
    for k, v in AF.items():
        if k.startswith("_"): continue
        for d in v["afecta"]:
            assert (ROOT / d).is_dir(), f"{k}: {d} no existe"


def test_libro_de_evidencia_no_usa_afectados_sin_invalidar():
    L = json.loads((ROOT / "docs/research/vias_rentabilidad_20261129/LIBRO_EVIDENCIA.json").read_text(encoding="utf-8"))
    mal = [(c["id"], e["fuente"][:80]) for c in L["candidatas"] for e in c.get("evidencias", [])
           if any(a in e["fuente"] for a in AFECTADOS) and not e.get("invalidada")]
    assert not mal, f"evidencia de un resultado afectado por un error registrado, sin `invalidada`: {mal}"


def test_ejecucion_operativa_no_apunta_a_afectados():
    cfg = (ROOT / "config/cartera/edges_probables.json").read_text(encoding="utf-8")
    fw = (ROOT / "tools/forward_mensual.py").read_text(encoding="utf-8")
    for a in AFECTADOS:
        assert a not in cfg, f"edges_probables.json apunta a {a} (afectado)"
        assert not re.search(rf"^MOTOR\s*=.*{a}", fw, re.M), f"forward_mensual.MOTOR apunta a {a} (afectado)"


def test_cada_k_reciente_de_la_guia_esta_en_el_registro():
    """Todo K desde K68 descrito en la guía de errores que diga «afecta»/«Pendiente» entra al registro legible por código."""
    g = (ROOT / "docs/research/ERRORES_Y_GUARDAS_AGENTE_DEBIAN_20261026.md").read_text(encoding="utf-8")
    ks = {int(m) for m in re.findall(r"\*\*K(\d+),", g) if int(m) >= 68}
    faltan = sorted(k for k in ks if f"K{k}" not in AF)
    assert not faltan, f"K sin entrada en config/errores_afectados.json: {faltan}"
