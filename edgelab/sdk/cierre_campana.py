"""Cierre de una campaña: el agente escribe sólo su LECTURA; EdgeLab arma y asienta todo lo demás.

`LECTURA.json` (en la carpeta de la campaña) tiene el juicio: veredicto, qué gana y de dónde, hallazgos, límites y qué queda sin medir.
Los números no se copian a mano: se citan como `{{prueba/sharpe}}` o `{{RESULTADO_1H.json#cuentas/X/neto12 :.0f}}` y se leen del JSON; una cita
que no existe corta el cierre. Con eso se generan RESULTADO.md (con las líneas que exige el CI), la entrada de FACTORES.jsonl y la de
MEDIDO / NO MEDIDO. Volver a correrlo no duplica nada."""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from edgelab.research import factores as FA

ROOT = Path(__file__).resolve().parents[2]
LIBRO_MEDIDO = "docs/research/HFT_ZONAS_ES_MEDIDO_Y_NO_MEDIDO.md"
SECCION = "## Cierres de campaña (`python -m edgelab cerrar`)"
CITA = re.compile(r"\{\{\s*(?:([\w.\-/]+\.json)#)?(.+?)(?:\s+:([^}]+))?\s*\}\}")
SUELTO = re.compile(r"(?<![\w\d/#_.\-])[+\-−]?\d+[.,]\d+(?![\w\d_/])")
OBLIGATORIOS = ("titulo", "fecha", "campania", "familia", "veredicto", "gana", "de_donde", "hallazgos", "limites", "frecuencia", "diagnostico", "k68",
                "factor", "medido", "no_medido")


def plantilla(camp: str) -> dict[str, Any]:
    return {"titulo": "", "fecha": "AAAA-MM-DD", "campania": camp, "familia": "", "veredicto": "una oración: qué pasó contra el criterio fijado",
            "gana": "Pregunta 1, citando {{ruta/del/json}}", "de_donde": "Pregunta 2: contra qué control",
            "tablas": [{"titulo": "", "encabezado": ["Prueba", "Sharpe", "p"], "filas": [["neto", "{{prueba/sharpe}}", "{{prueba/p_una_cola :.3f}}"]]}],
            "hallazgos": [""], "limites": [""], "frecuencia": "", "diagnostico": "cero perillas", "k68": "", "herramientas": ["tools/..."],
            "factor": {"id": "F-", "estado": "|".join(FA.ESTADOS), "factor": "", "efecto": "", "donde": "", "siguiente": ""},
            "medido": "", "no_medido": [""]}


def rutas_citables(d: Any, pre: str = "", tope: int = 60) -> list[str]:
    """Rutas `a/b/c` de los valores del JSON, para saber qué se puede citar."""
    out: list[str] = []
    for k, v in (d.items() if isinstance(d, dict) else enumerate(d) if isinstance(d, list) else []):
        r = f"{pre}{k}"
        if isinstance(v, (dict, list)): out += rutas_citables(v, r + "/", tope)
        else: out.append(r)
        if len(out) >= tope: break
    return out[:tope]


def _numero(v: Any, fmt: str | None) -> str:
    if isinstance(v, bool) or not isinstance(v, (int, float)): return str(v)
    s = format(v, fmt.strip()) if fmt else (f"{v:,}" if isinstance(v, int) else (f"{v:,.0f}" if abs(v) >= 1000 else str(v)))
    return s.replace(",", "\0").replace(".", ",").replace("\0", ".").replace("-", "−")


def citar(texto: str, carpeta: Path) -> str:
    """Reemplaza cada cita por su valor; KeyError con la cita exacta si no existe."""
    def una(m: re.Match) -> str:
        d: Any = json.loads((carpeta / (m[1] or "RESULTADO.json")).read_text(encoding="utf-8"))
        for parte in m[2].split("/"):
            try: d = d[int(parte)] if isinstance(d, list) else d[parte]
            except (KeyError, IndexError, ValueError): raise KeyError(f"cita inexistente: {m[0]} (falla en «{parte}»)") from None
        if isinstance(d, (dict, list)): raise KeyError(f"la cita no es un valor: {m[0]}")
        return _numero(d, m[3])
    return CITA.sub(una, texto)


def _recorrer(x: Any, fn) -> Any:
    if isinstance(x, str): return fn(x)
    if isinstance(x, list): return [_recorrer(v, fn) for v in x]
    return {k: _recorrer(v, fn) for k, v in x.items()} if isinstance(x, dict) else x


