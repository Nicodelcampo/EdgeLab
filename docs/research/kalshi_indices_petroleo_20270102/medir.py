"""Mide las cuatro reglas de IDEAS.md con operaciones reales de Kalshi (las arma tools/kalshi_operaciones.py). K68: no compara precios entre sesiones; todo empieza y termina en el mismo contrato.
Uso: PYTHONPATH=. python docs/research/kalshi_indices_petroleo_20270102/medir.py /dev/shm/kal"""
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from edgelab.sdk.tanda import exigir_subido

AQUI = Path(__file__).resolve().parent
MERCADOS = ("S&P", "NASDAQ", "PETROLEO")


def comision(p): return 0.07 * p * (1 - p)


def cargar(carpeta):
    from tools.kalshi_operaciones import dia_de, solo_desc
    c = pd.read_parquet(carpeta / "contratos.parquet").drop_duplicates("ticker"); t = pd.read_parquet(carpeta / "operaciones.parquet")
    assert set(c.event_ticker) == solo_desc(c.event_ticker)
    c["mercado"] = np.where(c.ticker.str.contains("NASDAQ"), "NASDAQ", np.where(c.ticker.str.contains("WTI"), "PETROLEO", "S&P"))
    c["rango"] = c.ticker.str.contains(r"-B[\d.]+$"); c["dia"] = c.event_ticker.map({e: dia_de(e) for e in c.event_ticker.unique()})
    t["ns"] = pd.to_datetime(t.created_time, utc=True).dt.as_unit("ns").astype("int64")
    for k in ("open_time", "close_time"): c[k] = pd.to_datetime(c[k], utc=True).dt.as_unit("ns").astype("int64")
    return c[c.ticker.isin(t.ticker.unique())].reset_index(drop=True), t.sort_values(["ticker", "ns"])


def operaciones(c, t):
    """Una fila por contrato, momento y regla. Se decide con la última operación previa y se entra en la primera compra real del mismo lado."""
    G = {k: (g.ns.to_numpy(), g["count"].to_numpy(), g.yes_price.to_numpy() / 100, (g.taker_side == "yes").to_numpy()) for k, g in t.groupby("ticker", sort=False)}; filas = []
    for r in c.itertuples():
        ns, n, p, es_si = G[r.ticker]; gana = r.result == "yes"
        for h in (4, 1):
            m = r.close_time - h * 3600 * 10 ** 9; i = int(np.searchsorted(ns, m, side="right"))
            if r.open_time >= m or i == 0 or n[:i].sum() < 100 or m - ns[i - 1] > 3600 * 10 ** 9: continue
            q = p[i - 1]; reglas = []
            if q <= .15: reglas.append(("BARATO", "no"))
            if q >= .85: reglas.append(("CARO", "si"))
            if r.rango and .15 < q <= .50: reglas.append(("RANGO", "no"))
            if not r.rango and .35 <= q <= .65: reglas.append(("CENTRO", "no"))
            j = int(np.searchsorted(ns, m + 1800 * 10 ** 9, side="right"))
            for regla, lado in reglas:
                d = {"mercado": r.mercado, "dia": r.dia, "evento": r.event_ticker, "hora": h, "regla": regla, "visto": q, "si": gana}
                for nombre, l in (("", lado), ("contra_", "si" if lado == "no" else "no")):
                    k = np.flatnonzero(es_si[i:j] == (l == "si")); pago = np.nan if not len(k) else (p[i + k[0]] if l == "si" else 1 - p[i + k[0]])
                    d[nombre + "pago"] = pago; d[nombre + "bruto"] = 100 * ((gana == (l == "si")) - pago); d[nombre + "neto"] = d[nombre + "bruto"] - 100 * comision(pago)
                filas.append(d)
    return pd.DataFrame(filas)


def por_dia(x, col):
    """Media por contrato y t agrupado por día: los contratos del mismo día dependen del mismo cierre."""
    g = x.groupby("dia")[col].agg(["sum", "size"]); n = g["size"].sum(); m = g["sum"].sum() / n; r = g["sum"] - m * g["size"]
    return m, m / (math.sqrt((r ** 2).sum() * len(g) / max(len(g) - 1, 1)) / n) if len(g) > 2 and (r ** 2).sum() > 0 else float("nan")


def resumen(todo, corte):
    x = todo[todo.pago.notna()]; m, t = por_dia(x, "neto"); a, b = x[x.dia <= corte], x[x.dia > corte]
    return {"avisos": len(todo), "n": len(x), "dias": int(x.dia.nunique()), "pago_c": round(100 * x.pago.mean(), 1), "bruto": round(x.bruto.mean(), 2), "neto": round(m, 2), "t": round(t, 2), "castigo": round(m - 1, 2),
            "pct_puesto": round(100 * x.neto.sum() / (100 * x.pago.sum()), 2), "contra": round(x.contra_neto.mean(), 2), "visto": round(100 * x.visto.mean(), 1), "salio_si": round(100 * x.si.mean(), 1),
            "mitad1": round(a.neto.mean(), 2), "mitad2": round(b.neto.mean(), 2)}


def main():
    exigir_subido(AQUI); c, t = cargar(Path(sys.argv[1])); d = operaciones(c, t); filas = []; pasa = {}
    for (r, h), x in d.groupby(["regla", "hora"]):
        corte = np.median(x[x.pago.notna()].dia.unique()); celdas = []
        for s in ("TODOS", *MERCADOS):
            y = x if s == "TODOS" else x[x.mercado == s]
            if y.pago.notna().sum() > 2: celdas.append({"regla": r, "horas": h, "mercado": s, **resumen(y, corte)})
        filas += celdas; a = celdas[0]
        pasa[f"{r}_{h}h"] = bool(a["t"] >= 2.5 and a["castigo"] > 0 and a["mitad1"] > 0 and a["mitad2"] > 0 and sum(z["neto"] > 0 for z in celdas[1:]) >= 2)
    print(c.dia.min(), c.dia.max(), len(c), "contratos,", len(t), "operaciones"); print(pd.DataFrame(filas).to_string(index=False)); print(pasa)
    k = d.drop_duplicates(["evento", "hora", "visto", "si", "regla"]).assign(anio=d.dia // 10000); print(k[k.pago.notna()].groupby(["regla", "hora", "anio"]).neto.agg(["size", "mean"]).round(2).unstack().to_string())
    (AQUI / "RESULTADOS.json").write_text(json.dumps({"desde": int(c.dia.min()), "hasta": int(c.dia.max()), "celdas": filas, "pasa": pasa}, ensure_ascii=False, indent=1, default=float))


if __name__ == "__main__": main()
