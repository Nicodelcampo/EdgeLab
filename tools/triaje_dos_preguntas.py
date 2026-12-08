"""Triaje con la lectura en dos preguntas (enmienda propuesta LECTURA-A1) sobre resultados que ya existen.

Los datos de estos resultados ya se usaron (para elegir o para mirar), así que la pregunta 1 sale como TRIAJE: ordena qué conviene medir en
datos nuevos (forward secuencial, HOLDOUT A5 con potencia), nunca promueve. La pregunta 2 se toma de los placebos que cada resultado ya publicó.

  python tools/triaje_dos_preguntas.py            # escribe docs/research/reencauce_20261208/TRIAJE_DOS_PREGUNTAS.json
"""
from __future__ import annotations

import json, sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "tools"))
SALIDA = ROOT / "docs/research/reencauce_20261208/TRIAJE_DOS_PREGUNTAS.json"


def catalogo_v5() -> dict:
    """Proceso (meses fuera de muestra del walk-forward: no usados para elegir) y cada mecanismo solo (TRIAJE)."""
    import corrida_mecanismos_v5 as C
    import mecanismos_v5 as M
    from edgelab.research import lectura_dos_preguntas as L
    aud = json.loads((C.CARPETA / "AUDITORIA_V5.json").read_text()); ops = pd.read_parquet(C.OPS)
    meses, primer, ac, cier = C.contexto_universo(aud, ops); U = C.Universo(ops, aud, meses, primer, ac)
    X = U.matriz(U.ops.neto_R.to_numpy()); serie, cols, _ = C.proceso(U, X)
    res = json.loads((C.CARPETA / "RESULTADOS.json").read_text())
    g = L.leer_familia({"PROCESO": serie}, no_usados_para_elegir=True)["PROCESO"]
    f = L.pregunta_fuente(g["sharpe"], res["placebos_sharpe"]["P1"], res["placebos_sharpe"]["P2"])
    proc = dict(pregunta_1=g, pregunta_2=f, decision=L.decidir(g, f, prior_economico=True),
                nota="fuente LADO: el lado elegido (95 % largo) cobra y el momento no agrega; su forma más simple es la exposición larga a índices, que ya está en la cartera como beta y no es un edge nuevo")
    solos = {}
    for mec in sorted(set(U.mec_de)):
        js = [j for j, k in enumerate(U.celdas) if not k.startswith("CARTERA|") and U.mec_de[j] == mec and U.cx_de[j] == "SIN_FILTRO"]
        if js: solos[mec] = np.nansum(X[np.ix_(js, cols)], axis=0) / len(js)
    fam = L.leer_familia(solos, no_usados_para_elegir=False)
    orden = sorted(fam, key=lambda k: fam[k]["p"])
    return dict(proceso=proc, mecanismos_solos={k: dict(**fam[k], prior=M.POR_ID[k].prior, familia=M.POR_ID[k].familia) for k in orden},
                pasarian_bh_si_fueran_nuevos=[k for k in orden if fam[k]["pasa_bh"]])


def fabrica_primas() -> dict:
    """Familias de la fábrica de primas v1 (serie DESC+REP publicada, usada para el tamiz: TRIAJE) con su p de placebo publicado."""
    from edgelab.research import lectura_dos_preguntas as L
    d = pd.read_csv(ROOT / "docs/research/fabrica_primas_prop_20261206/SERIES_DESC_REP.csv.gz", index_col=0, parse_dates=True)
    fam_cols = [c for c in d.columns if c.startswith("FAM_")]
    mens = {c: d[c].dropna().resample("ME").sum().pipe(lambda s: s[s != 0]).to_numpy() for c in fam_cols}
    fam = L.leer_familia(mens, no_usados_para_elegir=False)
    tam = json.loads((ROOT / "docs/research/fabrica_primas_prop_20261206/RESULTADO.json").read_text())["tamiz_familias"]
    out = {}
    for c in fam_cols:
        t = tam.get(c, {}) if isinstance(tam, dict) else {}
        out[c] = dict(**fam[c], banda=t.get("banda_confianza"), p_placebo=t.get("DR", {}).get("p_placebo"), sharpe_rep_publicado=t.get("REP", {}).get("sh"))
    return out


def main():
    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    r = dict(nota="TRIAJE: datos ya usados; ordena qué medir en datos nuevos, no promueve (enmienda propuesta LECTURA-A1)",
             catalogo_v5=catalogo_v5(), fabrica_primas_v1=fabrica_primas())
    SALIDA.write_text(json.dumps(r, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    print(json.dumps(dict(proceso=r["catalogo_v5"]["proceso"], bh=r["catalogo_v5"]["pasarian_bh_si_fueran_nuevos"],
                          top=list(r["catalogo_v5"]["mecanismos_solos"])[:8]), indent=1, ensure_ascii=False, default=str))
    for k, v in r["fabrica_primas_v1"].items(): print(k, v.get("sharpe"), v.get("t"), v.get("ic90"), v.get("banda"), v.get("p_placebo"))


if __name__ == "__main__":
    main()
