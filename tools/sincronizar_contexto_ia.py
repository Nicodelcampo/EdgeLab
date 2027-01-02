#!/usr/bin/env python3
"""§2.1 — Sincroniza AGENTS.md, CLAUDE.md, GEMINI.md y espeja .agents/skills <-> .claude/skills. El texto está en `config/instrucciones_agentes.md`.

Uso:
  python tools/sincronizar_contexto_ia.py --write
  python tools/sincronizar_contexto_ia.py --check
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from edgelab.research.preflight import north_star_sha256  # noqa: E402

FUENTE = "config/instrucciones_agentes.md"      # único texto que se edita
ENFOQUE = "config/enfoque.md"                    # va también en cada mensaje (tools/enfoque.py)
DESTINOS = ("AGENTS.md", "CLAUDE.md", "GEMINI.md")


def plantilla_maestra(root: Path | None = None) -> str:
    base = Path(root) if root is not None else ROOT
    return (base / FUENTE).read_text(encoding="utf-8").replace("@@NS@@", north_star_sha256(base)).replace("@@ENFOQUE@@", (base / ENFOQUE).read_text(encoding="utf-8").strip())


def espejar_skills(root: Path | None = None, dry_run: bool = False) -> list[str]:
    """Sincroniza archivos SKILL.md entre .agents/skills y .claude/skills normalizando a LF.

    Cuando difieren sólo por fin de línea (CRLF/LF), usa `.claude/skills` como canónico
    y normaliza ambos lados a `\\n` para evitar deriva entre Windows y Linux.
    """
    base = Path(root) if root is not None else ROOT
    dir_a = base / ".agents" / "skills"
    dir_c = base / ".claude" / "skills"
    dir_a.mkdir(parents=True, exist_ok=True)
    dir_c.mkdir(parents=True, exist_ok=True)

    nombres = sorted({p.name for p in dir_a.iterdir() if p.is_dir()} | {p.name for p in dir_c.iterdir() if p.is_dir()})
    cambios: list[str] = []
    for nom in nombres:
        fa = dir_a / nom / "SKILL.md"
        fc = dir_c / nom / "SKILL.md"
        if fa.exists() and not fc.exists():
            cambios.append(f".claude/skills/{nom}/SKILL.md")
            if not dry_run:
                fc.parent.mkdir(parents=True, exist_ok=True)
                txt = fa.read_bytes().decode("utf-8").replace("\r\n", "\n")
                fc.write_text(txt, encoding="utf-8", newline="\n")
                fa.write_text(txt, encoding="utf-8", newline="\n")
        elif fc.exists() and not fa.exists():
            cambios.append(f".agents/skills/{nom}/SKILL.md")
            if not dry_run:
                fa.parent.mkdir(parents=True, exist_ok=True)
                txt = fc.read_bytes().decode("utf-8").replace("\r\n", "\n")
                fa.write_text(txt, encoding="utf-8", newline="\n")
                fc.write_text(txt, encoding="utf-8", newline="\n")
        elif fa.exists() and fc.exists():
            raw_a = fa.read_bytes().decode("utf-8")
            raw_c = fc.read_bytes().decode("utf-8")
            na = raw_a.replace("\r\n", "\n")
            nc = raw_c.replace("\r\n", "\n")
            if na != nc:
                # Si hay diferencia de contenido, se toma `.claude/skills` como fuente canónica determinista.
                cambios.append(fa.relative_to(base).as_posix())
                if not dry_run:
                    fa.write_text(nc, encoding="utf-8", newline="\n")
                    fc.write_text(nc, encoding="utf-8", newline="\n")
            elif "\r\n" in raw_a or "\r\n" in raw_c:
                if "\r\n" in raw_a:
                    cambios.append(fa.relative_to(base).as_posix())
                    if not dry_run:
                        fa.write_text(na, encoding="utf-8", newline="\n")
                if "\r\n" in raw_c:
                    cambios.append(fc.relative_to(base).as_posix())
                    if not dry_run:
                        fc.write_text(nc, encoding="utf-8", newline="\n")
    return cambios


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Sincroniza AGENTS.md, CLAUDE.md, GEMINI.md y skills.")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--write", action="store_true")
    g.add_argument("--check", action="store_true")
    args = ap.parse_args(argv)

    texto = plantilla_maestra(ROOT)
    if args.write:
        for rel in DESTINOS:
            (ROOT / rel).write_text(texto, encoding="utf-8", newline="\n")
        espejar_skills(ROOT, dry_run=False)
        print("escrito AGENTS.md, CLAUDE.md, GEMINI.md y skills espejadas")
        return 0

    diffs = [
        rel
        for rel in DESTINOS
        if not (ROOT / rel).exists()
        or (ROOT / rel).read_bytes().decode("utf-8").replace("\r\n", "\n") != texto
    ]
    diffs += espejar_skills(ROOT, dry_run=True)
    if diffs:
        print("DESINCRONIZADO:", diffs)
        return 1
    print("OK: contexto IA y skills sincronizados")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
