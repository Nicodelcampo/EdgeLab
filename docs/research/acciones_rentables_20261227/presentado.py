"""Todo lo que presentó cada empresa a la SEC: formulario, puntos del 8-K y hora. Uso: python -I presentado.py <tmp> <salida.parquet>. Fuente: data.sec.gov."""
# K68: no aplica — no usa precios.
import json, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np, pandas as pd
T = Path(sys.argv[1]); UA = "Mozilla/5.0 research-client"; F = ("424B", "8-K", "SC TO", "425", "SC 13D", "SCHEDULE 13D", "S-1", "S-3", "10-Q", "10-K", "6-K")


def baja(n):
    for k in range(5):
        r = subprocess.run(["curl", "-s", "--compressed", "-m", "40", "-A", UA, "-w", "\n%{http_code}", f"https://data.sec.gov/submissions/{n}"], capture_output=True).stdout.decode("utf8", "replace").rsplit("\n", 1); time.sleep(.45)
        if r[-1] == "200": return json.loads(r[0])
        if r[-1] == "404": return None
        time.sleep(4 * (k + 1))
    print("falló", n, flush=True)


def tabla(c, d): z = pd.DataFrame({k: d[k] for k in ("form", "items", "acceptanceDateTime", "filingDate")}); z = z[z.form.str.startswith(F)]; z.insert(0, "cik", c); return z


def empresa(c):
    d = baja(f"CIK{c:010d}.json")
    if d is None: return None
    r = [tabla(c, d["filings"]["recent"])]
    for f in d["filings"].get("files", []):
        if f["filingTo"] >= "2003-01-01" and (x := baja(f["name"])): r.append(tabla(c, x))
    return pd.concat(r)


if __name__ == "__main__":
    e = pd.read_parquet(T / "f/earn.parquet"); m = e.drop_duplicates("ticker").set_index("ticker").cik; k = set().union(*[set(np.load(f)["tk"].tolist()) for f in T.glob("p_*.npz")]); C = sorted({int(m[t]) for t in k if t in m.index}); print(len(k), "símbolos;", len(C), "empresas", flush=True); R = []; t0 = time.time()
    with ThreadPoolExecutor(4) as p:
        for i, z in enumerate(p.map(empresa, C)):
            if z is not None: R.append(z)
            if i % 400 == 0: print(i, round(time.time() - t0), flush=True)
    R = pd.concat(R, ignore_index=True); R.form = R.form.astype("category"); R.to_parquet(sys.argv[2], compression="zstd"); print(len(R), "presentaciones", round(time.time() - t0), flush=True)
