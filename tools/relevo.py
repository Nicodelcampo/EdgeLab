"""Contrasta puntas revisadas y publicadas sin ejecutar código de otras ramas."""

from __future__ import annotations

import argparse
import csv
import io
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
RUTAS = (
    "edgelab",
    "tools",
    "config",
    "tests",
    ".claude",
    ".codex",
    ".gemini",
    "docs/transferencias",
    "docs/research/FACTORES.jsonl",
    "docs/research/HOLDOUT_VENTANAS.jsonl",
)
LIBRO = "docs/research/FACTORES.jsonl"


def git(*args, timeout=6):
    return subprocess.run(
        ["git", *args],
        cwd=ROOT,
        check=True,
        text=True,
        encoding="utf-8",
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        timeout=timeout,
        env={**os.environ, "GIT_TERMINAL_PROMPT": "0", "GIT_NO_LAZY_FETCH": "1"},
    ).stdout


def diferencias(previas, remotas):
    return [
        (rama, base, remotas.get(rama))
        for rama, base in previas.items()
        if remotas.get(rama) != base
    ]


def consultar(forzar=False, detalle=False):
    refs = json.loads((ROOT / "config/relevo.json").read_text(encoding="utf-8"))
    cache = ROOT / git("rev-parse", "--git-path", "edgelab-relevo.json").strip()
    datos = {}
    if (
        not forzar
        and cache.is_file()
        and 0 <= time.time() - cache.stat().st_mtime < 900
    ):
        try:
            datos = json.loads(cache.read_text(encoding="utf-8"))
        except ValueError:
            pass
    if not datos or datos.get("refs") != refs:
        raw = git(
            "ls-remote",
            "--heads",
            "origin",
            *[f"refs/heads/{r}" for r in refs],
            timeout=5,
        )
        remotas = {
            ref.removeprefix("refs/heads/"): sha
            for sha, ref in (l.split() for l in raw.splitlines())
        }
        tmp = cache.with_suffix(f".{os.getpid()}.tmp")
        tmp.write_text(json.dumps(dict(refs=refs, remotas=remotas)), encoding="utf-8")
        tmp.replace(cache)
    else:
        remotas = datos["remotas"]
    lineas = []
    for rama, base, sha in diferencias(refs, remotas):
        if not sha:
            lineas.append(f"Rama no disponible: {rama}. Verificar relevo.")
            continue
        lineas.append(
            f"Revisar {rama} {base[:8]} → {sha[:8]} antes de medir. python tools/relevo.py --detalle"
        )
        if detalle:
            for oid in [base, sha]:
                if not re.fullmatch("[a-f0-9]{40}", oid):
                    raise ValueError("Identificador no válido")
                try:
                    git("cat-file", "-e", oid + "^{commit}")
                except subprocess.CalledProcessError:
                    git(
                        "fetch",
                        "--no-write-fetch-head",
                        "--no-tags",
                        "--filter=blob:none",
                        "--depth=1",
                        "origin",
                        oid,
                        timeout=45,
                    )
            lineas.extend(
                git(
                    "diff",
                    "--no-ext-diff",
                    "--no-renames",
                    "--name-status",
                    base,
                    sha,
                    "--",
                    *RUTAS,
                ).splitlines()
            )
    return lineas


def aviso(forzar=False, detalle=False):
    try:
        return "\n".join(consultar(forzar, detalle))
    except (OSError, ValueError, subprocess.SubprocessError, KeyError) as e:
        return f"Sin verificación de ramas ({type(e).__name__}). Usar versión local y reintentar con python tools/relevo.py --detalle."


def incorporar(sha, root=ROOT):
    """Sólo metadatos publicados. No lee los experimentos ni reemplaza fichas existentes."""
    if sha not in json.loads((root / "config/relevo.json").read_text()).values():
        raise ValueError("Integrar sólo una revisión registrada")
    local = root / LIBRO
    existentes = {
        x["id"]: x
        for x in map(json.loads, local.read_text(encoding="utf-8").splitlines())
    }
    entradas = list(
        map(json.loads, git("show", sha + ":" + LIBRO, timeout=60).splitlines())
    )
    mapa = root / "docs/evidencia/fuentes_factores.csv"
    filas = (
        list(csv.reader(io.StringIO(mapa.read_text(encoding="utf-8"))))[1:]
        if mapa.exists()
        else []
    )
    nuevas = []
    for x in entradas:
        previo = existentes.get(x["id"])
        if previo:
            if any(
                previo.get(k) != x.get(k) for k in set(x) - {"evidencia"}
            ) or previo.get("rutas_originales", previo.get("evidencia")) != x.get(
                "evidencia"
            ):
                raise ValueError(f"Conflicto de factor {x['id']}")
            continue
        for ruta in x["evidencia"]:
            if ruta.startswith(("/", "\\")) or ".." in Path(ruta).parts:
                raise ValueError("Ruta no válida")
            filas.append(
                [
                    x["id"],
                    sha,
                    ruta,
                    f"https://github.com/Nicodelcampo/EdgeLab/blob/{sha}/"
                    + quote(ruta),
                ]
            )
        x["rutas_originales"] = x["evidencia"]
        x["evidencia"] = [mapa.relative_to(root).as_posix()]
        x["evidencia"].extend(p for p in x["rutas_originales"] if (root / p).is_file())
        nuevas.append(json.dumps(x, ensure_ascii=False))
        existentes[x["id"]] = x
    if nuevas:
        with mapa.open("w", encoding="utf-8", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["id", "commit", "ruta", "fuente"])
            w.writerows(filas)
        with local.open("a", encoding="utf-8") as f:
            f.write("\n".join(nuevas) + "\n")
    return len(nuevas)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--detalle", action="store_true")
    p.add_argument("--factores", metavar="SHA_REVISADO")
    args = p.parse_args()
    if args.factores:
        print(incorporar(args.factores), "factores agregados")
    else:
        mensaje = aviso(True, args.detalle)
        print(
            mensaje or "Las ramas vigiladas coinciden con las revisiones registradas."
        )
        sys.exit(int(bool(mensaje)))
