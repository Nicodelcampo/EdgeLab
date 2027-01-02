"""HistData con las cuatro columnas, para probar reglas congeladas en más países y más años. Guarda SOLO sesiones DESC. Uso: bajar_ohlc.py CARPETA par:desde:hasta ...

La etiqueta de HistData es hora local de Nueva York (ver futuros_flujos_hora_fija_20261225/control_reloj.py). Se sella por la sesión de Nueva York y por la fecha UTC; se guarda en UTC."""
import http.cookiejar, io, re, ssl, sys, time, urllib.parse, urllib.request, zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import pandas as pd
from edgelab.holdout import a5_bloque
BASE = "https://www.histdata.com/download-free-forex-historical-data/?/ascii/1-minute-bar-quotes/"


def bajar(x):
    d, par, y = x; f = d / f"{par}_{y}.parquet"
    if f.exists(): return f.name, "ya estaba"
    for intento in range(3):
        try:
            op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()), urllib.request.HTTPSHandler(context=ssl.create_default_context(cafile="/root/.ccr/ca-bundle.crt"))); ref = f"{BASE}{par}/{y}"; h = {"User-Agent": "Mozilla/5.0", "Referer": ref}
            tk = re.search(r'id="tk" value="([0-9a-f]+)"', op.open(urllib.request.Request(ref, headers=h), timeout=60).read().decode("utf8", "ignore"))[1]
            q = urllib.parse.urlencode(dict(tk=tk, date=str(y), datemonth=str(y), platform="ASCII", timeframe="M1", fxpair=par.upper())).encode(); b = op.open(urllib.request.Request("https://www.histdata.com/get.php", data=q, headers=h), timeout=120).read()
            z = zipfile.ZipFile(io.BytesIO(b)); t = pd.read_csv(z.open([n for n in z.namelist() if n.lower().endswith(".csv")][0]), sep=";", header=None, usecols=range(5), names=["t", *"ohlc"], dtype={"t": str}); break
        except Exception as e: err = repr(e)[:120]; time.sleep(3)
    else: return f.name, "ERROR " + err
    ny = pd.to_datetime(t.t, format="%Y%m%d %H%M%S"); utc = ny.dt.tz_localize("America/New_York", ambiguous="NaT", nonexistent="NaT").dt.tz_convert("UTC"); ses = (ny + pd.Timedelta(hours=6)).dt.strftime("%Y%m%d").astype(int); k = utc.notna(); ud = utc.dt.strftime("%Y%m%d").where(k, "19000101").astype(int)
    ok = {s: a5_bloque(int(s)) == "DESC" for s in {*ses.unique(), *ud[k].unique()}}; k &= ses.map(ok).astype(bool) & ud.map(lambda s: ok.get(s, False))
    r = t.loc[k, list("ohlc")].astype("float32"); r.insert(0, "t", (utc[k] - pd.Timestamp("1970-01-01", tz="UTC")) // pd.Timedelta(minutes=1)); r.to_parquet(f); return f.name, len(r)


if __name__ == "__main__":
    d = Path(sys.argv[1]); d.mkdir(exist_ok=True); X = [(d, p, y) for a in sys.argv[2:] for p, i, j in [a.split(":")] for y in range(int(i), int(j) + 1)]
    with ThreadPoolExecutor(6) as p: print(*[f"{n} {k}" for n, k in p.map(bajar, X)], sep=" | ")
