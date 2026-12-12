"""Confirmación en REP (una lectura) del nominado del lote 2: T-NQ sin `noche_estrecha` (PREREGISTRO_REP_T_NOCHE.md)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "tools"))
import filtros_masivos_correr as FMC  # noqa: E402
from edgelab.holdout import a5_bloque  # noqa: E402
from edgelab.research import filtros_masivos as FM  # noqa: E402

FILTRO, MOMENTO = "noche_estrecha", "apertura_ny"


def sesiones(bloques, desde=20050101, hasta=20260930):
    import datetime as dt
    d, fin, out = dt.date(desde // 10000, desde // 100 % 100, desde % 100), dt.date(hasta // 10000, hasta // 100 % 100, hasta % 100), []
    while d <= fin:
        i = d.year * 10000 + d.month * 100 + d.day
        if d.weekday() < 5 and a5_bloque(i) in bloques: out.append(i)
        d += dt.timedelta(days=1)
    return np.asarray(out, np.int64)


def main():
    hist = sesiones(("DESC", "REP"))                         # historia del percentil: DESC + REP, nunca HOLDOUT
    S = FMC.condiciones_mercado("NQ", hist)[[FILTRO]].reset_index()
    S = S.rename(columns={S.columns[0]: "fecha"}); S["fecha"] = S["fecha"].astype("int64")
    rep = set(sesiones(("REP",)).tolist())
    C = S[S.fecha.isin(rep)].assign(mercado="NQ").reset_index(drop=True)
    ops = FMC.serie_l2("T-NQ", bloque="REP")
    x = FM.condicion_por_operacion(ops, C, FILTRO, MOMENTO)
    perm = FM.PermutacionesMercado({"NQ": C["fecha"].to_numpy()}, semilla=FMC.SEMILLA)
    res = FM.p_permutacion(ops, x, C, FILTRO, MOMENTO, perm, semilla=FMC.SEMILLA)
    r = ops["r_neto"].to_numpy(float); dfn = np.isfinite(x); mk = dfn & (x == 0)
    meses = np.unique(ops["mes"].to_numpy()[dfn])
    rm = pd.Series(r[mk]).groupby(ops["mes"].to_numpy()[mk]).sum().reindex(meses, fill_value=0)
    out = dict(n_ops=int(len(r)), n_definidas=int(dfn.sum()), n_sin=int(mk.sum()), n_con=int((dfn & (x == 1)).sum()),
               meses=int(len(meses)), media_sin=float(r[mk].mean()), media_con=float(r[dfn & (x == 1)].mean()),
               media_madre=float(r[dfn].mean()), t_mes_sin=float(rm.mean() / (rm.std(ddof=1) / np.sqrt(len(rm)))),
               dif_sin=float(res["sin"][0]), p_sin=float(res["sin"][1]), n_placebos=int(res["sin"][2]),
               cobertura_con=float(np.nanmean(C[FILTRO])))
    ok = out["media_sin"] > 0 and out["t_mes_sin"] > 0
    out["veredicto"] = ("CONFIRMA" if ok and out["dif_sin"] > 0 and out["p_sin"] < 0.05 else
                        "REFUTA" if out["dif_sin"] <= 0 else "SIN_POTENCIA")
    (FMC.OUT / "RESULTADO_REP_T_NOCHE.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
