"""RUPTURA_PREVIA en NQ: lectura única de HOLDOUT A5 desde 2020, con la ficha congelada. Uso: regla.py ensayo (sólo DESC, no gasta nada) | regla.py leer (una sola vez).

K68: excluye — la sesión con cambio de contrato, la siguiente y las que siguen a un hueco no operan. Rango medio y contextos usan sesiones anteriores de
cualquier bloque como dato pasado, igual que en vivo; de REP no se calcula ni se escribe ningún resultado. Nada desde el 2026-10-01 (TERMINAL no se carga)."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import numpy as np

DIR = Path(__file__).resolve().parent; ROOT = DIR.parents[2]; sys.path.insert(0, str(ROOT))
from edgelab.sdk import fichas as F, regla_fija as RF  # noqa: E402

FAMILIA, CID, DESDE = "RUPTURA_PREVIA_NQ", "RUPTURA_PREVIA_NQ::holdout_a5_20261226", 20200101


def sellos() -> None:
    """La ficha, el código y los datos son los congelados: si cambió algo, no se lee."""
    for p, h in json.loads((DIR / "SELLOS.json").read_text(encoding="utf-8")).items():
        if hashlib.sha256((ROOT / p).read_bytes()).hexdigest() != h: raise SystemExit(f"cambió {p}: no se lee")


def operaciones(bloque: str):
    """Operaciones de un solo bloque, calculadas con la historia completa por detrás."""
    f = json.loads((DIR / "FICHA.json").read_text(encoding="utf-8")); o = F.operaciones([f], ("DESC", "REP", "HOLDOUT", "EMBARGO"))[f["id"]]; o = o.assign(fecha=o.fecha.astype(int)); return o[(o.bloque == bloque) & (o.fecha >= DESDE)].reset_index(drop=True)


def main(modo: str) -> None:
    sellos()
    if modo == "ensayo": print(json.dumps(RF.medir(operaciones("DESC"), "EVENTO", "DESC"), indent=1, ensure_ascii=False)); return
    if modo != "leer": raise SystemExit(__doc__)
    from edgelab.funnel.libro_lord import LibroLord
    from edgelab.research import holdout_ventanas as HV
    from edgelab.holdout import exigir_sin_holdout_no_abierto
    if (DIR / "RESULTADO.json").exists(): raise SystemExit("ya se leyó: la lectura de HOLDOUT es una sola")
    if not RF._esta_en_registro_global(DIR / "PREREGISTRO.md", ROOT): raise SystemExit("K51: la campaña no está contada")
    L = LibroLord(); L.reservar(FAMILIA, DIR.name); plan = HV.plan_potencia("fijo", 0.1637, 2.313, n=197, fuente_efecto="mitad del neto por operación de DESC con historia continua")
    HV.registrar_apertura_a6(FAMILIA, CID, DESDE, 197, plan=plan, informativa=True); o = operaciones("HOLDOUT"); exigir_sin_holdout_no_abierto(o.fecha.unique(), FAMILIA)
    x = RF.medir(o, "EVENTO", "HOLDOUT"); e = o[o.clase == "EVENTO"]; s = e.sort_values("R").R.to_numpy(); q = e.R.cumsum().to_numpy()
    x |= dict(total=round(float(s.sum()), 2), sin_10_mejores=round(float(s[:-10].sum()), 2), peor_caida=round(float((q - np.maximum(np.maximum.accumulate(q), 0)).min()), 2), epoca=RF.por_epoca(e, (2020, 2023, 2027)))
    x["lectura"] = "EN_CONTRA" if x["neto"] <= 0 else "A_FAVOR" if x["p"] <= 0.05 and x["neto_adverso"] > 0 else "NO_CONCLUYE"
    R = dict(cid=CID, plan=plan, HOLDOUT=x, DESC=RF.medir(operaciones("DESC"), "EVENTO", "DESC"), lord=L.resolver(FAMILIA, DIR.name, [("RUPTURA_PREVIA", x["p"])]))
    e.round(6).to_csv(DIR / "OPS_LECTURA.csv.gz", index=False, compression={"method": "gzip", "mtime": 0})
    (DIR / "RESULTADO.json").write_text(json.dumps(R, indent=1, ensure_ascii=False, default=float) + "\n", encoding="utf-8", newline="\n"); print(json.dumps(R, indent=1, ensure_ascii=False, default=float))


if __name__ == "__main__": main(sys.argv[1] if len(sys.argv) > 1 else "")
