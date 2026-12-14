#!/usr/bin/env python3
"""Contador GLOBAL de pruebas del proyecto (revisión 2026-10-04): consolida los registros por familia en un único
`docs/research/TRIAL_REGISTRY_GLOBAL.jsonl` encadenado (TrialRegistry). Idempotente: volver a correrlo no duplica.
Toda campaña nueva debe registrarse también acá (discovery_scan usa este archivo por defecto si no se pasa --registry).

    python tools/registro_global.py consolidar # consolida (sin argumentos sólo muestra la ayuda: K63, 2026-11-27)
    python tools/registro_global.py --total    # imprime el total de pruebas del proyecto
    python tools/registro_global.py --total --proyecto   # + las pruebas que agregan las otras ramas abiertas (PR hacia foundation)
    python tools/registro_global.py preregistrado <campaña> <FAMILIA> <n_pruebas> <PREREGISTRO.md>
        # la ÚNICA forma de contar una campaña fuera de la maquinaria estándar (K32): valida el pre-registro antes de registrar

Ramas abiertas (2026-12-11): ese día seis ramas trabajaron en paralelo y cada una sumaba sólo sus pruebas; la subasta del Tesoro
quedó contada en dos familias de dos ramas. `vista_proyecto()` suma, sin escribir nada, las filas que las ramas abiertas agregan a
este registro y que la rama propia todavía no tiene (una vez por campaña). `preregistrado` la imprime al contar. El archivo sigue
siendo el de la rama: las filas ajenas entran cuando su rama se integra, así no se cuentan dos veces.
"""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from edgelab.funnel.multiplicity import TrialRegistry  # noqa: E402

GLOBAL = REPO / "docs" / "research" / "TRIAL_REGISTRY_GLOBAL.jsonl"


PREFIJOS_MAQUINARIA = ("embudo/", "banco/", "analizador/", "analizador_embudo/", "atras/", "autopilot/", "cartera_forward/", "sqx/",
                       "discovery_", "variante_tau/")          # registran ellas mismas, con su propio preflight (embudo, banco, autopilot…)


def preregistrado(campania, familia, n, prereg):
    from edgelab.research.preflight import validar_preregistro
    if (mal := validar_preregistro(prereg)): raise SystemExit(f"no se cuenta {campania}: " + "; ".join(mal))
    nuevo = TrialRegistry(GLOBAL).ensure(campania, familia, int(n), str(prereg)); print("registrada" if nuevo else "ya estaba", campania, n)
    print(linea_proyecto(vista_proyecto()))


RUTA_REL = "docs/research/TRIAL_REGISTRY_GLOBAL.jsonl"


def _filas(texto: str) -> list:
    out = []
    for l in texto.splitlines():
        try: out.append(json.loads(l)) if l.strip() else None
        except ValueError: pass
    return out


def _gh(ruta: str, crudo: bool = False):
    if not shutil.which("gh"): raise RuntimeError("sin gh")
    r = subprocess.run(["gh", "api", ruta] + (["-H", "Accept: application/vnd.github.raw"] if crudo else []),
                       capture_output=True, text=True, timeout=30, encoding="utf-8")
    if r.returncode: raise RuntimeError(r.stderr.strip()[:120])
    return r.stdout if crudo else json.loads(r.stdout)


def fuente_gh(base: str = "foundation/f0b-compatibility-probe") -> list:
    """Registro global de cada PR abierto hacia `base`, leído en la punta de su rama: [{pr, rama, filas}]. Sólo lee."""
    r = subprocess.run(["git", "remote", "get-url", "origin"], cwd=REPO, capture_output=True, text=True)
    m = re.search(r"github\.com[:/]([^/]+/[^/.\s]+)", r.stdout); repo = m.group(1) if m else "Nicodelcampo/EdgeLab"
    out = []
    for pr in _gh(f"repos/{repo}/pulls?state=open&base={base}&per_page=100"):
        try: texto = _gh(f"repos/{repo}/contents/{RUTA_REL}?ref={pr['head']['sha']}", crudo=True)
        except RuntimeError: continue                      # la rama no tiene el archivo
        out.append({"pr": pr["number"], "rama": pr["head"]["ref"], "filas": _filas(texto)})
    return out


