#!/usr/bin/env python3
"""Unir ramas sin pelear por los registros que sólo se agregan (2026-12-11).

Problema: varias ramas del mismo día agregan líneas al final de los mismos registros y regeneran los mismos documentos. Git ve dos
agregados en el mismo lugar y marca conflicto, aunque las dos cosas tienen que quedar. En el TRIAL_REGISTRY_GLOBAL.jsonl, además,
cada fila encadena el hash de la anterior: dos ramas que agregan en paralelo apuntan las dos al mismo `prev`, así que pegar una
debajo de la otra rompe la cadena.

Qué hace (nunca toca una línea que ya estaba en la base común; si una rama editó o borró una línea vieja, se niega y deja el conflicto):
  - registros planos (FACTORES.jsonl y los demás .jsonl de docs/research que sólo se agregan): base + lo nuevo de un lado + lo nuevo
    del otro que no esté ya. Un mismo `id` con contenido distinto en las dos ramas es conflicto real: se deja para decidir.
  - TRIAL_REGISTRY_GLOBAL.jsonl: base + lo nuevo de un lado; las filas nuevas del otro lado se vuelven a encadenar con
    `TrialRegistry` (mismo cuerpo, `prev` y `hash` recalculados). Una misma campaña con distinto número de pruebas es conflicto real.
  - documentos generados (FACTORES_CON_VENTAJA.md, FAMILIAS.md, ESTADO_VIVO.md, INDEX.csv…): no se unen a mano; se regeneran.

Uso, durante un merge con conflictos (no hace falta configurar nada):
    python tools/unir_registros.py resolver            # resuelve registros y generados, regenera índices y los agrega al índice de git
Como driver de git (opcional; sin configurarlo git usa su unión de texto de siempre):
    git config merge.registro_encadenado.driver "python tools/unir_registros.py driver %O %A %B %P"
    (.gitattributes ya marca TRIAL_REGISTRY_GLOBAL.jsonl con merge=registro_encadenado; FACTORES.jsonl usa merge=union, que no
    necesita configuración)
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

ENCADENADOS = {"docs/research/TRIAL_REGISTRY_GLOBAL.jsonl"}
PLANOS_RE = re.compile(r"^docs/research/[^/]+\.jsonl$")
GENERADOS = {"docs/INDEX.csv"}
GENERADO_RE = re.compile(r"(?i)generad[oa] (de|con|por|desde)\b")


def trial_registry():
    """TrialRegistry sin importar el paquete edgelab.funnel (su __init__ carga numba): el driver tiene que andar en cualquier máquina."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("_multiplicity", ROOT / "edgelab/funnel/multiplicity.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m.TrialRegistry


class NoSeUne(Exception):
    """El caso no es un agregado limpio: queda como conflicto para una persona."""


def _filas(texto: str) -> list[str]:
    return [l for l in texto.splitlines() if l.strip()]


def _nuevas(base: list[str], lado: list[str], nombre: str) -> list[str]:
    if lado[: len(base)] != base:
        raise NoSeUne(f"la rama {nombre} cambió o borró líneas que ya estaban en la base: no es un agregado")
    return lado[len(base):]


def unir_plano(base: str, ours: str, theirs: str) -> str:
    b, o, t = _filas(base), _filas(ours), _filas(theirs)
    on, tn = _nuevas(b, o, "propia"), _nuevas(b, t, "entrante")
    por_id = {}
    for l in b + on:
        i = json.loads(l).get("id")
        if i is not None: por_id[i] = l
    salida = list(o)
    for l in tn:
        if l in salida: continue
        i = json.loads(l).get("id")
        if i is not None and i in por_id and por_id[i] != l:
            raise NoSeUne(f"el id {i} está en las dos ramas con contenido distinto")
        salida.append(l)
        if i is not None: por_id[i] = l
    return "\n".join(salida) + "\n"


def _cadena_integra(filas: list[str], TrialRegistry) -> bool:
    prev = "0" * 64
    for l in filas:
        r = json.loads(l); h = r.pop("hash", None)
        if r.get("prev") != prev or TrialRegistry._digest(r) != h: return False
        prev = h
    return bool(filas)


