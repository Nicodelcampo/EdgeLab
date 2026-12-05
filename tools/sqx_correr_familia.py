"""Corre una familia de la fábrica en StrategyQuant X por MCP (http://localhost:8080/mcp) y exporta las operaciones de TODAS las celdas.

Por instrumento usa un proyecto Retester `FABRICA_SQX_<INST>` (datos M1 del símbolo Dukascopy + gráfico D1, sin costos, sin filtros de
descarte, sin cross-checks, 2012-02-01 → 2026-09-29; lo crea clonando FABRICA_SQX_NQ si no existe).

  python tools/sqx_correr_familia.py F01 <carpeta .sqx relativa a SQX> <carpeta de salida local>
"""
from __future__ import annotations

import csv
import json
import shutil
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from sqx_plantillas import SIMBOLO  # noqa: E402

URL = "http://localhost:8080/mcp"; H = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"}
SQX_DIR = Path("C:/StrategyQuantX145")
FIN = "2026.9.29"                     # holdout terminal: nunca después del 2026-09-29


def _rpc(method, params, sid=None):
    h = dict(H)
    if sid: h["Mcp-Session-Id"] = sid
    req = urllib.request.Request(URL, json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode(), h)
    with urllib.request.urlopen(req, timeout=900) as r:
        body = r.read().decode("utf-8", "replace"); s = r.headers.get("Mcp-Session-Id", sid)
    if any(l.startswith("data:") for l in body.splitlines()):
        body = "\n".join(l[5:] for l in body.splitlines() if l.startswith("data:"))
    return (json.loads(body) if body.strip() else {}), s


def llamar(tool, args):
    _, s = _rpc("initialize", {"protocolVersion": "2025-03-26", "capabilities": {}, "clientInfo": {"name": "edgelab-fabrica", "version": "1"}})
    h = dict(H); h["Mcp-Session-Id"] = s
    urllib.request.urlopen(urllib.request.Request(URL, json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}).encode(), h), timeout=30).read()
    r, _ = _rpc("tools/call", {"name": tool, "arguments": args}, s)
    if "error" in r: raise RuntimeError(json.dumps(r["error"]))
    txt = "".join(c.get("text", "") for c in r.get("result", {}).get("content", []))
    try: return json.loads(txt)
    except Exception: return txt


def proyecto(inst, desde="2012.2.1", nulo=None, recrear=False):
    """Proyecto Retester del instrumento; con `nulo` (p. ej. 'b1') usa el placebo NULO_<símbolo>_M1_<nulo> en FABRICA_SQX_NULO_<inst>.
    `recrear` (2026-12-01): tras un reinicio de SQX los proyectos placebo quedaron con «Project has unresolved resources» y no arrancaban
    (corrida de 0 s, 0 operaciones, sin error). El proyecto roto se RENOMBRA (no se borra) y se clona uno nuevo desde FABRICA_SQX_NQ."""
    nombre = f"FABRICA_SQX_NULO_{inst}" if nulo else f"FABRICA_SQX_{inst}"
    if inst.startswith("FUT_") and desde == "2012.2.1": desde = "2006.1.9"   # futuros NT8: toda la historia (el corte A5 lo hace la ingesta)
    import os
    if os.environ.get("SQX_DESDE"): desde = os.environ["SQX_DESDE"]          # tanda 4 (ADENDA_V4): toda la historia de cada símbolo
    existentes = json.dumps(llamar("list_projects", {}))
    if recrear and (f'"name": "{nombre}"' in existentes or f'"name":"{nombre}"' in existentes):
        import time as _t
        llamar("manage_project", {"action": "rename", "name": nombre, "newName": f"{nombre}_ROTO_{int(_t.time())}"})
        existentes = json.dumps(llamar("list_projects", {}))
    if f'"name": "{nombre}"' not in existentes and f'"name":"{nombre}"' not in existentes:
        llamar("manage_project", {"action": "clone", "name": "FABRICA_SQX_NQ"})
        llamar("manage_project", {"action": "rename", "name": "FABRICA_SQX_NQ(2)", "newName": nombre})
    sym = f"NULO_{SIMBOLO[inst]}_M1_{nulo}" if nulo else SIMBOLO[inst]
    xml = (f'<Data><Setups><Setup dateFrom="{desde}" dateTo="{FIN}" testPrecision="1" session="No Session" slippage="0" minDist="0" engine="MetaTrader4">'
           f'<Chart symbol="{sym}" timeframe="M1" spread="0" /><Chart symbol="{sym}" timeframe="D1" spread="0" />'
           '<Commissions><Method type="None" use="true"><Params /></Method></Commissions></Setup></Setups><OutOfSample showGraph="false" /></Data>')
    llamar("set_task_config", {"name": nombre, "taskFile": "Retest-Task1.xml", "section": "Data", "xml": xml})
    return nombre


def main(fam, carpeta_sqx, salida, nulo=None):
    """Con `nulo` corre los .sqx con prefijo NULO_ (tools/sqx_plantillas.py ... NULO_) sobre el placebo de cada instrumento."""
    salida = Path(salida); (salida / "trades").mkdir(parents=True, exist_ok=True)
    filas = [r for r in csv.DictReader(open(ROOT / "docs" / "research" / "fabrica_sqx_20261130" / "PLAN_CORRIDAS.csv", encoding="utf-8")) if r["familia"] == fam]
    pre = "NULO_" if nulo else ""
    resumen = []
    for inst in sorted({r["instrumento"] for r in filas}):
        archivos = [pre + r["estrategia"] for r in filas if r["instrumento"] == inst and (SQX_DIR / carpeta_sqx / f"{pre}{r['estrategia']}.sqx").exists()]
        if not archivos:
            print(inst, ": sin archivos .sqx (omitido)"); continue
        proj = proyecto(inst, nulo=nulo)
        llamar("manage_databank", {"action": "clear", "project": proj, "databank": "Results"})
        for e in archivos:
            r = llamar("backtest_strategy_file_retester", {"file": f"{carpeta_sqx}/{e}.sqx", "project": proj, "timeoutSeconds": 300})
            vals = dict(zip(r["results"][0]["columns"], r["results"][0]["values"])) if r.get("results") else {}
            t = llamar("get_strategy_trades", {"name": proj, "databank": "Results", "strategy": e, "csv": True, "limit": 1})
            src = SQX_DIR / t["csvPath"]; shutil.copy(src, salida / "trades" / f"{e}.csv")
            resumen.append(dict(estrategia=e, instrumento=inst, simbolo=(f"NULO_{SIMBOLO[inst]}_M1_{nulo}" if nulo else SIMBOLO[inst]), operaciones=t["summary"]["trades"],
                                primera=t["summary"].get("firstOpen"), ultima=t["summary"].get("lastClose"), timeframe=vals.get("TimeFrame (IS)")))
            print(e, t["summary"]["trades"], "operaciones", flush=True)
    (salida / "resumen_corrida.json").write_text(json.dumps(resumen, indent=1, ensure_ascii=False), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(*sys.argv[1:5]))
