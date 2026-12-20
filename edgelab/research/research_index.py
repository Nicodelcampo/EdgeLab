"""Índice FTS5/BM25 local reconstruible para la memoria de investigación de EdgeLab.

Indexa `docs/research/**` (documentos `.md`, resúmenes `.json` <= 512 KB, carpetas
huérfanas y subcarpetas `tablas/`), `FACTORES.jsonl`, `TRIAL_REGISTRY_GLOBAL.jsonl` y
`docs/RAMAS_ACTIVAS.json`, **excluyendo estrictamente** cualquier ruta sellada
(`HOLDOUT_SELLADO`, `SERIES_HOLDOUT`, `TERMINAL`, `edgelab-holdout-sellado`).

Solo usa la biblioteca estándar (`sqlite3`, `json`, `re`, `pathlib`, `datetime`).
"""
from __future__ import annotations

import datetime as dt
import json
import os
import re
import sqlite3
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]

_MARCADORES_SELLADOS = (
    "holdout_sellado",
    "series_holdout",
    "edgelab-holdout-sellado",
    "dukascopy_holdout_sellado",
    "terminal",
)
_RE_TITLE = re.compile(r"^#\s+(.+)$", re.M)
_RE_STATE = re.compile(r"^\W*(?:\*\*)?Estado(?: actual)?(?:\*\*)?\s*:\s*(.+)$", re.I | re.M)
_RE_DATE = re.compile(r"(20\d{2})[-_]?(\d{2})[-_]?(\d{2})")
_RE_TOKEN = re.compile(r"[a-zA-Z0-9áéíóúñÁÉÍÓÚÑ_]{2,}")
_RE_DIR_REF = re.compile(r"docs/research/([A-Za-z0-9._\-]+)/?")
_JSON_CAMPOS_CLAVE = (
    "veredicto",
    "estado",
    "status",
    "sharpe",
    "familia",
    "family",
    "resumen",
    "lectura",
    "motivo",
    "conclusion",
    "n_ops",
    "n_trades",
)
_MAX_MD_BYTES = 24_000
_MAX_JSON_BYTES = 512 * 1024


def es_ruta_sellada(path: Path | str) -> bool:
    """Devuelve True si una ruta toca zonas selladas/holdout/terminal."""
    low = str(path).replace("\\", "/").lower()
    if any(m in low for m in _MARCADORES_SELLADOS):
        return True
    # Exclusión adicional para carpetas explícitamente nombradas HOLDOUT (salvo metadatos de registro)
    partes = low.split("/")
    for parte in partes[:-1]:
        if parte.startswith("holdout_") and ("sellad" in parte or "terminal" in parte):
            return True
    return False


def sanitizar_consulta_fts(query: str) -> str:
    """Convierte texto libre en una consulta FTS5 segura (`"tok1" OR "tok2"`)."""
    tokens = _RE_TOKEN.findall(query or "")
    vistos: set[str] = set()
    limpios: list[str] = []
    for t in tokens:
        low = t.lower()
        if low in vistos:
            continue
        vistos.add(low)
        limpios.append(f'"{t}"')
    return " OR ".join(limpios)


def _db_por_defecto(root: Path) -> Path:
    return root / "docs" / "research" / "research_index.sqlite"


def _extraer_fecha(texto: str, nombre: str) -> str:
    m = _RE_DATE.search(nombre) or _RE_DATE.search(texto[:1000])
    if not m:
        return ""
    return f"{m.group(1)}-{m.group(2)}-{m.group(3)}"


def _extraer_familia(rel: str) -> str:
    p = Path(rel)
    if len(p.parts) >= 4 and p.parts[:2] == ("docs", "research"):
        return p.parts[2]
    m = re.match(r"([A-Za-z0-9]+(?:[-_][A-Za-z0-9]+)?)", p.stem)
    return m.group(1).upper() if m else p.stem.upper()


def _cargar_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists() or es_ruta_sellada(path):
        return []
    rows: list[dict[str, Any]] = []
    for linea in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if not linea.strip():
            continue
        try:
            obj = json.loads(linea)
        except ValueError:
            continue
        if isinstance(obj, dict):
            rows.append(obj)
    return rows