def unir_encadenado(base: str, ours: str, theirs: str) -> str:
    TrialRegistry = trial_registry()
    b, o, t = _filas(base), _filas(ours), _filas(theirs)
    try:
        _nuevas(b, o, "propia"); tn = _nuevas(b, t, "entrante")
    except NoSeUne:
        # Historias cruzadas (2026-12-17): la misma campaña ya entró por otra rama con la cadena rehecha y la base virtual de git no es
        # prefijo de ningún lado. Si las dos cadenas están íntegras nadie editó filas viejas: se une por campaña.
        if not (_cadena_integra(o, TrialRegistry) and _cadena_integra(t, TrialRegistry)): raise
        tn = t
    filas = [json.loads(l) for l in o]
    vistas = {(r["campaign_id"], r["family_id"]): r["n_trials"] for r in filas}
    salida = list(o)
    for l in tn:
        r = json.loads(l)
        k = (r["campaign_id"], r["family_id"])
        if k in vistas:
            if vistas[k] != r["n_trials"]:
                raise NoSeUne(f"la campaña {k[0]}/{k[1]} figura con {vistas[k]} y con {r['n_trials']} pruebas")
            continue
        cuerpo = {"campaign_id": r["campaign_id"], "family_id": r["family_id"], "n_trials": int(r["n_trials"]), "note": r.get("note", ""),
                  "prev": filas[-1]["hash"] if filas else "0" * 64}
        nueva = {**cuerpo, "hash": TrialRegistry._digest(cuerpo)}
        filas.append(nueva); vistas[k] = nueva["n_trials"]
        salida.append(json.dumps(nueva))
    return "\n".join(salida) + "\n"


def tipo(ruta: str, texto: str = "") -> str | None:
    if ruta in ENCADENADOS: return "encadenado"
    if PLANOS_RE.match(ruta): return "plano"
    if ruta in GENERADOS or GENERADO_RE.search(texto[:600]): return "generado"
    return None


def unir(ruta: str, base: str, ours: str, theirs: str) -> str:
    t = tipo(ruta)
    if t == "encadenado": return unir_encadenado(base, ours, theirs)
    if t == "plano": return unir_plano(base, ours, theirs)
    raise NoSeUne(f"{ruta} no es un registro que sólo se agrega")


def _git(*a, check=True) -> str:
    return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", check=check).stdout


def _etapa(n: int, ruta: str) -> str:
    r = subprocess.run(["git", "show", f":{n}:{ruta}"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    return r.stdout if r.returncode == 0 else ""


def resolver() -> int:
    conflictos = [p for p in _git("diff", "--name-only", "--diff-filter=U").splitlines() if p]
    if not conflictos:
        print("no hay archivos en conflicto"); return 0
    generados, quedan = [], []
    for p in conflictos:
        ours = _etapa(2, p)
        t = tipo(p, ours)
        try:
            if t in ("plano", "encadenado"):
                (ROOT / p).write_text(unir(p, _etapa(1, p), ours, _etapa(3, p)), encoding="utf-8", newline="\n")
                _git("add", p); print(f"unido ({t}): {p}")
            elif t == "generado":
                _git("checkout", "--ours", "--", p); _git("add", p); generados.append(p)
            else:
                quedan.append(p)
        except NoSeUne as e:
            quedan.append(p); print(f"queda para decidir: {p}: {e}")
    if generados:
        if quedan:
            print("generados tomados de la rama propia; regenerar después de resolver lo que queda: python tools/indices.py --write")
        else:
            subprocess.run([sys.executable, str(ROOT / "tools/indices.py"), "--write"], cwd=ROOT, check=True)
            _git("add", "-u"); print(f"regenerados: {', '.join(generados)}")
    for p in quedan: print(f"CONFLICTO A MANO: {p}")
    return 1 if quedan else 0


def driver(o: str, a: str, b: str, ruta: str) -> int:
    lee = lambda x: Path(x).read_text(encoding="utf-8")
    try:
        Path(a).write_text(unir(ruta, lee(o), lee(a), lee(b)), encoding="utf-8", newline="\n"); return 0
    except NoSeUne as e:
        print(f"unir_registros: {ruta}: {e}", file=sys.stderr)
        subprocess.run(["git", "merge-file", "-L", "propia", "-L", "base", "-L", "entrante", a, o, b])
        return 1


def main(argv: list[str]) -> int:
    if argv[:1] == ["resolver"]: return resolver()
    if argv[:1] == ["driver"] and len(argv) == 5: return driver(*argv[1:])
    print(__doc__); return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
