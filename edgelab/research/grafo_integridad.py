"""Grafo de integridad: resultado ← datos ← código (acción 5 del plan del generador, handoff de Nico del 2026-12-11).

Motivo: K69 y K70 fueron correcciones que no llegaron a lo que dependía de ellas (el caché viejo de USDJPY siguió citándose y el
HOLDOUT A5 del motor siguió en el libro). Hasta hoy cada K se propagaba a mano: alguien buscaba qué carpetas usaban el archivo corregido.
Este módulo lo calcula.

Nodos y aristas (todo se deduce de lo que ya está committeado; no se lee ningún dato ni ningún desenlace):
- **resultado**: cada carpeta de `docs/research/` con un `RESULTADO*.md`.
- **código**: los `.py` de `tools/` y `edgelab/` que la carpeta cita en sus `.md`/`.json`, más lo que esos archivos importan del repo
  (cierre transitivo por AST). Ese cierre es lo que corrió, salvo que la carpeta no lo cite.
- **datos**: los datasets que la carpeta nombra (los de `tools/datos.DATASETS`, slugs de Kaggle `usuario/dataset`, cachés `.npz`/`.parquet`).
- **resultado → resultado**: una carpeta que cita a otra (`docs/research/<carpeta>/` o `<carpeta>/ARCHIVO.md`) depende de ella. Por ahí
  se propagó K70: el libro de evidencia citaba al motor.

Sellos (`config/integridad/sellos.json`): sha256 de cada archivo de código de un resultado, tomado en el commit que agregó su
RESULTADO (`sellar`, con historia de git) o en HEAD si no hay historia. `vigencia` compara el sello con el código de hoy: un archivo que
cambió después del resultado obliga a revisar si el cambio toca la medición (la misma regla que `preflight.codigo_vigente`, para todas
las carpetas y sin depender de que el kernel haya guardado sus módulos).

Propagación de un K (`afectados`): semillas = los archivos de código que el K corrigió (campo opcional `codigo` de
`config/errores_afectados.json`) y las carpetas que ya declara (`afecta`). El cierre por código y por citas da las carpetas
candidatas. Una candidata que no está en `afecta` tiene que figurar en `revisado_no_afecta` con el motivo:
`tests/test_grafo_integridad.py` lo exige para todo K que declare `codigo`. Así una corrección nueva no se puede cerrar sin decidir,
carpeta por carpeta, qué alcanza.

Avisos (`avisos`): cada `RESULTADO*.md` de una carpeta afectada lleva la mención de su K. Las que no la tienen reciben un aviso
estándar generado (debajo de la línea `Estado:`), con lo que dice el registro. El texto del resultado no se toca.
"""
from __future__ import annotations

import ast
import hashlib
import json
import re
import subprocess
from collections import defaultdict, deque
from pathlib import Path

from edgelab.research.por_contenido import analizar

ROOT = Path(__file__).resolve().parents[2]
RESEARCH = "docs/research"
ERRORES = "config/errores_afectados.json"
SELLOS = "config/integridad/sellos.json"

RX_CODIGO = re.compile(r"(?<![\w/.-])((?:tools|edgelab)/[\w/.-]+?\.py)\b")
RX_MODULO = re.compile(r"(?<![\w.])(edgelab(?:\.\w+)+)")
RX_KAGGLE = re.compile(r"(?<![\w/-])(nicolasbuttaro/[\w-]+)")
RX_CACHE = re.compile(r"(?<![\w/.-])([\w-]+\.(?:npz|parquet))\b")
RX_CARPETA = re.compile(r"(?<![\w/.-])(?:docs/research/)?([a-z0-9][\w-]*_20\d{6}(?:_[\w-]+)?)(?=/)")
RX_COMANDO = re.compile(r"(python3?\s+(?:-m\s+)?tools/[\w/.-]+\.py[^`\n|;]*)")
RX_K = re.compile(r"^K\d+$")
TEXTOS = ("*.md", "*.json")
LARGO_SELLO = 16                              # 64 bits de sha256: sobra para distinguir versiones de un mismo archivo
MAX_BYTES_TEXTO = 2_000_000                   # un .json de operaciones no se lee entero: no cita código


