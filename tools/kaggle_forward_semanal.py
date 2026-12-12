#!/usr/bin/env python3
"""FORWARD SEMANAL EN KAGGLE: ingesta diaria sellada + e-proceso, sin la PC de Nico (2026-12-11).

Es el runner pre-registrado de `docs/research/forward_eproceso_20261211/PREREGISTRO.md` corriendo en un notebook PRIVADO DE NICO, que él
lanza con «Save version» desde el navegador. Lee y escribe el TERMINAL (días ≥ 2026-10-01), así que:
- no lo lanza ningún agente: los puentes de Kaggle lo bloquean a propósito y así tiene que seguir;
- sólo imprime conteos, fechas y estados del e-proceso; nunca precios ni retornos diarios.

Qué hace, en orden:
1. Toma la credencial de Kaggle de los secretos del notebook (KAGGLE_USERNAME, KAGGLE_KEY).
2. Enlaza los datos de desarrollo (dataset adjunto `edgelab-desarrollo-forward`, ver `tools/kaggle_forward_desarrollo.py`).
3. Baja la ÚLTIMA versión del dataset privado `<usuario>/edgelab-diario-sellado` por la API (no la versión adjunta, que puede ser vieja;
   con una vieja se reconstruirían días ya guardados). Si no existe, arranca de cero desde el ancla 2026-09-30.
4. `forward_diario_sellado.diario`: agrega los días cerrados que faltan, sin reescribir ninguno.
5. Verifica que cada fila que ya estaba siga idéntica y publica una versión nueva del dataset del diario.
6. Si hay cartera débil congelada, baja la última versión de los ticks de NT8 (`<usuario>/edgelab-holdout-sellado`) de sus contratos.
7. `forward_eproceso.correr(<último día>)` y deja `FORWARD_<AAAAMMDD>.json` en /kaggle/working/salida/ para commitear.

Notebook (Python, script, privado, con internet; adjunto sólo `edgelab-desarrollo-forward`; secretos KAGGLE_USERNAME y KAGGLE_KEY):
  !git clone -q --depth 50 -b claude/forward-eproceso-motor-20270101 https://github.com/Nicodelcampo/EdgeLab /kaggle/working/EdgeLab
  !cd /kaggle/working/EdgeLab && python tools/kaggle_forward_semanal.py
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT, ROOT / "tools"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import forward_diario_sellado as FD  # noqa: E402
import kaggle_forward_desarrollo as KD  # noqa: E402

SLUG = "edgelab-diario-sellado"
TRABAJO = KD.TRABAJO
SELLO = ("Dataset SELLADO del forward (2026-12-11). Diarios de ETF, FX y tasas desde el cierre ancla 2026-09-30; TERMINAL desde 2026-10-01.\n"
         "Append-only: lo escribe sólo tools/kaggle_forward_semanal.py. Ningún agente lo lee; sólo el runner pre-registrado.\n")


def credenciales() -> str:
    if not (os.environ.get("KAGGLE_USERNAME") and os.environ.get("KAGGLE_KEY")):
        try:
            from kaggle_secrets import UserSecretsClient  # sólo existe dentro de Kaggle
            s = UserSecretsClient()
            os.environ["KAGGLE_USERNAME"] = s.get_secret("KAGGLE_USERNAME")
            os.environ["KAGGLE_KEY"] = s.get_secret("KAGGLE_KEY")
        except Exception:
            raise SystemExit("faltan los secretos KAGGLE_USERNAME y KAGGLE_KEY del notebook (Add-ons → Secrets)") from None
    return os.environ["KAGGLE_USERNAME"]


def _kaggle(*args: str, check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(["kaggle", *args], check=check, capture_output=True, text=True)


def bajar_diario(usuario: str, espejo: Path) -> bool:
    """Última versión del dataset del diario → <espejo>/diario. False si el dataset todavía no existe."""
    tmp = TRABAJO / "diario_bajado"
    shutil.rmtree(tmp, ignore_errors=True)
    r = _kaggle("datasets", "download", f"{usuario}/{SLUG}", "-p", str(tmp), "--unzip", check=False)
    if r.returncode != 0:
        if "404" in (r.stdout + r.stderr) or "not found" in (r.stdout + r.stderr).lower():
            return False
        raise SystemExit(f"no se pudo bajar {usuario}/{SLUG}: {(r.stderr or r.stdout)[-300:]}")
    dest = espejo / FD.CARPETA
    dest.mkdir(parents=True, exist_ok=True)
    for f in tmp.iterdir():
        if f.suffix in (".parquet", ".jsonl"):
            shutil.copy2(f, dest / f.name)
    return True


TICKS = "edgelab-holdout-sellado"         # = nt8_sellado_diario.DATASET: ticks diarios del registrador de NT8 (TERMINAL)


def bajar_ticks(usuario: str, espejo: Path, simbolos) -> dict[str, int]:
    """Última versión de los ticks de NT8 de `simbolos` → <espejo>/ticks_nt8 (cartera débil del forward). Baja archivo por archivo
    (`<SIM>_<yyyymmdd>_ticks.parquet`) y, si la lista falla, el dataset entero. Devuelve cuántos archivos hay por símbolo; no abre
    ninguno."""
    import csv
    import io
    import re
    import forward_eproceso as FE
    ds = f"{usuario}/{TICKS}"
    dest = espejo / FE.CARPETA_TICKS
    shutil.rmtree(dest, ignore_errors=True)
    dest.mkdir(parents=True)
    pat = re.compile(r"^(%s)_(\d{8})_ticks\.parquet$" % "|".join(map(re.escape, simbolos)))
    nombres, token = [], None
    while True:
        r = _kaggle("datasets", "files", ds, "--csv", "--page-size", "1000", *(["--page-token", token] if token else []), check=False)
        if r.returncode != 0:
            nombres = None
            break
        txt = r.stdout
        filas = [f for f in csv.reader(io.StringIO(txt[txt.find("name"):] if "name" in txt else txt))][1:]
        nombres += [f[0] for f in filas if f and pat.match(Path(f[0]).name)]
        m = re.search(r"Next Page Token = (\S+)", r.stdout + r.stderr)
        if not m:
            break
        token = m.group(1)
    if nombres:
        for n in nombres:
            _kaggle("datasets", "download", ds, "-f", n, "-p", str(dest), "--unzip")
    else:
        tmp = TRABAJO / "ticks_bajados"
        shutil.rmtree(tmp, ignore_errors=True)
        r = _kaggle("datasets", "download", ds, "-p", str(tmp), "--unzip", check=False)
        if r.returncode != 0:
            print(f"ticks de NT8: no se pudo bajar {ds} ({(r.stderr or r.stdout)[-200:]}); la cartera débil sale como ERROR_DATOS")
            return {}
        for f in tmp.rglob("*_ticks.parquet"):
            if pat.match(f.name):
                shutil.copy2(f, dest / f.name)
        shutil.rmtree(tmp, ignore_errors=True)
    n = {s: len(list(dest.rglob(f"{s}_*_ticks.parquet"))) for s in simbolos}
    print("ticks de NT8 bajados (archivos por contrato):", n)
    return n


def foto(espejo: Path) -> dict[str, pd.DataFrame]:
    return {p.stem: pd.read_parquet(p) for p in sorted((espejo / FD.CARPETA).glob("*.parquet"))}


def verificar_append_only(antes: dict[str, pd.DataFrame], despues: dict[str, pd.DataFrame]) -> None:
    for sym, viejo in antes.items():
        nuevo = despues.get(sym)
        if nuevo is None:
            raise SystemExit(f"{sym}: desapareció del diario")
        cab = nuevo[nuevo["fecha"].isin(viejo["fecha"])].sort_values("fecha").reset_index(drop=True)
        if not cab.equals(viejo.sort_values("fecha").reset_index(drop=True)):
            raise SystemExit(f"{sym}: cambió una fila ya guardada; no se publica nada")


def publicar(usuario: str, espejo: Path, existe: bool, hasta: int) -> None:
    pub = TRABAJO / "diario_publicar"
    shutil.rmtree(pub, ignore_errors=True)
    pub.mkdir(parents=True)
    for f in (espejo / FD.CARPETA).iterdir():
        if f.suffix in (".parquet", ".jsonl"):
            shutil.copy2(f, pub / f.name)
    (pub / "SELLADO.txt").write_text(SELLO, encoding="utf-8")
    (pub / "dataset-metadata.json").write_text(json.dumps(dict(title="edgelab diario sellado", id=f"{usuario}/{SLUG}",
                                                               licenses=[dict(name="other")])), encoding="utf-8")
    if existe:
        _kaggle("datasets", "version", "-p", str(pub), "-m", f"diario hasta {hasta}")
    else:
        _kaggle("datasets", "create", "-p", str(pub))          # privado por defecto
    print(f"publicado {usuario}/{SLUG}: {len(list(pub.glob('*.parquet')))} símbolos, hasta {hasta}")


def ultimo_dia(espejo: Path) -> int:
    d = pd.read_parquet(espejo / FD.CARPETA / "SPY.parquet", columns=["fecha"])
    return int(d["fecha"].max())


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--sin-publicar", action="store_true", help="no sube la versión nueva del diario (prueba)")
    x = ap.parse_args(argv)
    usuario = credenciales()
    print("datos de desarrollo enlazados:", ", ".join(KD.enlazar(KD.encontrar_datos())))
    espejo = TRABAJO / "espejo"
    shutil.rmtree(espejo, ignore_errors=True)
    espejo.mkdir(parents=True)
    (espejo / "SELLADO.txt").write_text(SELLO, encoding="utf-8")
    existe = bajar_diario(usuario, espejo)
    antes = foto(espejo)
    print(f"diario previo: {'sí' if existe else 'no (primera corrida)'}, {len(antes)} símbolos")
    FD.diario(espejo)
    despues = foto(espejo)
    verificar_append_only(antes, despues)
    hasta = ultimo_dia(espejo)
    if not x.sin_publicar:
        publicar(usuario, espejo, existe, hasta)
    import forward_eproceso as FE
    if FE.CARTERA_DEBIL.exists():
        from edgelab.generador_prior.forward_cartera_r2 import SIMBOLOS_FORWARD
        bajar_ticks(usuario, espejo, SIMBOLOS_FORWARD)
    FE.correr(hasta, espejo)                     # imprime estados y e-valores, nunca precios
    out = FE.DIR / f"FORWARD_{hasta}.json"
    if out.exists():
        print("salida para commitear:", KD._guardar(out))


if __name__ == "__main__":
    main()
