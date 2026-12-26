"""Baja de OANDA (Hugging Face, bunqi) sólo los meses con días DESC, desde 2010. Uso: bajar.py <carpeta>."""
import calendar, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, "/home/user/EdgeLab")
from edgelab.holdout import a5_bloque
Q = ["BCOUSD_Brent-Crude-Oil", "SUGARUSD_Sugar", "USDSEK_USDSEK", "USDMXN_USDMXN", "USDZAR_USDZAR", "USDNOK_USDNOK", "USDSGD_USDSGD"]; T = Path(sys.argv[1]); T.mkdir(exist_ok=True)
def uno(x):
    n, a, m = x; u = calendar.monthrange(a, m)[1]; f = T / f"{n[:6]}_{a}{m:02d}.parquet"
    if f.exists(): return "ya"
    for k in range(4):
        try:
            b = urllib.request.urlopen(f"https://huggingface.co/datasets/bunqi/OANDA_{n}/resolve/main/1/OANDA_{n}_1_{a}-{m:02d}-01_to_{a}-{m:02d}-{u}.parquet", timeout=40).read(); time.sleep(.3); f.write_bytes(b); return "ok"
        except Exception as e:
            if "404" in str(e): return f"{n} {a}-{m:02d} 404"
            time.sleep(20 * (k + 1))
    return f"{n} {a}-{m:02d} falla"
L = [(n, a, m) for n in Q for a in range(2010, 2027) for m in range(1, 13) if (a, m) <= (2026, 8) and any(a5_bloque(a * 10000 + m * 100 + d) == "DESC" for d in range(1, calendar.monthrange(a, m)[1] + 1))]
with ThreadPoolExecutor(2) as p: R = list(p.map(uno, L))
print(len(L), "meses;", R.count("ok"), "bajados;", R.count("ya"), "ya"); print(*[r for r in R if r not in ("ok", "ya")][:20], sep="\n")