def _rel(p: Path, root: Path) -> str:
    return p.relative_to(root).as_posix()


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b.replace(b"\r\n", b"\n")).hexdigest()


# ----------------------------------------------------------------------------------------------------------- código: imports del repo
def _modulo_a_ruta(mod: str, root: Path, desde: Path | None = None) -> str | None:
    partes = mod.split(".")
    for cand in (root.joinpath(*partes).with_suffix(".py"), root.joinpath(*partes, "__init__.py")):
        if cand.is_file():
            return _rel(cand, root)
    if desde is not None and len(partes) == 1:                          # tools/x.py hace `from cartera_nov import …` (sys.path de tools)
        cand = desde.parent / f"{partes[0]}.py"
        if cand.is_file():
            return _rel(cand, root)
    return None


def _importados(texto: str) -> list[str]:
    """Los módulos que nombra un archivo, sin mirar si existen. Uno que no parsea no aporta aristas (se informa en `grafo`)."""
    try: arbol = ast.parse(texto)
    except (SyntaxError, ValueError): return []
    q: list[str] = []
    for n in ast.walk(arbol):
        if isinstance(n, ast.Import): q += [a.name for a in n.names]
        elif isinstance(n, ast.ImportFrom) and n.module and n.level == 0: q += [n.module] + [f"{n.module}.{a.name}" for a in n.names]
    return list(dict.fromkeys(q))


def _resolver(ruta: str, mods: list[str], root: Path) -> set[str]:
    f = root / ruta; r = {_modulo_a_ruta(m, root, desde=f) for m in mods if m.split(".")[0] in ("edgelab", "tools") or (f.parent.name == "tools" and "." not in m)}; return {x for x in r if x and x != ruta}


def imports_locales(ruta: str, root: Path | None = None) -> set[str]:
    """Archivos del repo que `ruta` importa (directo)."""
    root = ROOT if root is None else root; return _resolver(ruta, _importados((root / ruta).read_text(encoding="utf-8", errors="ignore")), root)


def cierre_codigo(rutas: set[str], root: Path | None = None, cache: dict | None = None) -> set[str]:
    root = ROOT if root is None else root
    cache = {} if cache is None else cache
    vistos, cola = set(), deque(sorted(rutas))
    while cola:
        r = cola.popleft()
        if r in vistos or not (root / r).is_file():
            continue
        vistos.add(r)
        if r not in cache and not isinstance(cache, _Perezoso):
            cache[r] = imports_locales(r, root)
        cola.extend(sorted(cache[r] - vistos))
    return vistos


# -------------------------------------------------------------------------------------------------------------------- el grafo
def carpetas_resultado(root: Path | None = None) -> list[str]:
    root = ROOT if root is None else root
    base = root / RESEARCH
    return sorted(d.name for d in base.iterdir() if d.is_dir() and any(d.glob("RESULTADO*.md"))) if base.is_dir() else []


def _textos(d: Path) -> str:
    partes = []
    for patron in TEXTOS:
        for f in sorted(d.rglob(patron)):
            if f.is_file() and f.stat().st_size <= MAX_BYTES_TEXTO:
                partes.append(f.read_text(encoding="utf-8", errors="ignore"))
    return "\n".join(partes)


def _datasets_conocidos(root: Path) -> dict[str, str]:
    """{nombre corto: slug} de `tools/datos.DATASETS`, leído sin importar el módulo (no toca la red)."""
    f = root / "tools/datos.py"
    if not f.is_file():
        return {}
    t = f.read_text(encoding="utf-8", errors="ignore")
    return dict(re.findall(r'"(\w+)":\s*dict\(dataset="([\w/-]+)"', t))


