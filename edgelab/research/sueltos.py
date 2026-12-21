"""Trabajo suelto: lo que un agente midió y no está en esta rama (`python -m edgelab sueltos`).

Motivo (2026-12-21): 62 ideas evaluadas, 31 pre-registros revisados y varias campañas vivían sólo en la carpeta privada de un agente o en
otro worktree; el siguiente agente las habría repetido. Mira dos lugares, sin abrir datos ni desenlaces:
- carpetas `docs/research/*` de los otros worktrees de git que acá no existen o que allá tienen archivos que acá faltan;
- informes de los agentes fuera del repo (config/fuentes_externas.json) que ningún `MANIFIESTO.json` del repo reconoce por su sha256.
`absorber` copia un informe y lo que cita (scripts y JSON chicos) a `docs/research/externo_<fuente>_<fecha>/`, con el hash del original."""
from __future__ import annotations

import datetime as dt
import glob
import hashlib
import json
import re
import subprocess
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[2]
CONFIG = "config/fuentes_externas.json"
FECHADA = re.compile(r"_20\d{6}(?:_[\w-]+)?$")
ENLACE = re.compile(r"\((file:///[^)\s]+)\)")
SECRETO = re.compile(r"(?i)(api[_-]?key|password|passwd|secret|token)\s*[\"']?\s*[:=]\s*[\"'][^\"']{8,}")
SELLADO = re.compile(r"(?i)holdout_sellado|/sellado/|terminal_sellad")


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _config(root: Path) -> dict:
    f = root / CONFIG
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {"fuentes": {}}


def otros_worktrees(root: Path) -> list[Path]:
    r = subprocess.run(["git", "worktree", "list", "--porcelain"], cwd=root, capture_output=True, text=True, encoding="utf-8")
    ws = [Path(x[9:]) for x in r.stdout.splitlines() if x.startswith("worktree ")]
    return [w for w in ws if w.is_dir() and w.resolve() != root.resolve()]


def _archivos(d: Path) -> set[str]:
    return {p.name for p in d.iterdir() if p.is_file() and p.name.endswith((".md", ".json", ".csv.gz", ".csv", ".parquet"))}


def en_worktrees(root: Path | None = None, desde: str | None = None, worktrees: list[Path] | None = None) -> list[dict]:
    """Una fila por campaña fechada: dónde está y qué le falta a esta rama."""
    root = ROOT if root is None else root; corte = (desde or _config(root).get("desde", "")).replace("-", ""); out: dict[str, dict] = {}
    for w in otros_worktrees(root) if worktrees is None else worktrees:
        for d in (w / "docs/research").glob("*_20[0-9]*"):
            m = re.search(r"_(20\d{6})", d.name)
            if not FECHADA.search(d.name) or not d.is_dir() or m[1] < corte: continue
            aca = root / "docs/research" / d.name; falta = "" if aca.is_dir() else "no está en esta rama"
            if not falta and (de_mas := sorted(_archivos(d) - _archivos(aca))): falta = "acá faltan " + ", ".join(de_mas[:4]) + (f" y {len(de_mas) - 4} más" if len(de_mas) > 4 else "")
            if falta: out.setdefault(d.name, dict(campania=d.name, falta=falta, donde=[]))["donde"].append(w.as_posix())
    return sorted(out.values(), key=lambda x: x["campania"])


def absorbidos(root: Path) -> set[str]:
    return {h for m in (root / "docs/research").glob("externo_*/MANIFIESTO.json") for h in json.loads(m.read_text(encoding="utf-8"))["archivos"].values()}


