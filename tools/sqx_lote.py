"""Corrida EN LOTE de la fábrica SQX: carga todos los .sqx de un instrumento en el databank del proyecto y corre el Retester UNA vez
(SQX reparte las estrategias entre sus hilos), en vez de un backtest por llamada como `sqx_correr_familia.py`.

Mismo proyecto, mismos datos y misma exportación de operaciones (`get_strategy_trades csv=true`), así que el resultado debe ser
idéntico al de la corrida de a una; `--comparar <carpeta trades>` lo verifica archivo por archivo.

  python tools/sqx_lote.py <INST> <carpeta .sqx relativa a SQX> <salida local> [--nulo b1] [--comparar <carpeta trades>]
"""
from __future__ import annotations

import json
import shutil
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sqx_correr_familia import llamar, proyecto, SQX_DIR  # noqa: E402


def _correr(proj, carpeta_sqx, nombres):
    for intento in range(3):                 # si la corrida deja el databank incompleto (datos recién importados), se repite
        llamar("manage_databank", {"action": "clear", "project": proj, "databank": "Results"})
        r = llamar("manage_databank", {"action": "load_reports", "project": proj, "databank": "Results", "folder": carpeta_sqx})
        print("cargadas:", str(r)[:200], flush=True)
        for _ in range(60):                  # la carga es asíncrona: esperar a que el databank tenga todas antes de correr
            if _filas(proj) >= len(nombres): break
            time.sleep(5)
        rr = llamar("run_project", {"name": proj})
        if "unresolved" in str(rr).lower() or "cannot start" in str(rr).lower():
            print(f"{proj} no arranca: {str(rr)[:200]}", flush=True); return
        while True:
            w = llamar("wait_for_project", {"name": proj, "timeoutSeconds": 300})
            if (w.get("done") if isinstance(w, dict) else False): break
        if _filas(proj) >= len(nombres): return
        print(f"intento {intento + 1}: databank incompleto ({_filas(proj)}/{len(nombres)}), se repite", flush=True)
        time.sleep(30)


def _operaciones_totales(proj) -> int:
    """Suma de operaciones del databank: 0 en TODAS las estrategias = el proyecto no corrió (el caso del 2026-12-01 no daba error)."""
    q = llamar("query_databank", {"name": proj, "databank": "Results", "columns": "# of trades (IS)", "limit": 500})
    if not isinstance(q, dict): return 0
    tot = 0
    for fila in q.get("rows", []):
        v = fila["values"][0] if isinstance(fila, dict) and fila.get("values") else (fila[0] if isinstance(fila, list) else None)
        try: tot += int(float(v))
        except (TypeError, ValueError): pass
    return tot


def _filas(proj) -> int:
    q = llamar("query_databank", {"name": proj, "databank": "Results", "columns": "# of trades (IS)", "limit": 1})
    return int(q.get("totalRows", 0)) if isinstance(q, dict) else 0


def _opcion(resto, clave):
    return resto[resto.index(clave) + 1] if clave in resto else None


def main(inst, carpeta_sqx, salida, *resto):
    resto = list(resto)
    nulo = _opcion(resto, "--nulo")
    comparar = Path(_opcion(resto, "--comparar")) if "--comparar" in resto else None
    salida = Path(salida); (salida / "trades").mkdir(parents=True, exist_ok=True)
    nombres = sorted(p.stem for p in (SQX_DIR / carpeta_sqx).glob("*.sqx"))
    from sqx_reiniciar import asegurar_memoria
    asegurar_memoria()                       # SQX cachea cada símbolo: reinicia antes del 85 % que bloquea con un diálogo
    proj = proyecto(inst, nulo=nulo)
    t0 = time.time()
    for vuelta in range(2):                  # 2026-12-01: si el proyecto no arranca (corrida vacía), se recrea UNA vez
        _correr(proj, carpeta_sqx, nombres)
        if _operaciones_totales(proj) > 0: break
        if vuelta == 0:
            print(f"corrida vacía en {proj} (0 operaciones en todas): se recrea el proyecto", flush=True)
            proj = proyecto(inst, nulo=nulo, recrear=True)
    else:
        raise SystemExit(f"{proj}: 0 operaciones en todas las estrategias aun con proyecto recreado: no se exporta nada")
    t1 = time.time()
    print(f"{len(nombres)} estrategias en {t1 - t0:.0f} s ({(t1 - t0) / max(len(nombres), 1):.1f} s c/u)", flush=True)
    resumen, distintas = [], []
    for e in nombres:
        for _ in range(12):                  # reintento: el export puede responder un error transitorio
            t = llamar("get_strategy_trades", {"name": proj, "databank": "Results", "strategy": e, "csv": True, "limit": 1})
            if isinstance(t, dict) and "csvPath" in t: break
            time.sleep(10)
        else:
            raise SystemExit(f"{e}: sin operaciones exportadas: {str(t)[:300]}")
        dst = salida / "trades" / f"{e}.csv"; shutil.copy(SQX_DIR / t["csvPath"], dst)
        resumen.append(dict(estrategia=e, instrumento=inst, operaciones=t["summary"]["trades"]))
        if comparar is not None and (comparar / f"{e}.csv").exists():
            a = [l.split(",")[:8] for l in (comparar / f"{e}.csv").read_text().splitlines()]
            b = [l.split(",")[:8] for l in dst.read_text().splitlines()]
            if a != b: distintas.append(e)
    llamar("manage_databank", {"action": "clear", "project": proj, "databank": "Results"})   # no acumular operaciones en memoria
    (salida / "resumen_lote.json").write_text(json.dumps(dict(segundos=round(t1 - t0), estrategias=resumen, distintas=distintas), indent=1))
    if comparar is not None: print("distintas de la corrida de a una:", distintas or "ninguna")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(*sys.argv[1:]))
