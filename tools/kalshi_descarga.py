"""Baja de la API pública de Kalshi (sin clave) los contratos ya liquidados de una serie, con compra y venta por minuto. Sólo días de DESC:
la lista de eventos no trae resultados y los demás días no se piden. Salida: un JSON por línea y por evento, fuera del repositorio; si se corta, sigue.
Uso: python tools/kalshi_descarga.py KXINX SALIDA.jsonl [--desde-min 245 --hasta-min 50]"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

if str(Path(__file__).resolve().parents[1]) not in sys.path: sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from edgelab.holdout import a5_bloque  # noqa: E402

API = "https://external-api.kalshi.com/trade-api/v2"
MESES = {m: i + 1 for i, m in enumerate("JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split())}


def dia_de(evento: str) -> int | None:
    """Día del contrato (AAAAMMDD) según el nombre del evento: KXINX-26JUN10H1600 → 20260610. None si no se entiende."""
    m = re.match(r"[A-Z0-9]+-(\d{2})([A-Z]{3})(\d{2})", evento)
    return (2000 + int(m[1])) * 10000 + MESES[m[2]] * 100 + int(m[3]) if m and m[2] in MESES else None


def solo_desc(eventos: list[str]) -> list[str]:
    """Los eventos de días DESC. El que no se puede fechar queda afuera."""
    return sorted({e for e in eventos if (d := dia_de(e)) and a5_bloque(d) == "DESC"})


def pedir(camino: str, **q) -> dict:
    for k in range(9):
        try:
            r = urllib.request.Request(f"{API}{camino}?{urllib.parse.urlencode(q)}", headers={"User-Agent": "research-client"})
            with urllib.request.urlopen(r, timeout=30) as f: return json.load(f)
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504): raise
        except (urllib.error.URLError, TimeoutError): pass
        time.sleep(0.5 * 1.6 ** k)
    raise RuntimeError(f"la API no respondió: {camino}")


def paginar(camino: str, clave: str, **q) -> list[dict]:
    filas: list[dict] = []; cursor = ""
    while True:
        r = pedir(camino, **q, **({"cursor": cursor} if cursor else {})); filas += r.get(clave) or []; cursor = r.get("cursor") or ""
        if not cursor: return filas


def bajar_evento(evento: str, desde_min: int, hasta_min: int) -> dict:
    salida = []
    for m in paginar("/historical/markets", "markets", event_ticker=evento, limit=1000):
        if m.get("result") not in ("yes", "no"): continue
        fin = int(dt.datetime.fromisoformat(m["close_time"].replace("Z", "+00:00")).timestamp())
        fila = {k: m.get(k) for k in ("ticker", "close_time", "strike_type", "floor_strike", "cap_strike", "result", "volume_fp")}; fila["velas"] = []
        if float(m.get("volume_fp") or 0) > 0:
            v = pedir(f"/historical/markets/{m['ticker']}/candlesticks", start_ts=fin - 60 * desde_min, end_ts=fin - 60 * hasta_min, period_interval=1)
            fila["velas"] = [[c["end_period_ts"], c["yes_bid"]["close"], c["yes_ask"]["close"], c["open_interest"]] for c in v.get("candlesticks") or []]
        salida.append(fila)
    return {"evento": evento, "dia": dia_de(evento), "contratos": salida}


def main() -> int:
    p = argparse.ArgumentParser(); p.add_argument("serie"); p.add_argument("salida", type=Path)
    p.add_argument("--desde-min", type=int, default=245); p.add_argument("--hasta-min", type=int, default=50); p.add_argument("--hilos", type=int, default=3)
    a = p.parse_args()
    if Path(__file__).resolve().parents[1] in a.salida.resolve().parents: p.error("la salida va fuera del repositorio: es público")
    hechos = {json.loads(x)["evento"] for x in a.salida.read_text().splitlines()} if a.salida.exists() else set()
    todos = solo_desc([e["event_ticker"] for e in paginar("/events", "events", series_ticker=a.serie, limit=200)])
    faltan = [e for e in todos if e not in hechos]; print(f"{a.serie}: {len(todos)} eventos DESC, faltan {len(faltan)}", flush=True)
    with ThreadPoolExecutor(a.hilos) as ex, a.salida.open("a") as f:
        for i, r in enumerate(ex.map(lambda e: bajar_evento(e, a.desde_min, a.hasta_min), faltan)):
            f.write(json.dumps(r) + "\n"); f.flush()
            if i % 50 == 0: print(i, r["evento"], len(r["contratos"]), flush=True)
    return 0


if __name__ == "__main__": raise SystemExit(main())