def validar(L: dict[str, Any], root: Path) -> list[str]:
    mal = [f"falta `{k}`" for k in OBLIGATORIOS if not L.get(k) or L[k] == [""]]
    base = plantilla(""); mal += [f"`{k}` quedó con el texto de la plantilla" for k in ("veredicto", "gana", "de_donde") if L.get(k) == base[k]]
    f = L.get("factor") or {}
    mal += [f"falta `factor.{k}`" for k in ("id", "estado", "factor", "efecto", "donde", "siguiente") if not f.get(k)]
    if f.get("estado") and f["estado"] not in FA.ESTADOS: mal.append(f"`factor.estado` desconocido: {f['estado']}")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(L.get("fecha", ""))): mal.append("`fecha` no es AAAA-MM-DD")
    if re.search(r"apagad|se apag|muri[oó]", json.dumps(L, ensure_ascii=False), re.I) and not L.get("episodios"):
        mal.append("dice que una regla se apagó: falta `episodios` (edgelab.research.diagnostico_grilla.episodios)")
    return mal + [f"no existe {h}" for h in L.get("herramientas", []) if not (root / h).exists()]


def numeros_a_mano(L: dict[str, Any]) -> list[str]:
    """Decimales escritos sin cita (aviso, no bloqueo: puede ser el umbral de una regla)."""
    vistos: list[str] = []
    _recorrer({k: v for k, v in L.items() if k not in ("fecha", "herramientas")}, lambda s: vistos.extend(SUELTO.findall(CITA.sub("", s))))
    return vistos


def documento(L: dict[str, Any]) -> str:
    o = [f"# {L['titulo']} (resultado, {L['fecha']})", "",
         f"Estado: RESULTADO de [PREREGISTRO.md](PREREGISTRO.md) (`{L['campania']}`). Generado por `python -m edgelab cerrar` desde `LECTURA.json` y los JSON de la corrida; no editar a mano."]
    if L.get("herramientas"): o += ["Herramientas: " + ", ".join(f"`{h}`" for h in L["herramientas"]) + "."]
    o += ["", f"**Veredicto: {L['veredicto']}**", "", f"Lectura en dos preguntas: ¿gana? {L['gana']} ¿De dónde? {L['de_donde']}", ""]
    for t in L.get("tablas", []):
        if t.get("titulo"): o += [f"## {t['titulo']}"]
        n = len(t["encabezado"])
        if any(len(f) != n for f in t["filas"]): raise ValueError(f"tabla «{t.get('titulo')}»: filas con distinto largo que el encabezado")
        o += ["| " + " | ".join(t["encabezado"]) + " |", "|" + "---|" * n] + ["| " + " | ".join(str(c) for c in f) + " |" for f in t["filas"]] + [""]
    o += ["## Qué se aprendió"] + [f"- {h}" for h in L["hallazgos"]] + ["", "## Límites"] + [f"- {h}" for h in L["limites"]]
    o += ["", "## Sin medir"] + [f"- {h}" for h in L["no_medido"]] + ["", f"Frecuencia: {L['frecuencia']}", f"Diagnóstico de grilla: {L['diagnostico']}"]
    if L.get("episodios"): o.append(f"Episodios: {L['episodios']}")
    return "\n".join(o + [f"K68: {L['k68']}", ""])


def asentar_medido(L: dict[str, Any], carpeta: str, root: Path) -> bool:
    """Agrega las líneas de la campaña al libro MEDIDO / NO MEDIDO; si ya estaban, las actualiza en su lugar."""
    p = root / LIBRO_MEDIDO; t = p.read_text(encoding="utf-8"); m = f"<!-- cierre:{L['campania']} -->"
    nuevo = [f"- **MEDIDO ({L['fecha']}):** {L['campania']}: {L['medido']} `{carpeta}/RESULTADO.md`. {m}"] + [f"- **NO MEDIDO:** {x} {m}" for x in L["no_medido"]]
    lin = t.rstrip("\n").split("\n"); pos = [i for i, x in enumerate(lin) if x.endswith(m)]
    if pos: lin = [x for x in lin[:pos[0]] if not x.endswith(m)] + nuevo + [x for x in lin[pos[0]:] if not x.endswith(m)]
    else:
        if SECCION not in lin: lin += ["", SECCION]
        i = lin.index(SECCION) + 1
        while i < len(lin) and not lin[i].startswith("## "): i += 1
        while i > 0 and not lin[i - 1].strip(): i -= 1
        lin[i:i] = nuevo
    s = "\n".join(lin) + "\n"
    if s != t: p.write_text(s, encoding="utf-8", newline="\n")
    return s != t