def corredores_por_nombre(carpeta: str, root: Path | None = None) -> set[str]:
    """El corredor que una carpeta no cita pero que lleva su nombre (`fabrica_primas_prop_20261206` → `tools/run_fabrica_primas_prop.py`)."""
    root = ROOT if root is None else root
    base = re.sub(r"_20\d{6}.*$", "", carpeta)
    cands = [f"tools/{carpeta}.py", f"tools/{base}.py", f"tools/run_{base}.py", f"edgelab/{base}.py", f"edgelab/research/{base}.py"]
    return {c for c in cands if (root / c).is_file()}


def _citas(t: str, nombres: list[str]) -> dict[str, list[str]]:
    """Lo que un texto nombra: código, módulos, datos y carpetas, sin mirar si existen."""
    u = lambda rx: list(dict.fromkeys(rx.findall(t))); return dict(codigo=u(RX_CODIGO), modulos=u(RX_MODULO), kaggle=u(RX_KAGGLE), cache=u(RX_CACHE), carpetas=u(RX_CARPETA), nombres=[n for n in nombres if re.search(rf"\b{n}\b", t)])


def _dependencias(carpeta: str, root: Path, todas: set[str], ci: dict[str, list[str]], ds: dict[str, str]) -> dict:
    codigo = {c for c in ci["codigo"] if (root / c).is_file()} | corredores_por_nombre(carpeta, root)
    for m in ci["modulos"]:
        while m.count(".") >= 1:
            r = _modulo_a_ruta(m, root)
            if r:
                codigo.add(r)
                break
            m = m.rsplit(".", 1)[0]
    datos = {f"kaggle:{s}" for s in ci["kaggle"]} | {f"kaggle:{ds[n]}" for n in ci["nombres"]} | {f"cache:{c}" for c in ci["cache"]}
    return dict(codigo=sorted(codigo), datos=sorted(datos), resultados=sorted({c for c in ci["carpetas"] if c in todas and c != carpeta}))


def dependencias_directas(carpeta: str, root: Path | None = None, todas: set[str] | None = None) -> dict:
    """Lo que una carpeta de resultado cita: código (sin cierre), datos y otras carpetas de resultado."""
    root = ROOT if root is None else root; ds = _datasets_conocidos(root); return _dependencias(carpeta, root, set(carpetas_resultado(root)) if todas is None else todas, _citas(_textos(root / RESEARCH / carpeta), list(ds)), ds)


class _Perezoso(dict):
    """Diccionario que calcula lo que falta la primera vez que se pide."""

    def __init__(self, calcula) -> None: super().__init__(); self.calcula = calcula

    def __missing__(self, k): self[k] = self.calcula(k); return self[k]


def grafo(root: Path | None = None) -> dict:
    """{carpeta: {codigo (cierre transitivo), codigo_citado, datos, resultados}} para todas las carpetas con RESULTADO."""
    root = ROOT if root is None else root
    todas = set(carpetas_resultado(root)); ds = _datasets_conocidos(root); aqui = Path(__file__)
    citas = analizar("grafo_citas", ((c, _textos(root / RESEARCH / c)) for c in sorted(todas)), lambda t: _citas(t, list(ds)), aqui, json.dumps(ds, sort_keys=True), root)
    py = [_rel(p, root) for r in ("edgelab", "tools") if (root / r).is_dir() for p in sorted((root / r).rglob("*.py"))]
    mods = analizar("grafo_imports", ((r, (root / r).read_text(encoding="utf-8", errors="ignore")) for r in py), _importados, aqui, raiz=root)
    cache: dict = _Perezoso(lambda r: _resolver(r, mods[r], root) if r in mods else imports_locales(r, root))
    g = {}
    for c in sorted(todas):
        dd = _dependencias(c, root, todas, citas[c], ds)
        g[c] = dict(codigo=sorted(cierre_codigo(set(dd["codigo"]), root, cache)), codigo_citado=dd["codigo"],
                    datos=dd["datos"], resultados=dd["resultados"])
    return g


def dependientes(g: dict) -> dict[str, set[str]]:
    """Índice inverso resultado → carpetas que lo citan."""
    inv: dict[str, set[str]] = defaultdict(set)
    for c, v in g.items():
        for r in v["resultados"]:
            inv[r].add(c)
    return inv