def _resumen_json(path: Path) -> tuple[str, str, str, str] | None:
    """Devuelve `(title, status, date, body)` compactos para un JSON <= 512 KB."""
    try:
        if path.stat().st_size > _MAX_JSON_BYTES:
            return None
        data = json.loads(path.read_text(encoding="utf-8", errors="replace"))
    except (OSError, ValueError):
        return None
    if not isinstance(data, dict):
        return None
    claves = list(data.keys())[:40]
    extractos: list[str] = [f"keys: {', '.join(str(k) for k in claves)}"]
    status = ""
    for k in _JSON_CAMPOS_CLAVE:
        if k in data and data[k] is not None:
            val = json.dumps(data[k], ensure_ascii=False) if isinstance(data[k], (dict, list)) else str(data[k])
            extractos.append(f"{k}: {val[:400]}")
            if not status and k in ("veredicto", "estado", "status"):
                status = val[:80]
    title = path.name
    body = "\n".join(extractos)[:8000]
    date = _extraer_fecha(body, path.name)
    return title, status, date, body


def _cargar_factores_activos(root: Path) -> list[dict[str, Any]]:
    fp = root / "docs" / "research" / "FACTORES.jsonl"
    if not fp.exists():
        return []
    try:
        from edgelab.research import factores as FA

        return FA.cargar(fp)
    except Exception:
        raw = _cargar_jsonl(fp)
        reemplazados = {str(r.get("reemplaza")) for r in raw if r.get("reemplaza")}
        return [r for r in raw if str(r.get("id")) not in reemplazados]


def auditar_memoria(root: Path | None = None) -> dict[str, Any]:
    """Audita cobertura de `docs/research/` sin tocar rutas selladas."""
    base = Path(root) if root is not None else ROOT
    rdir = base / "docs" / "research"
    subdirs: list[Path] = []
    if rdir.exists():
        for p in sorted(rdir.iterdir()):
            if p.is_dir() and not es_ruta_sellada(p) and p.name != "tablas":
                subdirs.append(p)

    # Referencias en TRIAL_REGISTRY_GLOBAL y FACTORES
    referenciados: set[str] = set()
    for row in _cargar_jsonl(rdir / "TRIAL_REGISTRY_GLOBAL.jsonl"):
        texto = json.dumps(row, ensure_ascii=False)
        referenciados.update(_RE_DIR_REF.findall(texto))
        cid = str(row.get("campaign_id") or "")
        if cid:
            referenciados.add(cid.split("/")[0])

    factores_activos = _cargar_factores_activos(base)
    for row in _cargar_jsonl(rdir / "FACTORES.jsonl"):
        texto = json.dumps(row, ensure_ascii=False)
        referenciados.update(_RE_DIR_REF.findall(texto))

    preregistros_abiertos: list[str] = []
    carpetas_huerfanas: list[str] = []
    for d in subdirs:
        nombre = d.name
        tiene_prereg = any(p.is_file() for p in d.glob("PREREGISTRO*.md"))
        tiene_res = any(p.is_file() for p in d.glob("RESULTADO*.md"))
        if tiene_prereg and not tiene_res:
            preregistros_abiertos.append(nombre)
        if nombre not in referenciados:
            carpetas_huerfanas.append(nombre)

    por_estado = dict(sorted(Counter(str(e.get("estado", "?")) for e in factores_activos).items()))
    return {
        "total_subdirs": len(subdirs),
        "open_preregs_count": len(preregistros_abiertos),
        "preregistros_abiertos": preregistros_abiertos,
        "orphan_dirs_count": len(carpetas_huerfanas),
        "carpetas_huerfanas": carpetas_huerfanas[:50],
        "factores_activos_total": len(factores_activos),
        "factores_por_estado": por_estado,
    }


