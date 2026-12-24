#!/usr/bin/env python3
"""Wrapper CLI para el índice FTS5/BM25 de investigación (`edgelab.research.research_index`)."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from edgelab.research import research_index as RI  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Construye, audita y consulta docs/research/research_index.sqlite.")
    ap.add_argument("--build", action="store_true", help="Reconstruye el índice FTS5 local.")
    ap.add_argument("--audit", action="store_true", help="Audita carpetas huérfanas, preregistros abiertos y factores.")
    ap.add_argument("--query", help="Consulta BM25.")
    ap.add_argument("--limit", type=int, default=12)
    ap.add_argument("--kind", choices=("md", "json", "factor", "trial", "rama"))
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    out: dict = {}
    if args.build or (not args.audit and not args.query):
        out["build"] = RI.construir_indice(ROOT)
    if args.audit:
        out["audit"] = RI.auditar_memoria(ROOT)
    if args.query:
        out["query"] = args.query
        out["results"] = RI.buscar_indice(args.query, root=ROOT, limit=args.limit, kind=args.kind, auto_build=True)

    if args.json:
        print(json.dumps(out, indent=2, ensure_ascii=False))
        return 0

    if "build" in out:
        b = out["build"]
        print(f"build: {b['doc_count']} docs ({b['by_kind']}) -> {b['db_path']}")
    if "audit" in out:
        au = out["audit"]
        print(
            f"audit: subdirs={au['total_subdirs']} preregistros_abiertos={au['open_preregs_count']} "
            f"huerfanas={au['orphan_dirs_count']} factores={au['factores_por_estado']}"
        )
    if "results" in out:
        for r in out["results"]:
            print(f"[{r['kind']}] {r['path']} ({r['family']} | {r['status'] or '-'}) — {r['title'][:90]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
