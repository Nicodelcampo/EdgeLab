#!/usr/bin/env python3
"""Curvas de las ventajas intradía y de las que se quieren pasar a intradía, a igual riesgo (10 % de volatilidad anual).

  INTA=<carpeta temporal> python viz/curvas_intradia.py     # -> docs/research/curvas_intradia_20261224/{curvas_intradia.html,TABLA.csv}

Sólo DESC, salvo el ORB, que suma su lectura de REP ya hecha y publicada. Los meses DESC sin operaciones cuentan como cero."""
from __future__ import annotations

import contextlib
import io
import json
import runpy
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]; R = ROOT / "docs/research"; DIR = R / "curvas_intradia_20261224"
sys.path[:0] = [str(ROOT), str(ROOT / "viz"), str(R / "devuelve_vs_panico_20261224")]
from curvas_top15 import HTML, ibs_diaria  # noqa: E402
from edgelab.holdout import a5_bloque  # noqa: E402


def indices() -> dict[str, pd.Series]:
    """Resultado neto por día en ATR (media de los índices) de la devolución del cierre, PÁNICO e IBS, con las reglas de devuelve_vs_panico_20261224."""
    import medir as M
    from edgelab.live_swing.devuelve_cierre import CIERRE_FIN, CIERRE_INI, UMBRAL
    B = M.B; D, P, I, marcas = [], [], {}, []
    for s in ("NQ", "ES", "YM", "RTY"):
        p = B.P(s); q = pd.DatetimeIndex(p.dt); ca, ibs, c = M.caida(p); pan = (p.prev(ca) >= 3) & (p.prev(M.miedo(q)) >= 2); k = ibs_diaria(s, ("DESC",)) if s in ("YM", "RTY") else None
        w = p.prev(np.where(p.entera, (np.mean([p.sig(M.h(t)) for t in CIERRE_FIN], 0) - np.mean([p.sig(M.h(t)) for t in CIERRE_INI], 0)) / p.atr, np.nan))
        D.append(B.ops(p, -np.sign(w) * (np.abs(w) > UMBRAL), "09:31", "15:55")); P.append(B.ops(p, pan * 1.0, "18:05", "15:55")); marcas.append(pd.DataFrame(dict(sym=s, f=p.fe, pan=pan, ibs=k.abierta.reindex(p.fe).fillna(False).to_numpy() if k is not None else False)))
        if s in ("YM", "RTY"): I[s] = k.r
    D, P, m = pd.concat(D).merge(pd.concat(marcas)), pd.concat(P), pd.concat(marcas); dia_ibs = set(m.f[m.ibs]); D["ibs"] = D.f.isin(dia_ibs); dias = np.unique(m.f); z = lambda o: (o.groupby("f").neto.sum() / 4).reindex(dias).fillna(0.0)
    r = dict(dev=z(D), pan=z(P), ibs=(pd.DataFrame(I).sum(axis=1) / 2).reindex(dias).fillna(0.0), dev_pan=z(D[D.pan]), dev_solo=z(D[~D.pan & ~D.ibs])); u = {k: v / v.std() for k, v in r.items()}
    r["dos"] = u["pan"] + u["ibs"]; r["tres"] = r["dos"] + u["dev"]; r["ops"] = {k: len(x) for k, x in dict(dev=D, pan=P, dev_pan=D[D.pan], dev_solo=D[~D.pan & ~D.ibs]).items()}; return r


def orb(dias: pd.Index) -> tuple[pd.Series, int]:
    o = pd.read_csv(R / "orb_contexto_nq_rep_20261223/OPS.csv.gz"); o = o[(o.clase == "EVENTO") & o.bloque.isin(["DESC", "REP"])]; s = o.groupby("fecha").R.sum(); d = dias[dias >= 20180101]
    return s.reindex(d.union(s.index)).fillna(0.0), len(o)


def gas() -> tuple[pd.Series, int]:
    a, sys.argv = sys.argv, ["verificar_gas.py", "NG"]
    try:
        with contextlib.redirect_stdout(io.StringIO()): O = runpy.run_path(str(R / "intradia_nuevas_otras_clases_20261224/verificar_gas.py"))["O"]
    finally: sys.argv = a
    k = O.clase == "EVENTO"; return O.set_index("fecha").R.where(k.to_numpy(), 0.0), int(k.sum())