def asentar_current(L: dict[str, Any], carpeta: str, root: Path) -> bool:
    """Deja CURRENT.md al día: fecha del cierre y una línea por campaña (las últimas 8, la más nueva arriba). Sin CURRENT.md no hace nada."""
    p = root / "docs/CURRENT.md"
    if not p.exists(): return False
    t = p.read_text(encoding="utf-8"); ini, fin = "<!-- cierres:inicio -->", "<!-- cierres:fin -->"; m = f"`docs/research/{carpeta}/RESULTADO.md`"
    if ini not in t:
        i = t.index("## ") if "## " in t else len(t); t = t[:i] + f"## Últimos cierres (los escribe `python -m edgelab cerrar`)\n\n{ini}\n{fin}\n\n" + t[i:]
    a, b = t.index(ini) + len(ini), t.index(fin); lin = [x for x in t[a:b].strip().splitlines() if m not in x]
    lin = sorted([f"- {L['fecha']} · {L['factor']['estado']} · {L['titulo']}: {L['veredicto']} ({m})", *lin], key=lambda x: x[2:12], reverse=True)[:8]
    t = t[:a] + "\n" + "\n".join(lin) + "\n" + t[b:]
    fecha = max(L["fecha"], *(re.findall(r"\*\*Fecha:\*\* (\d{4}-\d{2}-\d{2})", t)[:1] or [""]))
    for k in ("Fecha", "Corte"): t = re.sub(rf"\*\*{k}:\*\* \d{{4}}-\d{{2}}-\d{{2}}", f"**{k}:** {fecha}", t, count=1)
    cambio = t != p.read_text(encoding="utf-8"); p.write_text(t, encoding="utf-8", newline="\n"); return cambio


def precargar(L: dict[str, Any], d: Path) -> dict[str, Any]:
    """Completa lo mecánico (tablas, frecuencia, episodios, K68, familia) cuando la corrida usó `edgelab.sdk.regla_fija`. La lectura queda para el agente."""
    R = json.loads((d / "RESULTADO.json").read_text(encoding="utf-8")); pre = (d / "PREREGISTRO.md").read_text(encoding="utf-8"); D = R.get("DESC")
    k68 = re.search(r"^K68: (.+)$", pre, re.M); tool = f"tools/{d.name}.py"; L = dict(L, campania=d.name.upper(), familia=d.name.upper())
    if k68: L["k68"] = k68[1]
    if (d.parents[2] / tool).exists(): L["herramientas"] = [tool]
    if not (isinstance(D, dict) and isinstance(R.get("epoca"), dict) and all(isinstance(x, dict) and "p_placebo" in x for x in D.values())): return L
    cols = (("Ops", "ops", ""), ("Bruto", "bruto", ""), ("Costo", "costo", ""), ("Neto", "neto", ""), ("Sharpe", "sharpe", ""), ("p", "p", " :.3f"), ("p placebo", "p_placebo", " :.3f"))
    tab = lambda b: dict(titulo=f"{b}, en R por operación", encabezado=["Regla", *(c[0] for c in cols)], filas=[[k, *(f"{{{{{b}/{k}/{c}{f}}}}}" for _, c, f in cols)] for k in R[b]])
    L["tablas"] = [tab(b) for b in ("DESC", "REP") if R.get(b)]
    L["tablas"].append(dict(titulo="Por época", encabezado=["Regla", "Años", "Ops", "Bruto", "Neto", "t"], filas=[[k, e, *(f"{{{{epoca/{k}/{e}/{c}}}}}" for c in ("ops", "bruto", "neto", "t"))] for k, x in R["epoca"].items() for e in x]))
    L["frecuencia"] = "; ".join(f"{k} {{{{DESC/{k}/ops_mes}}}} operaciones por mes" for k in D) + "."
    L["episodios"] = " ".join(f"{k}: {{{{episodios/{k}}}}}" for k in R["episodios"]); L["diagnostico"] = f"{len(D)} reglas fijas, sin grilla: cero perillas elegidas."; return L


