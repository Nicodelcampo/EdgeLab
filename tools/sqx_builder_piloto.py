#!/usr/bin/env python3
"""BUILDER-PILOTO (pre-registro: docs/research/builder_piloto_20261201/PREREGISTRO.md): el Builder de SQX sobre EURUSD H1 contra su nulo.

Clona la búsqueda de Nico («Busqueda EURUSD H1 con validacion», sin tocarla) en 4 proyectos idénticos salvo el símbolo:
  BUILDER_PILOTO_REAL  → EURUSD_M1_dukas
  BUILDER_PILOTO_NULO_b1..b3 → NULO_EURUSD_M1_dukas_M1_b1..b3 (placebo `barras`: misma volatilidad, orden destruido)
Ventana 2003-06-01 → 2011-12-30, sin OOS interno; ranking sólo «> 2 operaciones/mes» (sin filtro de PF ni Ret/DD, para registrar la
distribución sin elegir); misma condición de parada por TIEMPO. Corre sólo la tarea Build (sin el Retest de Monte Carlo).

  python tools/sqx_builder_piloto.py preparar
  python tools/sqx_builder_piloto.py correr [minutos=90]     # las 4 en serie; guarda el databank de cada una
  python tools/sqx_builder_piloto.py comparar                # cuantiles real vs nulos → RESULTADO.json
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
DIR = ROOT / "docs/research/builder_piloto_20261201"
ORIGEN = "Busqueda EURUSD H1 con validacion"
TAREA = "Generar candidatas"
CORRIDAS = {"BUILDER_PILOTO_REAL": "EURUSD_M1_dukas", **{f"BUILDER_PILOTO_NULO_b{k}": f"NULO_EURUSD_M1_dukas_M1_b{k}" for k in (1, 2, 3)}}
DESDE, HASTA = "2003.6.1", "2011.12.30"


def _existe(nombre):
    return f'"{nombre}"' in json.dumps(llamar("list_projects", {}))


def preparar(minutos=90):
    for nombre, sym in CORRIDAS.items():
        if not _existe(nombre):
            llamar("manage_project", {"action": "clone", "name": ORIGEN})
            llamar("manage_project", {"action": "rename", "name": f"{ORIGEN}(2)", "newName": nombre})
        data = llamar("get_project_config", {"name": nombre, "taskFile": "Build-Task2.xml", "section": "Data"})["xml"]
        data = re.sub(r'dateFrom="[^"]+" dateTo="[^"]+" testPrecision', f'dateFrom="{DESDE}" dateTo="{HASTA}" testPrecision', data, count=1)
        data = re.sub(r'<Chart symbol="[^"]+"', f'<Chart symbol="{sym}"', data)
        data = re.sub(r"<OutOfSample[^>]*>.*?</OutOfSample>", '<OutOfSample showGraph="false" />', data, flags=re.S)
        llamar("set_task_config", {"name": nombre, "taskFile": "Build-Task2.xml", "section": "Data", "xml": data})
        rk = llamar("get_project_config", {"name": nombre, "taskFile": "Build-Task2.xml", "section": "Rankings"})["xml"]
        # sólo «AvgTradesPerMonth > 2» (las demás condiciones se apagan, no se borran) y parada por tiempo, igual para las 4
        rk = re.sub(r'<Condition use="true">(\s*<Left-Side valueType="column">\s*<Column-Value column="(ProfitFactor|ReturnDDRatio)")',
                    r'<Condition use="false">\1', rk)
        rk = re.sub(r"<StopCondition [^/]*/>", f'<StopCondition type="time" passedStrategies="100000" restartCount="0" days="0" hours="0" minutes="{int(minutos)}" />', rk)
        llamar("set_task_config", {"name": nombre, "taskFile": "Build-Task2.xml", "section": "Rankings", "xml": rk})
        print("preparado", nombre, sym, flush=True)


def correr(minutos=90, solo=None):
    preparar(minutos)
    for nombre in ([solo] if solo else CORRIDAS):
        llamar("run_project", {"name": nombre, "mode": "this-task-only", "task": TAREA})
        t0 = time.time()
        while True:
            time.sleep(60)
            st = llamar("get_project_status", {"name": nombre})
            if isinstance(st, dict) and not st.get("running") and time.time() - t0 > 120: break
            if time.time() - t0 > (int(minutos) + 60) * 60:
                llamar("stop_project", {"name": nombre})  # 2026-12-02: antes estaba desactivado (if False) y las corridas se superponían
                break
        llamar("stop_project", {"name": nombre})  # la StopCondition por tiempo NO detiene el proyecto: se detiene explícitamente
        q = llamar("query_databank", {"name": nombre, "databank": "Results", "limit": 1000})
        DIR.mkdir(parents=True, exist_ok=True)
        (DIR / f"DATABANK_{nombre}.json").write_text(json.dumps(dict(estado=st, databank=q), ensure_ascii=False), encoding="utf-8")
        print("listo", nombre, (st or {}).get("strategiesGenerated"), "generadas", flush=True)


def comparar():
    import numpy as np
    out = {}
    for nombre in CORRIDAS:
        d = json.loads((DIR / f"DATABANK_{nombre}.json").read_text(encoding="utf-8"))
        q = d["databank"]; cols = q.get("columns", [])
        col = next((c for c in cols if c.lower().startswith("sharpe")), None) or next((c for c in cols if "ret/dd" in c.lower()), None)
        vals = np.array([float(r["values"][cols.index(col)]) for r in q.get("rows", []) if r["values"][cols.index(col)] not in (None, "")], float)
        out[nombre] = dict(metrica=col, generadas=(d["estado"] or {}).get("strategiesGenerated"), n=len(vals),
                           q50=float(np.quantile(vals, .5)) if len(vals) else None, q90=float(np.quantile(vals, .9)) if len(vals) else None,
                           q99=float(np.quantile(vals, .99)) if len(vals) else None, maximo=float(vals.max()) if len(vals) else None)
    nul = [v for k, v in out.items() if "NULO" in k]; real = out["BUILDER_PILOTO_REAL"]
    sep = {q: bool(real[q] is not None and all(n[q] is not None and real[q] > n[q] for n in nul)) for q in ("q50", "q90", "q99", "maximo")}
    veredicto = ("SEPARA" if sep["q90"] and sep["q99"] and sep["maximo"] else ("NO_SEPARA" if not any(sep.values()) else "NO_CONCLUYENTE"))
    (DIR / "RESULTADO.json").write_text(json.dumps(dict(corridas=out, real_supera_a_los_3_nulos=sep, veredicto=veredicto), indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(dict(sep=sep, veredicto=veredicto), ensure_ascii=False))


if __name__ == "__main__":
    a = sys.argv[1:]
    {"preparar": lambda: preparar(*a[1:]), "correr": lambda: correr(*a[1:3]), "comparar": comparar}[a[0]]()
