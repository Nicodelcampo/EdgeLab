"""Baja velas de 15 minutos y funding de TODOS los perpetuos USDT de Binance (vivos y dados de baja), sólo meses con días DESC.

Uso: bajar.py indice | velas | funding | oi
Guarda un panel compacto por mes (tiempo x moneda) en TMP; no guarda los zip. Cada fila se filtra por día DESC antes de guardarse.
"""
import datetime as dt
import http.client
import io
import json
import re
import ssl
import sys
import threading
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

sys.path.insert(0, "/home/user/EdgeLab")
from edgelab.holdout import a5_bloque  # noqa: E402

TMP = Path("/tmp/claude-0/-home-user-EdgeLab/c1d99ed7-90f8-5ca5-8a93-7e5ff1aefe21/scratchpad/n2")
PROXY = ("127.0.0.1", int(__import__("os").environ["HTTPS_PROXY"].rsplit(":", 1)[1].strip("/")))
CTX = ssl.create_default_context(cafile="/root/.ccr/ca-bundle.crt")
LOCAL = threading.local()
BUCKET = "s3-ap-northeast-1.amazonaws.com"
DATOS = "data.binance.vision"


def traer(host, ruta, intentos=5):
    for i in range(intentos):
        con = getattr(LOCAL, host, None)
        try:
            if con is None:
                con = http.client.HTTPSConnection(*PROXY, context=CTX, timeout=60)
                con.set_tunnel(host, 443)
                setattr(LOCAL, host, con)
            con.request("GET", ruta, headers={"User-Agent": "curl/8"})
            r = con.getresponse()
            b = r.read()
            if r.status == 404:
                return None
            if r.status == 200:
                return b
        except Exception:
            pass
        try:
            con.close()
        except Exception:
            pass
        setattr(LOCAL, host, None)
        threading.Event().wait(0.5 * (i + 1))
    return "ERROR"


def desc_del_mes(a, m):
    d, out = dt.date(a, m, 1), []
    while d.month == m:
        if a5_bloque(int(d.strftime("%Y%m%d"))) == "DESC":
            out.append(d)
        d += dt.timedelta(days=1)
    return out


MESES = [(a, m) for a in range(2020, 2027) for m in range(1, 13) if desc_del_mes(a, m)]


def listar(prefijo, delim=True):
    claves, marca = [], ""
    while True:
        x = traer(BUCKET, f"/data.binance.vision?prefix={prefijo}&marker={marca}" + ("&delimiter=/" if delim else ""))
        x = x.decode()
        c = re.findall(r"<Prefix>([^<]+)</Prefix>" if delim else r"<Key>([^<]+)</Key>", x)
        c = [k for k in c if k != prefijo]
        claves += c
        if "<IsTruncated>true" not in x or not c:
            return claves
        marca = c[-1]


def indice():
    base = "data/futures/um/monthly/klines/"
    sim = [k[len(base):-1] for k in listar(base)]
    sim = [s for s in sim if re.fullmatch(r"[A-Z0-9]+USDT", s)]
    print(len(sim), "simbolos USDT", flush=True)

    def uno(s):
        return s, sorted({m for k in listar(f"{base}{s}/15m/", False) for m in re.findall(r"-(\d{4}-\d{2})\.zip$", k)})

    with ThreadPoolExecutor(24) as ex:
        d = dict(ex.map(uno, sim))
    (TMP / "indice.json").write_text(json.dumps(d))
    print("mes-simbolo DESC", sum(f"{a}-{m:02d}" in v for v in d.values() for a, m in MESES))


def filas(b):
    z = zipfile.ZipFile(io.BytesIO(b))
    t = z.read(z.namelist()[0]).decode().strip().split("\n")
    return [x.split(",") for x in t if x and x[0].isdigit()]


