#!/usr/bin/env python3
"""Plantilla de robustez estándar de SQX (docs/research/SQX_ROBUSTEZ_ESTANDAR.md).

Clona un proyecto de SQX que tenga estrategias en un databank y una tarea Retest, y configura esa tarea como DIAGNÓSTICO:
  - costos realistas (spread total por defecto 2 pips en FX; ver el doc), sin OOS interno, ventana ≤ 2025-07-31 (nunca A5 ni holdout);
  - Monte Carlo de operaciones (orden + omisión 10 %, 200 simulaciones);
  - Monte Carlo de re-test (ruido de datos, spread, slippage);
  - precisión más alta;
  - mercados adicionales (por defecto GBPUSD y USDJPY);
  - TODAS las condiciones de aceptación apagadas: registra todo, no filtra (filtrar después de elegir no corrige la selección).

  python tools/sqx_robustez.py preparar "<proyecto origen>" [desde=2005.1.1] [hasta=2025.7.31] [spread=2]
  python tools/sqx_robustez.py correr   "<proyecto origen>"
  python tools/sqx_robustez.py leer     "<proyecto origen>"        # → docs/research/sqx_robustez/<proyecto>.json

Nunca toca el proyecto origen (trabaja sobre ROBUSTEZ_<origen>). No usa execute_shell/run_python de SQX.
"""
from __future__ import annotations

import json
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sqx_correr_familia import llamar  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
SALIDA = ROOT / "docs/research/sqx_robustez"
HASTA_MAX = (2025, 7, 31)  # límite duro: lo posterior es réplica/holdout
MERCADOS_EXTRA = ["GBPUSD_M1_dukas", "USDJPY_M1_dukas"]
ACTIVAR = ["MonteCarloManipulation", "MonteCarloRetest", "RetestWithHigherPrecision", "RetestOnAdditionalMarkets"]


def _destino(origen):
    return "ROBUSTEZ_" + re.sub(r"[^A-Za-z0-9]+", "_", origen).strip("_")


def _tarea_retest(nombre):
    px = llamar("get_project_config", {"name": nombre})["projectXml"]
    m = re.search(r'<Task type="Retest" name="([^"]+)" taskXMLFile="([^"]+)"', px)
    if not m:
        raise SystemExit(f"{nombre}: no tiene tarea Retest")
    return m.group(1), m.group(2)


def _fecha_ok(f):
    y, mo, d = (int(x) for x in f.split("."))
    if (y, mo, d) > HASTA_MAX:
        raise SystemExit(f"hasta={f} pasa el límite {HASTA_MAX}: la plantilla no toca réplica ni holdout")


