"""Triage mecánico de una propuesta de ideas externa (JSON con `ideas`: id, titulo, cuenta, ops_mes, ops_rep, potencia_rep, bruto_sd,
mecanismo_economico, regla_congelada, diferencia_vs_muertos). `python -m edgelab triage <propuesta.json> [--write]`.

Por idea: encaje con config/necesidades.json (con lo DECLARADO; lo medido lo verifica después `regla_fija`), choques con NO_REPETIR
(`memoria_activa.detectar_colisiones`, que no se queda en las palabras) y si la idea nombra el factor con el que choca. Motivo
(2026-12-17): Gemini declaró «cero solapamiento» con un control por palabras y hubo ideas que caían sobre familias ya medidas."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def _texto(i: dict) -> str:
    return " ".join(str(i.get(k, "")) for k in ("titulo", "mecanismo_economico", "regla_congelada", "ventana", "activos"))


def evaluar_idea(i: dict, root: Path | None = None) -> dict:
    from edgelab.research import encaje
    from edgelab.research.memoria_activa import detectar_colisiones
    r = root or ROOT
    e = encaje.evaluar(i.get("cuenta", ""), float(i.get("ops_mes") or 0), i.get("ops_rep"), i.get("potencia_rep"), i.get("bruto_sd"), r)
    col = detectar_colisiones(_texto(i), root=r)["colisiones_no_repetir"]
    dif = str(i.get("diferencia_vs_muertos", "")) + " " + str(i.get("mecanismo_economico", ""))
    sin_explicar = [c["id"] for c in col if c["id"] not in dif]
    estado = "NO_ENCAJA" if e["veredicto"] != "ENCAJA" else ("CHOCA_SIN_EXPLICAR" if sin_explicar else ("VARIANTE_DECLARADA" if col else "LIMPIA"))
    return dict(id=i.get("id"), cuenta=i.get("cuenta"), estado=estado, motivos=e["motivos"], choques=[c["id"] for c in col], sin_explicar=sin_explicar)


def triage(propuesta: Path, root: Path | None = None) -> list[dict]:
    d = json.loads(Path(propuesta).read_text(encoding="utf-8"))
    return [evaluar_idea(i, root) for i in (d["ideas"] if isinstance(d, dict) else d)]


def markdown(propuesta: Path, filas: list[dict]) -> str:
    orden = ("LIMPIA", "VARIANTE_DECLARADA", "CHOCA_SIN_EXPLICAR", "NO_ENCAJA")
    cuenta = {o: sum(f["estado"] == o for f in filas) for o in orden}
    L = [f"# Triage de `{Path(propuesta).name}`", "", "Estado: VIGENTE — generado por `python -m edgelab triage`; no editar a mano.", "",
         "Encaje con lo declarado (lo medido lo verifica `regla_fija` en DESC). LIMPIA: sin choques con NO_REPETIR. VARIANTE_DECLARADA: choca y "
         "nombra el factor (decidir si el cambio es de mecanismo o sólo de estimador). CHOCA_SIN_EXPLICAR: no correr sin antes leer el factor.", "",
         " · ".join(f"{o}: {n}" for o, n in cuenta.items()), "", "| Idea | Cuenta | Estado | Choques NO_REPETIR | Motivos de encaje |", "|---|---|---|---|---|"]
    for f in sorted(filas, key=lambda f: (orden.index(f["estado"]), f["id"] or "")):
        ch = ", ".join(f"**{c}**" if c in f["sin_explicar"] else c for c in f["choques"][:4]) or "—"
        L.append(f"| `{f['id']}` | {f['cuenta']} | {f['estado']} | {ch} | {'; '.join(f['motivos']) or '—'} |")
    return "\n".join(L) + "\n"
