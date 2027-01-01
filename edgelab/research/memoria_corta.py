"""La memoria del repo en una página: qué se probó parecido, qué pistas siguen abiertas y el código de una función, sin leer archivos enteros.

Medido el 2026-12-30: FACTORES.jsonl pesa 830 KB y no entra en el contexto; `buscar` devolvía 16 KB y, con 296 ideas ya medidas, el
antecedente directo aparecía entre los cinco primeros en el 66 % de los casos. Contaba palabras sin pesarlas: «de» valía lo que «madrugada».
Acá se pesan por rareza (BM25), se comparan por raíz y sin acentos, y se mira también el informe de la corrida: 94 %.
"""
from __future__ import annotations

import ast
import json
import math
import re
import unicodedata
from collections import Counter
from pathlib import Path
from typing import Any, Callable, Iterable

from edgelab.research import factores as FA

ROOT = Path(__file__).resolve().parents[2]
VACIAS = set("de la el los las en con por para que una uno un sin del mas y o a al se es su lo no si como contra cada cuando tras antes despues sobre entre hasta desde hoy ya mismo dia dias hora horas regla reglas".split())
CERRADO = ("NO_REPETIR", "SIN_FACTOR")


def raices(texto: str) -> list[str]:
    """Palabras sin acentos y cortadas a seis letras: «rupturas» y «ruptura» son la misma."""
    s = "".join(c for c in unicodedata.normalize("NFD", texto.lower()) if unicodedata.category(c) != "Mn"); return [w[:6] for w in re.findall(r"[a-z0-9]+", s) if len(w) > 1 and w not in VACIAS]


class Indice:
    """BM25 sobre una lista de textos: cuánto se parece cada uno a la consulta, con las palabras raras pesando más."""

    def __init__(self, textos: Iterable[str], k1: float = 1.2, b: float = .5) -> None:
        self.D = [Counter(raices(x)) for x in textos]; largo = [sum(x.values()) for x in self.D]; medio = sum(largo) / max(len(largo), 1) or 1; self.k1 = k1; self.piso = [k1 * (1 - b + b * x / medio) for x in largo]

    def _palabra(self, w: str) -> dict[int, float]:
        con = [j for j, x in enumerate(self.D) if w in x]; peso = math.log(1 + (len(self.D) - len(con) + .5) / (len(con) + .5)); return {j: peso * self.D[j][w] * (self.k1 + 1) / (self.D[j][w] + self.piso[j]) for j in con}

    def puntajes(self, consulta: str, grupos: Iterable[set[str]] = (), peso: float = .5) -> list[float]:
        """`grupos`: equivalentes de lo que dice la consulta. De cada grupo cuenta sólo la palabra que más suma en cada texto, y vale `peso` de una escrita."""
        s = [0.] * len(self.D); propias = set(raices(consulta))
        for w in propias:
            for j, x in self._palabra(w).items(): s[j] += x
        for g in grupos:
            mejor: dict[int, float] = {}
            for w in g - propias:
                for j, x in self._palabra(w).items(): mejor[j] = max(x, mejor.get(j, 0.))
            for j, x in mejor.items(): s[j] += peso * x
        return s


def equivalentes(consulta: str, raiz: Path | None = None) -> list[set[str]]:
    """Para cada grupo de `config/sinonimos.json` que la consulta nombra, sus palabras sueltas (de una frase, ninguna: sólo sirve para reconocerla)."""
    f = (raiz or ROOT) / "config/sinonimos.json"
    if not f.exists(): return []
    t = f" {' '.join(raices(consulta))} "; G = [[raices(x) for x in g] for g in json.loads(f.read_text(encoding="utf-8"))["grupos"]]
    return [{x[0] for x in g if len(x) == 1} for g in G if any(x and f" {' '.join(x)} " in t for x in g)]


def puntajes(consulta: str, textos: Iterable[str]) -> list[float]: return Indice(textos).puntajes(consulta)


def _informe(e: dict[str, Any], raiz: Path) -> str:
    m = next((m for x in e.get("evidencia", []) if (m := re.match(r"docs/research/([^/]+)/", x))), None)
    return "" if not m else " ".join(p.read_text(encoding="utf-8", errors="ignore")[:4000] for n in ("EXPLORACION.md", "RESULTADO.md") if (p := raiz / "docs/research" / m[1] / n).exists())


