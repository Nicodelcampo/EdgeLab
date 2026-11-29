"""Edges probables: nivel OPERATIVO (PROBABLE / POSIBLE / PISTA) y tamaño por probabilidad posterior, calculado del libro de evidencia.

No es un gate de validación ni una promoción: ordena qué se opera y con cuánto, con freno, en lugar de un umbral binario
confirmado/no confirmado (pedido de Nico, 2026-11-29). Criterios y textos en `config/cartera/edges_probables.json`; posteriores de
`tools/vias_rentabilidad.py` (`docs/research/vias_rentabilidad_20261129/LIBRO_EVIDENCIA.json`).

Uso: python tools/edges_probables.py [--write | --check]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import vias_rentabilidad as V  # noqa: E402

CONFIG = ROOT / "config/cartera/edges_probables.json"
DOC = ROOT / "docs/cartera/EDGES_PROBABLES.md"
LIMPIAS = {"holdout", "pre_muestra", "transferencia", "post_publicacion", "replica", "forward", "otra_construccion"}


def factor_tamano(p: float, cfg: dict) -> float:
    c = cfg["criterios"]
    return max(0.0, min(1.0, (p - c["P_tamano_cero"]) / (c["P_tamano_pleno"] - c["P_tamano_cero"])))


def nivel(p: float, n_limpias: int, cfg: dict) -> str:
    c = cfg["criterios"]
    if p >= c["umbral_P_probable"] and n_limpias >= 1:
        return "PROBABLE"
    if p >= c["umbral_P_posible"]:
        return "POSIBLE"
    return "PISTA"


def clasificar(libro: dict, cfg: dict) -> list[dict]:
    r = V.evaluar(libro)
    filas = []
    for c in libro["candidatas"]:
        p = r["post"][c["id"]]
        n_l = sum(1 for e in c.get("evidencias", []) if e["tipo"] in LIMPIAS)
        nv = nivel(p["p_pos"], n_l, cfg)
        op = cfg["operativa"].get(c["id"], {})
        f = factor_tamano(p["p_pos"], cfg) if nv != "PISTA" else 0.0
        filas.append(dict(id=c["id"], nivel=nv, media=p["media"], p_pos=p["p_pos"], q20=p["q20"], limpias=n_l, factor=f,
                          via=op.get("via", ""), ejecucion=op.get("ejecucion", ""), refuta=op.get("refuta", ""),
                          mecanismo=c.get("mecanismo", "")))
    orden = {"PROBABLE": 0, "POSIBLE": 1, "PISTA": 2}
    return sorted(filas, key=lambda x: (orden[x["nivel"]], -x["p_pos"]))


def informe(filas: list[dict], cfg: dict) -> str:
    f = lambda x, d=2: f"{x:.{d}f}".replace(".", ",")  # noqa: E731
    L = ["# Edges probables — qué se opera y con cuánto, por probabilidad posterior", "",
         "Estado: VIGENTE (GENERADO por `python tools/edges_probables.py --write` de `config/cartera/edges_probables.json` y "
         "`docs/research/vias_rentabilidad_20261129/LIBRO_EVIDENCIA.json`; no editar a mano).", "",
         f"- **Qué es:** {cfg['que_es']}",
         f"- **PROBABLE:** {cfg['criterios']['PROBABLE']}.", f"- **POSIBLE:** {cfg['criterios']['POSIBLE']}.",
         f"- **PISTA:** {cfg['criterios']['PISTA']}.", f"- **Tamaño:** {cfg['criterios']['factor_tamano']}.",
         f"- **Freno:** {cfg['criterios']['freno_comun']}.",
         "- Por qué existe y qué se corrigió: `docs/research/vias_rentabilidad_20261129/REVISION_SEVERIDAD.md`.", "",
         "| Edge | Nivel | Sharpe en vivo (media) | P(>0) | Cuantil 20 % | Muestras limpias | Factor de tamaño | Dónde | Ejecución | Qué la refuta |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for x in filas:
        L.append(f"| {x['id']} | **{x['nivel']}** | {f(x['media'])} | {f(x['p_pos'])} | {f(x['q20'])} | {x['limpias']} | {f(x['factor'])} | "
                 f"{x['via']} | {x['ejecucion']} | {x['refuta']} |")
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--write", action="store_true")
    g.add_argument("--check", action="store_true")
    a = ap.parse_args()
    cfg = json.loads(CONFIG.read_text(encoding="utf-8"))
    libro = json.loads(V.LIBRO.read_text(encoding="utf-8"))
    txt = informe(clasificar(libro, cfg), cfg)
    if a.check:
        if not DOC.exists() or DOC.read_text(encoding="utf-8") != txt:
            raise SystemExit("docs/cartera/EDGES_PROBABLES.md desactualizado: python tools/edges_probables.py --write")
        print("ok")
        return
    if a.write:
        DOC.write_text(txt, encoding="utf-8")
    print(txt)


if __name__ == "__main__":
    main()