def afectados_por(g: dict, codigo: set[str] = frozenset(), resultados: set[str] = frozenset(),
                  datos: set[str] = frozenset(), saltos_cita: int | None = 1, sellos: dict | None = None,
                  previas: dict[str, set[str]] | None = None) -> dict[str, str]:
    """Carpetas alcanzadas por un cambio en `codigo`, `datos` o en las carpetas `resultados`, con el motivo de cada una
    (la primera arista que la alcanzó). Las semillas `resultados` no se devuelven: ya se sabe que están afectadas.

    Código y datos se siguen enteros (si la carpeta corrió con el archivo, el archivo la alcanza). Las citas se siguen `saltos_cita`
    pasos desde lo alcanzado: una cita puede ser apoyo o sólo contexto ("la v2 ya se había refutado"), y la cadena entera de citas
    marca medio repositorio. Con 1 salto, la carpeta que cita un resultado afectado queda como candidata a revisar; `None` sigue todo.

    Con `sellos`, el código de cada carpeta sellada es el que existía en el commit de su resultado: una herramienta que hoy importa el
    archivo corregido no alcanza a un resultado escrito antes de que lo importara. Con `previas` ({archivo: sellos de sus versiones
    anteriores al arreglo}, ver `versiones_previas`), sólo cuenta la carpeta que corrió con una de esas versiones."""
    sellos = sellos or {}
    motivo: dict[str, str] = {}
    for c, v in g.items():
        if c in resultados:
            continue
        usados = {f for f, h in sellos[c]["codigo"].items() if h} if c in sellos else set(v["codigo"])
        toca = sorted(usados & set(codigo))
        if toca and previas is not None and c in sellos and sellos[c].get("origen") == "git":
            toca = [f for f in toca if sellos[c]["codigo"][f] in previas.get(f, set())]   # corrió con una versión anterior al arreglo
        if toca:
            motivo[c] = f"usa {toca[0]}" + (f" (+{len(toca) - 1})" if len(toca) > 1 else "")
            continue
        td = sorted(set(v["datos"]) & set(datos))
        if td:
            motivo[c] = f"lee {td[0]}"
    inv = dependientes(g)
    cola = deque((r, 0) for r in sorted(set(resultados) | set(motivo)))
    while cola:
        r, n = cola.popleft()
        if saltos_cita is not None and n >= saltos_cita:
            continue
        for dep in sorted(inv.get(r, ())):
            if dep not in motivo and dep not in resultados:
                motivo[dep] = f"cita {r}"
                cola.append((dep, n + 1))
    return dict(sorted(motivo.items()))


# ------------------------------------------------------------------------------------------------------------------ errores K
def leer_errores(root: Path | None = None) -> dict:
    root = ROOT if root is None else root
    f = root / ERRORES
    return {k: v for k, v in json.loads(f.read_text(encoding="utf-8")).items() if RX_K.match(k)} if f.is_file() else {}


def propagacion(k: str, root: Path | None = None, g: dict | None = None) -> dict:
    """Para un K del registro: carpetas declaradas, candidatas del grafo, cuáles faltan decidir (ni en `afecta` ni en
    `revisado_no_afecta`) y los comandos para re-ejecutar cada afectada."""
    root = ROOT if root is None else root
    e = leer_errores(root)[k]
    g = grafo(root) if g is None else g
    declaradas = {Path(d).name for d in e.get("afecta", [])}
    revisadas = set((e.get("revisado_no_afecta") or {}).keys())
    previas = versiones_previas(e["codigo"], e["corregido_en"], root) if e.get("codigo") and e.get("corregido_en") else None
    cand = afectados_por(g, codigo=set(e.get("codigo", [])), resultados=declaradas, datos=set(e.get("datos", [])),
                         sellos=leer_sellos(root), previas=previas)
    return dict(k=k, que=e.get("que", ""), declaradas=sorted(declaradas), candidatas=cand,
                sin_decidir=sorted(c for c in cand if c not in declaradas and c not in revisadas),
                reejecutar={c: comandos(c, root) for c in sorted(declaradas)})


