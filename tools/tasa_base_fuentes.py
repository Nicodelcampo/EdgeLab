#!/usr/bin/env python3
"""Tasa base de acierto por fuente de ideas (punto 1 del plan de Nico, 2026-12-11). Sin P&L nuevo: clasifica cada factor de
docs/research/FACTORES.jsonl y cada campaña de TRIAL_REGISTRY_GLOBAL.jsonl por la fuente de la idea (reglas de palabras clave,
publicadas abajo) y cuenta desenlaces. Acierto = EN_SEGUIMIENTO (sobrevivió réplica); pista = PISTA_VIVA; fallo = NO_REPETIR.
Los PALANCA_DE_DISENO / PROPUESTO_META / SIN_FACTOR / MEDIDO no son hipótesis de edge y se excluyen del denominador.

  python tools/tasa_base_fuentes.py
"""
from __future__ import annotations
import json, re, sys, collections
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs/research/tasa_base_fuentes_20261211"
# orden = prioridad (la primera que matchea gana)
FUENTES = [
    ("redes_sociales", r"reel|instagram|tiktok|youtube|funded ?cove|reqsearch|lilfish|hobbiecode|scrap"),
    ("plantilla_terceros", r"\bath\b|algotradinghub|ath_|quantlab|\bea[s]?\b mt5|mt5|sqx_catalogo|catalogo sqx|plantilla|fundedsync|lux|luxalgo"),
    ("literatura", r"paper|literatura|acad[eé]mic|ssrn|arxiv|literature"),
    ("busqueda_ciega", r"grilla|barrido|autopilot|discovery|f[aá]brica|fabrica|espiral|builder|mini_builder|motor|canasta_amplia|zoo|scan|generador|sweep|grid"),
    ("observacion_nico", r"\bnico\b|visor|chart"),
]


def fuente(texto: str, origen: str | None) -> str:
    t = texto.lower()
    for nom, rx in FUENTES:
        if re.search(rx, t): return nom
    if (origen or "").lower().startswith("nico"): return "observacion_nico"
    return "hipotesis_agente"


def main() -> int:
    fac = [json.loads(l) for l in (ROOT / "docs/research/FACTORES.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    tab = collections.defaultdict(collections.Counter)
    for r in fac:
        txt = " ".join(str(r.get(k, "")) for k in ("id", "factor", "donde", "evidencia", "origen", "fuente", "familia"))
        tab[fuente(txt, r.get("origen"))][r["estado"]] += 1
    reg = [json.loads(l) for l in (ROOT / "docs/research/TRIAL_REGISTRY_GLOBAL.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    pr = collections.Counter(); camp = collections.Counter()
    for r in reg:
        f = fuente(f"{r['campaign_id']} {r['family_id']} {r.get('note', '')}", None); pr[f] += int(r["n_trials"]); camp[f] += 1
    filas = []
    for f in sorted(set(tab) | set(pr)):
        c = tab[f]; a, p, x = c["EN_SEGUIMIENTO"], c["PISTA_VIVA"], c["NO_REPETIR"]; den = a + p + x
        filas.append(dict(fuente=f, campanas=camp[f], pruebas=pr[f], factores_hipotesis=den, aciertos=a, pistas=p, fallos=x,
                          tasa_acierto=round(a / den, 3) if den else None, tasa_acierto_o_pista=round((a + p) / den, 3) if den else None,
                          aciertos_por_1000_pruebas=round(1000 * a / pr[f], 2) if pr[f] else None))
    res = dict(definiciones=dict(acierto="EN_SEGUIMIENTO", pista="PISTA_VIVA", fallo="NO_REPETIR", reglas=FUENTES), filas=filas,
               nota="0 edges promovidos en el proyecto: 'acierto' = sobrevivió réplica, no edge confirmado.")
    (OUT / "TASA_BASE.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    for r in filas: print(r)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
