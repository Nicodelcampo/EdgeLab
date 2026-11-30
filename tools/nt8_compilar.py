"""Compila estrategias NT8 del repo FUERA de NinjaTrader (mono mcs + stub de la API en tools/nt8_stub/NT8Stub.cs).

Atrapa: archivos que faltan (dependencias entre .cs), nombres o tipos inexistentes, choques de nombres entre archivos que NT8
compila juntos y C# inválido. No ejecuta nada ni prueba el comportamiento (eso es `tools/nt8_cartera_paridad.py`); tampoco
reemplaza compilar en NT8: el stub cubre la superficie que usan las canastas, y un miembro que falte se agrega con la firma de la
documentación de NT8.

Uso:
  python tools/nt8_compilar.py                 # canastas: EdgeLabCartera (+ motores, libro y núcleo) y EdgeLabCanasta
  python tools/nt8_compilar.py A.cs B.cs ...   # cualquier conjunto (rutas relativas a nt8/strategies o absolutas)
"""
from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NT8 = ROOT / "nt8" / "strategies"
STUB = ROOT / "tools" / "nt8_stub" / "NT8Stub.cs"
CANASTAS = ["EdgeLabFundedSyncCore.cs", "EdgeLabCarteraEngines.cs", "EdgeLabCarteraBook.cs", "EdgeLabCartera.cs", "EdgeLabCanasta.cs"]


def compilar(archivos: list[str]) -> tuple[bool, str]:
    mcs = shutil.which("mcs")
    if mcs is None:
        return False, "no hay mono mcs (apt-get install mono-mcs)"
    rutas = [Path(a) if Path(a).is_absolute() else NT8 / a for a in archivos]
    faltan = [str(r) for r in rutas if not r.exists()]
    if faltan:
        return False, "faltan: " + ", ".join(faltan)
    with tempfile.TemporaryDirectory() as tmp:
        cmd = [mcs, "/nologo", "/target:library", f"/out:{Path(tmp) / 'nt8_check.dll'}", "/r:System.dll", "/r:System.Core.dll",
               str(STUB), *map(str, rutas)]
        r = subprocess.run(cmd, capture_output=True, text=True)
    return r.returncode == 0, (r.stdout + r.stderr).strip()


def main(argv: list[str]) -> int:
    ok, salida = compilar(argv or CANASTAS)
    print(salida)
    print("COMPILA" if ok else "NO COMPILA")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