def cerrar(camp_id: str, root: Path | None = None) -> dict[str, Any]:
    base = Path(root) if root else ROOT; rel = f"docs/research/{camp_id}"; d = base / rel; lec = d / "LECTURA.json"
    if not (d / "PREREGISTRO.md").exists(): raise SystemExit(f"{rel}: no hay PREREGISTRO.md; una campaña sin pre-registro no se cierra por acá")
    if not (d / "RESULTADO.json").exists(): raise SystemExit(f"{rel}: falta RESULTADO.json (la corrida no terminó)")
    if not lec.exists():
        lec.write_text(json.dumps(precargar(plantilla(camp_id.upper()), d), indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
        return dict(estado="FALTA_LECTURA", lectura=f"{rel}/LECTURA.json", citables=rutas_citables(json.loads((d / "RESULTADO.json").read_text(encoding="utf-8"))))
    cruda = json.loads(lec.read_text(encoding="utf-8")); mal = validar(cruda, base)
    if mal: raise SystemExit("LECTURA.json incompleta:\n  - " + "\n  - ".join(mal))
    previo = d / "RESULTADO.md"
    if previo.exists() and "Generado por `python -m edgelab cerrar`" not in previo.read_text(encoding="utf-8"): raise SystemExit(f"{rel}/RESULTADO.md fue escrito a mano: no se pisa")
    try: L = _recorrer(cruda, lambda s: citar(s, d))
    except KeyError as e: raise SystemExit(str(e.args[0])) from None
    previo.write_text(documento(L), encoding="utf-8", newline="\n"); asentar_medido(L, camp_id, base); asentar_current(L, camp_id, base)
    libro = base / "docs/research/FACTORES.jsonl"; f = L["factor"]
    if f["id"] not in {json.loads(x)["id"] for x in libro.read_text(encoding="utf-8").splitlines() if x.strip()}:
        FA.registrar(**{k: f[k] for k in ("id", "estado", "factor", "efecto", "donde", "siguiente")}, fecha=L["fecha"], evidencia=[f"{rel}/RESULTADO.md", *f.get("evidencia", [])],
                     origen=L["campania"], familia=L["familia"], reemplaza=f.get("reemplaza"), libro=libro, root=base); factor = "agregado"
    else: factor = "ya estaba (para corregirlo: id nuevo con `reemplaza`)"
    return dict(estado="CERRADA", resultado=f"{rel}/RESULTADO.md", factor=factor, numeros_a_mano=numeros_a_mano(cruda))


def abiertas(root: Path | None = None) -> list[dict[str, str]]:
    """Campañas contadas en el registro global cuya carpeta no tiene resultado, descarte ni factor, de la más nueva a la más vieja."""
    base = Path(root) if root else ROOT; out: dict[str, dict[str, str]] = {}
    libro = base / "docs/research/FACTORES.jsonl"; factores = libro.read_text(encoding="utf-8") if libro.exists() else ""
    for x in (base / "docs/research/TRIAL_REGISTRY_GLOBAL.jsonl").read_text(encoding="utf-8").splitlines():
        if not x.strip(): continue
        r = json.loads(x); m = re.match(r"docs/research/([^/]+_(20\d{6}))/", str(r.get("note", ""))); d = base / "docs/research" / m[1] if m else None
        if d is None or not d.is_dir() or f"docs/research/{m[1]}/" in factores: continue      # con factor asentado ya está leída
        if any(re.match(r"(RESULTADO|DESCARTAD|ANULAD|EXPLORACION).*\.md$", q.name) for q in d.rglob("*.md")): continue
        tabla = f"docs/research/tablas/{r.get('family_id')}/EXPLORACION.md"      # la cadena de tablas deja la corrida fuera de la carpeta
        falta = "cerrar (la corrida terminó)" if (d / "RESULTADO.json").exists() else f"leer y cerrar: ya corrió, {tabla}" if (base / tabla).exists() else "correr o descartar"
        if m[1].startswith("forward_") or str(r.get("campaign_id", "")).endswith("/forward"): falta = "seguimiento hacia adelante: no se corre, espera datos nuevos"
        out[m[1]] = dict(campania=m[1], fecha=m[2], falta=falta)
    return sorted(out.values(), key=lambda z: z["fecha"], reverse=True)