def buscador(raiz: Path | None = None, informe: bool = True) -> Callable[[str, int], list[dict[str, Any]]]:
    """Lee la memoria una vez y devuelve la función (idea, cuántos) -> factores vigentes más parecidos. `informe=False` mira sólo la nota."""
    raiz = raiz or ROOT
    V = FA.cargar(raiz / "docs/research/FACTORES.jsonl"); campos = ("factor", "factor", "donde", "efecto", "siguiente"); I = [Indice([" ".join([e["id"].replace("-", " ")] * 2 + [str(e.get(c, "")) for c in campos]) for e in V])] + ([Indice([_informe(e, raiz) for e in V])] if informe else [])

    def busca(idea: str, k: int = 6) -> list[dict[str, Any]]:
        g = equivalentes(idea, raiz); s = [sum(x) for x in zip(*(i.puntajes(idea, g) for i in I))]; return [V[i] for i in sorted(range(len(V)), key=lambda i: -s[i])[:k] if s[i] > 0]
    return busca


def parecidos(idea: str, k: int = 6, raiz: Path | None = None) -> list[dict[str, Any]]: return buscador(raiz)(idea, k)


def renglon(e: dict[str, Any], largo: int = 300) -> str:
    c = lambda x, n: x if len(x) <= n else x[:n].rsplit(" ", 1)[0] + "…"
    return f"[{e['estado']} {e['fecha']}] {e['id']}\n    {c(str(e.get('factor', '')), largo // 2)} → {c(str(e.get('efecto', '')), largo)}"


