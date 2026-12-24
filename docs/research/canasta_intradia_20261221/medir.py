"""Patas intradía que sobrevivieron a la verificación de los agentes, en el motor común, y su canasta en cuentas LucidFlex. Sólo DESC. PYTHONPATH = raíz y tools."""
import json
from pathlib import Path

import numpy as np
import pandas as pd

import cartera_lucid as CL
from edgelab.sdk import fichas as F

I, T = ["ES", "NQ", "YM", "RTY"], ["ES", "NQ", "YM"]; NOCHE = ["18:30", "15:55"]
PATAS = [dict(id="IBS", senal="IBS10", mercados=I, ventana=["18:30", "16:35"], stop_atr=1.5), dict(id="POSCIERRE", senal="POSCIERRE", ventana=["18:30", "09:25"]), dict(id="YEN_VOL", senal="DESINFLE_VOL", ventana=NOCHE, stop_atr=1.0),
         dict(id="YEN_CHOQUE", senal="CHOQUE_SPY", ventana=NOCHE, stop_atr=1.5), dict(id="REZAGO", senal="REZAGO_FIN_MES", ventana=NOCHE),
         dict(id="PRE_FOMC", senal="PRE_FOMC", mercados=T, ventana=["18:30", "13:55"], stop_atr=1.5)]
CONTROL = [dict(PATAS[1], id="POSCIERRE_ST1", stop_atr=1.0), dict(PATAS[4], id="REZAGO_ST15", stop_atr=1.5)]
CANASTAS = {"IBS": ["IBS"], "NUEVAS": ["POSCIERRE", "YEN_VOL", "YEN_CHOQUE", "REZAGO"], "IBS+NUEVAS": ["IBS", "POSCIERRE", "YEN_VOL", "YEN_CHOQUE", "REZAGO"], "TODAS": ["IBS", "POSCIERRE", "YEN_VOL", "YEN_CHOQUE", "REZAGO", "PRE_FOMC"],
            "TODAS_CON_STOP": ["IBS", "POSCIERRE_ST1", "YEN_VOL", "YEN_CHOQUE", "REZAGO_ST15", "PRE_FOMC"]}
RIESGO = {"50K": (300, 500, 800), "150K": (700, 1100, 1600)}


def main():
    O = F.operaciones(PATAS + CONTROL, ("DESC",), 2); assert all(set(o.bloque) == {"DESC"} for o in O.values()); S = dict(patas={k: F.medir_canasta(o) for k, o in O.items()}, canastas={})
    for k, v in S["patas"].items(): print(k, json.dumps({c: v.get(c) for c in ("ops", "dias_mes", "bruto", "neto", "neto_adverso", "sin_senal", "sharpe", "p", "p_placebo", "anios_pos", "por_epoca")}))
    dias = np.unique(np.concatenate([o.fecha.unique() for o in O.values()])); X = {}
    for k, o in O.items():
        e = o[o.clase == "EVENTO"]; n = o.mercado.nunique(); g = e.groupby("fecha"); X[k] = (g.R.sum().reindex(dias, fill_value=0) / n, -(g.mae.sum() + g.costo.sum()).reindex(dias, fill_value=0) / n, np.isin(dias, e.fecha))
    mes = pd.DataFrame({p["id"]: X[p["id"]][0].groupby(dias // 100).sum() for p in PATAS}); S["correlacion_mensual"] = mes.corr().round(2).to_dict(); print(mes.corr().round(2).to_string()); sh = lambda v: float(v.mean() / v.std() * 12 ** 0.5)
    for c, ps in CANASTAS.items():
        con = np.array([X[p][2] for p in ps]); w = 1 / np.maximum(con.sum(0), 1); r, m = (sum(X[p][i].to_numpy() * w for p in ps) for i in (0, 1)); s = pd.Series(r, index=dias); me = s.groupby(dias // 100).sum(); x = me[me.index >= 202201]; cu = s.cumsum()
        f = dict(dias_mes=round(con.any(0).sum() / len(me), 2), R_mes=round(me.mean(), 3), sharpe=round(sh(me), 2), sharpe_2022=round(sh(x), 2), sin_3_mejores=round(sh(me.sort_values()[:-3]), 2), caida_max=round(float((cu.cummax().clip(lower=0) - cu).max()), 2), peor_mes=round(me.min(), 2))
        for cta, us in RIESGO.items():
            for u in us:
                q = {n: CL._sim_cuenta(r * u, r.mean() * u * k, 10000, 7, cta, xmin=m * u) for n, k in (("media", 0.5), ("cero", 0.0))}; f[f"{cta}|{u}"] = dict(cobra=round(q["media"]["cobra"], 3), sin_ventaja=round(q["cero"]["cobra"], 3), valor=round(q["media"]["cobrado"] - q["cero"]["cobrado"]), dias=round(q["media"]["dias"]))
        S["canastas"][c] = f; print(c, json.dumps(f))
    (Path(__file__).parent / "MEDIDAS.json").write_text(json.dumps(S, indent=1, default=float) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
