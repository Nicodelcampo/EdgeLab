#!/usr/bin/env python3
"""Grafo de integridad resultado ← datos ← código (ver `edgelab/research/grafo_integridad.py`).

Uso:
  python tools/grafo_integridad.py deps <carpeta>          # qué código, datos y resultados usa una carpeta
  python tools/grafo_integridad.py afectados K70           # qué alcanza una corrección y qué falta decidir
  python tools/grafo_integridad.py afectados --codigo tools/x.py [--corregido-en COMMIT] [--saltos-cita 0]
                                                           # qué alcanza corregir un archivo (antes de abrir el K)
  python tools/grafo_integridad.py reejecutar K70          # comandos que dejaron escritos las carpetas afectadas
  python tools/grafo_integridad.py avisos [--write]        # resultados afectados sin la mención de su K
  python tools/grafo_integridad.py sellar [carpeta ...]    # sella el código de cada resultado (historia de git); sin nombres, las nuevas
  python tools/grafo_integridad.py vigencia                # resultados cuyo código cambió desde el sello

Al corregir un K: (1) `afectados --codigo <archivos corregidos> --corregido-en <commit>`; (2) en `config/errores_afectados.json`, `codigo` con esos
archivos, `corregido_en` con el commit,
`afecta` con las carpetas que alcanza de verdad y `revisado_no_afecta` con las que no, con el motivo; (3) `avisos --write`;
(4) `reejecutar K..` y re-ejecutar lo que siga vivo. El test `tests/test_grafo_integridad.py` no deja cerrar el K con candidatas sin decidir.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from edgelab.research import grafo_integridad as gi  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("deps"); p.add_argument("carpeta")
    p = sub.add_parser("afectados"); p.add_argument("k", nargs="?"); p.add_argument("--codigo", nargs="*", default=[])
    p.add_argument("--corregido-en", help="commit del arreglo: sólo cuentan los resultados que corrieron con una versión anterior")
    p.add_argument("--datos", nargs="*", default=[], help="nodos de datos, p. ej. cache:universo_v2.npz o kaggle:usuario/dataset")
    p.add_argument("--saltos-cita", type=int, default=1)
    p = sub.add_parser("reejecutar"); p.add_argument("k")
    p = sub.add_parser("avisos"); p.add_argument("--write", action="store_true")
    p = sub.add_parser("sellar"); p.add_argument("carpetas", nargs="*")
    sub.add_parser("vigencia")
    a = ap.parse_args(argv)

    if a.cmd == "deps":
        g = gi.grafo(ROOT)
        print(json.dumps(g.get(a.carpeta, {}), indent=1, ensure_ascii=False))
        return 0 if a.carpeta in g else 1
    if a.cmd == "afectados":
        if a.k:
            r = gi.propagacion(a.k, ROOT)
            print(f"{r['k']}: {r['que']}\n  declaradas ({len(r['declaradas'])}): {', '.join(r['declaradas'])}")
            print(f"  candidatas del grafo ({len(r['candidatas'])}):")
            for c, m in r["candidatas"].items():
                marca = "SIN DECIDIR" if c in r["sin_decidir"] else "decidida"
                print(f"    {c}  [{m}]  {marca}")
            return 1 if r["sin_decidir"] else 0
        previas = gi.versiones_previas(a.codigo, a.corregido_en, ROOT) if a.corregido_en else None
        cand = gi.afectados_por(gi.grafo(ROOT), codigo=set(a.codigo), datos=set(a.datos), saltos_cita=a.saltos_cita,
                                sellos=gi.leer_sellos(ROOT), previas=previas)
        for c, m in cand.items():
            print(f"{c}  [{m}]")
        print(f"{len(cand)} carpetas")
        return 0
    if a.cmd == "reejecutar":
        r = gi.propagacion(a.k, ROOT)
        for c, cmds in r["reejecutar"].items():
            print(f"# {c}")
            print("\n".join(cmds) if cmds else "  (no dejó comandos escritos: ver su PREREGISTRO)")
        return 0
    if a.cmd == "avisos":
        falt = gi.escribir_avisos(ROOT) if a.write else gi.avisos_faltantes(ROOT)
        for ruta, k in falt:
            print(f"{'escrito' if a.write else 'falta'}: {ruta} ({k})")
        return 0 if (a.write or not falt) else 1
    if a.cmd == "sellar":
        # Las claves del grafo son exactamente las carpetas con RESULTADO.
        pendientes = a.carpetas or sorted(set(gi.carpetas_resultado(ROOT)) - set(gi.leer_sellos(ROOT)))
        s = gi.sellar(pendientes, ROOT) if pendientes else {}
        f = gi.escribir_sellos(s, ROOT)
        origen = {o: sum(1 for v in s.values() if v["origen"] == o) for o in ("git", "HEAD")}
        print(f"{len(s)} carpetas selladas en {f.relative_to(ROOT)} (desde git: {origen['git']}, contra HEAD: {origen['HEAD']})")
        return 0
    if a.cmd == "vigencia":
        v = gi.vigencia(ROOT)
        for c, arch in v.items():
            print(f"{c}: {', '.join(arch)}")
        print(f"{len(v)} resultados con código cambiado desde su sello")
        return 0
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
