"""Descriptivo, pensado DESPUÉS de medir las reglas: cuánto gana, sin comisión, el que dejó la orden puesta contra el que cruzó, en todas las operaciones de las últimas 4 horas.
Supone que te tocan las mismas operaciones que al conjunto de los que esperan: con la cola real sería peor. K68: todo en el mismo contrato.
Uso: PYTHONPATH=. python docs/research/kalshi_indices_petroleo_20270102/quien_cobra.py /dev/shm/kal"""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

AQUI = Path(__file__).resolve().parent
_s = importlib.util.spec_from_file_location("medir_kalshi", AQUI / "medir.py"); M = importlib.util.module_from_spec(_s); _s.loader.exec_module(M)


def main():
    c, t = M.cargar(Path(sys.argv[1])); x = t.merge(c[["ticker", "mercado", "dia", "result", "close_time"]], on="ticker"); falta = (x.close_time - x.ns) / 3.6e12; x = x[(falta > 0) & (falta <= 4)]
    si = x.taker_side == "yes"; pago = np.where(si, x.yes_price, 100 - x.yes_price); x["espera"] = pago - 100.0 * (si == (x.result == "yes")); x["compro"] = np.where(si, "SI", "NO")
    x["precio"] = pd.cut(pago, [0, 15, 35, 65, 85, 100], labels=["1-15", "16-35", "36-65", "66-85", "86-99"]); x["anio"] = x.dia // 10000; filas = []
    def celda(y, **q):
        m, e = M.por_dia(y, "espera"); filas.append({**q, "operaciones": len(y), "dias": int(y.dia.nunique()), "gana_el_que_espera_c": round(m, 2), "t": round(e, 2), "por_contrato_c": round(float(np.average(y.espera, weights=y["count"])), 2)})
    celda(x, corte="todo", valor="")
    for k in ("mercado", "anio", "compro", "precio"):
        for v, y in x.groupby(k, observed=True): celda(y, corte=k, valor=str(v))
    print(pd.DataFrame(filas).to_string(index=False)); (AQUI / "QUIEN_COBRA.json").write_text(json.dumps(filas, ensure_ascii=False, indent=1))


if __name__ == "__main__": main()
