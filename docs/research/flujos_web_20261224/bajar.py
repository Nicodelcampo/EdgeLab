"""Datos públicos del calendario de liquidación del Tesoro y del RRP de la Fed -> TESORO_NETO.csv (USD miles de millones, < 2026-10-01).

Neto del día = emisión que liquida (aceptado menos lo que toma la Fed) menos lo que vence ese día; un vencimiento en día no hábil paga el hábil siguiente."""
import json
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd
from pandas.tseries.holiday import USFederalHolidayCalendar

FIN = "2026-09-30"; A = "https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/od/auctions_query?format=json&page%5Bsize%5D=10000"
CAMPOS = "security_type,issue_date,maturity_date,announcemt_date,total_accepted,soma_accepted"


def pedir(u):
    with urllib.request.urlopen(u, timeout=60) as r: return json.loads(r.read())


filas = []; p = 1
while True:
    j = pedir(f"{A}&page%5Bnumber%5D={p}&fields={CAMPOS}&filter=issue_date:lte:{FIN}"); filas += j["data"]
    if p >= j["meta"]["total-pages"]: break
    p += 1
T = pd.DataFrame(filas).replace("null", np.nan); T["n"] = (T.total_accepted.astype(float) - T.soma_accepted.astype(float).fillna(0)) / 1e9
hab = pd.offsets.CustomBusinessDay(holidays=USFederalHolidayCalendar().holidays("1979-01-01", "2060-12-31"))
D = pd.bdate_range("2006-01-02", FIN, freq=hab)
def al_habil(x):
    x = pd.to_datetime(x); i = D.searchsorted(x); ok = (x >= D[0]) & (x <= D[-1]) & (i < len(D)); return ok, D[np.minimum(i, len(D) - 1)]
o1, f1 = al_habil(T.issue_date); o2, f2 = al_habil(T.maturity_date); S = pd.DataFrame(index=D)
S["emite"] = T.n[o1].groupby(f1[o1]).sum().reindex(D).fillna(0); S["vence"] = T.n[o2].groupby(f2[o2]).sum().reindex(D).fillna(0); S["neto"] = S.emite - S.vence
r = {}
for y in range(2013, 2027):
    j = pedir(f"https://markets.newyorkfed.org/api/rp/reverserepo/propositions/search.json?startDate={y}-01-01&endDate={y}-{'09-30' if y == 2026 else '12-31'}")
    for q in j["repo"]["operations"]: r[q["operationDate"]] = r.get(q["operationDate"], 0) + (q.get("totalAmtAccepted") or 0) / 1e9
x = pd.Series(r, dtype=float); x.index = pd.to_datetime(x.index); S["rrp_previo"] = x.sort_index().reindex(D).ffill().shift(1)
S.index.name = "dia"; S.round(2).to_csv(Path(__file__).parent / "TESORO_NETO.csv"); print(len(T), S.neto.describe().round(1).to_dict()); print(S.tail(12).round(1)); print(S.groupby(S.index.year).agg(neto=("neto", "sum"), rrp=("rrp_previo", "median")).round(0).T.to_string())
