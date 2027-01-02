"""Captura transitoria de costo. Sin órdenes ni identificadores de usuarios."""

import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd
from websockets.sync.client import connect

ROOT = Path(__file__).parent


def stream(v, coins, end, path, detailed=False):
    url = (
        "wss://api.hyperliquid.xyz/ws"
        if v == "h"
        else "wss://fstream.binance.com/public/stream?streams="
        + "/".join(c.lower() + "usdt@depth5@100ms" for c in coins)
    )
    with connect(url, close_timeout=1, max_size=4000000) as w, open(path / v, "w") as f:
        if v == "h":
            for c in coins:
                for typ in ["bbo" if detailed else "l2Book", "trades"]:
                    w.send(
                        json.dumps(
                            {
                                "method": "subscribe",
                                "subscription": {"type": typ, "coin": c},
                            }
                        )
                    )
                time.sleep(0.055)
        while time.time() < end:
            m = json.loads(w.recv(timeout=12))
            now = time.time_ns() // 1000000
            d = m.get("data")
            if not d:
                continue
            if v == "b":
                if not d.get("b") or not d.get("a"):
                    continue
                print(json.dumps([d["s"][:-4], d["T"], now, d["b"], d["a"]]), file=f)
            elif m["channel"] == "bbo" and all(d["bbo"]):
                print(
                    json.dumps(
                        [
                            d["coin"],
                            d["time"],
                            now,
                            *[float(x["px"]) for x in d["bbo"]],
                            *[float(x["sz"]) for x in d["bbo"]],
                        ]
                    ),
                    file=f,
                )
            elif m["channel"] == "l2Book":
                print(
                    json.dumps(
                        [
                            d["coin"],
                            d["time"],
                            now,
                            *[float(x[0]["px"]) for x in d["levels"]],
                        ]
                    ),
                    file=f,
                )
            elif m["channel"] == "trades":
                for t in d:
                    print(
                        json.dumps(
                            [
                                t["coin"],
                                t["time"],
                                now,
                                t["side"],
                                float(t["px"]),
                                *([float(t["sz"])] if detailed else []),
                            ]
                        ),
                        file=f,
                    )


if __name__ == "__main__":
    coins = pd.read_csv(ROOT / "flujos.csv").coin.unique()
    end = time.time() + int(sys.argv[1])
    path = Path(sys.argv[2])
    path.mkdir(exist_ok=False)
    with ThreadPoolExecutor(2) as pool:
        jobs = [
            pool.submit(stream, v, coins, end, path, "--bbo" in sys.argv) for v in "hb"
        ]
        for j in jobs:
            j.result()
