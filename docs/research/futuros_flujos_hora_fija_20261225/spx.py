"""S&P 500 diario 2000-2006 (Yahoo), guardando sólo días DESC."""
import json, sys, urllib.request, ssl
import pandas as pd
sys.path.insert(0, "/home/user/EdgeLab")
from edgelab.holdout import a5_bloque
u = "https://query1.finance.yahoo.com/v8/finance/chart/%5EGSPC?period1=946684800&period2=1167609600&interval=1d"
r = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=60, context=ssl.create_default_context(cafile="/root/.ccr/ca-bundle.crt")))["chart"]["result"][0]
q = r["indicators"]["quote"][0]; s = pd.to_datetime(r["timestamp"], unit="s", utc=True).tz_convert("America/New_York").strftime("%Y%m%d").astype(int)
d = pd.DataFrame(dict(ses=s, o=q["open"], h=q["high"], l=q["low"], c=q["close"])).dropna(); d = d[[a5_bloque(int(x)) == "DESC" for x in d.ses]]
d.to_csv(sys.argv[1], index=False); print(len(d), d.head(2).to_string())