def main() -> None:
    X = indices(); n = X.pop("ops"); o, no = orb(X["dev"].index); g, ng = gas()
    E = [("DEVOLUCIÓN DEL CIERRE", "4 índices, 09:31 a 15:55: al revés del cierre de ayer", "Sólo de día", X["dev"], n["dev"]), ("… en días de PÁNICO", "La misma, sólo cuando ayer hubo caída y miedo", "Sólo de día", X["dev_pan"], n["dev_pan"]),
         ("… sin PÁNICO ni IBS", "La misma, sacando los días que ya cubren las otras dos", "Sólo de día", X["dev_solo"], n["dev_solo"]), ("PÁNICO", "4 índices, compra tras caída con miedo, 18:05 a 15:55", "Pasa la noche", X["pan"], n["pan"]),
         ("IBS_US2", "Dow y Russell: compra cierres muy bajos", "Pasa varios días", X["ibs"], None), ("PÁNICO + IBS", "Las dos a riesgo parejo", "Pasa la noche", X["dos"], None),
         ("PÁNICO + IBS + DEVOLUCIÓN", "Las tres a riesgo parejo", "Pasa la noche", X["tres"], None), ("ORB CON CONTEXTO", "Nasdaq: ruptura de la apertura en días elegidos", "Sólo de día", o, no), ("GAS TRAS LIQUIDACIÓN", "Gas natural: sigue el movimiento de 14:30 a 16:55", "Pasa la noche", g, ng)]
    F, C = [], []
    for i, (nom, que, tipo, s, ops) in enumerate(E, 1):
        s = s.sort_index(); s = s[s.index >= s[s != 0].index[0]]; b = np.array([a5_bloque(int(k)) for k in s.index]); assert set(b) <= ({"DESC", "REP"} if o is not s and nom.startswith("ORB") else {"DESC"}), nom
        mes = pd.Index(s.index // 100); md = s[b == "DESC"].groupby(mes[b == "DESC"]).sum(); m = s.groupby(mes).sum(); k = 10.0 / (md.std() * 12 ** .5); ac = (s * k).cumsum(); sh = lambda z: round(float(z.mean() / z.std() * 12 ** .5), 2); y = md.groupby(md.index // 100).sum()
        mr = s[b == "REP"].groupby(mes[b == "REP"]).sum(); t3 = md.sort_values().iloc[:-3]
        F.append(dict(n=i, estrategia=nom, que=que, estado=tipo, desde=int(m.index[0]), hasta=int(m.index[-1]), meses=len(m), ops_mes=round(ops / len(m), 1) if ops else None, sharpe=sh(md), sharpe_2018=sh(md[md.index >= 201800]), sharpe_rep=sh(mr) if len(mr) > 5 else None, sin_3_mejores=sh(t3),
                      caida_max=round(float((ac - ac.cummax().clip(lower=0)).min()), 1), meses_positivos=round(float((md[md != 0] > 0).mean() * 100)), anios_positivos=f"{int((y > 0).sum())}/{int((y != 0).sum())}"))
        v = ac.groupby(mes).last(); C.append(dict(m=[int(x) for x in v.index], v=[round(float(x), 2) for x in v], r=[int(x) for x in pd.Series(b == "REP", mes).groupby(level=0).mean().round()]))
    T = pd.DataFrame(F); T.to_csv(DIR / "TABLA.csv", index=False); print(T.drop(columns="que").to_string(index=False)); h = HTML; i = h.index("document.getElementById('tb')"); j = h.index("</script></html>")
    h = h[:i] + """document.getElementById('tb').innerHTML='<tr><th>#</th><th>Estrategia</th><th>Horario</th><th>Período</th><th>Ops/mes</th><th>Sharpe</th><th>Desde 2018</th><th>Control</th><th>Sin 3 mejores</th><th>Peor caída</th><th>Meses +</th><th>Años +</th></tr>'+F.map(r=>`<tr><td>${r.n}</td><td>${r.estrategia}</td><td>${r.estado}</td><td>${am(r.desde)} a ${am(r.hasta)}</td><td>${f(r.ops_mes,1)}</td><td>${f(r.sharpe)}</td><td>${f(r.sharpe_2018)}</td><td>${f(r.sharpe_rep)}</td><td>${f(r.sin_3_mejores)}</td><td>${f(r.caida_max,1)} %</td><td>${r.meses_positivos} %</td><td>${r.anios_positivos}</td></tr>`).join('');\n""" + h[j:]
    a = h.index('<p style="margin-top:14px">'); z = h.index("</p>", a); h = h[:a] + '<p style="margin-top:14px">Casi todo sale de los datos con los que se eligieron las reglas: en vivo hay que esperar bastante menos. La devolución del cierre se eligió entre 234 variantes, el ORB entre cientos y el gas entre 290. Del ORB también se muestra su lectura de control, ya hecha. El Sharpe es de los datos de armado. Guion: no hay dato.' + h[z:]
    h = h.replace("Las 15 mejores estrategias de EdgeLab", "Ventajas intradía y candidatas a intradía"); (DIR / "curvas_intradia.html").write_text(h.replace("__D__", json.dumps(C)).replace("__F__", json.dumps(json.loads(T.to_json(orient="records")), ensure_ascii=False)), encoding="utf-8")


if __name__ == "__main__":
    main()