def comandos(carpeta: str, root: Path | None = None) -> list[str]:
    """Comandos `python tools/…` que la carpeta deja escritos (pre-registro y resultado): el plan para re-ejecutarla."""
    root = ROOT if root is None else root
    d = root / RESEARCH / carpeta
    vistos: list[str] = []
    for f in sorted(d.glob("*.md")):
        for m in RX_COMANDO.findall(f.read_text(encoding="utf-8", errors="ignore")):
            m = " ".join(m.split()).rstrip(" .,:")
            if m not in vistos:
                vistos.append(m)
    return vistos


def _aviso(k: str, e: dict) -> str:
    que = " ".join(str(e.get("que", "")).split())
    res = f" Resuelto: {' '.join(str(e['resuelto']).split())}." if e.get("resuelto") else ""
    return (f"> **AFECTADO por {k} ({e.get('fecha', '?')})**: {que}. Las cifras de abajo no sostienen evidencia ni ejecución mientras "
            f"la carpeta figure en `{ERRORES}`.{res} (Aviso generado por `python tools/grafo_integridad.py avisos --write`.)")


def avisos_faltantes(root: Path | None = None) -> list[tuple[str, str]]:
    """(archivo RESULTADO, K) para cada resultado afectado que no menciona su K."""
    root = ROOT if root is None else root
    out = []
    for k, e in sorted(leer_errores(root).items(), key=lambda kv: int(kv[0][1:])):
        for d in e.get("afecta", []):
            for f in sorted((root / d).glob("RESULTADO*.md")):
                if not re.search(rf"\b{k}\b", f.read_text(encoding="utf-8", errors="ignore")):
                    out.append((_rel(f, root), k))
    return out


def escribir_avisos(root: Path | None = None) -> list[tuple[str, str]]:
    root = ROOT if root is None else root
    errores = leer_errores(root)
    hechos = avisos_faltantes(root)
    for ruta, k in reversed(hechos):                       # al revés: en cada archivo los K quedan en orden (K68 antes que K70)
        f = root / ruta
        lineas = f.read_text(encoding="utf-8").split("\n")
        i = next((j for j, l in enumerate(lineas[:40]) if l.startswith("Estado:")), None)
        if i is None:
            i = next((j for j, l in enumerate(lineas[:5]) if l.startswith("# ")), -1)
        while i + 1 < len(lineas) and lineas[i + 1].strip():  # fin del párrafo de `Estado:` (o del título): no se parte un párrafo
            i += 1
        lineas[i + 1:i + 1] = ["", _aviso(k, errores[k])]
        f.write_text("\n".join(lineas), encoding="utf-8", newline="\n")
    return hechos


# ------------------------------------------------------------------------------------------------------------------ sellos
def _git(root: Path, *args: str, entrada: bytes | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=root, capture_output=True, input=entrada)


def commit_del_resultado(carpeta: str, root: Path | None = None) -> str | None:
    """Commit que agregó el primer RESULTADO de la carpeta: el código con que corrió. Las ediciones posteriores (una nota, un aviso de K)
    no mueven el sello; una re-medición con código nuevo se sella a mano (`sellar <carpeta>` después de re-ejecutar)."""
    root = ROOT if root is None else root
    r = _git(root, "log", "--diff-filter=A", "--format=%H", "--", f"{RESEARCH}/{carpeta}/RESULTADO*.md")
    hs = r.stdout.decode().split()
    return hs[-1] if hs else None


