#!/usr/bin/env python3
"""Ficha de antecedentes de una idea y presupuesto de datos de su linaje, en una página (AUTOMATIZACION_PROCESOS_20261111 R1/R2).
Reemplaza la docena de búsquedas a mano del diseño: familias parecidas y su último desenlace, factores (sobre todo NO_REPETIR),
documentos, código reutilizable, ventanas del holdout ya consumidas y datos que el linaje todavía no miró.

  python tools/antecedentes.py "expansiones luxalgo OG VI 25% inicial"            # ficha
  python tools/antecedentes.py "..." --familia LUXIMB_HVN                          # + presupuesto de datos de esa familia y su linaje
  python tools/antecedentes.py "..." --sin-ramas                                   # sin mirar las ramas abiertas (sin red)

Ramas abiertas (2026-12-11): el mismo día se midió la subasta del Tesoro en dos familias de dos ramas (PR 205 y PR 211) porque esta
ficha solo miraba la rama propia. Ahora también lee los pre-registros y los factores nuevos de los PR abiertos de los últimos días.
"""
import csv
import os
import json
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "tools"))
R = ROOT / "docs/research"
VACIAS = {"de", "la", "el", "los", "las", "en", "con", "por", "para", "que", "una", "uno", "sin", "del", "más", "mas", "y", "o", "a"}
def palabras(q: str) -> list:
    return [w for w in re.findall(r"[a-záéíóúñ0-9]+", q.lower()) if len(w) >= 2 and w not in VACIAS]


def _puntaje(texto: str, ws) -> int:
    """Coincidencias por palabra entera; las palabras largas por raíz (6 letras: «expansiones» ~ «expansion», «EXPANSION_ZONAS»)."""
    toks = re.findall(r"[a-záéíóúñ0-9]+", texto.lower().replace("_", " ").replace("-", " "))
    return sum(1 for t in toks for w in ws if t == w or (len(w) >= 6 and len(t) >= 6 and t[:6] == w[:6]))


def _jsonl(p):
    return [json.loads(l) for l in Path(p).read_text(encoding="utf-8").splitlines() if l.strip()] if Path(p).exists() else []


def linaje(familia: str) -> list:
    padres = {l["familia"]: l.get("padres") or [] for l in _jsonl(R / "LINAJES.jsonl")}; out, cola = [], [familia]
    while cola:
        f = cola.pop(0)
        if f in out: continue
        out.append(f); cola += padres.get(f, [])
    return out


def presupuesto(familia: str) -> list:
    from edgelab.research import holdout_ventanas as HV
    lin = linaje(familia); md = [f"### Presupuesto de datos de `{familia}` (linaje: {', '.join(lin)})", ""]
    carpetas = set()
    for l in _jsonl(R / "LINAJES.jsonl"):
        if l["familia"] in lin: carpetas |= set(re.findall(r"docs/research/([\w\-]+)/", l.get("justificacion", "")))
    texto = " ".join(p.read_text(encoding="utf-8", errors="ignore") for c in carpetas for p in (R / c).glob("*.md") if (R / c).is_dir())
    from edgelab.holdout import HOLDOUT_PRIMERA_SESION_INT
    md.append("- A5 asigna meses por año y aplica embargo por sesión. Usar a5_bloque y sólo DESC para explorar.")
    for nom in ("DESC", "REP", "HOLDOUT"):
        mencion = bool(re.search(rf"\b{nom}\b", texto, re.I))
        md.append(f"- **{nom}** " + ("mencionado" if mencion else "sin mención, uso desconocido"))
    u = [x for f in lin if (x := HV.ultima_consumida(f))]
    ap = [a for f in lin for a in HV.aperturas_vigentes(f)]
    md.append(f"- Registro de HOLDOUT del linaje hasta {max(u) if u else '—'}, aperturas {len(ap)} "
              + ", ".join(a["cid"] for a in ap))
    md.append(f"- TERMINAL reservado desde {HOLDOUT_PRIMERA_SESION_INT}. La falta de registro no autoriza lecturas.")
    return md + [""]


def referencias_ramas(ws, root):
    """Fuentes históricas del catálogo local, incluso cuando una rama no tiene PR abierto."""
    catalogo = root / "docs/evidencia/procedencia.csv"
    if not catalogo.is_file() or not ws:
        return []
    hits = {}
    with catalogo.open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            ruta = r["ruta"]
            if not ruta.endswith(".md") or not ruta.startswith(("docs/research/", "docs/transferencias/")):
                continue
            nombre = ruta.split("/")[-1]
            if not nombre.startswith(("EXPLORACION", "RESULTADO", "RESPUESTA", "SWING", "IDEAS")):
                continue
            score = _puntaje(ruta, ws)
            if not score or (root / ruta).exists():
                continue
            carpeta = ruta.rsplit("/",1)[0]
            clave = (score, not nombre.startswith("IDEAS"), ruta)
            if carpeta not in hits or clave > hits[carpeta][0]:
                hits[carpeta] = (clave, r)
    return [r for _,r in sorted(hits.values(), key=lambda h:h[0], reverse=True)[:5]]