def _iter_archivos_research(rdir: Path) -> tuple[list[Path], list[Path]]:
    md_files: list[Path] = []
    json_files: list[Path] = []
    if not rdir.exists():
        return md_files, json_files
    for dirpath, dirnames, filenames in os.walk(rdir):
        dp = Path(dirpath)
        # Filtrar directorios sellados antes de descender
        dirnames[:] = sorted(d for d in dirnames if not es_ruta_sellada(dp / d) and d != "__pycache__")
        for fn in sorted(filenames):
            fp = dp / fn
            if es_ruta_sellada(fp):
                continue
            low = fn.lower()
            if low.endswith(".md"):
                md_files.append(fp)
            elif low.endswith(".json"):
                json_files.append(fp)
    return md_files, json_files


def construir_indice(root: Path | None = None, db_path: Path | None = None) -> dict[str, Any]:
    """Construye atómicamente el índice SQLite FTS5 de investigación."""
    base = Path(root) if root is not None else ROOT
    target = Path(db_path) if db_path is not None else _db_por_defecto(base)
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = target.with_suffix(target.suffix + ".tmp")
    if tmp_path.exists():
        tmp_path.unlink()

    rdir = base / "docs" / "research"
    md_files, json_files = _iter_archivos_research(rdir)

    registros: list[tuple[str, str, str, str, str, str, str, str]] = []
    by_kind: Counter[str] = Counter()

    # 1. Markdown bajo docs/research/**
    for fp in md_files:
        rel = fp.relative_to(base).as_posix()
        try:
            raw = fp.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        head = raw[:2000]
        m_title = _RE_TITLE.search(head)
        title = m_title.group(1).strip()[:160] if m_title else fp.stem
        m_state = _RE_STATE.search(head)
        status = re.sub(r"[*`]", "", m_state.group(1)).strip()[:80] if m_state else ""
        date = _extraer_fecha(head, fp.name)
        family = _extraer_familia(rel)
        body = raw[:_MAX_MD_BYTES]
        registros.append((f"md:{rel}", "md", rel, family, status, date, title, body))
        by_kind["md"] += 1

    # 2. Resúmenes JSON <= 512 KB bajo docs/research/**
    for fp in json_files:
        rel = fp.relative_to(base).as_posix()
        res = _resumen_json(fp)
        if res is None:
            continue
        title, status, date, body = res
        family = _extraer_familia(rel)
        registros.append((f"json:{rel}", "json", rel, family, status, date, title, body))
        by_kind["json"] += 1

    # 3. Factores activos
    for e in _cargar_factores_activos(base):
        fid = str(e.get("id") or "")
        estado = str(e.get("estado") or "")
        fecha = str(e.get("fecha") or "")
        donde = str(e.get("donde") or "")
        factor_txt = str(e.get("factor") or e.get("resumen") or "")
        siguiente = str(e.get("siguiente") or "")
        efecto = str(e.get("efecto") or "")
        evidencia = " ".join(str(x) for x in (e.get("evidencia") or []))
        body = f"{factor_txt}\nefecto: {efecto}\ndonde: {donde}\nsiguiente: {siguiente}\nevidencia: {evidencia}"
        registros.append((f"factor:{fid}", "factor", "docs/research/FACTORES.jsonl", donde or fid, estado, fecha, f"{fid}: {factor_txt[:120]}", body))
        by_kind["factor"] += 1

    # 4. TRIAL_REGISTRY_GLOBAL.jsonl
    for i, t in enumerate(_cargar_jsonl(rdir / "TRIAL_REGISTRY_GLOBAL.jsonl")):
        cid = str(t.get("campaign_id") or f"row-{i}")
        fam = str(t.get("family_id") or "")
        fecha = str(t.get("date") or t.get("fecha") or "")
        note = str(t.get("note") or "")
        n_trials = t.get("n_trials", "")
        body = f"campaign_id: {cid}\nfamily_id: {fam}\nn_trials: {n_trials}\nnote: {note}"
        registros.append((f"trial:{i}:{cid}", "trial", "docs/research/TRIAL_REGISTRY_GLOBAL.jsonl", fam, "CONTADA", fecha, cid, body))
        by_kind["trial"] += 1

    # 5. docs/RAMAS_ACTIVAS.json (opcional)
    ramas_path = base / "docs" / "RAMAS_ACTIVAS.json"
    if ramas_path.exists() and not es_ruta_sellada(ramas_path):
        try:
            ramas_data = json.loads(ramas_path.read_text(encoding="utf-8", errors="replace"))
        except (OSError, ValueError):
            ramas_data = None
        items = ramas_data.get("ramas", []) if isinstance(ramas_data, dict) else (ramas_data if isinstance(ramas_data, list) else [])
        for i, item in enumerate(items):
            if not isinstance(item, dict):
                continue
            nom = str(item.get("rama") or item.get("branch") or item.get("name") or f"rama-{i}")
            est = str(item.get("estado") or item.get("status") or "")
            body = json.dumps(item, ensure_ascii=False)[:4000]
            registros.append((f"rama:{nom}", "rama", "docs/RAMAS_ACTIVAS.json", nom, est, "", nom, body))
            by_kind["rama"] += 1

    auditoria = auditar_memoria(base)
    built_at = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")

    conn = sqlite3.connect(str(tmp_path))
    try:
        conn.execute(
            "CREATE VIRTUAL TABLE docs_fts USING fts5("
            "doc_id UNINDEXED, kind, path, family, status, date, title, body, "
            "tokenize='unicode61 remove_diacritics 2')"
        )
        conn.execute("CREATE TABLE meta (key TEXT PRIMARY KEY, value TEXT)")
        conn.executemany(
            "INSERT INTO docs_fts (doc_id, kind, path, family, status, date, title, body) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            registros,
        )
        meta_rows = [
            ("doc_count", str(len(registros))),
            ("by_kind", json.dumps(dict(sorted(by_kind.items())), ensure_ascii=False)),
            ("built_at", built_at),
            ("orphan_dirs_count", str(auditoria["orphan_dirs_count"])),
            ("open_preregs_count", str(auditoria["open_preregs_count"])),
        ]
        conn.executemany("INSERT INTO meta (key, value) VALUES (?, ?)", meta_rows)
        conn.commit()
    finally:
        conn.close()

    os.replace(tmp_path, target)
    return {
        "db_path": target.relative_to(base).as_posix() if target.is_relative_to(base) else str(target),
        "doc_count": len(registros),
        "by_kind": dict(sorted(by_kind.items())),
        "built_at": built_at,
        "orphan_dirs_count": auditoria["orphan_dirs_count"],
        "open_preregs_count": auditoria["open_preregs_count"],
        "total_subdirs": auditoria["total_subdirs"],
    }


