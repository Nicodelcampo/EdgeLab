"""LECTURA-A1 firmada por Nico (2026-12-08, «Si firmo la enmienda»): lo que se activa (§4 de la enmienda).

1. Todo pre-registro nuevo lleva «Pregunta 1:» y «Pregunta 2:» (preflight.validar_preregistro).
2. Todo RESULTADO nuevo lleva «Lectura en dos preguntas:» con la salida de lectura_dos_preguntas.decidir.
Las excepciones (documentos anteriores) son listas cerradas."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_resultados_nuevos_llevan_dos_preguntas():
    base = set(json.loads((ROOT / "config/resultados_sin_dos_preguntas.json").read_text(encoding="utf-8")))
    mal = [p.relative_to(ROOT).as_posix() for p in ROOT.glob("docs/research/**/RESULTADO*.md")
           if p.relative_to(ROOT).as_posix() not in base and "Lectura en dos preguntas:" not in p.read_text(encoding="utf-8", errors="ignore")]
    assert not mal, "falta «Lectura en dos preguntas:» (LECTURA-A1):\n" + "\n".join(mal)


def test_listas_cerradas():
    pre = json.loads((ROOT / "config/preregistros_sin_dos_preguntas.json").read_text(encoding="utf-8"))
    res = json.loads((ROOT / "config/resultados_sin_dos_preguntas.json").read_text(encoding="utf-8"))
    assert len(pre) <= 356 and len(res) <= 348, "las excepciones no crecen"


def test_preregistro_nuevo_sin_dos_preguntas_falla(tmp_path):
    from edgelab.research.preflight import validar_preregistro
    p = tmp_path / "docs/research/x/PREREGISTRO.md"; p.parent.mkdir(parents=True)
    (tmp_path / "docs/NORTH_STAR.md").write_bytes((ROOT / "docs/NORTH_STAR.md").read_bytes())
    p.write_text("nada\n", encoding="utf-8")
    errs = validar_preregistro(p, tmp_path, exigir_commit=False)
    assert any("Pregunta 1" in e for e in errs) and any("Pregunta 2" in e for e in errs)
    p.write_text("Pregunta 1: x\nPregunta 2: y\n", encoding="utf-8")
    errs = validar_preregistro(p, tmp_path, exigir_commit=False)
    assert not any("Pregunta" in e for e in errs)


def test_enmienda_firmada():
    t = (ROOT / "docs/incidents/AMENDMENT_LECTURA-A1_2026-12-08.md").read_text(encoding="utf-8")
    assert "Estado: VIGENTE" in t
