"""Espera los lotes lanzados (registro <nombre>_lanzamientos.jsonl) y baja mundos.jsonl y manifiesto.json de cada uno
a <salida>/<nombre>_<lote>.*. Reanudable: salta los ya bajados. Uso: recolectar.py <registro> <salida>"""
import json, os, subprocess, sys, time
from pathlib import Path
TOOLS = Path("E:/EdgeLab-rev1206/tools")
PY = "E:/EdgeLab/.venv/Scripts/python"


def kk(cuenta, *args):
    env = dict(os.environ, EDGELAB_KAGGLE_OWNER=cuenta)
    return subprocess.run([PY, "kaggle_kernel.py", *args], cwd=TOOLS, env=env, capture_output=True, text=True).stdout


def main(registro, salida):
    salida = Path(salida).resolve(); salida.mkdir(parents=True, exist_ok=True)
    while True:
        lanz = [json.loads(l) for l in open(registro, encoding="utf8")]
        pend = [x for x in lanz if not (salida / f"{x['slug'].split('/')[1]}.jsonl").exists()]
        for x in pend:
            c, slug = x["cuenta"], x["slug"]
            try:
                st = json.loads(kk(c, "status", "--slug", slug)).get("status")
            except ValueError:
                continue
            if st == "complete":
                base = salida / slug.split("/")[1]
                kk(c, "output", "--slug", slug, "--file", "manifiesto.json", "--out", str(base) + ".manifiesto.json")
                kk(c, "output", "--slug", slug, "--file", "mundos.jsonl", "--out", str(base) + ".tmp")
                n = sum(1 for _ in open(str(base) + ".tmp", encoding="utf8")) if Path(str(base) + ".tmp").exists() else 0
                if n == x["hasta"] - x["desde"]:
                    os.replace(str(base) + ".tmp", str(base) + ".jsonl")
                    print("BAJADO", slug, n, flush=True)
                else:
                    print("INCOMPLETO", slug, n, flush=True)
            elif st in ("error", "cancelAcknowledged", "cancelRequested"):
                print("FALLA", slug, st, flush=True)
        total = int(sys.argv[3]) if len(sys.argv) > 3 else None
        hechos = len(list(salida.glob("*.jsonl")))
        if total is not None and hechos >= total:
            print("COMPLETO", hechos, flush=True)
            return
        time.sleep(60)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
