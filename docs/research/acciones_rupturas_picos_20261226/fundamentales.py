"""Balances (hora de presentación), acciones en circulación y sector. Uso: python -I fundamentales.py <tmp>. Fuentes: FinzData en Hugging Face (8-K 2.02) y data.sec.gov."""
import json, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np, pandas as pd
T = Path(sys.argv[1]); UA = "Mozilla/5.0 research-client"


def baja(u):
    for k in range(4):
        r = subprocess.run(["curl", "-s", "-m", "40", "-A", UA, "-w", "\n%{http_code}", u], capture_output=True).stdout.decode("utf8", "replace").rsplit("\n", 1); time.sleep(.35)
        if r[-1] == "200": return json.loads(r[0])
        if r[-1] == "404": return None
        time.sleep(3 * (k + 1))


e = pd.read_parquet(T / "f/earn.parquet"); mapa = e.drop_duplicates("ticker").set_index("ticker").cik
tk = sorted(set().union(*[set(np.load(f)["tk"].tolist()) for f in T.glob("p_*.npz")])); cik = sorted({int(mapa[k]) for k in tk if k in mapa.index}); print("símbolos", len(tk), "con CIK", len(cik), flush=True)
f = T / "acciones.parquet"
if not f.exists():
    def q(z): a, t = z; d = baja(f"https://data.sec.gov/api/xbrl/frames/dei/EntityCommonStockSharesOutstanding/shares/CY{a}Q{t}I.json"); return [(x["cik"], x["end"], x["val"]) for x in d["data"]] if d else []
    with ThreadPoolExecutor(2) as p: R = [y for z in p.map(q, [(a, t) for a in range(2010, 2027) for t in (1, 2, 3, 4)]) for y in z]
    pd.DataFrame(R, columns=["cik", "fin", "acc"]).to_parquet(f); print("acciones", len(R), flush=True)
s = T / "sector.json"; S = json.loads(s.read_text()) if s.exists() else {}
def h(c): d = baja(f"https://data.sec.gov/submissions/CIK{c:010d}.json"); return c, (d or {}).get("sic", "")
with ThreadPoolExecutor(2) as p:
    for i, (c, v) in enumerate(p.map(h, [c for c in cik if str(c) not in S])): S[str(c)] = v
s.write_text(json.dumps(S)); print("sectores", len(S), flush=True)
