"""Operaciones de Kalshi de las 24 horas previas a cada partido de 2026 (días DESC). Uso: python bajar_operaciones.py <unido.parquet> <carpeta>. Retoma donde quedó. K68: sin futuros."""
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).parents[1] / "kalshi_quien_espera_20270102"))
from bajar_2026 import a5_bloque, centavos, dia, paginas


def una(x):
    tk, ini = x; u = f"historical/trades?ticker={tk}&limit=1000&min_ts={ini - 86400}&max_ts={ini}"
    return [(tk, int(pd.Timestamp(t["created_time"]).timestamp()), centavos(t), float(t.get("count_fp") or t.get("count")), t["taker_side"] == "yes") for t in paginas(u, "trades") if a5_bloque(dia(t["created_time"])) == "DESC"]


if __name__ == "__main__":
    u = pd.read_parquet(sys.argv[1]); u = u[(u.fecha >= "2026-01-01") & (u.vol > 0)].sample(frac=1, random_state=7); L = [(a, int(b.timestamp())) for a, b in zip(u.ticker, u.inicio)]; P = Path(sys.argv[2])
    for i in range(0, len(L), 400):
        f = P / f"o26-{i:05d}.parquet"
        if f.exists(): continue
        with ThreadPoolExecutor(6) as ex: r = [y for z in ex.map(una, L[i:i + 400]) for y in z]
        pd.DataFrame(r, columns=["ticker", "seg", "p", "n", "compra"]).to_parquet(f); print(i, "de", len(L), len(r), time.strftime("%H:%M:%S"), flush=True)
    print("LISTO", flush=True)
