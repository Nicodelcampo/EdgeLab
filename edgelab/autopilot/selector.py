"""Selección de la próxima corrida: Thompson sampling Beta-Bernoulli por (familia, grupo), ajustado por costo, con piso de exploración y sin repetir specs.
«Acierto» = la corrida terminó con un hallazgo que sobrevivió a su regla de decisión PRE-REGISTRADA (analyze.hit). La selección usa solo el historial de aciertos,
no resultados de pruebas futuras; cada corrida elegida sigue pagando su multiplicidad (contador global + alpha-investing), así que priorizar no regala significancia."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np


def cargar_priors_factores(root: Path | None = None, base_prior: tuple[float, float] = (1.0, 4.0)) -> dict[str, tuple[float, float]]:
    """Construye priors Beta `(a, b)` suaves por etiqueta/familia desde `docs/research/FACTORES.jsonl`."""
    base = Path(root) if root is not None else Path(__file__).resolve().parents[2]
    fp = base / "docs" / "research" / "FACTORES.jsonl"
    if not fp.exists():
        return {}
    raw = [json.loads(l) for l in fp.read_text(encoding="utf-8", errors="replace").splitlines() if l.strip()]
    reemplazados = {str(r.get("reemplaza")) for r in raw if r.get("reemplaza")}
    activos = [r for r in raw if str(r.get("id")) not in reemplazados]

    conteo: dict[str, list[float]] = {}
    for e in activos:
        est = str(e.get("estado") or "")
        donde = str(e.get("donde") or "").split()[0].strip(",;()").upper()
        fid_pref = str(e.get("id") or "").split("-")[1].upper() if "-" in str(e.get("id") or "") else ""
        claves = {k for k in (donde, fid_pref) if k and len(k) >= 2}
        for k in claves:
            acc = conteo.setdefault(k, [0.0, 0.0])
            if est in ("PISTA_VIVA", "PALANCA_DE_DISENO", "EN_SEGUIMIENTO"):
                acc[0] += 0.25
            elif est == "NO_REPETIR":
                acc[1] += 0.50

    a0, b0 = float(base_prior[0]), float(base_prior[1])
    return {k: (a0 + v[0], b0 + v[1]) for k, v in conteo.items()}


def rank(
    candidates: list,
    outcomes: list,
    ledger,
    seed: int,
    explore_floor: float = 0.15,
    prior: tuple[float, float] = (1.0, 4.0),
    family_priors: dict[str, tuple[float, float]] | None = None,
) -> list:
    """candidates: RunSpec. outcomes: [(family, group, hit)]. Devuelve [(score, spec, razón)] de mayor a menor. Determinista dado `seed` (queda registrado)."""
    rng = np.random.default_rng(seed); tally = {}
    for fam, grp, hit in outcomes:
        h, n = tally.get((fam, grp), (0, 0)); tally[(fam, grp)] = (h + hit, n + 1)
    out = []
    for c in candidates:
        if ledger.seen(c.spec_hash(), c.run_id if hasattr(c, "run_id") else None): continue                       # nunca repetir lo ya corrido
        h, n = tally.get((c.family, c.group), (0, 0))
        a_p, b_p = (family_priors or {}).get(str(c.family).upper(), prior)
        draw = rng.beta(a_p + h, b_p + n - h)
        explore = n == 0 and rng.random() < explore_floor            # grupos nunca probados reciben una chance mínima
        score = (max(draw, 0.5) if explore else draw) / np.sqrt(max(c.est_seconds, 60) / 600.0)
        out.append((float(score), c, f"{h}/{n} aciertos previos; sorteo {draw:.3f}" + ("; exploración" if explore else "")))
    return sorted(out, key=lambda x: -x[0])
