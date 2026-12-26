"""ORB_NQ (ruptura del rango de 15 y 60 minutos del NQ con 2 de 3 contextos): lectura única de HOLDOUT desde 2018 y relectura de REP con el reloj corregido.
Uso: leer.py ensayo (sólo DESC) | leer.py leer (una sola vez).

K68: excluye — la sesión con cambio de contrato, la siguiente y las que siguen a un hueco no operan. Rango medio y contextos usan sesiones anteriores de cualquier
bloque como dato pasado. Nada desde el 2026-10-01 (TERMINAL no se carga)."""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

DIR = Path(__file__).resolve().parent; ROOT = DIR.parents[2]; sys.path[:0] = [str(ROOT), str(DIR.parent / "ruptura_previa_nq_holdout_20261226")]
import regla  # noqa: E402  sellos de código y datos
from edgelab.sdk import fichas as F, regla_fija as RF  # noqa: E402

E = importlib.util.spec_from_file_location("lectura_rep", DIR.parent / "ruptura_previa_nq_rep_20261226/leer.py"); LR = importlib.util.module_from_spec(E); E.loader.exec_module(LR)
FAMILIA, CID, DESDE = "ORB_CONTEXTO", "ORB_CONTEXTO::holdout_a5_20261226", 20180101


def operaciones(contrato: Any = "micro") -> pd.DataFrame:
    """Un renglón por día operado, con la historia completa por detrás. `contrato`: con qué se cobra el costo."""
    f = json.loads((DIR / "FICHA.json").read_text(encoding="utf-8")) | dict(contrato=contrato); o = F.operaciones([f], ("DESC", "REP", "HOLDOUT", "EMBARGO"))[f["id"]]; o = o.assign(fecha=o.fecha.astype(int)); return o[(o.fecha >= DESDE) & (o.bloque != "EMBARGO")].reset_index(drop=True)


def medida(o: pd.DataFrame, n: str) -> dict[str, Any]: return LR.resumen(o, n) | dict(operaciones=int(o[o.clase == "EVENTO"].disparos.sum()))


def main(modo: str) -> None:
    regla.sellos(); o = operaciones(); d = o[o.bloque == "DESC"]
    if modo == "ensayo":
        m = operaciones("mini"); print(json.dumps(dict(micro=medida(d, "DESC"), mini=medida(m[m.bloque == "DESC"], "DESC")), ensure_ascii=False)); e = d[d.clase == "EVENTO"]; x = e.groupby(e.fecha // 100).R.sum().reindex(np.unique(d.fecha // 100)).fillna(0).to_numpy(); print(e.R.std())
        g = np.random.default_rng(1); from edgelab.holdout import a5_bloque; M = pd.period_range("2018-01", "2026-09", freq="M"); k = sum(a5_bloque(int(p.strftime("%Y%m15"))) == "HOLDOUT" for p in M)
        for c in (0, .5, 1): z = x - x.mean() * c; print(c, k, np.mean([RF.bootstrap_p_mensual(g.choice(z, k), seed=i) <= .05 for i in range(500)]), np.percentile([g.choice(z, k).sum() for _ in range(4000)], [10, 50, 90]).round(0))
        return
    if modo != "leer": raise SystemExit(__doc__)
    from edgelab.funnel.libro_lord import LibroLord
    from edgelab.holdout import exigir_sin_holdout_no_abierto
    from edgelab.research import holdout_ventanas as HV
    if (DIR / "RESULTADO.json").exists(): raise SystemExit("ya se leyó: la lectura de HOLDOUT es una sola")
    if not RF._esta_en_registro_global(DIR / "PREREGISTRO.md", ROOT): raise SystemExit("K51: la campaña no está contada")
    P = json.loads((DIR / "PLAN.json").read_text(encoding="utf-8")); L = LibroLord(); L.reservar(FAMILIA, DIR.name); HV.registrar_apertura_a6(FAMILIA, CID, DESDE, P["n"], plan=HV.plan_potencia("fijo", P["efecto"], P["sd"], n=P["n"], fuente_efecto=P["fuente"]), informativa=True)
    exigir_sin_holdout_no_abierto(o[o.bloque == "HOLDOUT"].fecha.unique(), FAMILIA); a = o.fecha // 10000; fuera = o.bloque != "DESC"; R: dict[str, Any] = {k: medida(o[o.bloque == k], k) for k in ("DESC", "REP", "HOLDOUT")}; x = R["HOLDOUT"]
    x["lectura"] = "EN_CONTRA" if x["neto"] <= 0 else "A_FAVOR" if x["p"] <= 0.05 and x["neto_adverso"] > 0 else "NO_CONCLUYE"
    R |= dict(TOTAL=medida(o, "TOTAL"), FUERA_DE_DESC=medida(o[fuera], "FUERA"), D2018_2024=medida(o[a < 2025], "ANTES"), D2025_2026=medida(o[a >= 2025], "RECIENTE"), FUERA_2025_2026=medida(o[fuera & (a >= 2025)], "FUERA"), lord=L.resolver(FAMILIA, DIR.name, [("ORB_NQ", x["p"])]))
    m = operaciones("mini"); R["mini"] = {k: medida(m[m.bloque == k], k) for k in ("DESC", "REP", "HOLDOUT")}
    p = pd.concat([regla.operaciones(b) for b in ("DESC", "REP", "HOLDOUT")]); s = lambda q: q[q.clase == "EVENTO"].groupby("fecha").R.sum(); J = pd.concat([s(o[o.fecha >= 20200101]), s(p)], axis=1).fillna(0.0); q = J.groupby(J.index // 100).sum(); R["con_ruptura_previa"] = dict(correlacion_diaria=round(float(J.corr().iloc[0, 1]), 2), correlacion_mensual=round(float(q.corr().iloc[0, 1]), 2))
    o[(o.clase == "EVENTO") & fuera].round(6).to_csv(DIR / "OPS_LECTURA.csv.gz", index=False, compression={"method": "gzip", "mtime": 0})
    (DIR / "RESULTADO.json").write_text(json.dumps(R, indent=1, ensure_ascii=False, default=float) + "\n", encoding="utf-8", newline="\n"); print(json.dumps(R, ensure_ascii=False, default=float))


if __name__ == "__main__": main(sys.argv[1] if len(sys.argv) > 1 else "")