def informes_externos(root: Path | None = None) -> list[dict]:
    root = ROOT if root is None else root; c = _config(root); ya = absorbidos(root) | set(c.get("no_absorber", {})); out = []
    corte = dt.datetime.fromisoformat(c["desde"]).timestamp() if c.get("desde") else 0
    for nombre, f in c["fuentes"].items():
        propio = re.compile(f.get("contiene", ""), re.I)
        for r in sorted(glob.glob(str(Path(f["informes"]).expanduser()))):
            p = Path(r)
            if p.name in f.get("ignorar", []) or p.stat().st_mtime < corte or _sha(p) in ya or not propio.search(p.read_text(encoding="utf-8", errors="replace")): continue
            out.append(dict(fuente=nombre, archivo=p.as_posix(), fecha=dt.date.fromtimestamp(p.stat().st_mtime).isoformat()))
    return out


def absorber(archivos: list[str], fuente: str, fecha: str, root: Path | None = None) -> dict:
    """Copia los informes y lo que enlazan. Se niega si hay algo con forma de credencial o una ruta sellada."""
    root = ROOT if root is None else root; tope = _config(root).get("max_bytes_adjunto", 300000)
    d = root / f"docs/research/externo_{fuente}_{fecha.replace('-', '')}"; man = d / "MANIFIESTO.json"
    M = json.loads(man.read_text(encoding="utf-8")) if man.exists() else {"fuente": fuente, "archivos": {}, "omitidos": {}}
    cola = [Path(a) for a in archivos]; informes = {p.resolve() for p in cola}; vistos: set[Path] = set(); copias: list[tuple[Path, str, str]] = []
    while cola:
        p = cola.pop(0)
        if p.resolve() in vistos: continue
        vistos.add(p.resolve())
        if not p.is_file(): M["omitidos"][p.name] = "no existe"; continue
        if p.suffix not in (".md", ".json", ".py"): M["omitidos"][p.name] = "tipo no admitido"; continue
        if p.stat().st_size > tope: M["omitidos"][p.name] = f"{p.stat().st_size} bytes, sha256 {_sha(p)}"; continue
        t = p.read_text(encoding="utf-8", errors="replace")
        if SECRETO.search(t) or SELLADO.search(t): M["omitidos"][p.name] = "tiene forma de credencial o nombra una ruta sellada"; continue
        if p.resolve() in informes:      # sólo se siguen los enlaces de los informes, y sólo dentro de su misma carpeta
            for u in ENLACE.findall(t):
                q = Path(unquote(u[8:].split("#")[0]))
                if p.parent.resolve() in q.resolve().parents and q.resolve() not in vistos: cola.append(q)
            if not re.search(r"(?m)^\W*Estado\W*:", t[:1500]): t = f"Estado: HISTORICO (copia de un informe de {fuente}; números sin volver a correr; original en MANIFIESTO.json)\n\n" + t
            t = ENLACE.sub(lambda m: f"({Path(unquote(m[1].split('#')[0])).name})", t)
        copias.append((p, p.name + (".txt" if p.suffix == ".py" else ""), t))      # .py.txt: evidencia, no código del repo
    d.mkdir(parents=True, exist_ok=True)
    for p, nom, t in copias:
        (d / nom).write_text(t, encoding="utf-8", newline="\n"); M["archivos"][nom] = _sha(p)
    man.write_text(json.dumps(M, indent=1, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    return dict(carpeta=d.relative_to(root).as_posix(), copiados=len(copias), omitidos=M["omitidos"])


def resumen(root: Path | None = None, tope: int = 6) -> str:
    """Texto para `inicio`: vacío si no hay nada suelto."""
    w, e = en_worktrees(root), informes_externos(root); lin = []
    if w: lin += [f"  {len(w)} campañas en otros worktrees:"] + [f"    {x['campania']}: {x['falta']} ({Path(x['donde'][0]).name})" for x in w[-tope:]]
    if e: lin += [f"  {len(e)} informes de agentes fuera del repo:"] + [f"    {x['fecha']} {x['fuente']}: {Path(x['archivo']).name}" for x in e[-tope:]]
    return "\n".join(lin + ["  detalle: python -m edgelab sueltos; traer un informe: python -m edgelab sueltos --absorber <archivo>"]) if lin else ""
