"""Guarda de memoria de StrategyQuant X para corridas largas de la fábrica (2026-11-30).

Causa medida: SQX cachea en memoria cada símbolo que usa (≈ 200 MB por M1 de 14 años) y los databanks de cada proyecto. Con decenas de
placebos la memoria llega al 85 % del máximo (-Xmx11g) y SQX abre un diálogo de confirmación en su ventana que BLOQUEA toda carga de
estrategias hasta que alguien responda (log: «Memory usage limit reached … Confirmation in progress»). No hay ajuste de caché.

Solución: antes de cada lote, si el proceso supera UMBRAL_GB, se cierra SQX (las estrategias, proyectos y datos están en disco; cada lote
ya exportó sus operaciones) y se vuelve a abrir; el servidor MCP arranca solo (~40 s). `asegurar_memoria()` lo hace y espera al MCP.

  python tools/sqx_reiniciar.py            # informa la memoria y reinicia sólo si pasa el umbral
  python tools/sqx_reiniciar.py --forzar
"""
from __future__ import annotations

import json
import subprocess
import sys
import time
import urllib.request

EXE = r"C:\StrategyQuantX145\StrategyQuantX.exe"
UMBRAL_GB = 8.0                       # el diálogo salta al 85 % de 11 GB ≈ 9,4 GB: se reinicia antes
URL = "http://localhost:8080/mcp"


def memoria_gb() -> float:
    out = subprocess.run(["powershell", "-NoProfile", "-Command",
                          "(Get-Process StrategyQuantX -ErrorAction SilentlyContinue | Measure-Object WorkingSet64 -Sum).Sum"],
                         capture_output=True, text=True).stdout.strip()
    return int(out or 0) / 1024 ** 3


def mcp_vivo() -> bool:
    try:
        req = urllib.request.Request(URL, json.dumps({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {
            "protocolVersion": "2025-03-26", "capabilities": {}, "clientInfo": {"name": "edgelab-fabrica", "version": "1"}}}).encode(),
            {"Content-Type": "application/json", "Accept": "application/json, text/event-stream"})
        with urllib.request.urlopen(req, timeout=10) as r:
            return r.status == 200
    except Exception:
        return False


def respaldar_databanks() -> list:
    """2026-12-01: el reinicio forzado (taskkill /F) borró el databank «Results» (8 estrategias) de la búsqueda de Nico, que estaba PAUSADA
    (no corriendo) y sólo vivía en memoria. Antes de matar SQX se guarda cada databank con estrategias de todo proyecto que no sea de la
    fábrica en user/respaldos/<fecha>/<proyecto>/<databank> (.sqx; se recupera con manage_databank load_reports). Si un respaldo falla,
    NO se reinicia."""
    from sqx_correr_familia import llamar
    ts = time.strftime("%Y%m%d_%H%M%S")
    hechos = []
    for p in llamar("list_projects", {}).get("projects", []):
        if p["name"].startswith("FABRICA_SQX"): continue
        for db in p.get("databanks", []):
            if db.get("strategies", 0) > 0:
                carpeta = f"user/respaldos/{ts}/{p['name']}/{db['name']}"
                try:
                    llamar("manage_databank", {"action": "save_reports", "project": p["name"], "databank": db["name"], "folder": carpeta})
                except Exception as e:  # noqa: BLE001
                    raise SystemExit(f"SQX: no se pudo respaldar {p['name']}/{db['name']} ({e}); no se reinicia")
                hechos.append(carpeta)
    if hechos: print("SQX: respaldados", hechos, flush=True)
    return hechos


def reiniciar(espera_max_s=300) -> None:
    if mcp_vivo():
        respaldar_databanks()
    print(f"SQX: reinicio (memoria {memoria_gb():.1f} GB)", flush=True)
    for im in ("StrategyQuantX.exe", "StrategyQuantX_ui.exe"):
        subprocess.run(["taskkill", "/F", "/IM", im], capture_output=True)
    time.sleep(10)
    subprocess.Popen([EXE], cwd=r"C:\StrategyQuantX145", creationflags=0x00000008)   # DETACHED_PROCESS
    t0 = time.time()
    while time.time() - t0 < espera_max_s:
        time.sleep(10)
        if mcp_vivo():
            time.sleep(20)                    # el MCP responde antes de que terminen de cargar proyectos y datos
            print(f"SQX: listo en {time.time() - t0:.0f} s (memoria {memoria_gb():.1f} GB)", flush=True)
            return
    raise SystemExit("SQX no volvió a levantar el MCP")


def proyectos_ajenos_corriendo() -> list:
    """Proyectos de SQX corriendo que NO son de la fábrica (p. ej. una búsqueda del usuario o del asistente de SQX). 2026-12-01: el
    reinicio por memoria cortó una búsqueda que Nico había lanzado con el asistente (quedó en BeforeStart, sin estrategias)."""
    import json
    from sqx_correr_familia import llamar
    try:
        nombres = [p["name"] for p in llamar("list_projects", {}).get("projects", [])]
    except Exception:
        return []
    out = []
    for n in nombres:
        if n.startswith("FABRICA_SQX"): continue
        try:
            st = llamar("get_project_status", {"name": n})
            if isinstance(st, dict) and st.get("running"): out.append(n)
        except Exception:
            pass
    return out


def asegurar_memoria(umbral_gb: float = UMBRAL_GB, espera_max_s: int = 6 * 3600) -> None:
    """Reinicia SQX si la memoria pasa el umbral o el MCP no responde, pero NUNCA mientras corre un proyecto ajeno a la fábrica: espera
    (consultando cada 5 min, hasta `espera_max_s`) a que termine."""
    import time
    if not mcp_vivo():
        reiniciar(); return
    if memoria_gb() <= umbral_gb: return
    t0 = time.time()
    while (ajenos := proyectos_ajenos_corriendo()) and time.time() - t0 < espera_max_s:
        print(f"SQX: memoria {memoria_gb():.1f} GB pero corre {ajenos}: no se reinicia; espero", flush=True)
        time.sleep(300)
    if proyectos_ajenos_corriendo():
        raise SystemExit("SQX: proyecto ajeno sigue corriendo tras la espera máxima; no se reinicia (cola detenida en este punto)")
    reiniciar()


if __name__ == "__main__":
    print(f"memoria SQX {memoria_gb():.1f} GB, MCP {'vivo' if mcp_vivo() else 'caído'}")
    if "--forzar" in sys.argv: reiniciar()
    else: asegurar_memoria()
