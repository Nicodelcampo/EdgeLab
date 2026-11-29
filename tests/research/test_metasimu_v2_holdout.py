"""La apertura del HOLDOUT A5 del motor no corre sin la autorización escrita de Nico (K27) y lee exactamente los 51 meses pre-registrados."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

import metasimu_v2_holdout as H  # noqa: E402


def test_leer_bloqueado_sin_autorizacion(monkeypatch):
    monkeypatch.setattr(H, "AUTORIZACION_K27", "")
    with pytest.raises(SystemExit, match="BLOQUEADO"):
        H.leer()


def test_autorizacion_cita_a_nico():
    assert "Nico" in H.AUTORIZACION_K27 and "2026-11-29" in H.AUTORIZACION_K27


def test_meses_holdout_preregistrados():
    m = H.meses_holdout()
    assert len(m) == 51 and m[0][0] == 2010 and max(m) < (2026, 10)


def test_veredicto():
    assert H.veredicto(2.0, 0.1) == "CONFIRMA" and H.veredicto(1.0, 0.1) == "NO_CONCLUYENTE" and H.veredicto(3.0, -0.1) == "EN_CONTRA"
