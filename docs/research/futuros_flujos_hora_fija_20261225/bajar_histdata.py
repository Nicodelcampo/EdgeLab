"""Baja velas de 1 minuto de histdata.com y guarda SOLO días DESC (apertura del minuto, UTC). Uso: bajar_histdata.py <carpeta> par:desde:hasta ...

HistData dice EST fija, pero la etiqueta es hora LOCAL de Nueva York todo el año (control_reloj.py): `t` guarda etiqueta + 5 h y `flujos.panel` lo deshace. El sello se aplica al bajar: lo que no es DESC no se guarda.
"""
import http.cookiejar, io, re, ssl, sys, time, urllib.parse, urllib.request, zipfile
from pathlib import Path

import pandas as pd

sys.path.insert(0, "/home/user/EdgeLab")
from edgelab.holdout import a5_bloque

DEST = Path(sys.argv[1]); DEST.mkdir(exist_ok=True)
BASE = "https://www.histdata.com/download-free-forex-historical-data/?/ascii/1-minute-bar-quotes/"


def bajar(par, anio, mes=None):
    jar = http.cookiejar.CookieJar()
    op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar), urllib.request.HTTPSHandler(context=ssl.create_default_context(cafile="/root/.ccr/ca-bundle.crt")))
    ref = BASE + f"{par}/{anio}" + (f"/{mes}" if mes else "")
    h = {"User-Agent": "Mozilla/5.0", "Referer": ref}
    pag = op.open(urllib.request.Request(ref, headers=h), timeout=60).read().decode("utf8", "ignore")
    m = re.search(r'id="tk" value="([0-9a-f]+)"', pag)
    if not m: return None
    dm = f"{anio}{mes:02d}" if mes else str(anio)
    d = urllib.parse.urlencode(dict(tk=m[1], date=str(anio), datemonth=dm, platform="ASCII", timeframe="M1", fxpair=par.upper())).encode()
    b = op.open(urllib.request.Request("https://www.histdata.com/get.php", data=d, headers=h), timeout=100).read()
    if b[:2] != b"PK": return None
    z = zipfile.ZipFile(io.BytesIO(b)); n = [x for x in z.namelist() if x.lower().endswith(".csv")][0]
    t = pd.read_csv(z.open(n), sep=";", header=None, usecols=[0, 1], names=["t", "o"], dtype={"t": str, "o": "f4"})
    loc = pd.to_datetime(t.t, format="%Y%m%d %H%M%S"); utc = (loc + pd.Timedelta(hours=5)).dt.tz_localize("UTC"); ny = utc.dt.tz_convert("America/New_York")
    ses = (ny + pd.Timedelta(hours=6)).dt.strftime("%Y%m%d").astype(int)          # la sesión que abre 18:00 NY lleva la fecha del día siguiente
    ok = {s: a5_bloque(int(s)) == "DESC" for s in ses.unique()}; k = ses.map(ok).to_numpy()
    return pd.DataFrame(dict(t=((utc - pd.Timestamp("1970-01-01", tz="UTC")) // pd.Timedelta(minutes=1)).to_numpy("i4"), o=t.o.to_numpy()))[k]


for arg in sys.argv[2:]:
    par, a, b = arg.split(":")
    for y in range(int(a), int(b) + 1):
        f = DEST / f"{par}_{y}.parquet"
        if f.exists(): continue
        for intento in range(3):
            try:
                d = bajar(par, y)
                if d is None: print(par, y, "sin archivo", flush=True); break
                d.to_parquet(f, compression="zstd", index=False); print(par, y, len(d), flush=True); break
            except Exception as e:
                print(par, y, "error", type(e).__name__, str(e)[:80], flush=True); time.sleep(5 * (intento + 1))
        time.sleep(1)
print("FIN")
