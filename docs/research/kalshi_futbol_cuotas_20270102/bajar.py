"""Contratos de partidos de fútbol en Kalshi (sólo los que cerraron en días DESC), con los nombres de los equipos. Uso: python bajar.py <carpeta fuera del repo> <series.json>. K68: sin futuros."""
import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).parents[1] / "kalshi_quien_espera_20270102"))
from bajar_2026 import a5_bloque, dia, paginas

LIGAS = {"KXEPLGAME": "E0", "KXEFLCHAMPIONSHIPGAME": "E1", "KXEFLL1GAME": "E2", "KXEFLL2GAME": "E3", "KXLALIGAGAME": "SP1", "KXLALIGA2GAME": "SP2", "KXLIGUE1GAME": "F1", "KXLIGUE2GAME": "F2", "KXSERIEAGAME": "I1", "KXSERIEBGAME": "I2", "KXBUNDESLIGAGAME": "D1", "KXBUNDESLIGA2GAME": "D2", "KXEREDIVISIEGAME": "N1", "KXSUPERLIGGAME": "T1", "KXBELGIANPLGAME": "B1", "KXLIGAPORTUGALGAME": "P1", "KXSLGREECEGAME": "G1", "KXSCOTTISHPREMGAME": "SC0", "KXMLSGAME": "USA", "KXBRASILEIROGAME": "BRA", "KXLIGAMXGAME": "MEX", "KXARGPREMDIVGAME": "ARG"}


def una(s):
    r = []
    for m in paginas(f"historical/markets?series_ticker={s}&limit=1000", "markets"):
        if a5_bloque(dia(m["close_time"])) != "DESC" or m.get("result") not in ("yes", "no"): continue
        x = re.search(r"(?:the|in) (.+?) vs\.? (.+?) (?:professional|men's|[A-Z][\w .]*(?:soccer|game|match)|soccer|game|match)", m["rules_primary"]); r.append((s, LIGAS[s], m["ticker"], m["event_ticker"], m.get("yes_sub_title"), x and x[1], x and x[2], m["rules_primary"][:260], m["result"] == "yes", m["close_time"], m.get("occurrence_datetime"), float(m.get("volume_fp") or m.get("volume") or 0)))
    return r


if __name__ == "__main__":
    hay = {x["ticker"] for x in json.load(open(sys.argv[2]))["series"]}; print("sin serie:", [s for s in LIGAS if s not in hay])
    with ThreadPoolExecutor(5) as ex: L = [y for r in ex.map(una, [s for s in LIGAS if s in hay]) for y in r]
    d = pd.DataFrame(L, columns=["serie", "liga", "ticker", "ev", "lado", "a", "b", "regla", "si", "cierre", "previsto", "vol"]); d.to_parquet(Path(sys.argv[1]) / "partidos.parquet"); print(d.assign(mes=d.cierre.str[:7]).pivot_table(index="liga", columns="mes", values="ev", aggfunc="nunique", fill_value=0).to_string()); print("sin nombres", d.a.isna().sum())
