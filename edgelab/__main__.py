"""Punto de entrada ejecutable: `python -m edgelab ...`."""
from __future__ import annotations

import os
import sys

from edgelab.cli_workflow import main

if __name__ == "__main__":
    try: cod = main(sys.argv[1:]); sys.stdout.flush()
    except BrokenPipeError: os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno()); cod = 0      # `| head` cerró la salida: no es un error (20 veces en una sesión)
    raise SystemExit(cod)
