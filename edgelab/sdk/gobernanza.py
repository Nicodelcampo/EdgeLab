"""Helpers de gobernanza: generación y validación de pre-registros, registro y aperturas A6."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from typing import Any

from edgelab.research import holdout_ventanas as HV
from edgelab.research.preflight import north_star_sha256, validar_preregistro

ROOT = Path(__file__).resolve().parents[2]


def plantilla_preregistro(
    *,
    titulo: str,
    fecha: str,
    etapa: str,
    antecedentes: str,
    potencia_previa: str,
    justificacion_economica: str,
    como_refutarse: str,
    pregunta_1: str,
    pregunta_2: str,
    frecuencia: str,
    diagnostico_mecanismo: str = "no aplica — hipótesis prespecificada sin búsqueda de grilla",
    k68: str = "excluye — saltos de empalme roll_nt8 excluidos en futuros NT8",
    cambio_respecto_falla: str = "primera prueba o separación estricta respecto a descartes previos",
    root: Path | None = None,
) -> str:
    """Construye un PREREGISTRO.md completo conforme a validar_preregistro()."""
    base = Path(root) if root is not None else ROOT
    ns_hash = north_star_sha256(base)
    return "\n".join([
        f"# Pre-registro: {titulo}",
        "",
        "Estado: PRE-REGISTRO",
        f"Fecha: {fecha}",
        f"Etapa del embudo: {etapa}",
        f"North Star sha256: `{ns_hash}`",
        "",
        "Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición A5 sin tocar TERMINAL; §3 costos canónicos `edgelab.costos`; §4/#11 lectura en dos preguntas y causalidad K61/K68).",
        f"Antecedentes: {antecedentes}",
        f"Cambio respecto a falla previa: {cambio_respecto_falla}",
        f"Potencia previa: {potencia_previa}",
        "",
        "## Justificación económica y cómo podría refutarse",
        "",
        f"- **Justificación económica:** {justificacion_economica}",
        f"- **Cómo podría refutarse:** {como_refutarse}",
        "",
        f"K68: {k68}",
        f"Diagnóstico de mecanismo: {diagnostico_mecanismo}",
        f"Pregunta 1: {pregunta_1}",
        f"Pregunta 2: {pregunta_2}",
        f"Frecuencia: {frecuencia}",
        "",
    ])


def verificar_preregistro(path: str | Path, exigir_commit: bool = True, root: Path | None = None) -> list[str]:
    base = Path(root) if root is not None else ROOT
    return validar_preregistro(path, base, exigir_commit=exigir_commit)


def registrar_apertura_segura(
    familia: str,
    cid: str,
    desde_aaaammdd: int,
    n_fijo: int,
    *,
    efecto_desc: float,
    fuente_efecto: str,
    sd_op: float = 1.0,
    informativa: bool = True,
) -> dict[str, Any]:
    """Verifica que no exista apertura previa de la familia y registra A6-2."""
    vigentes = HV.aperturas_vigentes(familia)
    if vigentes:
        raise RuntimeError(f"{familia} ya tiene apertura vigente: {vigentes}")
    plan = HV.plan_potencia("fijo", efecto=efecto_desc, sd_op=sd_op, n=n_fijo, fuente_efecto=fuente_efecto, alfa=0.05)
    return HV.registrar_apertura_a6(familia, cid, desde_aaaammdd, n_fijo, plan=plan, informativa=informativa)


def escribir_trial_shard(
    campania: str,
    familia: str,
    n_pruebas: int,
    preregistro: str | Path,
    root: Path | None = None,
) -> Path:
    """Escribe un shard local en la carpeta del pre-registro evitando conflictos en TRIAL_REGISTRY_GLOBAL.jsonl."""
    base = Path(root) if root is not None else ROOT
    p = Path(preregistro)
    if not p.is_absolute():
        p = base / p
    errs = validar_preregistro(p, base, exigir_commit=True)
    if errs:
        raise SystemExit("Pre-registro inválido para shard: " + "; ".join(errs))
    rel = p.resolve().relative_to(base.resolve()).as_posix()
    shard = p.parent / "trial_shard.json"
    shard.write_text(json.dumps({
        "campaign_id": campania,
        "family_id": familia,
        "n_trials": int(n_pruebas),
        "note": rel,
    }, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return shard


def bloquear_campana(campania: str, familia: str, n_pruebas: int, prereg_rel: str, shard: bool = False, root: Path | None = None) -> str:
    """Valida el pre-registro, hace commit aislado y lo registra en global o shard."""
    base = Path(root) if root is not None else ROOT
    errs = validar_preregistro(base / prereg_rel, base, exigir_commit=False)
    texto = (base / prereg_rel).read_text(encoding="utf-8").lower()
    errs += [f"quedó sin llenar: «{m}»" for m in ("por completar", "declarar ops/mes esperadas") if m in texto]   # texto de la plantilla de nueva-campana
    if errs:
        raise SystemExit("PREREGISTRO inválido: " + "; ".join(errs))
    subprocess.run(["git", "add", prereg_rel], cwd=base, check=True)
    if subprocess.run(["git", "diff", "--cached", "--quiet", "--", prereg_rel], cwd=base).returncode:   # ya commiteado: sólo falta contarlo
        subprocess.run(["git", "commit", "-m", f"research: preregistrar {campania} ({familia})", "--", prereg_rel], cwd=base, check=True)
    if shard:
        s = escribir_trial_shard(campania, familia, n_pruebas, prereg_rel, base)
        return str(s.relative_to(base).as_posix())
    subprocess.run([sys.executable, "tools/registro_global.py", "preregistrado", campania, familia, str(n_pruebas), prereg_rel], cwd=base, check=True)
    if (base / "tools/contexto_vivo.py").exists():   # contar una campaña cambia ESTADO_VIVO y la puerta se niega si quedó viejo
        subprocess.run([sys.executable, "tools/contexto_vivo.py", "--write"], cwd=base, check=True)
    return "TRIAL_REGISTRY_GLOBAL.jsonl"