def preparar(origen, desde="2005.1.1", hasta="2025.7.31", spread="2"):
    _fecha_ok(hasta)
    dest = _destino(origen)
    if f'"{dest}"' not in json.dumps(llamar("list_projects", {})):
        llamar("manage_project", {"action": "clone", "name": origen})
        llamar("manage_project", {"action": "rename", "name": f"{origen}(2)", "newName": dest})
    _, tf = _tarea_retest(dest)
    data = llamar("get_project_config", {"name": dest, "taskFile": tf, "section": "Data"})["xml"]
    data = re.sub(r'dateFrom="[^"]+" dateTo="[^"]+"', f'dateFrom="{desde}" dateTo="{hasta}"', data, count=1)
    data = re.sub(r'spread="[^"]+"', f'spread="{spread}"', data)
    data = re.sub(r"<OutOfSample[^>]*>.*?</OutOfSample>", '<OutOfSample showGraph="false" />', data, flags=re.S)
    llamar("set_task_config", {"name": dest, "taskFile": tf, "section": "Data", "xml": data})

    cc = llamar("get_project_config", {"name": dest, "taskFile": tf, "section": "CrossChecks"})["xml"]
    cc = re.sub(r'<CrossChecks use="\w+" evaluateAll="\w+">', '<CrossChecks use="true" evaluateAll="true">', cc)
    for nom in re.findall(r"\n  <(\w+) use=\"\w+\"", cc):
        cc = re.sub(rf'\n  <{nom} use="\w+"', f'\n  <{nom} use="{"true" if nom in ACTIVAR else "false"}"', cc)
    cc = cc.replace('<Condition use="true">', '<Condition use="false">')  # diagnóstico: nada filtra
    cc = re.sub(r"<NumberOfSimulations>\d+</NumberOfSimulations>", "<NumberOfSimulations>200</NumberOfSimulations>", cc)
    # mercados adicionales: mismo período y costos, otros símbolos
    bloque = re.search(r"(<RetestOnAdditionalMarkets.*?<Setups detailed=\"true\">)(.*?)(</Setups>)", cc, re.S)
    if bloque:
        modelo = re.search(r"<Setup .*?</Setup>", bloque.group(2), re.S).group(0)
        setups = []
        for sym in MERCADOS_EXTRA:
            s = re.sub(r'dateFrom="[^"]+" dateTo="[^"]+"', f'dateFrom="{desde}" dateTo="{hasta}"', modelo, count=1)
            s = re.sub(r'symbol="[^"]+"', f'symbol="{sym}"', s)
            s = re.sub(r'spread="[^"]+"', f'spread="{spread}"', s)
            setups.append(s)
        cc = cc[: bloque.start(2)] + "\n        " + "\n        ".join(setups) + "\n      " + cc[bloque.end(2):]
    llamar("set_task_config", {"name": dest, "taskFile": tf, "section": "CrossChecks", "xml": cc})
    # Rankings de la tarea: sus condiciones (PF > 1,3, Ret/DD > 4 en el modelo) filtrarían la salida; se apagan todas (2026-12-01)
    rk = llamar("get_project_config", {"name": dest, "taskFile": tf, "section": "Rankings"})["xml"]
    llamar("set_task_config", {"name": dest, "taskFile": tf, "section": "Rankings",
                               "xml": rk.replace('<Condition use="true">', '<Condition use="false">')})
    # el clon no trae estrategias: se COPIAN (nunca move) del databank de entrada del origen al del destino
    dbs = llamar("get_project_config", {"name": dest, "taskFile": tf, "section": "Databanks"})["xml"]
    entrada = re.search(r'name="Input" value="([^"]+)"', dbs).group(1)
    salida = re.search(r'name="Output" value="([^"]+)"', dbs).group(1)
    if f'"strategies": 0, "name": "{entrada}"' in json.dumps([p for p in llamar("list_projects", {})["projects"] if p["name"] == dest]):
        llamar("manage_databank", {"action": "copy", "project": origen, "databank": entrada, "destProject": dest,
                                   "destDatabank": entrada, "strategies": "all"})
    activos = re.findall(r'\n  <(\w+) use="true"', cc)
    print("entrada", entrada, "salida", salida, flush=True)
    print(json.dumps(dict(proyecto=dest, tarea=tf, ventana=[desde, hasta], spread=spread, activos=activos), ensure_ascii=False))
    return dest


def correr(origen):
    dest = _destino(origen)
    tarea, _ = _tarea_retest(dest)
    llamar("run_project", {"name": dest, "mode": "this-task-only", "task": tarea})
    t0 = time.time()
    while True:
        time.sleep(30)
        st = llamar("get_project_status", {"name": dest})
        if isinstance(st, dict) and not st.get("running") and time.time() - t0 > 60:
            break
        if time.time() - t0 > 6 * 3600:
            break
    print("terminado", dest, flush=True)


def leer(origen):
    dest = _destino(origen)
    _, tf = _tarea_retest(dest)
    dbs = llamar("get_project_config", {"name": dest, "taskFile": tf, "section": "Databanks"})["xml"]
    salida_db = re.search(r'name="Output" value="([^"]+)"', dbs).group(1)
    q = llamar("query_databank", {"name": dest, "databank": salida_db, "limit": 500})
    stats = {}
    for r in q.get("rows", []):
        s = r["strategy"]
        try:
            stats[s] = llamar("get_strategy_stats", {"name": dest, "databank": salida_db, "strategy": s})
        except Exception as e:  # noqa: BLE001
            stats[s] = {"error": str(e)}
    SALIDA.mkdir(parents=True, exist_ok=True)
    f = SALIDA / f"{dest}.json"
    f.write_text(json.dumps(dict(proyecto=dest, databank=salida_db, tabla=q, stats=stats), ensure_ascii=False, indent=1), encoding="utf-8")
    print(f)


if __name__ == "__main__":
    a = sys.argv[1:]
    {"preparar": lambda: preparar(*a[1:]), "correr": lambda: correr(*a[1:]), "leer": lambda: leer(*a[1:])}[a[0]]()
