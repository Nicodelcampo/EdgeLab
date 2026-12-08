"""Frecuencia (Nico 2026-11-19 y 2026-12-08): preferir más operaciones si el resultado POR MES es igual o mejor.

1. Todo pre-registro nuevo declara «Frecuencia:» (preflight.validar_preregistro).
2. Todo RESULTADO nuevo lleva la línea «Frecuencia:» (R/mes, ops/mes, t mensual, % meses +) de diagnostico_grilla.frecuencia.
Las excepciones (documentos anteriores al 2026-12-08) son listas cerradas."""
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def test_resultados_nuevos_llevan_frecuencia():
    base = set(json.loads((ROOT / "config/resultados_sin_frecuencia.json").read_text(encoding="utf-8")))
    mal = [p.relative_to(ROOT).as_posix() for p in ROOT.glob("docs/research/**/RESULTADO*.md")
           if p.relative_to(ROOT).as_posix() not in base and "Frecuencia:" not in p.read_text(encoding="utf-8", errors="ignore")]
    assert not mal, "falta «Frecuencia:» (edgelab.research.diagnostico_grilla.frecuencia):\n" + "\n".join(mal)


def test_listas_cerradas():
    pre = json.loads((ROOT / "config/preregistros_sin_frecuencia.json").read_text(encoding="utf-8"))
    res = json.loads((ROOT / "config/resultados_sin_frecuencia.json").read_text(encoding="utf-8"))
    assert len(pre) <= 355 and len(res) <= len(set(res)) and len(res) <= 400, "las excepciones no crecen"


def test_preregistro_nuevo_sin_frecuencia_falla(tmp_path):
    from edgelab.research.preflight import validar_preregistro
    p = tmp_path / "docs/research/x/PREREGISTRO.md"; p.parent.mkdir(parents=True)
    (tmp_path / "docs/NORTH_STAR.md").write_bytes((ROOT / "docs/NORTH_STAR.md").read_bytes())
    p.write_text("Estado: PRE-REGISTRO\n", encoding="utf-8")
    assert any("Frecuencia" in e for e in validar_preregistro(p, tmp_path, exigir_commit=False))
    p.write_text("Estado: PRE-REGISTRO\nFrecuencia: ≈ 3 ops/mes; se compara contra la variante de 6 ops/mes en R/mes\n", encoding="utf-8")
    assert not any("Frecuencia" in e for e in validar_preregistro(p, tmp_path, exigir_commit=False))


def test_linea_frecuencia_cuenta_meses_vacios():
    from edgelab.research.diagnostico_grilla import frecuencia
    d = frecuencia(pd.DataFrame(dict(R=[1.0, 1.0, -0.5], mes=["a", "a", "b"])), meses_totales=4)
    assert d["meses"] == 4 and abs(d["ops_mes"] - 0.75) < 1e-9 and abs(d["r_mes"] - 0.375) < 1e-9 and d["pct_meses_pos"] == 0.25
    assert d["linea"].startswith("Frecuencia:")
