"""Punto de entrada ejecutable: `python -m edgelab ...`."""
from __future__ import annotations

import sys

from edgelab.cli_workflow import main

if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
