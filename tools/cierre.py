#!/usr/bin/env python3
"""Cierre de un turno de trabajo en UN comando (AUTOMATIZACION_PROCESOS_20261111 C3): regenera todos los archivos generados y
corre los tests que los vigilan, para que ningún commit deje el CI rojo por un índice viejo (pasó dos veces el 2026-11-11).
  python tools/cierre.py            # regenera y prueba; sale 1 si algo falla
  python tools/cierre.py --rapido   # sólo regenera
Además de la lista fija corre las pruebas de cualquier carpeta que importan un módulo cambiado y todavía no subido (2026-12-28: una guarda nueva
en `edgelab/sdk/en_cuenta.py` rompió `tests/propfirm/`, que no estaba en la lista, y se vio recién en el CI).
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGENERAR = json.loads((ROOT / "config/indices.json").read_text(encoding="utf-8"))["generadores"]   # una sola lista (tools/indices.py)
TESTS = ["tests/test_existente.py", "tests/test_persistencia_contexto.py", "tests/test_holdout_a5.py", "tests/research/test_m1nt8.py", "tests/research/test_u1_zonas_grilla_sellado.py", "tests/test_verify_indices.py", "tests/research/test_factores.py", "tests/test_holdout_unico.py",
         "tests/test_dependencias_lock.py", "tests/test_parametros_por_defecto.py", "tests/test_cadena_accesible.py",
         "tests/test_auditoria_patrones.py",                       # auditoría de corridas 2026-11-16
         "tests/test_guardas_principiante_20261117.py",            # K27–K33: potencia, simuladores, pre-registros, contador, costos
         # K34 (2026-11-17): lo que se rompió sin que el cierre lo viera (kernels embebidos, costos, embudo, promoción, índice de docs)
         "tests/research/test_kernel_areas_al_dia.py", "tests/research/test_luximb_grilla.py::test_kernel_e0_al_dia", "tests/test_costos_canonicos.py",
         "tests/research/test_embudo_runners.py", "tests/test_autopilot_promocion.py", "tests/research/test_holdout_ventanas.py",
         "tests/foundation/test_product_registry.py", "tests/research/test_canastas_vigentes.py",
         "tests/research/test_lucid_canastas.py", "tests/research/test_vida_ventaja.py",
         "tests/test_frecuencia_obligatoria.py", "tests/test_diagnostico_obligatorio.py",
         "tests/test_indices.py", "tests/test_cierre_campana.py", "tests/test_estado_rama.py", "tests/propfirm/test_cuenta.py", "tests/test_grafo_integridad.py", "tests/test_preregistro_generado.py",
         "tests/test_current_md.py", "tests/test_regla_fija.py", "tests/autopilot/test_agentes.py",
         "tests/research/test_kaggle_ideas_baratas_dax.py::test_lotes_6_y_7_no_cambian", "tests/generador_prior/test_presupuesto.py"]   # frecuencia y diagnóstico (2026-12-08)

# Los hijos escriben en UTF-8 aunque la consola de Windows sea cp1252 (2026-12-16: un generador caía por una flecha y el cierre moría sin decir por qué).
SALIDA = dict(capture_output=True, text=True, encoding="utf-8", errors="replace", env={**os.environ, "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"})


def pruebas_de(cambiados: list[str], raiz: Path) -> list[str]:
    """Pruebas cambiadas, y las que importan directamente un módulo cambiado de `edgelab/` o `tools/`. Un script de estudio cambiado suma las pruebas que revisan todo `docs/research` (el 2026-12-28 una de ellas falló recién en el CI)."""
    mods = [Path(c).with_suffix("") for c in cambiados if c.endswith(".py") and c.startswith(("edgelab/", "tools/")) and not c.endswith("__init__.py")]
    q = [re.compile(rf"{re.escape('.'.join(m.parts))}\b|from {re.escape('.'.join(m.parts[:-1]))} import [^\n]*\b{re.escape(m.name)}\b" + (rf"|^\s*(import|from) {re.escape(m.name)}\b|{re.escape(m.name)}\.py" if m.parts[0] == "tools" else ""), re.M) for m in mods]
    estudios = {Path(c).parts[2] for c in cambiados if re.fullmatch(r"docs/research/[^/]+/.*\.py", c)}
    if estudios:
        q.append(re.compile(r"""docs/research/\*/\*\.py"""))
    elegidas = set()
    for p in (raiz / "tests").rglob("test_*.py"):
        ruta = p.relative_to(raiz).as_posix()
        if ruta in cambiados:
            elegidas.add(ruta)
        elif q:
            texto = p.read_text(encoding="utf-8", errors="ignore")
            if any(x.search(texto) for x in q):
                elegidas.add(ruta)
    # Los estudios tienen pruebas propias fuera de tests/, incluso para scripts importados localmente.
    for estudio in estudios:
        for p in (raiz / "docs/research" / estudio).rglob("test_*.py"):
            elegidas.add(p.relative_to(raiz).as_posix())
    return sorted(elegidas)


def sin_subir() -> list[str]:
    """Archivos distintos de lo que ya está en GitHub, con y sin commit."""
    g = lambda *a: subprocess.run(["git", *a], cwd=ROOT, **SALIDA).stdout.split("\n"); base = (g("merge-base", "HEAD", "@{upstream}")[0] or "HEAD"); return sorted({f for f in g("diff", "--name-only", base) + g("ls-files", "--others", "--exclude-standard") if f})


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    mal = 0
    for c in REGENERAR:
        r = subprocess.run([sys.executable, *c], cwd=ROOT, **SALIDA)
        print(("ok   " if not r.returncode else "FALLA"), " ".join(c)); mal += bool(r.returncode)
        if r.returncode: print((r.stdout + r.stderr)[-600:])
    if "--rapido" in sys.argv:          # explorando también se tocan scripts de estudio: sus guardas tardan segundos
        ch = [c for c in sin_subir() if re.fullmatch(r"docs/research/[^/]+/.*\.py", c)]; g = pruebas_de(ch, ROOT) if ch else []
        if g: r = subprocess.run([sys.executable, "-m", "pytest", *g, "-q", "-p", "no:cacheprovider"], cwd=ROOT, **SALIDA); print("guardas de los estudios:", (r.stdout.strip().splitlines() or ["sin salida"])[-1]); mal += bool(r.returncode); print(r.stdout[-900:] if r.returncode else "", end="")
    else:
        propias = [t for t in pruebas_de(sin_subir(), ROOT) if t not in TESTS]; p = subprocess.Popen([sys.executable, "-m", "pytest", *propias, "-q", "-p", "no:cacheprovider"], cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, **{k: v for k, v in SALIDA.items() if k != "capture_output"}) if propias else None
        r = subprocess.run([sys.executable, "-m", "pytest", *[t for t in TESTS if (ROOT / t.split("::")[0]).exists()], "-q", "-p", "no:cacheprovider"],
                           cwd=ROOT, **SALIDA)
        print(r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr[-600:]); mal += bool(r.returncode)
        if r.returncode: print(r.stdout[-2500:])
        if p:
            s = p.communicate()[0].strip(); print(f"pruebas de lo cambiado ({len(propias)} archivos): {s.splitlines()[-1] if s else 'sin salida'}"); mal += bool(p.returncode)
            if p.returncode: print(s[-2500:])
    st = subprocess.run(["git", "status", "--short"], cwd=ROOT, **SALIDA).stdout
    print("archivos cambiados:\n" + (st or "  (ninguno)"))
    return 1 if mal else 0


if __name__ == "__main__":
    sys.exit(main())