def buscar_indice(
    query: str,
    root: Path | None = None,
    db_path: Path | None = None,
    limit: int = 12,
    kind: str | None = None,
    auto_build: bool = True,
) -> list[dict[str, Any]]:
    """Consulta BM25 en el índice FTS5 local."""
    base = Path(root) if root is not None else ROOT
    target = Path(db_path) if db_path is not None else _db_por_defecto(base)
    fts_q = sanitizar_consulta_fts(query)
    if not fts_q:
        return []
    if not target.exists():
        if not auto_build:
            return []
        construir_indice(base, target)

    sql = (
        "SELECT kind, path, family, status, date, title, "
        "snippet(docs_fts, 7, '[', ']', '…', 18) AS snippet, "
        "bm25(docs_fts, 0.5, 0.5, 1.0, 2.0, 1.0, 0.5, 3.0, 1.0) AS score "
        "FROM docs_fts WHERE docs_fts MATCH ?"
    )
    params: list[Any] = [fts_q]
    if kind:
        sql += " AND kind = ?"
        params.append(kind)
    sql += " ORDER BY score LIMIT ?"
    params.append(max(1, int(limit)))

    conn = sqlite3.connect(str(target))
    try:
        rows = conn.execute(sql, params).fetchall()
    finally:
        conn.close()

    return [
        {
            "kind": r[0],
            "path": r[1],
            "family": r[2],
            "status": r[3],
            "date": r[4],
            "title": r[5],
            "snippet": r[6],
            "score": round(float(r[7]), 4),
        }
        for r in rows
        if not es_ruta_sellada(r[1])
    ]
