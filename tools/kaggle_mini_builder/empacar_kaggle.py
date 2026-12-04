#!/usr/bin/env python3
"""Empaqueta el Mini-Builder en un script autocontenido de 1 archivo listo para `tools/kaggle_launch.py --gpu`."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PKG_DIR = ROOT / "tools" / "kaggle_mini_builder"
CATALOGO = ROOT / "config" / "mini_builder" / "catalogo_bloques.json"
OUT_DEFECTO = PKG_DIR / "mini_builder_kaggle_bundle.py"

ARCHIVOS_A_EMBEBER = (
    "edgelab/holdout.py",
    "tools/kaggle_mini_builder/__init__.py",
    "tools/kaggle_mini_builder/contratos.py",
    "tools/kaggle_mini_builder/bloques_base.py",
    "tools/kaggle_mini_builder/bloques_contexto.py",
    "tools/kaggle_mini_builder/bloques_gatillo.py",
    "tools/kaggle_mini_builder/bloques_salida.py",
    "tools/kaggle_mini_builder/fase1_gpu_matricial.py",
    "tools/kaggle_mini_builder/fase2_cpu_numba.py",
    "tools/kaggle_mini_builder/compositor.py",
    "tools/kaggle_mini_builder/loader_datos.py",
    "tools/kaggle_mini_builder/run_kaggle_mini_builder.py",
    "tools/kaggle_mini_builder/run_motor_mini_builder.py",
    "config/mini_builder/catalogo_bloques.json",
)


def empacar(out_path: Path = OUT_DEFECTO) -> Path:
    embebidos: dict[str, str] = {}
    for rel in ARCHIVOS_A_EMBEBER:
        src = ROOT / rel
        if not src.exists():
            raise FileNotFoundError(f"Falta archivo requerido para bundle Kaggle: {src}")
        embebidos[rel] = src.read_text(encoding="utf-8")

    codigo = (
        '#!/usr/bin/env python3\n'
        '"""Bundle autocontenido del Mini-Builder Kaggle (Fase 1 GPU + 5 Nulos -> Fase 2 CPU Numba).\n'
        'Generado por tools/kaggle_mini_builder/empacar_kaggle.py. No editar a mano.\n'
        '"""\n'
        "from __future__ import annotations\n\n"
        "import os\n"
        "import sys\n"
        "import tempfile\n"
        "from pathlib import Path\n\n"
        f"ARCHIVOS = {json.dumps(embebidos, ensure_ascii=True)}\n\n"
        "def _materializar_y_correr() -> int:\n"
        "    base = Path(tempfile.mkdtemp(prefix='mini_builder_'))\n"
        "    for rel, contenido in ARCHIVOS.items():\n"
        "        dest = base / rel\n"
        "        dest.parent.mkdir(parents=True, exist_ok=True)\n"
        "        dest.write_text(contenido, encoding='utf-8')\n"
        "    (base / 'edgelab' / '__init__.py').touch()\n"
        "    (base / 'tools' / '__init__.py').touch()\n"
        "    sys.path.insert(0, str(base))\n"
        "    os.environ.setdefault('MINI_CATALOGO', str(base / 'config/mini_builder/catalogo_bloques.json'))\n"
        "    if os.environ.get('MINI_MODO', '').lower() == 'motor':\n"
        "        from tools.kaggle_mini_builder import run_motor_mini_builder\n"
        "        return run_motor_mini_builder.main()\n"
        "    from tools.kaggle_mini_builder import run_kaggle_mini_builder\n"
        "    return run_kaggle_mini_builder.main()\n\n"
        "if __name__ == '__main__':\n"
        "    raise SystemExit(_materializar_y_correr())\n"
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(codigo, encoding="utf-8")
    return out_path


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path, default=OUT_DEFECTO)
    args = ap.parse_args()
    dest = empacar(args.out)
    print(f"bundle generado: {dest} ({dest.stat().st_size:,} bytes)")
    print(
        "Comando Kaggle (dry-run / lanzamiento):\n"
        f"  E:\\EdgeLab\\.venv\\Scripts\\python.exe tools/kaggle_launch.py "
        f"--slug nicolasbuttaro/mini-builder-mnq-v1 --script {dest.relative_to(ROOT).as_posix()} "
        f"--need MNQ:2012-02-01:2026-09-29 --gpu --env MINI_INST=MNQ --env MINI_FREQ=1h --dry-run"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
