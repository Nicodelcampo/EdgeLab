"""Las 24 propuestas tal como vinieron, una sola vez: ¿eligió bien la competencia?, ¿alguna supera al azar? Uso: juzgar.py

K68: excluye — lo hace el motor de fichas."""
import json
from pathlib import Path

import numpy as np
import pandas as pd

from edgelab.sdk import en_cuenta as Q
from edgelab.sdk import fichas as F
from edgelab.sdk.tanda import exigir_subido

ACA = Path(__file__).resolve().parent


def orden(a, b): return float(np.corrcoef(pd.Series(a).rank(), pd.Series(b).rank())[0, 1])


def main():
    exigir_subido(ACA); fs = F.expandir(json.loads((ACA / "PROPUESTAS.json").read_text(encoding="utf-8"))); O = F.operaciones(fs, procesos=F.procesos_posibles()); az = np.random.default_rng(12); q, azar = [], []
    for f in fs:
        o = O[f["id"]]; o = o[o.fecha >= 20180101]; X = {c: Q.por_dia(o[o.clase == c].assign(clase="EVENTO")) for c in ("EVENTO", "NADA")}; e, n = (x.bruto - x.costo for x in X.values()); u = X["EVENTO"].bruto; s = e.std(); t = e.mean() / s * len(e) ** .5
        azar.append([(w := az.choice([-1., 1.], len(u)) * u.to_numpy() - X["EVENTO"].costo.to_numpy()).mean() / w.std() * len(w) ** .5 for _ in range(2000)]); a = e.index // 10000
        q.append(dict(id=f["id"], dias=len(e), bruto=u.mean(), costo=X["EVENTO"].costo.mean(), neto=e.mean(), net_sd=e.mean() / s, t=t, contra_control=(e.mean() - n.mean()) / (e.var() / len(e) + n.var() / len(n)) ** .5, desde2022=e[a >= 2022].mean(), pares=e[a % 2 == 0].mean(), impares=e[a % 2 == 1].mean(), costo_mov=X["EVENTO"].costo.mean() / s))
    T = pd.DataFrame(q).sort_values("t", ascending=False); r = orden(-T.costo_mov, T.net_sd); p = float(np.mean([orden(-T.costo_mov, az.permutation(T.net_sd)) >= r for _ in range(5000)])); b = orden(-T.costo_mov, T.bruto / (T.neto / T.net_sd)); tope = float(np.quantile(np.max(azar, 0), .95)); k = T.costo_mov.rank() <= len(T) / 3
    print(T.round(3).to_string(index=False)); R = dict(ideas=len(T), orden_neto=round(r, 3), p=p, orden_bruto=round(b, 3), tercio_barato=round(T.net_sd[k].mean(), 4), resto=round(T.net_sd[~k].mean(), 4), tope_azar_t=round(tope, 2), mejor_t=round(T.t.max(), 2)); print(R)
    (ACA / "juicio.json").write_text(json.dumps(dict(resumen=R, ideas=T.round(4).to_dict("records")), indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__": main()
