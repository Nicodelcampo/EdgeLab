"""K68/K70/K71/K72: todo lector del M1 de NT8 sin ajuste de roll declara, en una línea `K68: <modo> — <motivo>`, cómo lo trata:

- `ajusta`: ajusta el empalme (`edgelab.metasimu.roll_nt8`, `ajuste_roll`, `datos_fut.barras_futuro`); el archivo tiene que llamarlo.
- `intrasesión`: ninguna tenencia cruza la reapertura de las 18:00 ET (el empalme cae a las 22:00–23:00 ET dentro de la sesión).
- `excluye`: saca las series CME sin ajustar del cálculo.
- `delega`: sólo las bibliotecas de `DELEGAN`, cuyos consumidores la búsqueda también ve y deben declarar lo suyo.

La lectura indirecta cuenta (K71: `m1_largo.cargar`; K72, 2026-12-09: `datos_v2.load_or_build_bars_v2` y `m1_intradia.leer_m1nt8`, nueve
lectores que la búsqueda del nombre del archivo no veía). Los lectores anteriores sin revisar son una lista cerrada
(config/lectores_nonadj_sin_revisar.json): sus resultados de varios días no se citan y `preflight.validar_preregistro` rechaza un
pre-registro que los nombre como corredor."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PATRON = re.compile(r"M1_nonadj_utc|from m1_largo import cargar|m1_largo\.cargar\(|load_or_build_bars_v2|leer_m1nt8\(")
DECLARACION = re.compile(r"K68:\s*(ajusta|intrasesi[oó]n|excluye|delega)\b", re.I)
AJUSTE = re.compile(r"roll_nt8|ajuste_roll|barras_futuro|detectar_rolls|ajustar\(")
DELEGAN = {"edgelab/metasimu/datos_v2.py", "edgelab/research/m1_intradia.py"}
# Archivos sellados o empaquetados por huella (agregarles la línea cambiaría el sello): revisados acá, con el texto que lo prueba.
DECLARADOS_AFUERA = {
    "edgelab/discovery/forma_m1.py": "isin(rolls)",                 # excluye: quita las sesiones de saltos_por_empalme
    "tools/evaluador/kaggle.py": "lanzamiento.py",                  # sólo ubica la carpeta de datos para el evaluador congelado
    "tools/frontera/empaquetar.py": "edgelab/discovery/forma_m1.py",  # sólo ubica la carpeta; los datos los lee forma_m1
}
TOPE_LISTA = 74   # 65 + 9 lectores indirectos de K72; no crece


def _lectores():
    fs = [p for p in list(ROOT.glob("edgelab/**/*.py")) + list(ROOT.glob("tools/**/*.py")) if "__pycache__" not in str(p)]
    out = {}
    for p in fs:
        t = p.read_text(encoding="utf-8", errors="ignore")
        if PATRON.search(t):
            out[p.relative_to(ROOT).as_posix()] = t
    return out


def _viejos():
    return set(json.loads((ROOT / "config/lectores_nonadj_sin_revisar.json").read_text(encoding="utf-8")))


def test_lectores_declaran_k68_estricto():
    viejos, mal = _viejos(), []
    for f, t in sorted(_lectores().items()):
        if f in viejos:
            continue
        if f in DECLARADOS_AFUERA:
            if DECLARADOS_AFUERA[f] not in t: mal.append(f"{f}: cambió lo que justificaba su K68; revisarlo de nuevo")
            continue
        m = DECLARACION.search(t)
        if not m:
            mal.append(f"{f}: falta «K68: ajusta|intrasesión|excluye|delega — motivo»")
        elif m.group(1).lower() == "ajusta" and not AJUSTE.search(t):
            mal.append(f"{f}: declara «ajusta» pero no llama a roll_nt8 / ajuste_roll / barras_futuro")
        elif m.group(1).lower() == "delega" and f not in DELEGAN:
            mal.append(f"{f}: «delega» sólo vale para las bibliotecas {sorted(DELEGAN)}")
    assert not mal, "K68 (roll de NT8):\n" + "\n".join(mal)


def test_lista_cerrada():
    viejos = _viejos()
    assert len(viejos) <= TOPE_LISTA, "la lista de lectores sin revisar no crece"
    revisados = sorted(f for f in viejos if (ROOT / f).exists() and DECLARACION.search((ROOT / f).read_text(encoding="utf-8", errors="ignore")))
    assert not revisados, "ya declaran K68: sacarlos de config/lectores_nonadj_sin_revisar.json:\n" + "\n".join(revisados)


def test_preflight_rechaza_corredor_sin_revisar(tmp_path):
    from edgelab.research.preflight import errores_k68_preregistro
    viejo = sorted(_viejos())[0]
    assert errores_k68_preregistro(f"Corredor: `{viejo}`\n", ROOT)
    assert not errores_k68_preregistro("Corredor: `tools/pre_fomc_holdout_a6.py`\n", ROOT)
