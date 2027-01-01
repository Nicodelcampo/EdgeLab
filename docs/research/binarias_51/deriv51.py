"""Consulta pública sin comprar contratos. La latencia de consulta no mide ejecuciones."""

import json, time, datetime
from websockets.sync.client import connect
from pathlib import Path
import csv


def observar():
    with connect(
        "wss://api.derivws.com/trading/v1/options/ws/public", open_timeout=10
    ) as ws:
        for par in ["AUDJPY", "USDJPY", "EURJPY", "GBPJPY", "EURGBP"]:
            sym = "frx" + par
            ws.send(json.dumps(dict(contracts_for=sym)))
            catalog = json.loads(ws.recv(timeout=10))["contracts_for"]["available"]
            for lado in ("PUT", "CALL"):
                limites = [
                    x["min_contract_duration"]
                    for x in catalog
                    if x["contract_type"] == lado and x["expiry_type"] == "intraday"
                ]
                for plazo in [5, 15]:
                    r = dict(
                        utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                        par=par,
                        lado=lado,
                        minimo="|".join(limites),
                        minutos=plazo,
                    )
                    req = dict(
                        proposal=1,
                        amount=10,
                        basis="stake",
                        contract_type=lado,
                        currency="USD",
                        duration=plazo,
                        duration_unit="m",
                        underlying_symbol=sym,
                    )
                    t = time.perf_counter()
                    ws.send(json.dumps(req))
                    a = json.loads(ws.recv(timeout=10))
                    v = a.get("proposal", {})
                    yield dict(
                        **r,
                        ms=round(1000 * (time.perf_counter() - t)),
                        pago=round(float(v["payout"]) / float(v["ask_price"]) - 1, 5)
                        if v.get("ask_price")
                        else "",
                        error=a.get("error", {}).get("message", ""),
                    )
                    time.sleep(0.3)


if __name__ == "__main__":
    filas = list(observar())
    with Path("DERIV51.csv").open("x", newline="") as f:
        w = csv.DictWriter(f, fieldnames=filas[0], lineterminator="\n")
        w.writeheader()
        w.writerows(filas)
