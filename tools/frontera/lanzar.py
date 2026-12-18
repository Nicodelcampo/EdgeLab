"""Lanza la corrida completa en las cuentas secundarias, con a lo sumo `tope` kernels activos por cuenta.
Cada lote es un tramo [desde, hasta) del plan determinista; registro en lanzamientos.jsonl. Sin credenciales: usa
tools/kaggle_kernel.py de E:/EdgeLab-rev1206 con EDGELAB_KAGGLE_OWNER = la cuenta (cabecera por cuenta)."""
import json, os, subprocess, sys, time
from pathlib import Path
AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import empaquetar as E
TOOLS = Path("E:/EdgeLab-rev1206/tools")
PY = "E:/EdgeLab/.venv/Scripts/python"


def kk(cuenta, *args):
    env = dict(os.environ, EDGELAB_KAGGLE_OWNER=cuenta, EDGELAB_KAGGLE_DATASET_OWNERS="nicolasbuttaro")
    return subprocess.run([PY, "kaggle_kernel.py", *args], cwd=TOOLS, env=env, capture_output=True, text=True).stdout


def estado(cuenta, slug):
    try:
        return json.loads(kk(cuenta, "status", "--slug", slug)).get("status", "?")
    except ValueError:
        return "?"


def main(nombre, cuentas, total, tam, semilla, nulos, plantados, sorteos, procesos, tope):
    reg = Path(os.environ.get("FRONTERA_SALIDA", AQUI)) / f"{nombre}_lanzamientos.jsonl"
    hechos = {json.loads(l)["lote"] for l in reg.open(encoding="utf8")} if reg.exists() else set()
    lotes = [(k, a, min(a + tam, total)) for k, a in enumerate(range(0, total, tam)) if k not in hechos]
    activos = {c: [] for c in cuentas}
    for k, a, b in lotes:
        while True:
            for c in cuentas:
                activos[c] = [s for s in activos[c] if estado(c, s) in ("running", "queued", "?")]
            libres = [c for c in cuentas if len(activos[c]) < tope]
            if libres:
                break
            time.sleep(60)
        c = min(libres, key=lambda x: len(activos[x]))
        slug = E.paquete(Path(os.environ.get("FRONTERA_SALIDA", AQUI)) / "lotes" / f"{nombre}_{k:03d}", c, f"edgelab-{nombre}-{k:03d}", semilla=semilla, desde=a,
                         hasta=b, nulos=nulos, plantados=plantados, sorteos=sorteos, procesos=procesos)
        out = kk(c, "push", "--slug", slug, "--title", slug.split("/")[1].replace("-", " "), "--script",
                 str(Path(os.environ.get("FRONTERA_SALIDA", AQUI)) / "lotes" / f"{nombre}_{k:03d}" / "main.py"), "--dataset", E.DATASET)
        ok = '"hasError":false' in out
        with reg.open("a", encoding="utf8") as fh:
            fh.write(json.dumps(dict(lote=k, desde=a, hasta=b, cuenta=c, slug=slug, ok=ok, hora=time.time())) + "\n")
        if not ok:
            raise SystemExit(f"push falló en lote {k}: {out[-300:]}")
        activos[c].append(slug)
        print("ENVIADO", k, slug, flush=True)
        time.sleep(5)


if __name__ == "__main__":
    a = sys.argv[1:]
    main(a[0], a[1].split(","), *map(int, a[2:10]))