def _hashes_en(commit: str, rutas: list[str], root: Path) -> dict[str, str | None]:
    """sha256 del contenido de cada ruta en `commit` (None si no existía), con una sola llamada a git."""
    if not rutas:
        return {}
    entrada = "".join(f"{commit}:{r}\n" for r in rutas).encode()
    out = _git(root, "cat-file", "--batch", entrada=entrada).stdout
    res, i = {}, 0
    for r in rutas:
        fin = out.index(b"\n", i)
        cab = out[i:fin].split()
        if len(cab) == 2 and cab[1] == b"missing":
            res[r], i = None, fin + 1
            continue
        n = int(cab[2])
        res[r] = sha256_bytes(out[fin + 1: fin + 1 + n])[:LARGO_SELLO]
        i = fin + 1 + n + 1
    return res


def versiones_previas(archivos: list[str], corregido_en: str, root: Path | None = None) -> dict[str, set[str]]:
    """{archivo: sellos de cada versión que tuvo antes del commit del arreglo (sin incluirlo)}. Necesita la historia de git."""
    root = ROOT if root is None else root
    out = {}
    for a in archivos:
        commits = _git(root, "log", "--format=%H", f"{corregido_en}^", "--", a).stdout.decode().split()
        hs = set()
        for com in commits:
            h = _hashes_en(com, [a], root)[a]
            if h:
                hs.add(h)
        out[a] = hs
    return out


def es_superficial(root: Path | None = None) -> bool:
    root = ROOT if root is None else root
    return _git(root, "rev-parse", "--is-shallow-repository").stdout.decode().strip() == "true"


def sellar(carpetas: list[str] | None = None, root: Path | None = None, g: dict | None = None) -> dict:
    """Sella cada carpeta (un sello no se rehace solo: un aviso agregado después a un RESULTADO no lo mueve): commit de su RESULTADO y sha256 de cada archivo de su código en ese commit. En un clon superficial (sin la
    historia del resultado) sella contra HEAD y lo dice (`origen: HEAD`): sirve para detectar cambios de acá en adelante, no hacia atrás."""
    root = ROOT if root is None else root
    g = grafo(root) if g is None else g
    carpetas = sorted(g) if carpetas is None else carpetas
    superficial = es_superficial(root)
    head = _git(root, "rev-parse", "HEAD").stdout.decode().strip()
    sellos = {}
    for c in carpetas:
        com = None if superficial else commit_del_resultado(c, root)
        origen = "git" if com else "HEAD"
        com = com or head
        sellos[c] = dict(commit=com, origen=origen, codigo=_hashes_en(com, g[c]["codigo"], root), datos=g[c]["datos"])
    return sellos


def leer_sellos(root: Path | None = None) -> dict:
    root = ROOT if root is None else root
    f = root / SELLOS
    return json.loads(f.read_text(encoding="utf-8"))["carpetas"] if f.is_file() else {}


def escribir_sellos(sellos: dict, root: Path | None = None, reemplazar: bool = False) -> Path:
    root = ROOT if root is None else root
    f = root / SELLOS
    previos = {} if reemplazar else leer_sellos(root)
    previos.update(sellos)
    f.parent.mkdir(parents=True, exist_ok=True)
    doc = {"_doc": "Sellos del grafo de integridad (edgelab/research/grafo_integridad.py): sha256 del código de cada resultado en el "
                   "commit que lo escribió. GENERADO por `python tools/grafo_integridad.py sellar`; no editar a mano.",
           "carpetas": dict(sorted(previos.items()))}
    f.write_text(json.dumps(doc, indent=1, ensure_ascii=False, sort_keys=False) + "\n", encoding="utf-8", newline="\n")
    return f


def vigencia(root: Path | None = None, sellos: dict | None = None) -> dict[str, list[str]]:
    """{carpeta: [archivos de código que cambiaron (o desaparecieron) desde su sello]}; sólo las que tienen cambios."""
    root = ROOT if root is None else root
    sellos = leer_sellos(root) if sellos is None else sellos
    out = {}
    for c, s in sorted(sellos.items()):
        cambios = []
        for r, h in s["codigo"].items():
            f = root / r
            actual = sha256_bytes(f.read_bytes())[:LARGO_SELLO] if f.is_file() else None
            if actual != h:
                cambios.append(r)
        if cambios:
            out[c] = cambios
    return out
