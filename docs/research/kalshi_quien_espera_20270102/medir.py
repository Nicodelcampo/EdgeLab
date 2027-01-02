"""Ganancia del que esperaba, por categoría, precio y lado. Uso: python medir.py <carpeta de juntar.py> <series.json de la API pública de Kalshi> <salida.json>. K68: sin futuros."""
import json
import sys
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

P = Path(sys.argv[1]); SER = {s["ticker"]: (s.get("category") or "?", s.get("fee_type") or "?") for s in json.load(open(sys.argv[2]))["series"]}
T = duckdb.connect().execute(f"select * from '{P}/res-*.parquet'").df(); viejo = {s[2:]: v for s, v in SER.items() if s.startswith("KX")}
SIN = {"INXD": "Financials", "INXU": "Financials", "INXW": "Financials", "INXY": "Financials", "NASDAQ100D": "Financials", "NASDAQ100U": "Financials", "NASDAQ100W": "Financials"}


def info(s): return SER.get(s) or viejo.get(s) or (SIN.get(s, "?"), "quadratic")


d = {s: info(s) for s in T.serie.unique()}; T["cat"] = T.serie.map(lambda s: "Combinadas" if "MULTIGAME" in s or "MVE" in s else d[s][0]); T["fee"] = T.serie.map(lambda s: .0175 if "maker" in d[s][1] else 0.)
medio = T.cobrado / T.contratos / 100; T["com"] = T.fee * medio * (1 - medio) * 100 * T.contratos; T["neto"] = T.cobrado - T.pagado - T.com; print("operaciones", int(T.ops.sum()), "contratos M", round(T.contratos.sum() / 1e6), "sin categoría %", round(100 * T[T.cat == "?"].contratos.sum() / T.contratos.sum(), 1))


def res(x):
    """Centavos por contrato del que espera. t agrupado por evento, con tope por evento para que una final no decida todo."""
    if not len(x): return None
    g = x.groupby("ev")[["neto", "contratos", "uno", "ops"]].sum(); m = x.groupby("mes")[["neto", "contratos", "uno", "ops"]].sum(); w = g.contratos.clip(upper=g.contratos.quantile(.95) if len(g) > 20 else None); y = g.neto / g.contratos; c = (w * y).sum() / w.sum(); se = float(np.sqrt((w ** 2 * (y - c) ** 2).sum()) / w.sum()); b = m.neto / m.contratos
    return {"eventos": len(g), "M contratos": round(x.contratos.sum() / 1e6, 1), "por contrato": round(x.neto.sum() / x.contratos.sum(), 2), "con tope": round(float(c), 2), "t": round(float(c / se), 1) if se else None, "igual por operación": round(x.uno.sum() / x.ops.sum(), 2), "meses a favor": f"{int((b > 0).sum())}/{len(b)}"}


S = {}; serio = {"Financials", "Crypto", "Economics", "Companies", "Commodities"}; T["par"] = T.mes.rank(method="dense").astype(int) % 2 == 0; afic = ~T.cat.isin(serio) & (T.cat != "?"); barato = T.tramo.isin([1, 6])
S["principal: vender SÍ de 1 a 15, aficionados"] = res(T[afic & barato & (T.lado == "yes")]); S["control: el NO a la misma altura"] = res(T[afic & barato & (T.lado == "no")]); S["principal en los serios"] = res(T[~afic & barato & (T.lado == "yes")]); S["cualquier SÍ, aficionados"] = res(T[afic & (T.lado == "yes")]); S["cualquier NO, aficionados"] = res(T[afic & (T.lado == "no")])
for n, v in S.items(): print(n, v)
S["por categoría"] = {}
for cat, x in sorted(T.groupby("cat"), key=lambda z: -z[1].contratos.sum()):
    S["por categoría"][cat] = {f"{l} {'1-15' if b else '16-99'} {n}": res(x[(x.lado == l) & (x.tramo.isin([1, 6]) == b) & q]) for l in ("yes", "no") for b in (True, False) for n, q in (("elige", ~x.par), ("lee", x.par))}; print("==", cat); print(pd.DataFrame(S["por categoría"][cat]).T.to_string())
x = T[afic]; S["por tramo"] = {f"{l} {t}": res(x[(x.lado == l) & (x.tramo == t)]) for l in ("yes", "no") for t in (1, 6, 16, 36, 66, 86)}; print(pd.DataFrame(S["por tramo"]).T.to_string()); S["por horas al cierre"] = {f"{l} desde {h} h": res(x[(x.lado == l) & (x.horas == h)]) for l in ("yes", "no") for h in (0, 1, 6, 24, 168)}; print(pd.DataFrame(S["por horas al cierre"]).T.to_string())
Path(sys.argv[3]).write_text(json.dumps(S, indent=1, ensure_ascii=False))
