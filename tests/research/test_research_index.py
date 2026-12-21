"""Tests unitarios del índice FTS5/BM25 de investigación (`edgelab.research.research_index`)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from edgelab.research import research_index as RI  # noqa: E402


def _crear_mini_research(tmp_path: Path) -> Path:
    rdir = tmp_path / "docs" / "research"
    (rdir / "camp_ref_20261101").mkdir(parents=True)
    (rdir / "camp_huerfana_20261110").mkdir(parents=True)
    (rdir / "camp_abierta_20261120").mkdir(parents=True)
    (rdir / "HOLDOUT_SELLADO").mkdir(parents=True)

    (rdir / "camp_ref_20261101" / "RESULTADO.md").write_text(
        "# IBS RTH en futuros ES-NQ\nEstado: PISTA_VIVA\nFecha: 2026-11-01\nSharpe neto 1.04 en DESC.\n",
        encoding="utf-8",
    )
    (rdir / "camp_ref_20261101" / "RESUMEN.json").write_text(
        json.dumps({"veredicto": "PISTA_VIVA", "sharpe": 1.04, "resumen": "Rebote IBS RTH ES-NQ 60/40"}),
        encoding="utf-8",
    )
    (rdir / "camp_huerfana_20261110" / "NOTA.md").write_text(
        "# Nota huérfana de prueba\nContenido sobre señal híbrida gamma.\n",
        encoding="utf-8",
    )
    (rdir / "camp_abierta_20261120" / "PREREGISTRO.md").write_text(
        "# Preregistro sin cerrar\nEstado: PRE-REGISTRO\n",
        encoding="utf-8",
    )
    # Archivo sellado que NO debe entrar al índice ni a la auditoría
    (rdir / "HOLDOUT_SELLADO" / "SECRETO.md").write_text(
        "# SECRETO SELLADO\nTokenUnicoSellado12345\n",
        encoding="utf-8",
    )
    (rdir / "SERIES_HOLDOUT_20261001.json").write_text(
        json.dumps({"resumen": "TokenUnicoSellado67890"}),
        encoding="utf-8",
    )
    (rdir / "FACTORES.jsonl").write_text(
        json.dumps({
            "id": "F-DEMO-IBS",
            "fecha": "2026-11-01",
            "estado": "PISTA_VIVA",
            "factor": "IBS RTH futuros ES-NQ",
            "donde": "ES, NQ",
            "evidencia": ["docs/research/camp_ref_20261101/RESULTADO.md"],
            "siguiente": "Seguir observando",
        }) + "\n",
        encoding="utf-8",
    )
    (rdir / "TRIAL_REGISTRY_GLOBAL.jsonl").write_text(
        json.dumps({
            "campaign_id": "camp_ref_20261101",
            "family_id": "IBS",
            "n_trials": 2,
            "note": "docs/research/camp_ref_20261101/PREREGISTRO.md",
        }) + "\n",
        encoding="utf-8",
    )
    return tmp_path


def test_construir_buscar_y_excluir_sellados(tmp_path):
    repo = _crear_mini_research(tmp_path)
    db = repo / "docs" / "research" / "research_index.sqlite"
    info = RI.construir_indice(repo, db)
    assert db.exists()
    assert info["doc_count"] >= 6
    assert info["by_kind"]["md"] == 3
    assert info["by_kind"]["json"] == 1
    assert info["by_kind"]["factor"] == 1
    assert info["by_kind"]["trial"] == 1

    # Búsqueda con puntuación compleja no debe fallar en FTS5
    res = RI.buscar_indice("ES-NQ 60/40 R>=0.1", root=repo, db_path=db, limit=10, auto_build=False)
    assert res and any("camp_ref_20261101" in r["path"] for r in res)

    # Búsqueda con diacríticos normalizados
    res_g = RI.buscar_indice("senal hibrida gamma", root=repo, db_path=db, limit=5, auto_build=False)
    assert res_g and any("camp_huerfana_20261110" in r["path"] for r in res_g)

    # Nada sellado debe aparecer nunca
    assert RI.es_ruta_sellada("docs/research/HOLDOUT_SELLADO/SECRETO.md")
    assert RI.es_ruta_sellada("docs/research/SERIES_HOLDOUT_20261001.json")
    assert RI.buscar_indice("TokenUnicoSellado12345", root=repo, db_path=db, auto_build=False) == []
    assert RI.buscar_indice("TokenUnicoSellado67890", root=repo, db_path=db, auto_build=False) == []


def test_auditar_memoria_detecta_huerfanas_y_abiertos(tmp_path):
    repo = _crear_mini_research(tmp_path)
    au = RI.auditar_memoria(repo)
    assert au["total_subdirs"] == 3
    assert au["open_preregs_count"] == 1
    assert au["preregistros_abiertos"] == ["camp_abierta_20261120"]
    assert "camp_huerfana_20261110" in au["carpetas_huerfanas"]
    assert "camp_abierta_20261120" in au["carpetas_huerfanas"]
    assert "camp_ref_20261101" not in au["carpetas_huerfanas"]
    assert au["factores_por_estado"] == {"PISTA_VIVA": 1}
