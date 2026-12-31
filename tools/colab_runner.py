#!/usr/bin/env python3
"""Lanzador unificado de corridas EdgeLab en Google Colab (sin repetir boilerplate).

Uso:
  python tools/colab_runner.py mi_job.py --session edgelab-run --out docs/research/mi_lote/RESULTADOS.json --remote-out /content/out.json

Sube automáticamente `edgelab/sdk/cloud_kit.py` -> `/content/edgelab_cloud_kit.py`,
credenciales de Kaggle (modo 0600), ejecuta el job, descarga el resultado y SIEMPRE
cierra la sesión en `finally` verificando 0 sesiones activas y consumo 0.00/hr.
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLOUD_KIT = ROOT / "edgelab" / "sdk" / "cloud_kit.py"
DEFAULT_COLAB = Path(r"C:\Users\nicoc\AppData\Local\Programs\Python\Python312\Scripts\colab.exe")


def detectar_colab(explicit: str | None = None) -> str:
    if explicit:
        return explicit
    found = shutil.which("colab")
    if found:
        return found
    if DEFAULT_COLAB.exists():
        return str(DEFAULT_COLAB)
    return "colab"


def _run(cmd: list[str], *, check: bool = True, input_text: str | None = None) -> subprocess.CompletedProcess:
    print(">>", " ".join(cmd), flush=True)
    return subprocess.run(cmd, check=check, text=True, input=input_text)


def correr_en_colab(
    job_local: Path,
    *,
    session: str = "edgelab-job",
    out_local: Path | None = None,
    remote_out: str = "/content/resultados.json",
    timeout: int = 1200,
    high_mem: bool = False,
    colab_exe: str | None = None,
    subir_kaggle: bool = True,
) -> int:
    if not job_local.exists():
        raise FileNotFoundError(f"No existe el script: {job_local}")
    colab = detectar_colab(colab_exe)
    created = False
    kdir = Path(os.environ.get("USERPROFILE", os.environ.get("HOME", ""))) / ".kaggle"
    try:
        new_cmd = [colab, "new", "-s", session]
        if high_mem:
            new_cmd.append("--high-mem")
        _run(new_cmd)
        created = True

        if CLOUD_KIT.exists():
            _run([colab, "upload", "-s", session, str(CLOUD_KIT), "/content/edgelab_cloud_kit.py"])
        _run([colab, "upload", "-s", session, str(job_local), "/content/job.py"])

        setup_lines = [
            "import os, shutil, pathlib, sys",
            "sys.path.insert(0, '/content')",
            "k = pathlib.Path('/root/.kaggle'); k.mkdir(parents=True, exist_ok=True)",
        ]
        if subir_kaggle and kdir.exists():
            for fname in ("kaggle.json", "access_token", "credentials.json"):
                src = kdir / fname
                if src.exists():
                    _run([colab, "upload", "-s", session, str(src), f"/content/.kauth_{fname}"])
                    setup_lines.append(
                        f"p=pathlib.Path('/content/.kauth_{fname}'); d=k/'{fname}'; "
                        f"shutil.move(str(p), str(d)); os.chmod(d, 0o600)"
                    )
        _run([colab, "exec", "-s", session, "--timeout", "120"], input_text="\n".join(setup_lines) + "\n")

        exec_code = """
import os, pathlib, runpy, sys
sys.path.insert(0, '/content')
tok_p = pathlib.Path('/root/.kaggle/access_token')
if tok_p.exists():
    os.environ['KAGGLE_API_TOKEN'] = tok_p.read_text(encoding='utf-8').strip()
os.environ['KAGGLE_CONFIG_DIR'] = '/root/.kaggle'
runpy.run_path('/content/job.py', run_name='__main__')
"""
        _run([colab, "exec", "-s", session, "--timeout", str(int(timeout))], input_text=exec_code)

        if out_local is not None:
            out_local.parent.mkdir(parents=True, exist_ok=True)
            _run([colab, "download", "-s", session, remote_out, str(out_local)])
            print(f"[OK] Descargado {out_local} ({out_local.stat().st_size} B)", flush=True)
        return 0
    finally:
        if created:
            _run([colab, "stop", "-s", session], check=False)
        _run([colab, "sessions"], check=False)
        _run([colab, "usage"], check=False)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Ejecuta un script Python en Colab con cloud_kit y cierre seguro.")
    ap.add_argument("job", help="Ruta local del script Python a correr en Colab.")
    ap.add_argument("--session", default="edgelab-job", help="Nombre de sesión Colab.")
    ap.add_argument("--out", help="Ruta local donde guardar el JSON de salida.")
    ap.add_argument("--remote-out", default="/content/resultados.json", help="Ruta remota del resultado en Colab.")
    ap.add_argument("--timeout", type=int, default=1200, help="Timeout en segundos para la ejecución.")
    ap.add_argument("--high-mem", action="store_true", help="Solicitar runtime con memoria alta.")
    ap.add_argument("--colab-exe", help="Ruta explícita a colab.exe.")
    ap.add_argument("--sin-kaggle", action="store_true", help="No subir credenciales de Kaggle.")
    args = ap.parse_args(argv)
    return correr_en_colab(
        Path(args.job),
        session=args.session,
        out_local=Path(args.out) if args.out else None,
        remote_out=args.remote_out,
        timeout=args.timeout,
        high_mem=args.high_mem,
        colab_exe=args.colab_exe,
        subir_kaggle=not args.sin_kaggle,
    )


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
