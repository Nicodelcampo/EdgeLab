"""Contexto que un agente no puede perder al abrir, retomar o compactar una sesión: decisiones de Nico, en qué se estaba, pedidos de datos y dónde está cada dato.

Fuente manual: `config/contexto_agentes.json` (se cambia con `python -m edgelab anotar`). Lo último medido sale solo de `FACTORES.jsonl` y los datos de `config/datasets_locales.json`."""
from __future__ import annotations

import datetime as dt
import json
import re
import subprocess
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CLAVES = {"decisiones", "lecturas_gastadas", "en_curso", "mejoras"}


def leer(raiz: Path | None = None) -> dict:
    d = json.loads(((raiz or ROOT) / "config/contexto_agentes.json").read_text(encoding="utf-8"))
    if CLAVES - set(d): raise ValueError(f"config/contexto_agentes.json sin {sorted(CLAVES - set(d))}")
    return d


def _factores(raiz: Path | None = None) -> list[dict]:
    return [json.loads(x) for x in ((raiz or ROOT) / "docs/research/FACTORES.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]


def pedidos(raiz: Path | None = None) -> list[tuple[str, str]]:
    """(archivo, estado) de cada pedido de datos entre agentes."""
    q = sorted(((raiz or ROOT) / "docs/transferencias").glob("PEDIDO_*.md"), reverse=True); r = []
    for p in q: m = re.search(r"^Estado:\s*(.+)$", p.read_text(encoding="utf-8"), re.M); r.append((p.name, m.group(1).strip() if m else "SIN ESTADO"))
    return r


def atrasado(raiz: Path | None = None) -> str | None:
    """Aviso si se registró una medición después de la última vez que se anotó en qué se está."""
    ult, tras = _factores(raiz)[-1]["id"], leer(raiz)["en_curso"]["tras_factor"]
    return None if ult == tras else f"«En curso» quedó en {tras} y lo último registrado es {ult}. Actualizar: python -m edgelab anotar --en-curso \"<qué se hizo>\" --sigue \"<qué falta>\" --mejora \"<qué quedó mejor en el proyecto>\""


def resumen(raiz: Path | None = None, n: int = 6) -> str:
    d = leer(raiz); e = d["en_curso"]; L = [f"EN CURSO ({e['fecha']}, rama {e['rama']}): {e['que']}", f"  Sigue: {e['sigue']}"]
    if a := atrasado(raiz): L.append("  OJO: " + a)
    L += ["", f"LO ÚLTIMO MEDIDO (de FACTORES.jsonl, {n} más nuevos)"] + [f"  {f['fecha']} {f['estado']} {f['id']}: {str(f.get('efecto', ''))[:170]}" for f in _factores(raiz)[::-1][:n]]
    L += ["", "ÚLTIMAS MEJORAS DEL PROYECTO"] + [f"  - {x['fecha']} {x['que']}" for x in d["mejoras"][::-1][:3]]
    L += ["", "DECISIONES VIGENTES DE NICO"] + [f"  - {x['que']}" for x in d["decisiones"]] + ["", "REP Y HOLDOUT YA GASTADOS (no releer para ajustar): " + ", ".join(d["lecturas_gastadas"])]
    ab = [f"  {a}: {s[:200]}" for a, s in pedidos(raiz) if not re.match(r"(RESPONDIDO|CERRADO)", s)]
    L += ["", f"PEDIDOS DE DATOS SIN RESPUESTA: {len(ab)}", *ab, "", "¿Hay tal dato? python -m edgelab datos <palabra> (antes de pedirlo o bajarlo). ¿Se probó tal idea? python -m edgelab buscar \"<idea>\""]
    return "\n".join(L)


def _plano(x) -> str: return "".join(c for c in unicodedata.normalize("NFD", json.dumps(x, ensure_ascii=False).lower()) if not unicodedata.combining(c))


def datos(palabras: list[str], raiz: Path | None = None) -> str:
    """Datasets y pedidos que nombran todas las palabras, también los de ramas que todavía no se unieron."""
    raiz = raiz or ROOT; q = [_plano(p).strip('"') for p in palabras]; va = lambda x: all(p in _plano(x) for p in q); L = []
    for x in json.loads((raiz / "config/datasets_locales.json").read_text(encoding="utf-8"))["datasets"]:
        if va(x): L.append(f"{x['id']}: {x['corte_temporal']} · {x['acceso_agente']}\n  local: {x['ruta']}" + (f" · Kaggle: {x['kaggle']}" if x.get("kaggle") else "") + (f"\n  se lee con: {x['lector_recomendado']}" if x.get("lector_recomendado") else "") + (f"\n  {x['notas'][:400]}" if x.get("notas") else ""))
    L = L or ["Ningún dataset registrado con esas palabras."]; g = lambda *a: subprocess.run(["git", *a], cwd=raiz, capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
    vistos = {}
    for r in ["HEAD", *[b for b in g("for-each-ref", "--format=%(refname:short)", "refs/remotes").split() if "/" in b and not b.endswith("HEAD")]]:
        for f in g("ls-tree", "-r", "--name-only", r, "docs/transferencias/").split(): vistos.setdefault(f, r)
    P = [f"  {f} (en {r})" for f, r in sorted(vistos.items()) if va([f, g("show", f"{r}:{f}")])]
    return "\n".join([*L, "", f"PEDIDOS Y RESPUESTAS QUE LO NOMBRAN: {len(P)}", *P])


def anotar(en_curso: str | None = None, sigue: str | None = None, mejora: str | None = None, decision: str | None = None, gastada: str | None = None, raiz: Path | None = None) -> dict:
    raiz = raiz or ROOT; d = leer(raiz); hoy = dt.date.today().isoformat()
    if len({bool(x) for x in (en_curso, sigue, mejora)}) > 1: raise ValueError("--en-curso, --sigue y --mejora van juntos: cada tanda deja también algo mejor en el proyecto (Nico, 2026-12-29); si no hubo, decir por qué")
    if mejora: d["mejoras"].append(dict(fecha=hoy, que=mejora))
    if en_curso: d["en_curso"] = dict(fecha=hoy, rama=subprocess.run(["git", "branch", "--show-current"], cwd=raiz, capture_output=True, text=True).stdout.strip(), que=en_curso, sigue=sigue, tras_factor=_factores(raiz)[-1]["id"])
    if decision: d["decisiones"].append(dict(fecha=hoy, que=decision))
    if gastada and gastada not in d["lecturas_gastadas"]: d["lecturas_gastadas"].append(gastada)
    (raiz / "config/contexto_agentes.json").write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n"); return d