def factores_relevantes(ws, libro):
    from edgelab.research.factores import cargar
    filas = []
    for e in cargar(libro):
        texto = " ".join(str(e.get(k) or "") for k in ("id","factor","resumen","donde","efecto"))
        score = _puntaje(texto,ws)
        if score:
            # Cobertura de conceptos antes que cantidad de repeticiones de un solo término.
            cobertura = sum(bool(_puntaje(texto,[w])) for w in set(ws))
            filas.append((cobertura,score,e))
    filas.sort(key=lambda fila:(fila[0],fila[1],fila[2].get("fecha","")),reverse=True)
    return [e for _,_,e in filas[:12]]


def _gh(ruta: str, crudo: bool = False):
    if not shutil.which("gh"): raise RuntimeError("sin gh")
    cmd = ["gh", "api", ruta] + (["-H", "Accept: application/vnd.github.raw"] if crudo else [])
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=20, encoding="utf-8")
    if r.returncode: raise RuntimeError(r.stderr.strip()[:120])
    return r.stdout if crudo else json.loads(r.stdout)


def _repo() -> str:
    r = subprocess.run(["git", "remote", "get-url", "origin"], cwd=ROOT, capture_output=True, text=True)
    m = re.search(r"github\.com[:/]([^/]+/[^/.\s]+)", r.stdout)
    return m.group(1) if m else "Nicodelcampo/EdgeLab"


def _paginas_gh(ruta):
    for n in range(1, 101):
        pagina = _gh(f"{ruta}&page={n}")
        yield from pagina
        if len(pagina) < 100:
            return
    raise RuntimeError("GitHub no terminó la paginación")


def _leer_pr(repo, pr, root):
    """Reusar sólo si tanto la base como la punta del PR siguen iguales."""
    clave = [repo, pr["number"], pr["base"]["sha"], pr["head"]["sha"], pr["head"]["ref"], pr["title"], 1]
    cache = root / "runs/cache/antecedentes" / f"{pr['number']}.json"
    try:
        previo = json.loads(cache.read_text(encoding="utf-8"))
        if previo["clave"] == clave and isinstance(previo["datos"]["prereg"],list):
            return previo["datos"]
    except (OSError, ValueError, TypeError, KeyError):
        pass
    prereg, factores = [], []
    for f in _paginas_gh(f"repos/{repo}/pulls/{pr['number']}/files?per_page=100"):
        ruta = f["filename"]
        if f.get("status") == "removed" or not ruta.startswith("docs/research/"):
            continue
        if re.search(r"/(PRE_?REGISTRO|RESULTADO|EXPLORACION)[^/]*\.md$", ruta):
            # En documentos agregados, el parche ya contiene la cabecera.
            texto = ""
            if f.get("status")=="added":
                texto = "\n".join(l[1:] for l in f.get("patch","").splitlines() if l.startswith("+"))[:2000]
            if not texto:
                texto = _gh(f"repos/{repo}/contents/{ruta}?ref={pr['head']['sha']}", crudo=True)[:2000]
            prereg.append({"ruta": ruta, "texto": texto})
        elif ruta.endswith("FACTORES.jsonl"):
            for l in f.get("patch","").splitlines():
                if l.startswith("+{"):
                    factores.append(json.loads(l[1:]))
    datos = dict(pr=pr["number"],rama=pr["head"]["ref"],titulo=pr["title"],prereg=prereg,factores=factores)
    if (root/"runs").is_dir():
        try:
            cache.parent.mkdir(parents=True,exist_ok=True)
            tmp=cache.with_suffix(f".{os.getpid()}.tmp")
            tmp.write_text(json.dumps(dict(clave=clave,datos=datos)),encoding="utf-8")
            tmp.replace(cache)
        except OSError:
            pass
    return datos


