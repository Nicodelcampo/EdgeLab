import io
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

from edgelab.costos import tabla
from edgelab.holdout import mascara_a5_desc

ROOT = Path(__file__).parent


def study(pair):
    c, d = pair
    assert mascara_a5_desc([d.replace("-", "")])[0]
    url = f"https://data.binance.vision/data/futures/um/daily/aggTrades/{c}USDT/{c}USDT-aggTrades-{d}.zip"
    with urllib.request.urlopen(url, timeout=45) as r:
        a = pd.read_csv(io.BytesIO(r.read()), compression="zip", usecols=[1, 5, 6])
    p, t, m = a.to_numpy().T
    p = p.astype(float)
    t = t.astype("int64")
    assert a.iloc[:, 2].dtype == bool and np.all(np.diff(t) >= 0)
    s = np.where(m, -1, 1)
    idx = np.flatnonzero(s[1:] * np.diff(p) > 0) + 1
    idx = idx[np.unique(t[idx] // 60000, return_index=True)[1]]
    start = np.searchsorted(t, t[idx] + 1000)
    end = np.searchsorted(t, t[idx] + 6000)
    k = end < len(t)
    idx, start, end = idx[k], start[k], end[k]
    k = (t[start] - t[idx] <= 2000) & (t[end] - t[idx] <= 7000)
    ret = (s[idx] * (p[end] / p[start] - 1) * 10000)[k]
    fee = 2 * tabla()["all_escenario_bp"]["bn"]
    return [c, d, len(ret), ret.mean(), ret.mean() - fee, -ret.mean() - fee]


if __name__ == "__main__":
    x = pd.read_csv(ROOT / "flujos.csv")
    coins = sorted(x[x.fecha.str.startswith("2025-02")].coin.unique())[:8]
    pairs = [
        (c, d)
        for d in ["2025-07-10", "2026-02-10", "2026-03-10", "2026-07-10"]
        for c in coins
    ]
    with ThreadPoolExecutor(4) as pool:
        results = [pool.submit(study, p) for p in pairs]
        rows = []
        for p, f in zip(pairs, results):
            try:
                rows.append(f.result())
            except (OSError, ValueError, AssertionError) as exc:
                print(p, repr(exc), flush=True)
    pd.DataFrame(rows, columns=["coin", "date", "n", "gross", "net", "inverse"]).to_csv(
        ROOT / "proxy56.csv", index=False
    )
