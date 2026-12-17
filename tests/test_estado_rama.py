"""estado.py tiene que leer la rama declarada en el CLAUDE.md de verdad: el 2026-12-16 el formato cambió y daba OK sin comparar nada."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import estado as E


def test_lee_la_rama_del_claude_md_vigente_y_del_formato_viejo():
    assert E.rama_declarada() == "foundation/f0b-compatibility-probe"
    assert E.leer_rama("Branch de trabajo:\n`x/y`") == "x/y"
    assert E.leer_rama("sin rama") is None


def test_un_main_local_que_sigue_a_la_declarada_cuenta_como_la_declarada():
    assert E.rama_remota("main", "origin/foundation/f0b-compatibility-probe") == "foundation/f0b-compatibility-probe"
    assert E.rama_remota("otra", "") == "otra"
