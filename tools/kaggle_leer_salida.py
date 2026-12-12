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
El notebook se guarda con `kernelDataSources` = el notebook cuya salida se lee. `{ENTRADA}/nombre` se resuelve por separado para cada archivo
(pueden venir de varios notebooks fuente); `{SALIDA}` es /kaggle/working/salida. Los paquetes `__init__.py` de cada carpeta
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


def armar(embeber: list[str], comando: str, volcar: list[str], volcar_claves: list[str], raiz: Path = ROOT,
          commit: str | None = None, repo_github: str = "Nicodelcampo/EdgeLab", correr_generado: str | None = None) -> str:
    """Con `commit`, el script no lleva los archivos: los baja de GitHub en ese commit (repo público; el notebook necesita
    internet) y verifica el sha256 de cada uno contra el del árbol local, que tiene que coincidir con el commit. Así el texto
    que se envía a Kaggle pesa unos pocos KB y no hay que copiar base64.

    Con `correr_generado` (md5 esperado), el comando es un generador de scripts de Kaggle: lo que imprime se guarda, se verifica su md5
    contra el del script generado en el árbol local y se corre en el mismo notebook (ENTRADA y SALIDA de Kaggle)."""
    rels = list(dict.fromkeys(embeber))
    rels += [i for i in _inits(rels) if i not in rels] if raiz == ROOT else []
    for t in [comando, *rels, *volcar, *volcar_claves]:
        if PALABRAS_VEDADAS.search(t):
            raise ValueError(f"nombre vedado en {t!r}")
    if commit:
        import hashlib
        archivos = {r: "sha256:" + hashlib.sha256((raiz / r).read_bytes()).hexdigest() for r in rels}
    else:
        archivos = {r: base64.b64encode(gzip.compress((raiz / r).read_bytes(), mtime=0)).decode() for r in rels}
    primero = next((a for a in comando.split() if a.startswith("{ENTRADA}/")), None)
    return f'''# EdgeLab: lector de la salida de otro notebook. Generado por tools/kaggle_leer_salida.py; no editar a mano.
import base64, gzip, glob, hashlib, json, os, runpy, shlex, sys, urllib.request
ARCHIVOS = {json.dumps(archivos, indent=0)}
COMMIT = {commit!r}
REPO_GITHUB = {json.dumps(repo_github)}
TRABAJO = os.environ.get("LECTOR_TRABAJO", "/kaggle/working")
ENTRADAS = os.environ.get("LECTOR_ENTRADAS", "/kaggle/input")
REPO = os.path.join(TRABAJO, "repo")
SALIDA = os.path.join(TRABAJO, "salida")
os.makedirs(SALIDA, exist_ok=True)
for rel, b in ARCHIVOS.items():
    p = os.path.join(REPO, rel); os.makedirs(os.path.dirname(p), exist_ok=True)
    if b.startswith("sha256:"):
        url = "https://raw.githubusercontent.com/" + REPO_GITHUB + "/" + COMMIT + "/" + rel
        datos = urllib.request.urlopen(url, timeout=60).read()
        assert hashlib.sha256(datos).hexdigest() == b[7:], "sha256 distinto en " + rel
    else:
        datos = gzip.decompress(base64.b64decode(b))
    open(p, "wb").write(datos)
PRIMERO = {primero!r}
def hallar(nombre):
    hall = sorted(glob.glob(ENTRADAS + "/**/" + nombre, recursive=True))
    assert hall, "no aparece " + nombre + " en la salida del notebook fuente"
    return hall[0]
ENTRADA = os.path.dirname(hallar(PRIMERO.split("/", 1)[1])) if PRIMERO else ""
argv = []
for a in shlex.split({json.dumps(comando)}):
    if a.startswith("{{ENTRADA}}/"):
        a = hallar(a.split("/", 1)[1])
        print("entrada", os.path.basename(a), hashlib.sha256(open(a, "rb").read()).hexdigest(), flush=True)
    argv.append(a.replace("{{SALIDA}}", SALIDA))
os.chdir(REPO); sys.path.insert(0, REPO)
sys.argv = [os.path.join(REPO, argv[0])] + argv[1:]
GENERADO_MD5 = {correr_generado!r}
if GENERADO_MD5:
    import contextlib, io
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        runpy.run_path(sys.argv[0], run_name="__main__")
    script = buf.getvalue()
    assert hashlib.md5(script.encode()).hexdigest() == GENERADO_MD5, "el script generado no es el del árbol local"
    print("generado md5", GENERADO_MD5, len(script), "bytes", flush=True)
    ruta = os.path.join(TRABAJO, "generado.py"); open(ruta, "w").write(script)
    os.chdir(TRABAJO); sys.argv = [ruta]
    runpy.run_path(ruta, run_name="__main__")
else:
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
    a.add_argument("--commit", help="bajar los archivos de GitHub en este commit en vez de embeberlos (necesita internet)")
    a.add_argument("--correr-generado", metavar="MD5", help="el comando imprime un script de Kaggle: verificar su md5 y correrlo")
    x = a.parse_args()
    if x.commit:
        import subprocess
        for r in x.embeber + _inits(x.embeber):
            remoto = subprocess.run(["git", "-C", str(ROOT), "show", f"{x.commit}:{r}"], capture_output=True, check=True).stdout
            if remoto != (ROOT / r).read_bytes():
                raise SystemExit(f"{r} difiere del commit {x.commit}: commitear y pushear antes")
    sys.stdout.write(armar(x.embeber, x.comando, x.volcar, x.volcar_claves, commit=x.commit, correr_generado=x.correr_generado))


if __name__ == "__main__":
    main()
