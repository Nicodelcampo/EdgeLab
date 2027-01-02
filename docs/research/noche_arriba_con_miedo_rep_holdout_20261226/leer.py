"""NOCHE_ARRIBA_CON_MIEDO en ES, NQ, YM y RTY: lectura única y conjunta de REP y HOLDOUT, con las fichas congeladas. Uso: leer.py ensayo (muestra sólo DESC) | leer.py leer (una sola vez).

La unidad es el día: el promedio de los índices que operan ese día, porque son la misma apuesta. K68: excluye — la sesión con cambio de contrato, la siguiente y las
que siguen a un hueco no operan. Un tramo de cinco sesiones con corte tampoco. Rango medio y VIX usan sesiones anteriores de cualquier bloque como dato pasado. Nada desde el 2026-10-01 (TERMINAL no se carga)."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

DIR = Path(__file__).resolve().parent; ROOT = DIR.parents[2]; sys.path[:0] = [str(ROOT), str(DIR.parent / "ruptura_previa_nq_holdout_20261226")]
from edgelab.sdk import fichas as F, regla_fija as RF  # noqa: E402

E = importlib.util.spec_from_file_location("lectura_rep", DIR.parent / "ruptura_previa_nq_rep_20261226/leer.py"); LR = importlib.util.module_from_spec(E); E.loader.exec_module(LR)
FAMILIA, CID, NUEVOS = "NOCHE_ARRIBA_MIEDO_INDICES", "NOCHE_ARRIBA_MIEDO_INDICES::rep_holdout_a5_20261226", ("REP", "HOLDOUT")


def sellos() -> None:
    """Las fichas, el código y los datos son los congelados: si cambió algo, no se lee."""
    for p, h in json.loads((DIR / "SELLOS.json").read_text(encoding="utf-8")).items():
        if hashlib.sha256((ROOT / p).read_bytes()).hexdigest() != h: raise SystemExit(f"cambió {p}: no se lee")


def por_mercado() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Un renglón por mercado y sesión, con la historia completa por detrás: la regla que decide y la misma sin el VIX (ya leída, sólo para comparar)."""
    f = json.loads((DIR / "FICHAS.json").read_text(encoding="utf-8")); T = F.operaciones(f, ("DESC", *NUEVOS, "EMBARGO"), procesos=2); o, base = (T[x["id"]] for x in f)
    return tuple(x[x.bloque != "EMBARGO"].assign(fecha=lambda y: y.fecha.astype(int)).reset_index(drop=True) for x in (o, base))


def por_dia(o: pd.DataFrame) -> pd.DataFrame:
    """Un renglón por día: promedio de los índices con señal; si no hay ninguno con señal, promedio de todos (NADA)."""
    con = o.fecha.isin(o[o.clase == "EVENTO"].fecha); o = o[(o.clase == "EVENTO") | ~con]; g = o.groupby(["fecha", "bloque", "clase"], as_index=False)
    return g.agg(bruto=("bruto", "mean"), costo=("costo", "mean"), R=("R", "mean"), R_adv=("R_adv", "mean"), stop=("stop", "mean"), indices=("mercado", "nunique")).sort_values("fecha", ignore_index=True)


def medida(d: pd.DataFrame, n: str) -> dict[str, Any]: return LR.resumen(d, n) | dict(operaciones=int(d[d.clase == "EVENTO"].indices.sum()))


def con_y_sin(o: pd.DataFrame, base: pd.DataFrame) -> dict[str, Any]:
    """Pregunta 2: la misma señal con el VIX sobre su media contra los días con el VIX debajo. Diferencia y p mezclando la etiqueta entre los días."""
    c = por_dia(o); c = c[c.clase == "EVENTO"]; b = por_dia(base); s = b[(b.clase == "EVENTO") & ~b.fecha.isin(c.fecha)]; x = np.r_[c.R, s.R]; n, g = len(c), np.random.default_rng(5); d = x[:n].mean() - x[n:].mean()
    q = np.array([(lambda y: y[:n].mean() - y[n:].mean())(g.permutation(x)) for _ in range(5000)]); return dict(dias_con=n, dias_sin=len(s), con=round(float(x[:n].mean()), 4), sin=round(float(x[n:].mean()), 4), diferencia=round(float(d), 4), p=round(float(((q >= d).sum() + 1) / 5001), 4))