def entera(id_: str, raiz: Path | None = None) -> str:
    """Una nota completa, con quién la reemplazó. Acepta el id sin la «F-» o un pedazo si es único."""
    raiz = raiz or ROOT
    T = [json.loads(l) for l in (raiz / "docs/research/FACTORES.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]; q = [e for e in T if e["id"] in (id_, f"F-{id_}")] or [e for e in T if id_.upper() in e["id"]]
    if len(q) != 1: return f"{id_}: " + (f"hay {len(q)}: " + ", ".join(e["id"] for e in q[:15]) if q else "no hay ninguna nota con ese id")
    e = q[0]; por = [x["id"] for x in T if x.get("reemplaza") == e["id"]]; return "\n".join(f"{c}: {', '.join(v) if isinstance(v, list) else v}" for c, v in e.items()) + (f"\nREEMPLAZADA POR: {', '.join(por)}" if por else "")


def por_revisar(V: list[dict[str, Any]]) -> dict[str, str]:
    """Pistas vivas que una nota de cierre posterior nombra sin reemplazarlas: {pista: nota}. El 2026-12-30 eran seis y dos ya estaban cerradas."""
    return {e["id"]: c[-1]["id"] for e in V if e["estado"] == "PISTA_VIVA" and (c := [x for x in V if x["estado"] in CERRADO and x["fecha"] >= e["fecha"] and FA.nombra(x, e["id"])])}


def _parientes(e: dict[str, Any], V: list[dict[str, Any]]) -> list[str]:
    tema = lambda x: x["id"].split("-")[1:3]; return [x["id"] for x in V if x["estado"] in CERRADO and x["fecha"] >= e["fecha"] and tema(x) == tema(e)]


def pistas(palabras: str = "", k: int = 20, raiz: Path | None = None) -> str:
    """Las pistas que siguen abiertas, un renglón cada una con las notas de cierre del mismo tema al lado, y aparte las que una nota de cierre nombra."""
    raiz = raiz or ROOT
    V = FA.cargar(raiz / "docs/research/FACTORES.jsonl"); mal = por_revisar(V); P = [e for e in V if e["estado"] == "PISTA_VIVA"]; n = len(P)
    if palabras: s = puntajes(palabras, [f"{e['id'].replace('-', ' ')} {e['factor']} {e['donde']}" for e in P]); P = [P[i] for i in sorted(range(n), key=lambda i: -s[i]) if s[i] > 0]
    else: P = sorted(P, key=lambda e: e["fecha"], reverse=True)
    md = [f"{n} pistas abiertas; se muestran {min(k, len(P))}"] + [renglon(e, 160) + (f"\n    ojo, del mismo tema y cerrada después: {', '.join(c[-2:])}" if (c := _parientes(e, V)) else "") for e in P[:k]]
    return "\n".join(md + ([f"\nNombradas por una nota de cierre posterior ({len(mal)}); leer las dos y, si está cerrada, registrarlo con `reemplaza`:"] + [f"  {a} ← {b}" for a, b in mal.items()] if mal else []))


def fuente(nombre: str, raiz: Path | None = None, tope: int = 70) -> str:
    """El código de una función o clase (`senales.miedo_unico`, `operar`) y nada más; con sólo el módulo (`sdk.tanda`), sus firmas."""
    raiz = raiz or ROOT
    *mod, ultimo = nombre.split("."); ruta = "/".join(mod); F = [p for d in ("edgelab", "tools") for p in sorted((raiz / d).rglob("*.py")) if "archive" not in p.parts]; firma = lambda n: f"{n.name}({ast.unparse(n.args)})" if not isinstance(n, ast.ClassDef) else f"class {n.name}"
    modulo = [p for p in F if p.with_suffix("").as_posix().endswith("/" + nombre.replace(".", "/"))]
    if modulo:
        p = min(modulo, key=lambda x: len(x.parts)); t = ast.parse(p.read_text(encoding="utf-8"))
        return f"{p.relative_to(raiz).as_posix()}: {(ast.get_docstring(t) or '').splitlines()[0] if ast.get_docstring(t) else ''}\n" + "\n".join(f"  {n.lineno}: {firma(n)[:150]}  # {(ast.get_docstring(n) or '').split(chr(10))[0][:130]}" for n in t.body if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and not n.name.startswith("_"))
    q = []
    for p in F:
        if ruta and not p.with_suffix("").as_posix().endswith(ruta): continue
        s = p.read_text(encoding="utf-8", errors="ignore")
        if f"def {ultimo}(" in s or f"class {ultimo}" in s: q += [(p, n, s) for n in ast.walk(ast.parse(s)) if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name == ultimo]
    q.sort(key=lambda x: ("/sdk/" not in x[0].as_posix(), len(x[0].parts), x[0].as_posix()))
    if not q: return f"{nombre}: no hay función, clase ni módulo con ese nombre. Probar: python -m edgelab buscar \"<qué hace>\""
    p, n, s = q[0]; L = s.splitlines()[n.lineno - 1:n.end_lineno]
    return f"{p.relative_to(raiz).as_posix()}:{n.lineno}\n" + "\n".join(L[:tope]) + (f"\n… {len(L) - tope} líneas más" if len(L) > tope else "") + (f"\nTambién en: {', '.join(f'{a.relative_to(raiz).as_posix()}:{b.lineno}' for a, b, _ in q[1:6])}" if len(q) > 1 else "")


def pagina(idea: str, raiz: Path | None = None, k: int = 6) -> str:
    """Lo que hace falta para plantear bien una idea, en una página: antecedentes, fichas medidas, piezas y código."""
    raiz = raiz or ROOT
    from edgelab.sdk import fichas as F, senales as Q
    P = parecidos(idea, k, raiz); cerr = [e for e in P if e["estado"] in CERRADO]; md = [f"== Lo más parecido que ya se midió: «{idea}» (nota entera: python -m edgelab nota <id>) =="] + ([renglon(e) for e in P] or ["nada parecido"])
    M = [x for x in F.medidas(raiz / "docs/research/FICHAS_MEDIDAS.jsonl").values() if x.get("p") is not None]; s = puntajes(idea, [f"{x['id'].replace('_', ' ')} {x['senal'].replace('_', ' ')} {x['lote'].replace('_', ' ')}" for x in M]); mejores = [M[i] for i in sorted(range(len(M)), key=lambda i: -s[i])[:4] if s[i] > 0]
    if mejores: md += ["\n== Fichas medidas en DESC =="] + [f"- {x['id']} ({x['lote']}): {x['ops']} ops, neto {x['neto']:+.3f} R, p {x['p']:.3f}, contra placebo {x['p_placebo']:.3f}" for x in mejores]
    N = list(Q.SENALES); s = puntajes(idea, [f"{n.replace('_', ' ')} {Q.SENALES[n].funcion.__doc__ or ''} {Q.SENALES[n].origen}" for n in N]); pz = [N[i] for i in sorted(range(len(N)), key=lambda i: -s[i])[:4] if s[i] > 0]
    if pz: md += ["\n== Piezas para armarla sin código (python -m edgelab armar) =="] + [f"- {n}: {(Q.SENALES[n].funcion.__doc__ or Q.SENALES[n].origen).splitlines()[0][:170]}" for n in pz]
    return "\n".join(md + ["\n== Antes de medir ==", (f"{len(cerr)} de las {len(P)} más parecidas ya se cerraron: escribir en IDEAS.md qué cambia de fondo respecto de cada una." if cerr else "Ninguna de las más parecidas está cerrada."),
                           "Escribir en IDEAS.md: quién está obligado a operar, a qué hora y para qué lado; qué resultado la descarta; `exige` con las horas y los días por mes reales."])
