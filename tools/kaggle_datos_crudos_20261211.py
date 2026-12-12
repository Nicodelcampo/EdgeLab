#!/usr/bin/env python3
"""Arma el script autocontenido que baja M1 bid/ask de Dukascopy para los mercados que faltan, dentro de un notebook de Kaggle.

Frente 3 (datos crudos nuevos al servicio del generador, 2026-12-11). Huecos del inventario de Kaggle: Francia, Hong Kong, Australia y los
cruces del yen (`edgelab/kaggle_inventario_20261211`). Más mercados por clase = más canastas de la misma clase en el generador por
transferencia (`edgelab/generador_prior/transferir.misma_clase`).

Qué hace el notebook (cuenta nicolasbuttaro, con internet):
- Baja de `datafeed.dukascopy.com` las velas de 1 minuto BID y ASK por día UTC, sólo de los días cuyas sesiones son DESC o REP de A5
  (calculadas ACÁ con `edgelab.holdout.a5_bloque`, hasta la sesión 2026-09-30). Los días de los meses reservados de A5, su embargo y todo
  desde la sesión 2026-10-01 no se piden: no existen en la salida ni pasan por memoria. Sesión = fecha de (hora de NY + 6 h), la misma
  convención de la lectura del M1 de NT8 (`tools/kaggle_transferencia_20261211.py`).
- Valida contra lo que ya hay (sólo sesiones DESC y REP, filtradas en pyarrow antes de pandas): DAX, EURUSD y USDJPY de los datasets
  Dukascopy privados; triangula cada cruce del yen con los mayores que baja; y compara el retorno diario de cada índice CFD con el índice
  contado de Yahoo, pidiendo a Yahoo sólo los tramos DESC/REP. Imprime sólo agregados, nunca precios.
- Escribe `m1/<SIMBOLO>_m1.parquet`, `PROCEDENCIA.json`, `CALIDAD.json`, `VALIDACION.json` y `RESUMEN.json` en /kaggle/working.

Uso: python tools/kaggle_datos_crudos_20261211.py > /tmp/nb.py   (script privado, internet on, datasets de validación adjuntos).
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from edgelab.holdout import HOLDOUT_PRIMERA_SESION_INT, a5_bloque  # noqa: E402

PALABRAS_VEDADAS = re.compile(r"hold\s*out|termina[l]|sellad", re.I)
INICIO = dt.date(2003, 1, 1)
FIN = dt.date(2026, 9, 30)          # última sesión de desarrollo (la frontera es la sesión 2026-10-01)

# símbolo Dukascopy: (clase en el generador, rango plausible del precio para fijar el divisor, ticker Yahoo del contado, zona, cierre local)
SIMBOLOS = {
    # huecos del inventario (prioridad)
    "FRAIDXEUR": ("Equity_EU", (1500, 15000), "^FCHI", "Europe/Paris", "17:30"),
    "HKGIDXHKD": ("Equity_Asia", (6000, 50000), "^HSI", "Asia/Hong_Kong", "16:00"),
    "AUSIDXAUD": ("Equity_Asia", (2000, 15000), "^AXJO", "Australia/Sydney", "16:00"),
    "EURJPY": ("FX", (70, 260), None, None, None),
    "GBPJPY": ("FX", (90, 300), None, None, None),
    "AUDJPY": ("FX", (40, 160), None, None, None),
    "CADJPY": ("FX", (50, 160), None, None, None),
    "CHFJPY": ("FX", (60, 250), None, None, None),
    "NZDJPY": ("FX", (35, 140), None, None, None),
    # mayores: anclas de la validación (triangulación) y más mercados de la clase FX
    "EURUSD": ("FX", (0.7, 1.8), None, None, None),
    "USDJPY": ("FX", (70, 170), None, None, None),
    "GBPUSD": ("FX", (1.0, 2.2), None, None, None),
    "AUDUSD": ("FX", (0.4, 1.2), None, None, None),
    "NZDUSD": ("FX", (0.35, 1.0), None, None, None),
    "USDCAD": ("FX", (0.9, 1.7), None, None, None),
    "USDCHF": ("FX", (0.7, 1.8), None, None, None),
    # índices que ya están en parte (DAX desde 2016; SQX M1 en hora de servidor): historia completa con la misma tubería
    "DEUIDXEUR": ("Equity_EU", (3000, 30000), "^GDAXI", "Europe/Berlin", "17:30"),
    "GBRIDXGBP": ("Equity_EU", (3000, 12000), "^FTSE", "Europe/London", "16:30"),
    "EUSIDXEUR": ("Equity_EU", (1500, 7000), "^STOXX50E", "Europe/Berlin", "17:30"),
    "JPNIDXJPY": ("Equity_Asia", (6000, 60000), "^N225", "Asia/Tokyo", "15:00"),
    "CHEIDXCHF": ("Equity_EU", (4000, 16000), "^SSMI", "Europe/Zurich", "17:30"),
    "ESPIDXEUR": ("Equity_EU", (4000, 20000), "^IBEX", "Europe/Madrid", "17:30"),
    "NLDIDXEUR": ("Equity_EU", (150, 1300), "^AEX", "Europe/Amsterdam", "17:30"),
}
# datasets privados con los que se valida (sólo sesiones DESC/REP, filtradas en pyarrow)
VALIDAR = {
    "DEUIDXEUR": "nicolasbuttaro/edgelab-dukascopy-deuidxeur",
    "EURUSD": "nicolasbuttaro/edgelab-dukascopy-6e-eurusd",
    "USDJPY": "nicolasbuttaro/edgelab-dukascopy-6j-usdjpy",
}
TRIANGULOS = {  # cruce: (pata 1, pata 2, modo) con cruce = p1*p2 ('mul') o p1/p2 ('div')
    "EURJPY": ("EURUSD", "USDJPY", "mul"), "GBPJPY": ("GBPUSD", "USDJPY", "mul"), "AUDJPY": ("AUDUSD", "USDJPY", "mul"),
    "NZDJPY": ("NZDUSD", "USDJPY", "mul"), "CADJPY": ("USDJPY", "USDCAD", "div"), "CHFJPY": ("USDJPY", "USDCHF", "div"),
}


def tramos(desde=INICIO, hasta=FIN) -> list:
    """Días de calendario contiguos con la misma etiqueta DESC/REP: [[desde, hasta, 'DESC'|'REP'], ...]. Nada más sale de acá."""
    out, d, cur = [], desde, None
    while d <= hasta:
        f = int(d.strftime("%Y%m%d"))
        b = a5_bloque(f) if f < HOLDOUT_PRIMERA_SESION_INT else None
        b = b if b in ("DESC", "REP") else None
        if b and cur and cur[2] == b and cur[1] == int((d - dt.timedelta(days=1)).strftime("%Y%m%d")):
            cur[1] = f
        else:
            if cur: out.append(cur)
            cur = [f, f, b] if b else None
        d += dt.timedelta(days=1)
    if cur: out.append(cur)
    return out


CUERPO = r'''
import os, io, sys, json, time, lzma, hashlib, datetime as dt, urllib.request, urllib.error, urllib.parse, glob, traceback
import concurrent.futures as cf
import numpy as np, pandas as pd, pyarrow as pa, pyarrow.parquet as pq, pyarrow.dataset as pds

OUT = os.environ.get("SALIDA", "/kaggle/working"); ENTRADA = os.environ.get("ENTRADA", "/kaggle/input")
os.makedirs(OUT + "/m1", exist_ok=True)
SOLO = [s for s in os.environ.get("SOLO", "").split(",") if s] or GRUPO or []
HILOS = int(os.environ.get("HILOS", str(CONF.get("hilos", 16))))
LADOS = tuple(CONF.get("lados", ("BID", "ASK")))
DESDE = CONF.get("desde")                       # YYYYMMDD: arranque fijo (sin sondeo) cuando el servidor corta pedidos
PLAZO = time.time() + 3600 * CONF["plazo_horas"] if CONF.get("plazo_horas") else None
URL = "https://datafeed.dukascopy.com/datafeed/{s}/{y:04d}/{m:02d}/{d:02d}/{lado}_candles_min_1.bi5"
REC = np.dtype([("t", ">u4"), ("o", ">i4"), ("c", ">i4"), ("l", ">i4"), ("h", ">i4"), ("v", ">f4")])
T0 = time.time()

def fecha(i): return dt.date(i // 10000, i // 100 % 100, i % 100)
def ent(d): return d.year * 10000 + d.month * 100 + d.day

GUARDA = {}
for a, b, lab in TRAMOS:
    d = fecha(a)
    while d <= fecha(b): GUARDA[ent(d)] = lab; d += dt.timedelta(days=1)
ULTIMA = max(GUARDA)
assert ULTIMA <= 20260930

def sesion(ts_ns):
    """Sesión (YYYYMMDD) de cada instante UTC en ns: fecha de la hora de NY + 6 h."""
    ny = pd.DatetimeIndex(np.asarray(ts_ns, dtype="int64").view("datetime64[ns]")).tz_localize("UTC").tz_convert("America/New_York")
    ny = ny.tz_localize(None) + pd.Timedelta(hours=6)
    return (ny.year * 10000 + ny.month * 100 + ny.day).to_numpy(np.int32)

def bajar(url):
    for i in range(7):
        if PLAZO and time.time() > PLAZO: return None
        try:
            r = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=40)
            return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 404: return b""
            time.sleep(min(60, 2 ** i))
        except Exception:
            time.sleep(min(60, 2 ** i))
    return None

def dia(s, d, lado):
    b = bajar(URL.format(s=s, y=d.year, m=d.month - 1, d=d.day, lado=lado))
    if b is None: return None
    if not b: return np.zeros(0, REC)
    raw = lzma.decompress(b)
    return np.frombuffer(raw[: len(raw) // REC.itemsize * REC.itemsize], dtype=REC)

def hay_datos(s, d0):
    """Sondea hasta 3 días hábiles desde d0 cuyos dos días de sesión (d y d+1) estén guardados; nunca otro día."""
    vistos = 0
    for k in range(0, 200):
        d = d0 + dt.timedelta(days=k)
        if d.weekday() >= 5 or ent(d) not in GUARDA or ent(d + dt.timedelta(days=1)) not in GUARDA: continue
        a = dia(s, d, "BID"); vistos += 1
        if a is not None and len(a) and float(a["v"].sum()) > 0: return True
        if vistos >= 3: break
    return False

def primer_mes(s):
    """Primer mes con datos (búsqueda binaria por meses; la historia de Dukascopy es continua desde su inicio)."""
    meses = [(y, m) for y in range(2003, 2027) for m in range(1, 13) if (y, m) <= (2026, 9)]
    lo, hi = 0, len(meses) - 1
    if not any(hay_datos(s, dt.date(*meses[i], 1)) for i in (hi, hi - 1, hi - 2, hi - 3)): return None
    while lo < hi:
        mid = (lo + hi) // 2
        if hay_datos(s, dt.date(*meses[mid], 3)): hi = mid
        else: lo = mid + 1
    return dt.date(*meses[lo], 1)

def divisor(s, a):
    lo, hi = RANGO[s]; med = float(np.median(a["c"][a["v"] > 0])) if (a["v"] > 0).any() else float(np.median(a["c"]))
    for dv in (100000, 10000, 1000, 100, 10, 1):
        if lo <= med / dv <= hi: return dv
    raise ValueError(f"{s}: ningún divisor deja el precio en su rango")

def orden_ok(a):
    v = a["v"] > 0
    if not v.any(): return 1.0
    o, c, l, h = a["o"][v], a["c"][v], a["l"][v], a["h"][v]
    return float(((l <= np.minimum(o, c)) & (h >= np.maximum(o, c))).mean())

def bajar_simbolo(s):
    t0 = time.time(); ini = fecha(DESDE) if DESDE else primer_mes(s)
    if ini is None: return dict(simbolo=s, estado="SIN_DATOS")
    dias = []
    d = ini
    while d <= fecha(ULTIMA):
        f, f1 = ent(d), ent(d + dt.timedelta(days=1))
        if d.weekday() != 5 and (f in GUARDA or f1 in GUARDA): dias.append(d)
        d += dt.timedelta(days=1)
    tareas = [(d, lado) for d in reversed(dias) for lado in LADOS]          # de lo más reciente hacia atrás: si se acaba el plazo queda lo nuevo
    res, fallas = {}, []
    with cf.ThreadPoolExecutor(HILOS) as ex:
        fut = {ex.submit(dia, s, d, lado): (d, lado) for d, lado in tareas}
        for f in cf.as_completed(fut):
            k = fut[f]; a = f.result()
            if a is None: fallas.append(k)
            else: res[k] = a
    for k in list(fallas):                                    # segundo intento, en serie
        if PLAZO and time.time() > PLAZO: break
        a = dia(s, *k)
        if a is not None: res[k] = a; fallas.remove(k)
    partes = {"BID": [], "ASK": []}
    for (d, lado), a in res.items():
        if not len(a): continue
        base = int(pd.Timestamp(d).value)
        partes[lado].append(pd.DataFrame(dict(ts=base + a["t"].astype("int64") * 1_000_000_000, o=a["o"], h=a["h"], l=a["l"], c=a["c"],
                                              v=a["v"])))
    if not partes["BID"]: return dict(simbolo=s, estado="VACIO", primer_mes=str(ini))
    B = pd.concat(partes["BID"]).sort_values("ts").drop_duplicates("ts")
    A = pd.concat(partes["ASK"]).sort_values("ts").drop_duplicates("ts") if partes["ASK"] else B.iloc[:0]
    dv = divisor(s, B.to_records(index=False).astype([("ts", "i8"), ("o", "i4"), ("h", "i4"), ("l", "i4"), ("c", "i4"), ("v", "f4")]))
    if not len(A): A = B.iloc[:0].copy()
    M = B.merge(A, on="ts", how="outer", suffixes=("_bid", "_ask")).sort_values("ts")
    M = M[(M.v_bid.fillna(0) > 0) | (M.v_ask.fillna(0) > 0)]          # minuto sin ticks en ningún lado = sin vela
    ses = sesion(M.ts.to_numpy())
    lab = np.array([GUARDA.get(int(x), "") for x in ses])
    keep = lab != ""
    M, ses, lab = M[keep], ses[keep], lab[keep]
    assert int(M.ts.max()) < 1_790_805_600_000_000_000, "una vela pasó la frontera de desarrollo"
    assert set(np.unique(lab)) <= {"DESC", "REP"}
    D = pd.DataFrame(dict(ts_utc=pd.to_datetime(M.ts.to_numpy(), utc=True), sesion=ses, particion=pd.Categorical(lab, ["DESC", "REP"])))
    for lado in [x.lower() for x in LADOS]:
        for k in "ohlc":
            D[f"{k}_{lado}"] = (M[f"{k}_{lado}"].to_numpy(float) / dv)
        D[f"v_{lado}"] = M[f"v_{lado}"].to_numpy(np.float32)
    D = D.reset_index(drop=True)
    ruta = f"{OUT}/m1/{s}_m1.parquet"
    D.to_parquet(ruta, index=False, compression="zstd")
    sha = hashlib.sha256(open(ruta, "rb").read()).hexdigest()
    # calidad (agregados, sin precios)
    bid_ok = orden_ok(np.rec.fromarrays([B.o, B.c, B.l, B.h, B.v], names="o,c,l,h,v"))
    if "c_ask" not in D: D_ask = pd.Series(np.nan, index=D.index)
    else: D_ask = D.c_ask
    mid = D.c_bid if "c_ask" not in D else (D.c_bid + D.c_ask) / 2
    spr = ((D_ask - D.c_bid) / mid * 1e4).replace([np.inf, -np.inf], np.nan)
    r1 = np.log(mid).diff()
    r1[D.sesion.ne(D.sesion.shift())] = np.nan
    porses = D.groupby("sesion").size()
    dias_sem = pd.to_datetime(porses.index.astype(str)).weekday < 5
    q = dict(simbolo=s, estado="OK", clase=CLASE[s], primer_mes=str(ini), divisor=dv, filas=int(len(D)), bytes=os.path.getsize(ruta),
             sha256=sha, sesion_desde=int(D.sesion.min()), sesion_hasta=int(D.sesion.max()), sesiones=int(D.sesion.nunique()),
             sesiones_desc=int(D.loc[D.particion == "DESC", "sesion"].nunique()), sesiones_rep=int(D.loc[D.particion == "REP", "sesion"].nunique()),
             minutos_mediana_sesion_habil=float(porses[dias_sem].median()), sesiones_habiles_cortas=int((porses[dias_sem] < 0.5 * porses[dias_sem].median()).sum()),
             orden_ohlc_ok=bid_ok, ohlc_incoherente_bid=int(((D.l_bid > D[["o_bid", "c_bid"]].min(axis=1) + 1e-12) | (D.h_bid < D[["o_bid", "c_bid"]].max(axis=1) - 1e-12)).sum()),
             sin_ask=int(D_ask.isna().sum()), sin_bid=int(D.c_bid.isna().sum()),
             spread_bps_mediana=float(spr.median()), spread_bps_p95=float(spr.quantile(0.95)), spread_negativo=int((spr < 0).sum()),
             saltos_1m_mayores_5pct=int((r1.abs() > 0.05).sum()), duplicados=int(D.ts_utc.duplicated().sum()),
             dias_pedidos=len(dias), lados=list(LADOS), archivos_fallidos=len(fallas), dias_sin_bid=int(sum(1 for d in dias if (d, "BID") not in res)), segundos=round(time.time() - t0, 1))
    return q

# ------------------------------------------------------------------------------------------------ lectura filtrada de lo que ya existe
def tramos_utc():
    """[inicio, fin) en UTC de cada tramo DESC/REP: sesión f = [18:00 NY del día anterior, 18:00 NY del día f)."""
    out = []
    for a, b, _ in TRAMOS:
        ini = (pd.Timestamp(str(a)) - pd.Timedelta(hours=6)).tz_localize("America/New_York").tz_convert("UTC")
        fin = (pd.Timestamp(str(b)) + pd.Timedelta(hours=18)).tz_localize("America/New_York").tz_convert("UTC")
        out.append((ini, fin))
    return out

def leer_existente(path):
    sch = pq.read_schema(path); nombres = sch.names
    col = next((n for n in nombres if pa.types.is_timestamp(sch.field(n).type)), None)
    if col is None: return None, dict(archivo=os.path.basename(path), columnas=nombres, error="sin columna de tiempo")
    typ = sch.field(col).type; campo = pds.field(col); expr = None
    for ini, fin in tramos_utc():
        a = pa.scalar(ini.tz_localize(None).value, type=pa.timestamp("ns")); b = pa.scalar(fin.tz_localize(None).value, type=pa.timestamp("ns"))
        if typ.tz: a = pa.scalar(ini.value, type=pa.timestamp("ns", tz="UTC")); b = pa.scalar(fin.value, type=pa.timestamp("ns", tz="UTC"))
        e = (campo >= a.cast(typ)) & (campo < b.cast(typ)); expr = e if expr is None else (expr | e)
    T = pds.dataset(path, format="parquet").to_table(filter=expr).to_pandas()
    t = pd.DatetimeIndex(T[col]); t = t.tz_convert("UTC") if t.tz is not None else t.tz_localize("UTC")
    T.index = t.as_unit("ns")
    T = T[~T.index.duplicated(keep="last")]
    ses = sesion(t.tz_convert("UTC").tz_localize(None).as_unit("ns").asi8)
    T = T[[int(x) in GUARDA for x in ses]]
    return T, dict(archivo=os.path.basename(path), columnas=nombres, col_tiempo=col, tz=str(typ.tz))

def validar_existente(s, ref):
    mio = pd.read_parquet(f"{OUT}/m1/{s}_m1.parquet").set_index("ts_utc"); mio.index = mio.index.as_unit("ns")
    out = dict(simbolo=s, dataset=ref, archivos=[])
    for p in sorted(glob.glob(f"{ENTRADA}/**/*{s}*m1*.parquet", recursive=True)):
        T, info = leer_existente(p)
        if T is None: out["archivos"].append(info); continue
        cand = [c for c in T.columns if c.lower() in ("close", "c", "close_bid", "bid_close", "c_bid", "closebid", "close_ask", "ask_close", "c_ask", "mid_close", "close_mid")]
        info["filas_desc_rep"] = int(len(T))
        comun = mio.index.intersection(T.index)
        info.update(solapan=int(len(comun)), solo_mio=int(len(mio.index.difference(T.index))), solo_existente=int(len(T.index.difference(mio.index))))
        for c in cand:
            x = T.loc[comun, c].to_numpy(float)
            for mc in [m for m in ("c_bid", "c_ask") if m in mio]:
                y = mio.loc[comun, mc].to_numpy(float); rel = pd.Series(np.abs(x - y) / y * 1e4)
                info[f"{c}_vs_{mc}"] = dict(iguales_1e7=float((np.abs(x - y) <= 1e-7 * y).mean()) if len(y) else None,
                                            dif_bps_mediana=float(rel.median()) if len(rel) else None, dif_bps_p99=float(rel.quantile(0.99)) if len(rel) else None)
        out["archivos"].append(info)
    return out

def triangular(cruce, p1, p2, modo):
    def m(s):
        D = pd.read_parquet(f"{OUT}/m1/{s}_m1.parquet").set_index("ts_utc")
        return (D.c_bid + D.c_ask) / 2 if "c_ask" in D else D.c_bid
    X, A, B = m(cruce), m(p1), m(p2)
    idx = X.index.intersection(A.index).intersection(B.index)
    imp = A[idx] * B[idx] if modo == "mul" else A[idx] / B[idx]
    d = (np.log(X[idx]) - np.log(imp)).abs() * 1e4
    return dict(cruce=cruce, patas=[p1, p2], minutos=int(len(idx)), dif_bps_mediana=float(d.median()), dif_bps_p99=float(d.quantile(0.99)),
                mayor_5bps=float((d > 5).mean()), mayor_25bps=int((d > 25).sum()))

def yahoo(ticker, a, b):
    p1 = int(pd.Timestamp(str(a)).timestamp()); p2 = int((pd.Timestamp(str(b)) + pd.Timedelta(hours=12)).timestamp())   # barras del día b y ninguna del b+1
    u = f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(ticker)}?period1={p1}&period2={p2}&interval=1d"
    for i in range(5):
        try:
            j = json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read())["chart"]["result"][0]
            if "timestamp" not in j: return pd.Series(dtype=float)
            off = int(j["meta"].get("gmtoffset", 0) or 0)
            f = pd.to_datetime(np.asarray(j["timestamp"]) + off, unit="s").normalize()
            c = pd.Series(j["indicators"]["quote"][0]["close"], index=f, dtype=float).dropna()
            return c[~c.index.duplicated(keep="last")]
        except Exception:
            time.sleep(3 * (i + 1))
    return None

def validar_indice(s):
    _, _, tk, zona, hora = INFO[s]
    D = pd.read_parquet(f"{OUT}/m1/{s}_m1.parquet")
    if "c_ask" not in D: D["c_ask"] = D.c_bid
    loc = D.ts_utc.dt.tz_convert(zona)
    D["fl"] = loc.dt.tz_localize(None).dt.normalize()
    hh, mm = map(int, hora.split(":"))
    D = D[(loc.dt.hour * 60 + loc.dt.minute) <= hh * 60 + mm]
    cfd = ((D.c_bid + D.c_ask) / 2).groupby(D.fl).last()
    rets, fallas = [], 0
    for a, b, _ in TRAMOS:
        if b < int(D.fl.min().strftime("%Y%m%d")): continue
        y = yahoo(tk, a, b); time.sleep(0.25)
        if y is None: fallas += 1; continue
        y = y[(y.index >= pd.Timestamp(str(a))) & (y.index <= pd.Timestamp(str(b)))]
        j = pd.concat([y.rename("y"), cfd.rename("x")], axis=1, join="inner").dropna()
        if len(j) < 3: continue
        rets.append(np.log(j).diff().dropna())
    if not rets: return dict(simbolo=s, ticker=tk, error="sin pares", tramos_fallidos=fallas)
    R = pd.concat(rets); dif = (R.x - R.y).abs() * 1e4
    return dict(simbolo=s, ticker=tk, dias=int(len(R)), corr_retornos=float(R.x.corr(R.y)), dif_bps_mediana=float(dif.median()),
                dif_bps_p95=float(dif.quantile(0.95)), dias_dif_mayor_200bps=int((dif > 200).sum()), tramos_fallidos=fallas,
                desde=str(R.index.min().date()), hasta=str(R.index.max().date()))

# ------------------------------------------------------------------------------------------------------------------------------------
CLASE = {k: v[0] for k, v in SIMBOLOS.items()}; RANGO = {k: v[1] for k, v in SIMBOLOS.items()}; INFO = SIMBOLOS
lista = SOLO or list(SIMBOLOS)
CAL = []
print(f"tramos DESC/REP: {len(TRAMOS)}; sesiones guardadas: {len(GUARDA)}; última {ULTIMA}", flush=True)
for s in lista:
    try:
        q = bajar_simbolo(s)
    except Exception as e:
        q = dict(simbolo=s, estado="ERROR", error=repr(e)[:300], traza=traceback.format_exc()[-800:])
    CAL.append(q)
    print(json.dumps({k: q.get(k) for k in ("simbolo", "estado", "primer_mes", "divisor", "filas", "sesiones", "minutos_mediana_sesion_habil",
                                             "orden_ohlc_ok", "ohlc_incoherente_bid", "spread_bps_mediana", "saltos_1m_mayores_5pct",
                                             "archivos_fallidos", "segundos", "error")}), flush=True)
    json.dump(CAL, open(f"{OUT}/CALIDAD.json", "w"), indent=1)
ok = {q["simbolo"] for q in CAL if q.get("estado") == "OK"}
VAL = dict(existentes=[], triangulos=[], indices=[])
for s, ref in VALIDAR.items():
    if s in ok:
        try: VAL["existentes"].append(validar_existente(s, ref))
        except Exception as e: VAL["existentes"].append(dict(simbolo=s, error=repr(e)[:300]))
for c, (p1, p2, modo) in TRIANGULOS.items():
    if {c, p1, p2} <= ok:
        try: VAL["triangulos"].append(triangular(c, p1, p2, modo))
        except Exception as e: VAL["triangulos"].append(dict(cruce=c, error=repr(e)[:300]))
for s in sorted(ok):
    if SIMBOLOS[s][2]:
        try: VAL["indices"].append(validar_indice(s))
        except Exception as e: VAL["indices"].append(dict(simbolo=s, error=repr(e)[:300]))
json.dump(VAL, open(f"{OUT}/VALIDACION.json", "w"), indent=1, default=str)
PROC = dict(fuente="Dukascopy datafeed, velas de 1 minuto BID y ASK por día UTC", url=URL, registro="t,o,c,l,h (int32) + volumen (float32), big endian, LZMA",
            regla="sólo sesiones DESC y REP de A5 hasta 2026-09-30 (sesión = fecha de NY + 6 h); el resto no se pide",
            minuto_sin_ticks="se descarta (volumen 0 en ambos lados)", precios="enteros / divisor del símbolo (en CALIDAD.json)",
            columnas="ts_utc (apertura del minuto, UTC), sesion, particion, o/h/l/c y v por lado (bid, ask)",
            codigo_sha256=CODIGO_SHA, armador="tools/kaggle_datos_crudos_20261211.py", generado_utc=pd.Timestamp.now("UTC").isoformat(),
            archivos={q["simbolo"]: dict(sha256=q.get("sha256"), bytes=q.get("bytes"), filas=q.get("filas")) for q in CAL if q.get("estado") == "OK"})
json.dump(PROC, open(f"{OUT}/PROCEDENCIA.json", "w"), indent=1)
RES = dict(calidad=[{k: q.get(k) for k in ("simbolo", "estado", "clase", "primer_mes", "sesion_desde", "sesion_hasta", "sesiones_desc", "sesiones_rep",
                                              "filas", "spread_bps_mediana", "archivos_fallidos")} for q in CAL], validacion=VAL,
           minutos=round((time.time() - T0) / 60, 1))
json.dump(RES, open(f"{OUT}/RESUMEN.json", "w"), indent=1, default=str)
print("RESUMEN " + json.dumps(RES, default=str), flush=True)
'''


def armar(solo=None, conf=None) -> str:
    conf = conf or {}
    tr = tramos()
    if conf.get("desde"):            # con arranque fijo, los tramos anteriores no sirven: se dejan afuera para achicar el script
        tr = [x for x in tr if x[1] >= conf["desde"]]
    sim = {k: v for k, v in SIMBOLOS.items() if not solo or k in solo}
    val = {k: v for k, v in VALIDAR.items() if k in sim}
    tri = {k: v for k, v in TRIANGULOS.items() if {k, *v[:2]} <= set(sim)}
    cab = ("# EdgeLab: M1 bid/ask de Dukascopy para los mercados que faltan (sólo sesiones DESC y REP de A5). Armado por "
           "tools/kaggle_datos_crudos_20261211.py; no editar a mano.\n"
           f"TRAMOS = {tr!r}\nSIMBOLOS = {sim!r}\nVALIDAR = {val!r}\nTRIANGULOS = {tri!r}\nGRUPO = {solo!r}\nCONF = {conf!r}\n")
    sha = hashlib.sha256((cab + CUERPO).encode()).hexdigest()
    texto = cab + f"CODIGO_SHA = {json.dumps(sha)}\n" + CUERPO
    m = PALABRAS_VEDADAS.search(texto)
    if m:
        raise SystemExit(f"el notebook contiene una palabra que el puente rechaza: {m.group(0)!r}")
    assert all(b <= 20260930 for _, b, _ in tr)
    return texto


CONFS = {  # Dukascopy corta ~la mitad de los pedidos que salen de Kaggle (sondeo del 2026-12-11): un índice por notebook, sólo BID,
           # desde 2016 (como el DAX que ya está), de lo reciente hacia atrás y con plazo para cerrar antes del límite de 12 h de Kaggle
    "fra": (["FRAIDXEUR"], dict(hilos=6, lados=["BID"], desde=20160101, plazo_horas=10.5)),
    "hkg": (["HKGIDXHKD"], dict(hilos=6, lados=["BID"], desde=20160101, plazo_horas=10.5)),
    "aus": (["AUSIDXAUD"], dict(hilos=6, lados=["BID"], desde=20160101, plazo_horas=10.5)),
}
GRUPOS = {  # dos notebooks en paralelo; los mayores van con los cruces porque la triangulación los necesita juntos
    "a": ["FRAIDXEUR", "HKGIDXHKD", "AUSIDXAUD", "EURJPY", "GBPJPY", "AUDJPY", "CADJPY", "CHFJPY", "NZDJPY",
          "EURUSD", "USDJPY", "GBPUSD", "AUDUSD", "NZDUSD", "USDCAD", "USDCHF"],
    "b": ["DEUIDXEUR", "GBRIDXGBP", "EUSIDXEUR", "JPNIDXJPY", "CHEIDXCHF", "ESPIDXEUR", "NLDIDXEUR"],
}

if __name__ == "__main__":
    g = sys.argv[1] if len(sys.argv) > 1 else ""
    if g in CONFS: sys.stdout.write(armar(*CONFS[g]))
    else: sys.stdout.write(armar(GRUPOS[g] if g else None))