def fuente_gh(dias: int = 90, base: str = "foundation/f0b-compatibility-probe") -> list:
    """PR abiertos hacia `base` tocados en los últimos `dias`, con sus pre-registros y resultados (cabecera) y los factores que agregan.
    Eran 2 días: once PR de resultados quedaron invisibles para `buscar` una semana (2026-12-17).
    Devuelve [{pr, rama, titulo, prereg: [{ruta, texto}], factores: [dict]}]. Lee solo lo que cada PR agrega bajo docs/research."""
    repo, desde = _repo(), datetime.now(timezone.utc) - timedelta(days=dias)
    actual = subprocess.run(["git", "branch", "--show-current"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    prs = [pr for pr in _paginas_gh(f"repos/{repo}/pulls?state=open&base={base}&per_page=100")
           if pr["head"]["ref"] != actual and datetime.fromisoformat(pr["updated_at"].replace("Z", "+00:00")) >= desde]
    with ThreadPoolExecutor(6) as ex: return list(ex.map(lambda pr: _leer_pr(repo,pr,ROOT), prs))


def ramas_abiertas(ws, fuente=None, minimo: int = 2) -> tuple:
    """Pre-registros y factores de otras ramas abiertas que se parecen a la idea (puntaje ≥ `minimo`).
    Devuelve (líneas markdown, resumen corto para la línea final). Sin red o sin gh: lo dice y sigue."""
    try: prs = (fuente or fuente_gh)()
    except Exception as e:
        return ["## Ramas abiertas (otras familias en curso)", "", f"- No se pudo consultar ({str(e)[:80]}). Mirá los PR abiertos a mano antes de pre-registrar.", ""], "sin consultar"
    hits = []
    for pr in prs:
        for p in pr.get("prereg", []):
            s = _puntaje(p["ruta"] + " " + p["texto"], ws)
            if s >= minimo:
                tit = next((l.lstrip("# ").strip() for l in p["texto"].splitlines() if l.startswith("#")), "")
                hits.append((s, f"- PR {pr['pr']} (`{pr['rama']}`): `{p['ruta']}` — {tit[:100]}", f"{p['ruta'].split('/')[2]} (PR {pr['pr']})"))
        for e in pr.get("factores", []):
            s = _puntaje(" ".join(str(e.get(k, "")) for k in ("id", "factor", "resumen", "donde", "efecto")), ws)
            if s >= minimo:
                hits.append((s, f"- PR {pr['pr']}: factor **{e.get('estado', '?')}** `{e.get('id', '?')}` — {str(e.get('factor', e.get('resumen', '')))[:120]}",
                             f"{e.get('id', '?')} (PR {pr['pr']})"))
    hits.sort(key=lambda x: -x[0])
    md = ["## Ramas abiertas (otras familias en curso)", "", f"PR abiertos revisados: {', '.join(str(p['pr']) for p in prs) or 'ninguno'}.", ""]
    md += [h[1] for h in hits[:10]] or ["- Ninguna rama revisada presentó coincidencias."]
    if hits: md.append("- Si es la misma idea: no la midas otra vez en otra familia; sumate a esa rama o esperá su resultado (cuenta como un solo ensayo).")
    return md + [""], (", ".join(dict.fromkeys(h[2] for h in hits[:4])) or "ninguna")


def ramas_cortas(q: str, fuente=None, tope: int = 3) -> str:
    """Lo que otra rama abierta ya mide de esta idea, en tres renglones. Pide tres palabras distintas en común (o todas): contar repetidas llenaba la página."""
    from edgelab.research.memoria_corta import raices
    try: prs = (fuente or fuente_gh)()
    except Exception as e: return f"Ramas abiertas: no se pudo consultar ({str(e)[:60]}); mirar los PR a mano antes de pre-registrar."
    w = set(raices(q)); piso = min(3, len(w)); h = {}
    for pr in prs:
        for nombre, texto in [(p["ruta"].split("docs/research/")[-1], p["ruta"] + " " + p["texto"]) for p in pr.get("prereg", [])] + [(e.get("id", "?"), " ".join(str(e.get(k, "")) for k in ("id", "factor", "donde", "efecto"))) for e in pr.get("factores", [])]:
            n = len(w & set(raices(texto.replace("_", " "))))
            if n >= piso: h[nombre] = max(h.get(nombre, (0, 0)), (n, pr["pr"]))
    return "== Ramas abiertas ==\n" + ("\n".join(f"- PR {p}: {k}" for k, (n, p) in sorted(h.items(), key=lambda x: -x[1][0])[:tope]) or "- ninguna mide algo parecido")


def ficha(q: str, familia: str | None = None, ramas: bool = True, fuente=None) -> str:
    import familias as FA
    from existente import buscar
    ws = palabras(q); md = [f"# Antecedentes: «{q}»", ""]
    red = ThreadPoolExecutor(1).submit(ramas_abiertas, ws, fuente) if ramas else None          # la red trabaja mientras se lee el repo
    codigo = buscar(q, k=8)
    fam = sorted(((_puntaje(json.dumps(f, ensure_ascii=False), ws), f) for f in FA.tabla()), key=lambda x: -x[0])
    md += ["## Familias parecidas", "", "| familia | padres | pruebas | último desenlace | factores |", "|---|---|---|---|---|"]
    md += [f"| {f['familia']} | {', '.join(f['padres'])} | {f['pruebas']} | {(f['desenlaces'] or ['—'])[-1]} | {', '.join(f['factores'][:3])} |"
           for s, f in fam[:8] if s > 0]
    fac = factores_relevantes(ws, R / "FACTORES.jsonl")
    md += ["", "## Factores vigentes (NO_REPETIR primero)", ""]
    for e in sorted(fac, key=lambda x:x["estado"]!="NO_REPETIR"):
        fuente = (e.get("evidencia") or [""])[0]
        md += [f"- **{e['estado']}** `{e['id']}` {e.get('factor', e.get('resumen', ''))} — {e.get('efecto','')[:180]}",
               f"  Siguiente prueba — {e.get('siguiente','')[:180]} · `{fuente}`"]
    if set(ws) & {"kaggle","caile","nt8","sanidad","sanitización","sanitizacion","empalme","6j","nkd","cl"}:
        md += ["", "## Control de datos", "", "Ver docs/SANIDAD_DATOS.md y ejecutar python -m edgelab datos. K76, K84 y K68 se aplican mediante el SDK."]
    from parciales import consultar
    if parciales := consultar(ws, ROOT):
        md += ["", "## Ventajas parciales y riesgos", ""] + parciales
    if fuentes := referencias_ramas(ws, ROOT):
        md += ["", "## Otras ramas en el catálogo local (histórico, verificar vigencia)", ""]
        md += [f"- [{f['ruta']}]({f['fuente']}) · {f['rama']}" for f in fuentes]
    docs = []
    for p in R.glob("**/*.md"):
        try:
            with p.open(encoding="utf-8", errors="ignore") as archivo:
                cab = archivo.read(600)
        except OSError: continue
        s = _puntaje(p.parent.name + " " + p.name + " " + cab, ws)
        if s >= 2: docs.append((s, p))
    md += ["", "## Documentos", ""] + [f"- `{p.relative_to(ROOT)}`" for s, p in sorted(docs, key=lambda x: -x[0])[:10]]
    try:
        from edgelab.research.research_index import buscar_indice
        ya_listados = {p.relative_to(ROOT).as_posix() for _, p in sorted(docs, key=lambda x: -x[0])[:10]}
        fts_hits = [h for h in buscar_indice(q, root=ROOT, limit=8) if h["path"] not in ya_listados]
        if fts_hits:
            md += ["", "## Índice FTS5 completo (research_index.sqlite)", ""]
            md += [f"- [{h['kind']}] `{h['path']}` ({h['family']} | {h['status'] or '—'}) — {h['title'][:100]}" for h in fts_hits[:8]]
    except Exception as error:
        md.append(f"- No se pudo consultar el índice FTS5 ({type(error).__name__}).")
    md += ["", "## Código reutilizable (tools/existente.py)", ""] + [f"- `{r['ref']}` — {r['doc'][:120]}" for r in codigo]
    md += ["", "## Ventanas del holdout ya consumidas (todas las familias)", ""]
    md += [f"- {r['familia']}: {r['desde']} → {r['hasta']} (relacionadas: {', '.join(r.get('relacionadas', []))})" for r in _jsonl(R / "HOLDOUT_VENTANAS.jsonl")
           if r.get("tipo") == "consumida" and _puntaje(r["familia"] + " " + " ".join(r.get("relacionadas", [])), ws)]
    if familia: md += [""] + presupuesto(familia)
    try:
        from edgelab.research.memoria_activa import detectar_colisiones
        col = detectar_colisiones(q, familia=familia, root=ROOT)["colisiones_no_repetir"]
        if col:
            md += ["", "## Bloqueo de memoria activa (NO_REPETIR)", ""]
            md += [f"- `{c['id']}` ({', '.join(c['motivos'])}): {c['factor']}" for c in col[:6]]
            md.append("- Todo pre-registro relacionado exige: `Cambio respecto a falla previa: <qué cambia estructuralmente>`.")
    except Exception as error:
        md.append(f"- Control NO_REPETIR incompleto ({type(error).__name__}). Revisar FACTORES.jsonl.")
    corto = None
    if red:
        bloque, corto = red.result()
        md += [""] + bloque
    nr = [e["id"] for e in fac if e["estado"] == "NO_REPETIR"]
    md += ["", f"Antecedentes: «{q}» — familias parecidas: {', '.join(f['familia'] for s, f in fam[:3] if s > 0) or 'ninguna'}; "
               f"NO_REPETIR: {', '.join(nr[:4]) or 'ninguno'}; código: {', '.join(r['ref'] for r in codigo[:3]) or '—'}"
               + (f"; ramas abiertas: {corto}" if corto is not None else "")]
    return "\n".join(md) + "\n"


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    fam = sys.argv[sys.argv.index("--familia") + 1] if "--familia" in sys.argv else None
    if "--solo-ramas" in sys.argv: print(ramas_cortas(a[0])); raise SystemExit
    print(ficha(a[0] if a and a[0] != fam else "", fam, ramas="--sin-ramas" not in sys.argv))
