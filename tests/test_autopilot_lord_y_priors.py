"""Tests de `LordFDRAdapter` y priors desde `FACTORES.jsonl` en `edgelab.autopilot`."""
from __future__ import annotations

import json
import sys
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from edgelab.autopilot.fdr_lord import LordFDRAdapter  # noqa: E402
from edgelab.autopilot.selector import cargar_priors_factores, rank  # noqa: E402


def test_lord_fdr_adapter_bid_settle_release(tmp_path):
    ad = LordFDRAdapter(tmp_path / "libro_lord.json", alfa=0.05, permitir_otra_ruta=True, familia_default="TEST_FAM")
    w0 = ad.wealth
    assert w0 > 0.0

    a1 = ad.bid("c1", n_tests=3)
    assert a1 > 0.0
    assert ad.open_bid("c1") is not None
    # Idempotente
    assert ad.bid("c1", n_tests=3) == a1

    w1 = ad.settle("c1", rejections=1, p_min=0.001)
    assert ad.open_bid("c1") is None
    assert w1 > 0.0

    ad.bid("c2", n_tests=2)
    assert ad.release("c2", "fallo previo") is True
    assert ad.open_bid("c2") is None
    assert ad.release("c2", "ya liberada") is False


def test_selector_priors_desde_factores(tmp_path):
    rdir = tmp_path / "docs" / "research"
    rdir.mkdir(parents=True)
    rows = [
        {"id": "F-IBS-1", "estado": "PISTA_VIVA", "donde": "ES", "factor": "ibs"},
        {"id": "F-IBS-2", "estado": "PISTA_VIVA", "donde": "ES", "factor": "ibs2"},
        {"id": "F-MALO-1", "estado": "NO_REPETIR", "donde": "GC", "factor": "bad"},
        {"id": "F-MALO-2", "estado": "NO_REPETIR", "donde": "GC", "factor": "bad2"},
    ]
    (rdir / "FACTORES.jsonl").write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")
    priors = cargar_priors_factores(tmp_path)
    assert priors["IBS"][0] > priors["MALO"][0]
    assert priors["MALO"][1] > priors["IBS"][1]

    class _FakeLedger:
        def seen(self, *_a):
            return False

    cands = [
        SimpleNamespace(family="IBS", group="g1", est_seconds=600, spec_hash=lambda: "h1", run_id="r1"),
        SimpleNamespace(family="MALO", group="g1", est_seconds=600, spec_hash=lambda: "h2", run_id="r2"),
    ]
    ranked = rank(cands, [], _FakeLedger(), seed=42, explore_floor=0.0, family_priors=priors)
    assert len(ranked) == 2
