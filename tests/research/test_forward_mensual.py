"""Forward mensual: una foto no se reescribe y el estado marca las series atrasadas."""
import datetime as dt
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

import forward_mensual as F  # noqa: E402


def test_foto_no_se_reescribe():
    existentes = sorted(F.DIR.glob("FOTO_[0-9]*.json"))
    assert existentes, "debe existir al menos una foto commiteada"
    mes = existentes[-1].stem.split("_")[1]
    with pytest.raises(SystemExit, match="no se reescribe"):
        F.foto(mes)


def test_estado_marca_atraso():
    filas = F.estado(dias=7, hoy=dt.date(2030, 1, 1))
    assert filas and all(x["alerta"] for x in filas)
