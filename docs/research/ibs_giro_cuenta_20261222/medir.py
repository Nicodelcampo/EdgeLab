"""IBS con giro, sola y con patas de VIX y Fed, en cuentas LucidFlex. Sólo DESC. Uso: python medir.py (PYTHONPATH = raíz y tools)."""
import json
from pathlib import Path

import numpy as np
import pandas as pd

import cartera_lucid as CL
from edgelab.sdk import fichas as F

I, T = ["ES", "NQ", "YM", "RTY"], ["ES", "NQ", "YM"]
GIRO = dict(disparador="giro", parametros=dict(atr=0.5, memoria=60), disparos=3)
FICHAS = [
    dict(id="GIRO", senal="IBS10", mercados=I, ventana=["18:30", "16:35"], stop_atr=1.0, entrada=GIRO),
    dict(id="FIJA_ST15", senal="IBS10", mercados=I, ventana=["18:30", "16:35"], stop_atr=1.5),
    dict(id="VIX", senal="DESCOMPRESION_VIX9D", mercados=I, ventana=["18:30", "15:55"], stop_atr=1.0),
    dict(id="MINUTAS", senal="CALENDARIO_FLUJO", parametros=dict(tipo="fomc_minutes"), mercados=T, ventana=["09:30", "13:55"], stop_atr=1.0),
    dict(id="TESTIMONIO", senal="CALENDARIO_FLUJO", parametros=dict(tipo="fed_testimony"), mercados=T, ventana=["18:30", "15:55"], stop_atr=1.5),
    dict(id="PRE_FOMC", senal="PRE_FOMC", mercados=T, ventana=["18:30", "13:55"], stop_atr=1.5)]
CANASTAS = {"FIJA_ST15": ["FIJA_ST15"], "GIRO": ["GIRO"], "GIRO+VIX": ["GIRO", "VIX"], "GIRO+FED": ["GIRO", "MINUTAS", "TESTIMONIO", "PRE_FOMC"],
            "GIRO+VIX+FED": ["GIRO", "VIX", "MINUTAS", "TESTIMONIO", "PRE_FOMC"]}
RIESGO = {"50K": (300, 500, 800), "150K": (700, 1100, 1600)}


def diaria(o, dias):
    """1 R por día entre los mercados de la pata; el mínimo del día suma los de todos (peor caso)."""
    assert set(o.bloque) == {"DESC"}
    n = o.mercado.nunique(); e = o[o.clase == "EVENTO"]; g = e.groupby("fecha")
    return (pd.DataFrame(dict(R=g.R.sum() / n, mae=-(g.mae.sum() + g.costo.sum()) / n)).reindex(dias).fillna(0.0), set(e.fecha))


def main():
    O = F.operaciones(FICHAS, ("DESC",), 1); dias = np.unique(np.concatenate([o.fecha.unique() for o in O.values()])); D = {k: diaria(o, dias) for k, o in O.items()}
    S = {}
    for c, patas in CANASTAS.items():
        con = np.array([[d in D[p][1] for d in dias] for p in patas]); w = 1 / np.maximum(con.sum(0), 1)       # tope: 1 R por día entre patas
        r = sum(D[p][0].R.to_numpy() * w for p in patas); m = sum(D[p][0].mae.to_numpy() * w for p in patas); s = pd.Series(r, index=dias)
        me = s.groupby(dias // 100).sum(); x = me[me.index >= 202201]; cu = s.cumsum(); sh = lambda v: float(v.mean() / v.std() * 12 ** 0.5)
        f = dict(dias_mes=round(con.any(0).sum() / len(me), 2), R_mes=round(me.mean(), 3), sharpe=round(sh(me), 2), sharpe_2022=round(sh(x), 2), caida_max=round(float((cu.cummax().clip(lower=0) - cu).max()), 2), peor_mes=round(me.min(), 2))
        for cta, us in RIESGO.items():
            for u in us:
                q = {n: CL._sim_cuenta(r * u, r.mean() * u * k, 10000, 7, cta, xmin=m * u) for n, k in (("media", 0.5), ("cero", 0.0))}
                f[f"{cta}|{u}"] = dict(cobra=round(q["media"]["cobra"], 3), cobra_sin_ventaja=round(q["cero"]["cobra"], 3), valor_de_la_ventaja=round(q["media"]["cobrado"] - q["cero"]["cobrado"], 0), dias=round(q["media"]["dias"]))
        S[c] = f; print(c, json.dumps(f))
    (Path(__file__).parent / "MEDIDAS.json").write_text(json.dumps(S, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
