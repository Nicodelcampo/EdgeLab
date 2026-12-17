#!/usr/bin/env python3
"""NG_EIA_CONTINUACION_20261217: futuro de gas, a favor del movimiento 10:30–10:45 NY tras el informe de inventarios del jueves.

  python tools/ng_eia_continuacion_20261217.py

K68: excluye sesiones con empalme. Regla, costos y decisión: docs/research/ng_eia_continuacion_20261217/PREREGISTRO.md."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
for _p in (str(ROOT), str(ROOT / "tools")):
    if _p not in sys.path: sys.path.insert(0, _p)

import registro_global as RG  # noqa: E402
from edgelab import costos  # noqa: E402
from edgelab.research.diagnostico_grilla import episodios  # noqa: E402
from edgelab.sdk.stats import bh_fdr  # noqa: E402
from gotobi_usdjpy_20261217 import medir  # noqa: E402
from huecos_intradia_prop_20261215 import cargar  # noqa: E402

DIR = ROOT / "docs/research/ng_eia_continuacion_20261217"; UMBRAL = {"NG_CONT": 0.0, "NG_CONT_U15": 0.15}


def operaciones() -> pd.DataFrame:
    S, D = cargar("NG"); D = D[D.m.between(630, 875)]; base, adv = (costos.friccion_rt_puntos("NG", e) for e in ("base", "adverso")); out = []
    for f, x in D.groupby("f"):
        s = S.loc[f]; m = x.m.to_numpy()
        if s.empalme or not (np.isfinite(s.atr) and s.atr > 0) or not {630, 644, 645} <= set(m) or not (m >= 865).any(): continue
        o, h, l, c = (x[k].to_numpy(float) for k in "ohlc"); i, j = int(np.searchsorted(m, 645)), int(np.searchsorted(m, 865)); mov = c[i - 1] - o[0]
        if mov == 0: continue
        z = 1 if mov > 0 else -1; e = o[i]; T = 0.5 * s.atr; st = e - z * T; toca = np.flatnonzero((l[i:j] <= st) if z > 0 else (h[i:j] >= st)); hay = bool(len(toca))
        sal = (min(st, o[i + toca[0]]) if z > 0 else max(st, o[i + toca[0]])) if hay else o[j]; g = z * (sal - e) / T
        out.append(dict(fecha=int(f), bloque=s.blq, dia=pd.Timestamp(str(f)).weekday(), lado=z, mov_atr=abs(mov) / s.atr, D=T, precio=e, bruto=g, spread=base / T, costo=base / T, R=g - base / T, R_adv=g - adv / T, stop=hay))
    return pd.DataFrame(out)


def main():
    RG.exigir_contada(DIR / "PREREGISTRO.md"); O = operaciones(); O["clase"] = np.where(O.dia == 3, "INFORME", "NADA"); F = {k: O[O.mov_atr > u] for k, u in UMBRAL.items()}
    lim = lambda x: {k: v for k, v in x.items() if "pips" not in k}; R: dict = dict(DESC={k: lim(medir(x, "INFORME", "DESC")) for k, x in F.items()}); pasa, q = bh_fdr([R["DESC"][k]["p"] for k in F], 0.10); nom = []
    for k, a, b in zip(F, pasa, q):
        x = R["DESC"][k]; x["q_bh"] = round(float(b), 4); x["nominada"] = bool(a and x["R_mes"] > 0 and x["bruto"] >= 2 * x["costo"] and x["neto_adverso"] > 0 and x["p_placebo"] <= 0.10); nom += [k] * x["nominada"]
    R["nominadas"] = nom; R["REP"] = {k: lim(medir(F[k], "INFORME", "REP")) for k in nom}; R["epoca"], R["episodios"] = {}, {}; G = []
    for k, x in F.items():
        v = x[(x.clase == "INFORME") & ((x.bloque == "DESC") | (k in nom))]; G.append(v.assign(regla=k)); R["episodios"][k] = episodios(v.assign(mes=v.fecha // 100))["linea"].removeprefix("Episodios: ")
        R["epoca"][k] = {n: dict(ops=len(w), bruto=round(float(w.bruto.mean()), 4), neto=round(float(w.R.mean()), 4), t=round(float(w.R.mean() / w.R.std(ddof=1) * np.sqrt(len(w))), 2)) for n, w in (("2008-2014", v[v.fecha < 20150101]), ("2015-2021", v[v.fecha.between(20150101, 20211231)]), ("2022-2026", v[v.fecha >= 20220101]))}
    for x in R["REP"].values(): x["lectura"] = "NO_REPLICA" if x["neto"] <= 0 else ("REPLICA" if x["p"] <= 0.10 else "SIN_POTENCIA")
    lec = {x["lectura"] for x in R["REP"].values()}; R["veredicto"] = "NO_PASA_DESC" if not nom else next(v for v in ("REPLICA", "SIN_POTENCIA", "NO_REPLICA") if v in lec)
    pd.concat(G).round(6).to_csv(DIR / "OPS.csv.gz", index=False); (DIR / "RESULTADO.json").write_text(json.dumps(R, indent=1, ensure_ascii=False, default=float) + "\n", encoding="utf-8", newline="\n"); print(json.dumps(R, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