def vista_proyecto(fuente=None, registro: Path | None = None) -> dict:
    """Multiplicidad del proyecto: la rama propia más las campañas que sólo existen en otras ramas abiertas (cada campaña una vez,
    la primera rama que la trae). No escribe. Sin red o sin gh devuelve la de la rama con `ramas_consultadas=False` y el motivo."""
    locales = _filas((registro or GLOBAL).read_text(encoding="utf-8"))
    vistas = {r["campaign_id"] for r in locales}
    base = dict(campanias=len(vistas), pruebas=sum(int(r["n_trials"]) for r in locales))
    try: prs = (fuente or fuente_gh)()
    except Exception as e:
        return dict(rama_propia=base, ramas=[], ramas_consultadas=False, motivo=str(e)[:120],
                    pruebas_proyecto=base["pruebas"], campanias_proyecto=base["campanias"])
    ramas = []
    for pr in prs:
        nuevas = []
        for r in pr["filas"]:
            if r.get("campaign_id") in vistas: continue
            vistas.add(r["campaign_id"]); nuevas.append(r)
        if nuevas:
            ramas.append(dict(pr=pr["pr"], rama=pr["rama"], campanias=len(nuevas), pruebas=sum(int(r["n_trials"]) for r in nuevas),
                              familias=sorted({r["family_id"] for r in nuevas}), notas=[r.get("note", "") for r in nuevas]))
    extra = sum(r["pruebas"] for r in ramas)
    return dict(rama_propia=base, ramas=ramas, ramas_consultadas=True,
                pruebas_proyecto=base["pruebas"] + extra, campanias_proyecto=base["campanias"] + sum(r["campanias"] for r in ramas))


def linea_proyecto(v: dict) -> str:
    if not v["ramas_consultadas"]:
        return f"proyecto: {v['pruebas_proyecto']} pruebas sólo de esta rama (otras ramas sin consultar: {v['motivo']})"
    otras = ", ".join(f"PR {r['pr']} +{r['pruebas']} ({', '.join(r['familias'][:4])})" for r in v["ramas"]) or "ninguna suma"
    return f"proyecto: {v['pruebas_proyecto']} pruebas en {v['campanias_proyecto']} campañas (esta rama {v['rama_propia']['pruebas']}; otras ramas abiertas: {otras})"


def shard(campania, familia, n, prereg):
    from edgelab.sdk.gobernanza import escribir_trial_shard
    s = escribir_trial_shard(campania, familia, int(n), prereg, REPO)
    print("shard escrito", s.relative_to(REPO).as_posix(), campania, n)


def exigir_contada(prereg) -> None:
    """K51 (2026-11-19): una corrida ad hoc arrancó aunque `preregistrado` se había negado a contarla (la cadena de comandos siguió).
    Toda herramienta que mide desenlaces llama a esto antes de leer datos: se niega si el pre-registro no figura en el registro global
    ni en `trial_shard.json` dentro de la carpeta del pre-registro."""
    p = Path(prereg).resolve().relative_to(REPO).as_posix() if Path(prereg).is_absolute() else Path(prereg).as_posix()
    for l in GLOBAL.read_text(encoding="utf-8").splitlines():
        if l.strip() and json.loads(l).get("note") == p: return
    shard_p = (REPO / p).parent / "trial_shard.json"
    if shard_p.exists():
        d = json.loads(shard_p.read_text(encoding="utf-8"))
        if d.get("note") == p and int(d.get("n_trials", 0)) > 0:
            return
    raise SystemExit(f"K51: {p} no está contado en TRIAL_REGISTRY_GLOBAL.jsonl ni trial_shard.json (python tools/registro_global.py preregistrado …); no se corre")


def main():
    if sys.argv[1:2] == ["preregistrado"]: return preregistrado(*sys.argv[2:6])
    if sys.argv[1:2] == ["shard"]: return shard(*sys.argv[2:6])
    if not ({"consolidar", "--total"} & set(sys.argv[1:])):
        # K63: correrlo sin argumentos (pensando en `preregistrado`) consolidaba y reescribía el registro global sin querer.
        print(__doc__)
        raise SystemExit(2)
    g = TrialRegistry(GLOBAL)
    if "--proyecto" in sys.argv:
        v = vista_proyecto(); print(json.dumps(v, ensure_ascii=False)); print(linea_proyecto(v)); return
    if "--total" not in sys.argv:
        for f in sorted((REPO / "docs" / "research").glob("*/trial_registry.jsonl")):
            for line in f.read_text().splitlines():
                if line.strip():
                    r = json.loads(line)
                    g.ensure(f"{f.parent.name}/{r['campaign_id']}", r["family_id"], int(r["n_trials"]), r.get("note", ""))
        for f in sorted((REPO / "docs" / "research").glob("*/trial_shard.json")):
            r = json.loads(f.read_text(encoding="utf-8"))
            g.ensure(r["campaign_id"], r["family_id"], int(r["n_trials"]), r.get("note", ""))
    print(json.dumps(dict(campanias=g.n_campaigns(), pruebas_totales=g.total(), archivo=str(GLOBAL.relative_to(REPO)))))


if __name__ == "__main__":
    main()
