#!/usr/bin/env python3
"""Paso «correr» de `a5_campana` cuando la tabla se calculó en Kaggle (`tools/tablas.py lanzar <modulo> M1NT8:<INST>:D0:D1`).

Arma `<carpeta>/OPS_DESC_REP.csv.gz` y `CORRIDA.json` con el MISMO formato que `a5_campana.correr`: una fila por operación con `inst`,
`ses`, `bloque` (A5) y las columnas de definiciones y de desenlace (`r_*`, `k_*`). Sólo DESC y REP: los módulos generados no calculan
HOLDOUT ni EMBARGO. Exige CALIBRACION.json commiteada (como `correr`) y una tabla de código vigente (K41).

  python tools/a5_desde_tabla.py <carpeta de campaña>
Después: `python tools/a5_campana.py desc <carpeta>` (y `rep` sólo con potencia, K49).
"""
import glob, json, sys
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "tools"))


def main(carpeta):
    import a5_campana as C
    from tablas import carpeta as carpeta_mod
    from edgelab.research.preflight import codigo_vigente
    from edgelab.research import a5 as A5, tablas as TB
    cfg = C._cfg(carpeta)
    if not C._commiteado(cfg["dir"] / "CALIBRACION.json"): raise SystemExit("CALIBRACION.json sin commitear: la corrida va después")
    nombre = TB.cargar(cfg["modulo"]).NOMBRE; partes, cnt = [], {}
    defs = list(cfg["definiciones"]) + sorted(set(cfg.get("control", {}).values()))
    for inst in cfg["instrumentos"]:
        fs = sorted(glob.glob(str(carpeta_mod(cfg["modulo"]) / "tablas" / f"TABLA_{nombre}_M1NT8-{inst}_*.csv.gz")))
        fs = [f for f in fs if "NO_VIGENTE" not in f]
        if not fs: raise SystemExit(f"falta la tabla M1NT8 de {inst} (tools/tablas.py traer {cfg['modulo']})")
        js = json.loads(Path(fs[-1].replace(".csv.gz", ".json")).read_text(encoding="utf-8"))
        viejo = codigo_vigente(js, ROOT)
        if viejo: raise SystemExit(f"tabla de código NO vigente ({viejo[:3]}): relanzar")
        T = pd.read_csv(fs[-1])
        if "ses" not in T: raise SystemExit(f"la tabla no trae `ses`: columnas {list(T.columns)[:20]}")
        T["inst"] = inst; T["bloque"] = A5.bloques(T.ses.to_numpy())
        if T.bloque.isin(["HOLDOUT", "EMBARGO", "TERMINAL"]).any(): raise SystemExit("la tabla trae sesiones fuera de DESC/REP: el módulo no filtró")
        cnt[inst] = {b: {d: int(T.loc[T.bloque == b, d].astype(bool).sum()) for d in defs if d in T} for b in ("DESC", "REP")}
        partes.append(T)
    O = pd.concat(partes, ignore_index=True)
    O[C.columnas_ops(O, cfg)].to_csv(cfg["dir"] / "OPS_DESC_REP.csv.gz", index=False)
    (cfg["dir"] / "CORRIDA.json").write_text(json.dumps(dict(ventana=cfg["ventana"], instrumentos=cfg["instrumentos"], marcas_por_bloque=cnt,
                                                              fuente="Kaggle M1NT8 (tools/tablas.py)"), indent=1))
    print(len(O), "operaciones;", json.dumps(cnt)[:300])


if __name__ == "__main__":
    main(sys.argv[1])
