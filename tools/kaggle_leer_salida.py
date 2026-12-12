#!/usr/bin/env python3
"""Arma un script de Kaggle que lee la salida de OTRO notebook (fuente de kernel) con código del repo embebido y vuelca al log
los archivos que produce, con su sha256, para versionarlos sin bajar nada (generador ronda 2, 2026-12-12).

Por qué: la salida de un notebook (p. ej. `lote6_eventos.json`, las operaciones por celda) se sirve desde un host que la sesión de
Duet no puede abrir, y la regla de Nico es no correr nada en su PC. Antes cada lector se reescribía a mano dentro del notebook de
medición; con esto, el mismo `leer` del repo corre en Kaggle sobre la salida ya hecha, sin repetir la medición ni gastar pruebas.

Uso:
    python tools/kaggle_leer_salida.py --embeber tools/x.py edgelab/a.py docs/.../IDEAS.json \
        --comando "tools/x.py leer {ENTRADA}/res.json {ENTRADA}/eventos.json {SALIDA}" \
        --volcar RESULTADO.md --volcar-claves RESULTADO.json:lote,celdas,cartera_provisional_desc > script.py
El notebook se guarda con `kernelDataSources` = el notebook cuya salida se lee. `{ENTRADA}` es la carpeta de /kaggle/input donde
está el primer archivo pedido por el comando; `{SALIDA}` es /kaggle/working/salida. Los paquetes `__init__.py` de cada carpeta
embebida se agregan solos si existen en el repo. Lee sólo lo que el comando pide: no lista ni abre otros datos de /kaggle/input.
"""
from __future__ import annotations

import argparse
import base64
import gzip
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PALABRAS_VEDADAS = re.compile(r"hold\s*out|termina[l]|sellad", re.I)


def _inits(rels: list[str]) -> list[str]:
    extra = []
    for r in rels:
        p = Path(r).parent
        while str(p) not in ("", "."):
            i = (p / "__init__.py").as_posix()
            if (ROOT / i).exists() and i not in rels and i not in extra:
                extra.append(i)
            p = p.parent
    return extra


def armar(embeber: list[str], comando: str, volcar: list[str], volcar_claves: list[str], raiz: Path = ROOT) -> str:
    rels = list(dict.fromkeys(embeber))
    rels += [i for i in _inits(rels) if i not in rels] if raiz == ROOT else []
    for t in [comando, *rels, *volcar, *volcar_claves]:
        if PALABRAS_VEDADAS.search(t):
            raise ValueError(f"nombre vedado en {t!r}")
    archivos = {r: base64.b64encode(gzip.compress((raiz / r).read_bytes(), mtime=0)).decode() for r in rels}
    primero = next((a for a in comando.split() if a.startswith("{ENTRADA}/")), None)
    return f'''# EdgeLab: lector de la salida de otro notebook. Generado por tools/kaggle_leer_salida.py; no editar a mano.
import base64, gzip, glob, hashlib, json, os, runpy, shlex, sys
ARCHIVOS = {json.dumps(archivos)}
TRABAJO = os.environ.get("LECTOR_TRABAJO", "/kaggle/working")
ENTRADAS = os.environ.get("LECTOR_ENTRADAS", "/kaggle/input")
REPO = os.path.join(TRABAJO, "repo")
SALIDA = os.path.join(TRABAJO, "salida")
os.makedirs(SALIDA, exist_ok=True)
for rel, b in ARCHIVOS.items():
    p = os.path.join(REPO, rel); os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "wb").write(gzip.decompress(base64.b64decode(b)))
PRIMERO = {json.dumps(primero)}
ENTRADA = ""
if PRIMERO:
    nombre = PRIMERO.split("/", 1)[1]
    hall = sorted(glob.glob(ENTRADAS + "/**/" + nombre, recursive=True))
    assert hall, "no aparece " + nombre + " en la salida del notebook fuente"
    ENTRADA = os.path.dirname(hall[0])
argv = [a.replace("{{ENTRADA}}", ENTRADA).replace("{{SALIDA}}", SALIDA) for a in shlex.split({json.dumps(comando)})]
for a in argv:
    if a.startswith(ENTRADA + "/") and ENTRADA:
        print("entrada", os.path.basename(a), hashlib.sha256(open(a, "rb").read()).hexdigest(), flush=True)
os.chdir(REPO); sys.path.insert(0, REPO)
sys.argv = [os.path.join(REPO, argv[0])] + argv[1:]
runpy.run_path(sys.argv[0], run_name="__main__")

def volcar(nombre, texto):
    b = texto.encode("utf-8")
    print("=== " + nombre + " sha256=" + hashlib.sha256(b).hexdigest() + " bytes=" + str(len(b)) + " ===", flush=True)
    print(texto, flush=True)
    print("=== fin " + nombre + " ===", flush=True)

for n in {json.dumps(volcar)}:
    volcar(n, open(os.path.join(SALIDA, n), encoding="utf-8").read())
for spec in {json.dumps(volcar_claves)}:
    n, claves = spec.split(":", 1)
    d = json.load(open(os.path.join(SALIDA, n), encoding="utf-8"))
    volcar(n + " [" + claves + "]", json.dumps({{k: d.get(k) for k in claves.split(",")}}, ensure_ascii=False, indent=1))
'''


def main() -> None:
    a = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    a.add_argument("--embeber", nargs="+", required=True)
    a.add_argument("--comando", required=True)
    a.add_argument("--volcar", nargs="*", default=[])
    a.add_argument("--volcar-claves", nargs="*", default=[])
    x = a.parse_args()
    sys.stdout.write(armar(x.embeber, x.comando, x.volcar, x.volcar_claves))


if __name__ == "__main__":
    main()
