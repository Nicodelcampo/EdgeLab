"""Catálogo de evidencia publicada. Sólo metadatos de Git, nunca series ni operaciones."""
import argparse
import csv
import io
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs/evidencia"
BASE = "42323286f49252b45149693bf6e714aed750a4ae"
AREAS = ("docs/research", "docs/cartera", "docs/estrategias", "docs/incidents", "docs/transferencias")
REFS = OUT / "ramas.json"
HISTORY = OUT / "procedencia.csv"
LOCAL = OUT / "vigente.csv"


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT).decode()


def entries(raw):
    result = {}
    for line in raw.split("\0"):
        if line:
            meta, path = line.split("\t", 1)
            if path.endswith((".md", "/FACTORES.jsonl")):
                result[path] = meta.split()[1]
    return result


def tree(sha):
    raw = git("ls-tree", "-rz", "--format=%(objectmode) %(objectname)%x09%(path)", sha, "--", *AREAS)
    return entries(raw)


def table(header, rows):
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(header)
    writer.writerows(sorted(rows))
    return buf.getvalue()


def heads():
    return {ref.removeprefix("refs/heads/"): sha for sha, ref in
            (line.split() for line in git("ls-remote", "--heads", "origin").splitlines())}


def changes(previous, remote):
    return {k: v for k, v in remote.items() if previous.get(k) != v}


def collect(records, name, sha, paths):
    for path, blob in paths.items():
        records.setdefault((path, blob), (name, sha))


def refresh(previous, pending, save):
    records = {}
    if HISTORY.exists():
        with HISTORY.open(encoding="utf8") as f:
            for r in csv.DictReader(f):
                records[r["ruta"], r["blob"]] = r["rama"], r["commit"]
    known = set(records) | set(entries(git("ls-files", "-sz", "--", *AREAS)).items())
    for name, sha in sorted(pending.items(), key=lambda item: (item[1] != BASE, item[0])):
        if subprocess.run(["git", "--no-lazy-fetch", "cat-file", "-e", sha + "^{commit}"],
                          cwd=ROOT, stderr=subprocess.DEVNULL).returncode:
            git("fetch", "--no-tags", "--depth=1", "--filter=blob:none", "origin", sha)
        collect(records, name, sha, tree(sha))
    if not save:
        for path, blob in sorted(set(records) - known):
            print("Falta", path, blob, records[path, blob][0])
        return int(bool(set(records) - known))
    rows = [(p, b, n, s, f"https://github.com/Nicodelcampo/EdgeLab/blob/{s}/{p}")
            for (p, b), (n, s) in records.items()]
    HISTORY.write_text(table(["ruta", "blob", "rama", "commit", "fuente"], rows), encoding="utf8")
    REFS.write_text(json.dumps(previous | pending, indent=2, sort_keys=True) + "\n", encoding="utf8")


    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--write", action="store_true", help="actualizar desde el índice de Git tras git add")
    mode.add_argument("--remoto", action="store_true", help="avisar si hay evidencia remota sin registrar")
    mode.add_argument("--sincronizar", action="store_true", help="incorporar versiones remotas al catálogo histórico")
    args = parser.parse_args()
    if args.remoto or args.sincronizar:
        previous = json.loads(REFS.read_text()) if REFS.exists() else {}
        pending = changes(previous, heads())
        for name, sha in sorted(pending.items()):
            print(name, sha)
        return refresh(previous, pending, args.sincronizar)
    local = entries(git("ls-files", "-sz", "--", *AREAS))
    if not local:
        raise SystemExit("Índice de Git vacío")
    result = table(["ruta", "blob"], local.items())
    if args.write:
        LOCAL.write_text(result, encoding="utf8")
    elif not LOCAL.exists() or LOCAL.read_bytes() != result.encode():
        print("Hay evidencia sin registrar. Tras git add, ejecutar python tools/evidencia.py --write")
        return 1
    print(len(local), "documentos y registros en el índice de Git")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
