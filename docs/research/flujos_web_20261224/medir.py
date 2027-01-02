"""Exploración (sólo DESC) de dos ideas de flujos: día de liquidación neta del Tesoro (corto en índices) y RTY contra ES antes de fin de mes.

  python docs/research/flujos_web_20261224/bajar.py ; python docs/research/flujos_web_20261224/medir.py   # -> RESULTADO.json

Operaciones y costos salen del motor de fichas (señal SIEMPRE = todos los días); acá sólo se marca qué día es evento. Placebo: los demás días."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from edgelab.sdk import fichas as F  # noqa: E402
from edgelab.sdk import regla_fija as RF  # noqa: E402

AQUI = Path(__file__).parent; UMBRAL = 25.0
V = {"dia": ["09:30", "15:55"], "noche_y_dia": ["18:05", "15:55"]}


def linea(O, ev, dentro=None):
    x = O if dentro is None else O[dentro]; e = ev if dentro is None else ev[dentro]; x = x.assign(clase=np.where(e, "EVENTO", "NADA"))
    if e.sum() < 20: return dict(ops=int(e.sum()), nota="pocas")
    m = RF.medir(x, "EVENTO", "DESC"); m["epoca"] = RF.por_epoca(x[e]); return {k: m[k] for k in ("ops", "ops_mes", "bruto", "costo", "neto", "t_ops", "sharpe", "ic90", "p", "placebo_neto", "p_placebo", "epoca")}


def main():
    fi = [dict(id=f"{m}|{n}|{l}", senal="SIEMPRE", parametros={"lado": l}, mercados=[m], ventana=v) for m in ("ES", "NQ", "RTY") for n, v in V.items() for l in (1, -1)]
    fi.append(dict(id="IBS10", senal="IBS10", mercados=["ES", "NQ", "YM", "RTY"], ventana=["18:05", "15:55"]))
    O = F.operaciones(fi, ("DESC",), procesos=3); R = {"variantes_miradas": 0, "tesoro": {}, "fin_de_mes": {}}
    print({k: (len(v), list(v.columns)) for k, v in list(O.items())[:1]})
    T = pd.read_csv(AQUI / "TESORO_NETO.csv", parse_dates=["dia"]); T["f"] = T.dia.dt.strftime("%Y%m%d").astype(int); T = T.set_index("f")
    esc = ((T.index >= 20181001) & (T.index <= 20200315)) | (T.index >= 20251015)          # reservas escasas: antes de la expansión de 2020 y desde que el RRP quedó vacío
    for k, x in O.items():
        if k == "IBS10": continue
        m, n, l = k.split("|"); f = x.fecha.to_numpy(); ok = np.isin(f, T.index); x = x[ok & (x.clase == "EVENTO")]; f = x.fecha.to_numpy()
        ne = T.neto.reindex(f).to_numpy(); es = pd.Series(esc, T.index).reindex(f).to_numpy(bool)
        ev = ne > UMBRAL if l == "-1" else ne < -UMBRAL; nom = "drenaje_corto" if l == "-1" else "devolucion_largo"
        for reg, d in (("todo", None), ("escasez", es), ("abundancia", ~es)):
            R["tesoro"][f"{m}|{n}|{nom}|{reg}"] = linea(x, ev, d); R["variantes_miradas"] += 1
    ib = O["IBS10"]; ib = ib[ib.clase == "EVENTO"]; ne = T.neto.reindex(ib.fecha).fillna(0).to_numpy(); R["ibs_segun_tesoro"] = {}
    for a, b in (("drenaje", ne > UMBRAL), ("devolucion", ne < -UMBRAL), ("neutral", np.abs(ne) <= UMBRAL)):
        d = ib[b].groupby("fecha").R.mean(); R["ibs_segun_tesoro"][a] = dict(dias=len(d), neto=round(float(d.mean()), 4), t=RF._t(d.to_numpy()))
    # RTY corto y ES largo, por sesión; ambos en ATR de cada mercado, o sea a igual volatilidad
    for n in V:
        a = O[f"RTY|{n}|-1"]; b = O[f"ES|{n}|1"]; z = a[a.clase == "EVENTO"].merge(b[b.clase == "EVENTO"], on="fecha", suffixes=("", "_e"))
        z = z.assign(bruto=z.bruto + z.bruto_e, costo=z.costo + z.costo_e, R=z.R + z.R_e, R_adv=z.R_adv + z.R_adv_e)[["fecha", "bloque", "clase", "bruto", "costo", "R", "R_adv", "stop"]]
        d = T.index.to_numpy(); rk = pd.Series(d, d).groupby(d // 100).rank(ascending=False).astype(int) - 1      # 0 = último día hábil del mes
        t = rk.reindex(z.fecha); ok = t.notna().to_numpy(); z, t = z[ok], t[ok].to_numpy(int); f = z.fecha.to_numpy(); corr = np.where(f >= 20240528, 0, np.where(f >= 20170905, 1, 2))
        tabla = {}
        for s in range(-2, 13):                                                                                  # s = primer día desde el final; la hipótesis es s=3 (T-8 a T-3)
            q = t - corr; e = (q >= s) & (q <= s + 5); tabla[s] = round(float(z.R[e].mean()), 4)
        R["fin_de_mes"][n] = dict(hipotesis=linea(z, (t - corr >= 3) & (t - corr <= 8)), neto_por_ventana_desplazada=tabla, puesto_de_la_hipotesis=int(sum(v >= tabla[3] for v in tabla.values())), ventanas=len(tabla)); R["variantes_miradas"] += 1
    (AQUI / "RESULTADO.json").write_text(json.dumps(R, indent=1, ensure_ascii=False, default=float) + "\n", encoding="utf-8")
    for k, m in R["tesoro"].items(): print(f"{k:42}", {q: m.get(q) for q in ("ops", "bruto", "costo", "neto", "t_ops", "placebo_neto", "p_placebo")})
    print(json.dumps(R["ibs_segun_tesoro"])); print(json.dumps(R["fin_de_mes"])); print("variantes", R["variantes_miradas"])


if __name__ == "__main__": main()
