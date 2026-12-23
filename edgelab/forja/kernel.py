"""Un trabajador: toma tareas (mercado, ventana) de la lista hasta agotarla o quedarse sin tiempo. `python -m edgelab.forja.kernel pedido.json <n> <datos> <salida>`"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

from .carrera import tanda
from .conjunto import tanda as tanda_conjunta
from .datos import presentes, velas


def tomar(f: Path) -> bool:
    try: os.close(os.open(f, os.O_CREAT | os.O_EXCL)); return True
    except FileExistsError: return False


def main(pedido, n, datos, salida):
    ped = json.loads(Path(pedido).read_text(encoding="utf8")); sal = Path(salida); cache = Path(ped.get("cache") or sal / "velas"); turnos = sal / "turnos"; turnos.mkdir(parents=True, exist_ok=True); fin = ped["inicio"] + 60 * ped["minutos"]
    hay = presentes(datos); falta = {t["m"] for t in ped["tareas"]} - set(hay)
    if falta: raise FileNotFoundError(f"sin velas de {sorted(falta)} en {datos}")
    for m in hay:
        if tomar(turnos / f"velas_{m}"): velas(m, datos, cache); (turnos / f"listo_{m}").touch()
    while not all((turnos / f"listo_{m}").exists() for m in hay):
        if time.time() > fin: return
        time.sleep(1)
    if ped.get("modo") == "conjunto":
        r = tanda_conjunta(datos, cache, sal / f"bases_{n}.jsonl", ped["semilla"], int(n), fin - 45); (sal / f"brazos_{n}.jsonl").write_text(json.dumps(r) + "\n", encoding="utf8"); return
    bases = {}
    for i, t in enumerate(ped["tareas"]):
        if time.time() > fin - 45 or not tomar(turnos / f"tarea_{i}"): continue
        r = tanda(datos, cache, sal / f"bases_{n}.jsonl", t["m"], t["v"], t["familias"], t["costo"], ped["semilla"] + i, fin, tope=ped["tope"], bases=bases, semillas=t.get("semillas"))
        with (sal / f"brazos_{n}.jsonl").open("a", encoding="utf8") as fh: fh.write(json.dumps(r) + "\n")


if __name__ == "__main__": main(*sys.argv[1:5])
