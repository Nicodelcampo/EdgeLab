#!/usr/bin/env python3
"""Orquestador automático zero-token para las 3 cuentas de Kaggle (EdgeLab 2026-12-03).

Reparte lanzamientos de `tools/tablas.py` entre todas las cuentas de `config/kaggle_cuentas.json`,
descarga resultados completos (`traer`), ejecuta `explorar` al cerrar todas las ventanas de un módulo,
actualiza el tablero de 4 compuertas (`embudo_sistema.py`) y escribe `docs/research/ALERTAS_SISTEMA.md`
únicamente cuando hay novedades relevantes (cero tokens mientras espera).

Uso:
  python tools/kaggle_orquestador.py agregar edgelab.research.reversion_extremos_mc M1NT8:NQ:20080102:20250731 ...
  python tools/kaggle_orquestador.py ciclo
  python tools/kaggle_orquestador.py loop --intervalo 300
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CUENTAS_CFG = ROOT / "config/kaggle_cuentas.json"
COLA_PATH = ROOT / "config/kaggle_cola_auto.json"
ALERTAS_PATH = ROOT / "docs/research/ALERTAS_SISTEMA.md"
MAX_ACTIVOS_POR_CUENTA = 5
COOLDOWN_429_S = 600


def cargar_cuentas(cfg_path: Path = CUENTAS_CFG) -> list[str]:
    if not cfg_path.exists():
        return ["nicolasbuttaro"]
    data = json.loads(cfg_path.read_text(encoding="utf-8"))
    cuentas = [k for k in data if not k.startswith("_")]
    return cuentas or ["nicolasbuttaro"]


def cargar_cola(path: Path = COLA_PATH) -> list[dict]:
    if not path.exists():
        return []
    return json.loads(path.read_text(encoding="utf-8"))


def guardar_cola(items: list[dict], path: Path = COLA_PATH) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(items, indent=2, ensure_ascii=False), encoding="utf-8")


def seleccionar_cuenta(
    cuentas: list[str],
    activas_por_cuenta: dict[str, int],
    cooldown_hasta: dict[str, float] | None = None,
    ahora: float | None = None,
    tope: int = MAX_ACTIVOS_POR_CUENTA,
) -> str | None:
    """Elige la cuenta elegible (< tope activos y fuera de cooldown 429) con menor carga actual."""
    ts = time.time() if ahora is None else float(ahora)
    cd = cooldown_hasta or {}
    elegibles = [
        (int(activas_por_cuenta.get(c, 0)), idx, c)
        for idx, c in enumerate(cuentas)
        if int(activas_por_cuenta.get(c, 0)) < tope and ts >= float(cd.get(c, 0.0))
    ]
    if not elegibles:
        return None
    elegibles.sort()
    return elegibles[0][2]


def resumir_novedades(nuevas_tablas: list[str], explorados: list[str], alertas_c1_c2: list[dict]) -> str:
    """Genera reporte breve solo si hubo descargas, exploraciones cerradas o candidatas C1/C2."""
    if not nuevas_tablas and not explorados and not alertas_c1_c2:
        return ""
    lineas = [f"# Alertas Automáticas EdgeLab ({time.strftime('%Y-%m-%d %H:%M:%S')})", ""]
    if nuevas_tablas:
        lineas.append(f"- **Tablas descargadas ({len(nuevas_tablas)}):** " + ", ".join(nuevas_tablas))
    if explorados:
        lineas.append(f"- **Módulos explorados ({len(explorados)}):** " + ", ".join(explorados))
    if alertas_c1_c2:
        lineas.append("")
        lineas.append("## Señales C1/C2 detectadas")
        for a in alertas_c1_c2:
            lineas.append(
                f"- `{a.get('banda')}` | {a.get('modulo')} | `{a.get('corte')}` | "
                f"`{a.get('defn')}` + `{a.get('filtro')}` (`t={a.get('t_observado'):+.2f}`, "
                f"`ops/mes={a.get('ops_mes', 0.0):.1f}`)"
            )
    return "\n".join(lineas) + "\n"


def _estado_slug(slug: str) -> tuple[str, bool]:
    """Consulta el estado de un kernel Kaggle; devuelve (status, es_429)."""
    owner = slug.split("/")[0]
    env = dict(os.environ, EDGELAB_KAGGLE_OWNER=owner)
    r = subprocess.run(
        [sys.executable, str(ROOT / "tools/kaggle_kernel.py"), "status", "--slug", slug],
        capture_output=True, text=True, encoding="utf-8", errors="replace", env=env,
    )
    txt = (r.stdout + "\n" + r.stderr).strip()
    if "429" in txt or "TooManyRequests" in txt:
        return "429", True
    try:
        st = json.loads(r.stdout.strip().splitlines()[-1]).get("status") or "?"
        return str(st), False
    except (ValueError, IndexError):
        return "?", False


def agregar(modulo: str, ventanas: list[str], cola_path: Path = COLA_PATH) -> int:
    items = cargar_cola(cola_path)
    existentes = {(x["modulo"], x["fuente"], int(x["desde"]), int(x["hasta"])) for x in items}
    nuevos = 0
    for v in ventanas:
        f, d0, d1 = v.rsplit(":", 2)
        clave = (modulo, f, int(d0), int(d1))
        if clave in existentes:
            continue
        items.append({
            "modulo": modulo,
            "fuente": f,
            "desde": int(d0),
            "hasta": int(d1),
            "estado": "pendiente",
            "cuenta": None,
            "slug": None,
            "ts": time.time(),
        })
        existentes.add(clave)
        nuevos += 1
    guardar_cola(items, cola_path)
    print(f"Cola: +{nuevos} ventanas agregadas (total {len(items)})")
    return nuevos


def ciclo(cola_path: Path = COLA_PATH) -> dict:
    """Ejecuta un ciclo sin tokens: consulta corriendo -> baja completas -> empuja pendientes -> actualiza tablero."""
    cuentas = cargar_cuentas()
    items = cargar_cola(cola_path)
    cooldown: dict[str, float] = {}
    activas: dict[str, int] = {c: 0 for c in cuentas}
    nuevas_tablas: list[str] = []
    modulos_con_bajada: set[str] = set()

    # 1. Revisar lanzadas
    for it in items:
        if it.get("estado") != "lanzada" or not it.get("slug"):
            continue
        st, es_429 = _estado_slug(it["slug"])
        c = it.get("cuenta") or it["slug"].split("/")[0]
        if es_429:
            cooldown[c] = time.time() + COOLDOWN_429_S
            activas[c] = activas.get(c, 0) + 1
        elif st == "complete":
            it["estado"] = "completa"
            modulos_con_bajada.add(it["modulo"])
            nuevas_tablas.append(f"{it['modulo']}:{it['fuente']}")
        elif st == "error":
            it["estado"] = "error"
        else:
            activas[c] = activas.get(c, 0) + 1

    # 2. Traer y explorar módulos con novedades
    explorados: list[str] = []
    for mod in sorted(modulos_con_bajada):
        subprocess.run([sys.executable, str(ROOT / "tools/tablas.py"), "traer", mod], check=False)
        pend_mod = [x for x in items if x["modulo"] == mod and x["estado"] in ("pendiente", "lanzada")]
        if not pend_mod:
            r = subprocess.run([sys.executable, str(ROOT / "tools/tablas.py"), "explorar", mod], check=False)
            if r.returncode == 0:
                explorados.append(mod)

    # 3. Lanzar pendientes repartidos en las 3 cuentas
    for it in items:
        if it.get("estado") != "pendiente":
            continue
        cuenta = seleccionar_cuenta(cuentas, activas, cooldown)
        if not cuenta:
            break
        win = f"{it['fuente']}:{it['desde']}:{it['hasta']}"
        env = dict(os.environ, EDGELAB_KAGGLE_OWNER=cuenta)
        r = subprocess.run(
            [sys.executable, str(ROOT / "tools/tablas.py"), "lanzar", it["modulo"], win],
            capture_output=True, text=True, encoding="utf-8", errors="replace", env=env,
        )
        sal = r.stdout + "\n" + r.stderr
        if "429" in sal or "TooManyRequests" in sal:
            cooldown[cuenta] = time.time() + COOLDOWN_429_S
            continue
        if "Maximum batch CPU session count" in sal:
            activas[cuenta] = MAX_ACTIVOS_POR_CUENTA
            continue
        if r.returncode == 0 and "lanzada " in sal:
            slug_line = [ln for ln in sal.splitlines() if ln.strip().startswith("lanzada ")]
            it["estado"] = "lanzada"
            it["cuenta"] = cuenta
            it["slug"] = slug_line[-1].split("lanzada ", 1)[1].strip() if slug_line else None
            activas[cuenta] = activas.get(cuenta, 0) + 1
            print(f"[orq] lanzada {it['slug']} en {cuenta}")
        else:
            print(f"[orq] fallo al lanzar {it['modulo']} {win} en {cuenta}: {sal[-300:]}")
            cooldown[cuenta] = time.time() + 120

    guardar_cola(items, cola_path)

    # 4. Actualizar tablero y generar alerta solo si hay novedades
    alertas_c1_c2: list[dict] = []
    if nuevas_tablas or explorados:
        try:
            sys.path.insert(0, str(ROOT / "tools"))
            import embudo_sistema as ES
            tb = ES.generar_tablero()
            alertas_c1_c2 = [c for c in tb.get("kaggle_candidatas", []) if c.get("banda") in ("C1", "C2")]
        except Exception as ex:
            print(f"[orq] aviso al actualizar tablero: {ex}")

    rep = resumir_novedades(nuevas_tablas, explorados, alertas_c1_c2)
    if rep:
        ALERTAS_PATH.parent.mkdir(parents=True, exist_ok=True)
        ALERTAS_PATH.write_text(rep, encoding="utf-8")
        print(f"[orq] alerta escrita en {ALERTAS_PATH}")
    else:
        print(f"[orq] ciclo sin novedades ({sum(activas.values())} activos, {sum(1 for x in items if x['estado']=='pendiente')} pendientes)")
    return {"activas": activas, "nuevas": nuevas_tablas, "explorados": explorados}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p_add = sub.add_parser("agregar")
    p_add.add_argument("modulo")
    p_add.add_argument("ventanas", nargs="+")
    sub.add_parser("ciclo")
    p_loop = sub.add_parser("loop")
    p_loop.add_argument("--intervalo", type=int, default=300)
    args = ap.parse_args()
    if args.cmd == "agregar":
        agregar(args.modulo, args.ventanas)
    elif args.cmd == "ciclo":
        ciclo()
    elif args.cmd == "loop":
        while True:
            ciclo()
            time.sleep(max(30, int(args.intervalo)))


if __name__ == "__main__":
    main()
