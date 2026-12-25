"""Baja de OANDA (Hugging Face, bunqi) sólo los meses con días DESC. Uso: bajar.py <carpeta_temporal>."""
import calendar, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, "/home/user/EdgeLab")
from edgelab.holdout import a5_bloque
Q = {"XPTUSD_Platinum": (2005, 1, 2026, 8), "XPDUSD_Palladium": (2005, 1, 2026, 8), "XAUUSD_Gold": (2005, 1, 2008, 2), "XAGUSD_Silver": (2005, 1, 2008, 3), "XCUUSD_Copper": (2005, 1, 2012, 5)}
T = Path(sys.argv[1])
def uno(x):
    n, a, m = x; u = calendar.monthrange(a, m)[1]; f = T / f"{n[:6]}_{a}{m:02d}.parquet"
    if f.exists(): return "ya"
    try:
        b = urllib.request.urlopen(f"https://huggingface.co/datasets/bunqi/OANDA_{n}/resolve/main/1/OANDA_{n}_1_{a}-{m:02d}-01_to_{a}-{m:02d}-{u}.parquet", timeout=40).read(); time.sleep(0.4); f.write_bytes(b); return "ok"
    except Exception as e: return f"{n} {a}-{m:02d} {e}"
L = [(n, a, m) for n, (a0, m0, a1, m1) in Q.items() for a in range(a0, a1 + 1) for m in range(1, 13) if a0 * 12 + m0 <= a * 12 + m <= a1 * 12 + m1 and any(a5_bloque(a * 10000 + m * 100 + d) == "DESC" for d in range(1, calendar.monthrange(a, m)[1] + 1))]
with ThreadPoolExecutor(2) as p: R = list(p.map(uno, L))
print(len(L), "meses;", R.count("ok"), "bajados;", R.count("ya"), "ya estaban"); print(*[r for r in R if r not in ("ok", "ya")][:15], sep="\n")
