"""¿La ruptura con contexto rinde más el día después del balance de una gigante? Se vio en ORB_NQ 2018+; acá se mira donde no se eligió: otros índices, otra ruptura y años previos. Sólo DESC. Uso: balance_y_ruptura.py → BALANCE_Y_RUPTURA.csv

K68: excluye — lo mismo que reglas.py."""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

DIR = Path(__file__).resolve().parent; sys.path.insert(0, str(DIR))
import reglas as G  # noqa: E402
from reglas import F, S  # noqa: E402

E = {e["id"]: e["ficha"] for e in json.loads((G.ROOT / "config/estrategias.json").read_text(encoding="utf-8"))["estrategias"] if e["id"] in ("ORB_NQ", "RUPTURA_PREVIA")}


def _m(a):
    k, sym = a; M = S.cargar_con_pasado(sym, ("DESC",)); o = F.operar(M, dict(E[k], id=k, mercados=[sym], costo="hora")); b = pd.Series(G.tras_balance(M), index=M.ses); o = o[o.clase == "EVENTO"]
    d = o.groupby("fecha").agg(R=("R", "sum"), bruto=("bruto", "sum")).reset_index(); return d.assign(regla=k, mercado=sym, bal=b.reindex(d.fecha).to_numpy(bool))


def fila(n, d):
    e, c = d[d.bal], d[~d.bal]; g = np.random.default_rng(5); x, b = d.R.to_numpy(), d.bal.to_numpy(); dif = e.R.mean() - c.R.mean(); s = np.array([x[p].mean() for p in (g.permutation(len(x))[:b.sum()] for _ in range(4000))]); s = s - (x.sum() - s * b.sum()) / (len(x) - b.sum())
    return dict(caso=n, dias_balance=len(e), neto_balance=e.R.mean(), bruto_balance=e.bruto.mean(), dias_resto=len(c), neto_resto=c.R.mean(), diferencia=dif, p_azar=(s >= dif).mean())


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as ex: D = pd.concat(ex.map(_m, [("ORB_NQ", s) for s in ("NQ", "ES", "YM", "RTY")] + [("RUPTURA_PREVIA", s) for s in ("NQ", "ES")]))
    f = [fila("ORB_NQ, donde se vio (NQ 2018+)", D[(D.regla == "ORB_NQ") & (D.mercado == "NQ") & (D.fecha >= 20180101)]), fila("ORB_NQ, NQ antes de 2018", D[(D.regla == "ORB_NQ") & (D.mercado == "NQ") & (D.fecha < 20180101)])]
    for s in ("ES", "YM", "RTY"): f.append(fila(f"misma regla en {s} 2018+", D[(D.regla == "ORB_NQ") & (D.mercado == s) & (D.fecha >= 20180101)]))
    for s in ("NQ", "ES"): f.append(fila(f"RUPTURA_PREVIA en {s} 2018+", D[(D.regla == "RUPTURA_PREVIA") & (D.mercado == s) & (D.fecha >= 20180101)]))
    T = pd.DataFrame(f).round(4); T.to_csv(DIR / "BALANCE_Y_RUPTURA.csv", index=False, lineterminator="\n"); pd.set_option("display.width", 220); print(T.round(3).to_string())