def velas():
    ind = json.loads((TMP / "indice.json").read_text())
    for a, m in MESES:
        sal = TMP / f"v15_{a}{m:02d}.npz"
        if sal.exists():
            continue
        dias = desc_del_mes(a, m)
        t0 = int(dt.datetime(a, m, 1, tzinfo=dt.UTC).timestamp())
        n = ((dt.date(a + m // 12, m % 12 + 1, 1) - dt.date(a, m, 1)).days) * 96
        ok = np.zeros(n, bool)
        for d in dias:
            ok[(d.day - 1) * 96:d.day * 96] = True
        sim = sorted(s for s, v in ind.items() if f"{a}-{m:02d}" in v)

        def uno(s):
            b = traer(DATOS, f"/data/futures/um/monthly/klines/{s}/15m/{s}-15m-{a}-{m:02d}.zip")
            if b is None or b == "ERROR":
                return s, None
            f = np.array([[x[0], x[1], x[2], x[3], x[4], x[7], x[10]] for x in filas(b)], float)
            i = ((f[:, 0] / 1000 - t0) / 900).round().astype(int)
            k = (i >= 0) & (i < n)
            p = np.full((n, 6), np.nan, np.float32)
            p[i[k]] = f[k, 1:]
            p[~ok] = np.nan
            return s, p

        with ThreadPoolExecutor(24) as ex:
            r = list(ex.map(uno, sim))
        mal = [s for s, p in r if p is None]
        r = [(s, p) for s, p in r if p is not None]
        x = np.stack([p for _, p in r], 1)[ok]
        np.savez_compressed(sal, x=x, sim=np.array([s for s, _ in r]), t=(t0 + 900 * np.arange(n))[ok])
        print(a, m, len(r), "faltan", len(mal), mal[:4], sal.stat().st_size >> 20, "MB", flush=True)


def funding():
    ind = json.loads((TMP / "indice.json").read_text())
    pares = [(s, f"{a}-{m:02d}", {int(d.strftime("%Y%m%d")) for d in desc_del_mes(a, m)}) for a, m in MESES for s, v in ind.items()
             if f"{a}-{m:02d}" in v]

    def uno(p):
        s, mes, dias = p
        b = traer(DATOS, f"/data/futures/um/monthly/fundingRate/{s}/{s}-fundingRate-{mes}.zip")
        if b is None or b == "ERROR":
            return []
        out = []
        for x in filas(b):
            t = round(int(x[0]) / 1000 / 60) * 60
            if int(dt.datetime.fromtimestamp(t, dt.UTC).strftime("%Y%m%d")) in dias:
                out.append((s, t, float(x[2])))
        return out

    with ThreadPoolExecutor(32) as ex:
        r = [y for x in ex.map(uno, pares) for y in x]
    import pandas as pd
    pd.DataFrame(r, columns=["s", "t", "f"]).to_parquet(TMP / "funding.parquet")
    print("funding", len(r), "de", len(pares), "meses-simbolo")


def oi():
    """OI cada 15 min (dato de la marca de 5 min que cierra el cuarto) de las monedas-día listadas en oi_pedidos.parquet."""
    import pandas as pd
    p = pd.read_parquet(TMP / "oi_pedidos.parquet")
    for mes, g in p.groupby("mes"):
        sal = TMP / f"oi_{mes}.parquet"
        if sal.exists():
            continue

        def uno(k):
            s, d = k
            assert a5_bloque(int(d.replace("-", ""))) == "DESC"
            b = traer(DATOS, f"/data/futures/um/daily/metrics/{s}/{s}-metrics-{d}.zip")
            if b is None or b == "ERROR":
                return []
            z = zipfile.ZipFile(io.BytesIO(b))
            o = []
            for x in z.read(z.namelist()[0]).decode().strip().split("\n")[1:]:
                x = x.split(",")
                try:
                    t = int(dt.datetime.strptime(x[0], "%Y-%m-%d %H:%M:%S").replace(tzinfo=dt.UTC).timestamp())
                    if t % 900 == 0:
                        o.append((s, t, *[float(v) if v.strip('" ') else np.nan for v in x[2:8]]))
                except ValueError:
                    pass
            return o

        with ThreadPoolExecutor(48) as ex:
            r = [y for x in ex.map(uno, list(zip(g.s, g.d))) for y in x]
        q = pd.DataFrame(r, columns=["s", "t", "oi", "oiv", "top_n", "top_v", "ls_n", "taker"])
        for c in q.columns[2:]:
            q[c] = q[c].astype("float32")
        q["s"] = q.s.astype("category")
        q[["s", "t", "oi", "oiv", "top_v", "ls_n"]].to_parquet(sal, compression="zstd")
        print(mes, len(g), len(q), flush=True)


if __name__ == "__main__":
    {"indice": indice, "velas": velas, "funding": funding, "oi": oi}[sys.argv[1]]()