def main(modo: str) -> None:
    sellos(); o, base = por_mercado(); d = por_dia(o); D = d[d.bloque == "DESC"]
    if modo == "ensayo":
        print(json.dumps(medida(D, "DESC"))); print(con_y_sin(*(v[v.bloque == "DESC"] for v in (o, base)))); from edgelab.holdout import a5_bloque
        e = D[D.clase == "EVENTO"]; x = e.groupby(e.fecha // 100).R.sum().reindex(np.unique(D.fecha // 100)).fillna(0).to_numpy(); g = np.random.default_rng(1)
        k = sum(a5_bloque(int(p.strftime("%Y%m15"))) in NUEVOS for p in pd.period_range("2006-02", "2026-09", freq="M")); print("desvio por dia", e.R.std(), "meses nuevos", k, "dias esperados", len(e) / len(x) * k)
        for c in (1, .5, 0): z = x - x.mean() * (1 - c); s = [g.choice(z, k) for _ in range(500)]; print("efecto", c, "potencia", np.mean([RF.bootstrap_p_mensual(v, seed=i) <= .05 for i, v in enumerate(s)]), "total 10-50-90", np.percentile([v.sum() for v in s], [10, 50, 90]).round(1))
        return
    if modo != "leer": raise SystemExit(__doc__)
    from edgelab.funnel.libro_lord import LibroLord
    from edgelab.holdout import exigir_sin_holdout_no_abierto
    from edgelab.research import holdout_ventanas as HV
    if (DIR / "RESULTADO.json").exists(): raise SystemExit("ya se leyó: la lectura es una sola")
    if not RF._esta_en_registro_global(DIR / "PREREGISTRO.md", ROOT): raise SystemExit("K51: la campaña no está contada")
    P = json.loads((DIR / "PLAN.json").read_text(encoding="utf-8")); L = LibroLord(); L.reservar(FAMILIA, DIR.name); HV.registrar_apertura_a6(FAMILIA, CID, P["desde"], P["n"], plan=HV.plan_potencia("fijo", P["efecto"], P["sd"], n=P["n"], fuente_efecto=P["fuente"]), informativa=True)
    exigir_sin_holdout_no_abierto(d[d.bloque == "HOLDOUT"].fecha.unique(), FAMILIA); a = d.fecha // 10000; e = d[d.clase == "EVENTO"]; fuera = d.bloque != "DESC"; x = medida(d[fuera], "NUEVOS")
    x["lectura"] = "EN_CONTRA" if x["neto"] <= 0 else "A_FAVOR" if x["p"] <= 0.05 and x["neto_adverso"] > 0 else "NO_CONCLUYE"
    R: dict[str, Any] = dict(NUEVOS=x, DESC=medida(D, "DESC"), REP=medida(d[d.bloque == "REP"], "REP"), HOLDOUT=medida(d[d.bloque == "HOLDOUT"], "HOLDOUT"), TOTAL=medida(d, "TOTAL"))
    R |= {f"NUEVOS_{p}_{q - 1}": medida(d[fuera & (a >= p) & (a < q)], "TRAMO") for p, q in ((2006, 2013), (2013, 2020), (2020, 2027))}
    R["con_y_sin"] = {k: con_y_sin(*(v[v.bloque.isin(b)] for v in (o, base))) for k, b in dict(NUEVOS=NUEVOS, REP=("REP",), HOLDOUT=("HOLDOUT",)).items()}
    R["por_anio"] = {str(k): dict(dias=len(v), neto=round(float(v.R.mean()), 4), total=round(float(v.R.sum()), 2)) for k, v in e.groupby(e.fecha // 10000)}
    v = o[(o.bloque != "DESC") & (o.clase == "EVENTO")]; R["por_indice"] = {k: dict(ops=len(w), bruto=round(float(w.bruto.mean()), 4), neto=round(float(w.R.mean()), 4)) for k, w in v.groupby("mercado")}
    R["lord"] = L.resolver(FAMILIA, DIR.name, [("NOCHE_ARRIBA_CON_MIEDO", x["p"])]); v.round(6).to_csv(DIR / "OPS_LECTURA.csv.gz", index=False, compression={"method": "gzip", "mtime": 0})
    (DIR / "RESULTADO.json").write_text(json.dumps(R, indent=1, ensure_ascii=False, default=float) + "\n", encoding="utf-8", newline="\n"); print(json.dumps(R, ensure_ascii=False, default=float))


if __name__ == "__main__": main(sys.argv[1] if len(sys.argv) > 1 else "")
