"""K68: excluye — no toca precios. ¿El buscador encuentra el antecedente de una idea ya medida? Para cada plan escrito antes de medir (IDEAS.md o PREREGISTRO.md) se busca su
título y se mira en qué puesto sale la nota que dejó esa misma corrida. El plan no está en el índice. Uso: medir.py (medio minuto)."""
import collections
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]; sys.path[:0] = [str(ROOT), str(ROOT / "tools")]
from antecedentes import _puntaje, palabras

from edgelab.research import factores as FA, memoria_corta as MC

if __name__ == "__main__":
    R = ROOT / "docs/research"; C = collections.defaultdict(set); Q = []
    for e in FA.cargar():
        for x in e["evidencia"]:
            if m := re.match(r"docs/research/([^/]+)/", x): C[m[1]].add(e["id"])
    for c, ids in C.items():
        p = next((p for n in ("IDEAS.md", "PREREGISTRO.md") if (p := R / c / n).exists()), None); t = p and next((l for l in p.read_text(encoding="utf-8", errors="ignore").splitlines() if l.startswith("# ")), None)
        if t and len(palabras(t := re.sub(r"\(.*?\)|`[^`]*`|\d{4}-?\d\d-?\d\d|\w+_\d{8}|Pre-?registro", "", t[2:], flags=re.I).strip(" :—-"))) >= 3: Q.append((t, ids))
    T = [json.loads(l) for l in (R / "FACTORES.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    antes = lambda q, k: [T[i]["id"] for i in sorted(range(len(T)), key=lambda i, w=palabras(q): -_puntaje(f"{T[i].get('factor', T[i].get('resumen', ''))} {T[i].get('donde', '')} {T[i].get('efecto', '')}", w))[:k]]; solo, todo = MC.buscador(informe=False), MC.buscador()
    print(len(Q), "ideas ya medidas; el antecedente directo sale entre los primeros…")
    for n, f in (("antes", antes), ("sólo la nota", lambda q, k: [e["id"] for e in solo(q, k)]), ("nota e informe", lambda q, k: [e["id"] for e in todo(q, k)])):
        r = [next((i for i, x in enumerate(f(q, 12)) if x in ids), 99) for q, ids in Q]; print(f"{n:15s} " + "  ".join(f"{k}: {sum(x < k for x in r) / len(r):.0%}" for k in (3, 6, 12)))
