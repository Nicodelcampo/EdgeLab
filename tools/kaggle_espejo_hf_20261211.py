#!/usr/bin/env python3
"""Arma el script autocontenido que suma M1 de los cruces del yen desde la copia pública de Dukascopy en Hugging Face, en un notebook de Kaggle.

Frente 3 (datos crudos nuevos al servicio del generador, 2026-12-11). Por qué esta fuente: el datafeed de Dukascopy desde Kaggle corta entre la
mitad y tres cuartos de los pedidos (sondeo `edgelab-m1-sondeo-ritmo`), así que se reserva para los tres índices que no tienen otra fuente
(Francia, Hong Kong, Australia). Para los cruces del yen existe `qleap/dukascopy-ticks-ohlcv` (licencia MIT, derivado de los ticks de
Dukascopy): velas de 1 minuto por mes, 2020-04 a 2026-03, para AUDJPY, CHFJPY, EURJPY y GBPJPY, y los mayores EURUSD, GBPUSD y AUDUSD.

Regla de lectura (la misma frontera que el resto de EdgeLab): cada archivo es un mes UTC entero, así que sólo se pide un mes si TODOS sus
días UTC tienen sus dos sesiones posibles (d y d+1; sesión = fecha de NY + 6 h) en DESC, REP o EMBARGO de A5. Así ningún archivo que se
baja contiene filas de los meses reservados ni de después de la frontera; el embargo se descarta al leer. La lista de meses se calcula
ACÁ con `edgelab.holdout.a5_bloque` y viaja escrita en el script.

Validación dentro del notebook (sólo agregados, nunca precios):
- Etiqueta del minuto y tipo de precio: EURUSD de la copia contra el datafeed de Dukascopy (la fuente primaria) en dos días DESC/REP por mes
  permitido (unos 80 pedidos, a un pedido por segundo), probando desfases de -1, 0 y +1 minuto y cierre BID, ASK o medio. Se adopta el
  desfase y el lado que más coinciden y se aplica a todos los pares. No usa los datasets privados, así que corre en cualquier cuenta de
  Kaggle sin compartir nada.
- Triangulación: cada cruce contra mayor de la copia × USDJPY del datafeed en esos mismos días.

Uso: python tools/kaggle_espejo_hf_20261211.py > /tmp/nb_espejo.py  (script privado, internet on, sin datasets adjuntos).
"""
from __future__ import annotations

import datetime as dt
import hashlib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from edgelab.holdout import a5_bloque  # noqa: E402
from tools.kaggle_datos_crudos_20261211 import PALABRAS_VEDADAS, tramos  # noqa: E402

REPO = "qleap/dukascopy-ticks-ohlcv"
PRIMER_MES, ULTIMO_MES = (2020, 4), (2026, 3)       # 2026-04 viene incompleto en la copia
# par en la copia: (símbolo EdgeLab, clase, se guarda como mercado nuevo)
PARES = {
    "eur_jpy": ("EURJPY", "FX", True), "gbp_jpy": ("GBPJPY", "FX", True), "aud_jpy": ("AUDJPY", "FX", True), "chf_jpy": ("CHFJPY", "FX", True),
    "eur_usd": ("EURUSD", "FX", False), "gbp_usd": ("GBPUSD", "FX", False), "aud_usd": ("AUDUSD", "FX", False),
}
TRIANGULOS = {"EURJPY": "EURUSD", "GBPJPY": "GBPUSD", "AUDJPY": "AUDUSD", "CHFJPY": None}   # cruce = mayor × USDJPY; CHFJPY sólo contra USDJPY/USDCHF (no hay)


def meses_permitidos() -> list:
    """Meses de la copia cuyos días UTC sólo tocan sesiones DESC, REP o EMBARGO."""
    out = []
    y, m = PRIMER_MES
    while (y, m) <= ULTIMO_MES:
        d = dt.date(y, m, 1)
        ok = True
        while d.month == m:
            for x in (d, d + dt.timedelta(days=1)):
                if a5_bloque(int(x.strftime("%Y%m%d"))) not in ("DESC", "REP", "EMBARGO"):
                    ok = False
            d += dt.timedelta(days=1)
        if ok:
            out.append(f"{y:04d}_{m:02d}")
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return out


def embargo(meses) -> list:
    out = set()
    for ym in meses:
        y, m = map(int, ym.split("_"))
        d = dt.date(y, m, 1)
        while d.month == m:
            for x in (d, d + dt.timedelta(days=1)):
                f = int(x.strftime("%Y%m%d"))
                if a5_bloque(f) == "EMBARGO":
                    out.add(f)
            d += dt.timedelta(days=1)
    return sorted(out)


CUERPO = r'''
import os, io, json, time, glob, lzma, hashlib, traceback, urllib.request, urllib.error
import numpy as np, pandas as pd, pyarrow as pa, pyarrow.parquet as pq, pyarrow.dataset as pds

OUT = os.environ.get("SALIDA", "/kaggle/working"); ENTRADA = os.environ.get("ENTRADA", "/kaggle/input")
os.makedirs(OUT + "/m1", exist_ok=True)
URL = "https://huggingface.co/datasets/{repo}/resolve/main/1min/{par}/{mes}.parquet"
T0 = time.time()
FRONTERA_NS = 1_790_805_600_000_000_000          # 2026-09-30 22:00 UTC: apertura de la primera sesión fuera de desarrollo

def fecha(i): return pd.Timestamp(str(i)).date()
GUARDA = {}
for a, b, lab in TRAMOS:
    for d in pd.date_range(str(a), str(b), freq="D"): GUARDA[int(d.strftime("%Y%m%d"))] = lab
PERMITIDAS = set(GUARDA) | set(EMBARGO)

def sesion(ts_ns):
    ny = pd.DatetimeIndex(np.asarray(ts_ns, dtype="int64").view("datetime64[ns]")).tz_localize("UTC").tz_convert("America/New_York")
    ny = ny.tz_localize(None) + pd.Timedelta(hours=6)
    return (ny.year * 10000 + ny.month * 100 + ny.day).to_numpy(np.int32)

def bajar(url):
    for i in range(6):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "edgelab-kaggle"}), timeout=120).read()
        except urllib.error.HTTPError as e:
            if e.code == 404: return b""
            time.sleep(min(60, 3 * 2 ** i))
        except Exception:
            time.sleep(min(60, 3 * 2 ** i))
    return None

ESQUEMA = {}
def leer_mes(par, mes):
    b = bajar(URL.format(repo=REPO, par=par, mes=mes))
    if not b: return None, ("faltante" if b == b"" else "fallo")
    T = pq.read_table(io.BytesIO(b))
    D = T.to_pandas()
    ESQUEMA.setdefault(par, dict(columnas=list(T.schema.names), indice=str(D.index.dtype), nombre_indice=D.index.name))
    if isinstance(D.index, pd.DatetimeIndex): t = D.index
    else:
        col = next(c for c in D.columns if pd.api.types.is_datetime64_any_dtype(D[c]))
        t = pd.DatetimeIndex(D[col])
    t = t.tz_convert("UTC") if t.tz is not None else t.tz_localize("UTC")
    ren = {c: c.lower()[0] for c in D.columns if c.lower() in ("open", "high", "low", "close", "volume")}
    D = D.rename(columns=ren)[["o", "h", "l", "c", "v"]].astype(float)
    D.index = t.tz_localize(None).as_unit("ns")
    return D[~D.index.duplicated(keep="last")].sort_index(), "ok"

def bajar_par(par):
    partes, estados = [], {}
    for mes in MESES:
        D, e = leer_mes(par, mes)
        estados[e] = estados.get(e, 0) + 1
        if D is not None and len(D): partes.append(D)
    return (pd.concat(partes).sort_index() if partes else None), estados

def etiquetar(D, lag_s):
    """Aplica el desfase (apertura del minuto) y deja sólo DESC/REP. Cuenta filas fuera de lo permitido (deben ser 0)."""
    ts = D.index.asi8 + int(lag_s) * 1_000_000_000
    ses = sesion(ts)
    fuera = int((~np.isin(ses, list(PERMITIDAS))).sum())
    lab = np.array([GUARDA.get(int(x), "") for x in ses])
    keep = lab != ""
    D = D[keep].copy(); D.index = pd.DatetimeIndex(ts[keep]).as_unit("ns")
    D["sesion"] = ses[keep]; D["particion"] = lab[keep]
    if len(D): assert int(D.index.asi8.max()) < FRONTERA_NS
    assert set(np.unique(D["particion"])) <= {"DESC", "REP"}
    return D, fuera

REC = np.dtype([("t", ">u4"), ("o", ">i4"), ("c", ">i4"), ("l", ">i4"), ("h", ">i4"), ("v", ">f4")])
DUKA = "https://datafeed.dukascopy.com/datafeed/{s}/{y:04d}/{m:02d}/{d:02d}/{lado}_candles_min_1.bi5"
def dias_referencia(n_por_mes=2):
    """Días hábiles UTC cuyos dos días de sesión (d y d+1) son DESC/REP, unos pocos por mes permitido."""
    out = []
    for mes in MESES:
        y, m = map(int, mes.split("_")); k = 0
        for d in pd.date_range(f"{y}-{m:02d}-08", periods=20, freq="D"):
            f, f1 = int(d.strftime("%Y%m%d")), int((d + pd.Timedelta(days=1)).strftime("%Y%m%d"))
            if d.weekday() < 4 and f in GUARDA and f1 in GUARDA:
                out.append(d.date()); k += 1
                if k >= n_por_mes: break
    return out
def referencia_dukascopy(sim, divisor, dias):
    """Cierres BID, ASK y medio del datafeed de Dukascopy (la fuente primaria) para unos pocos días DESC/REP. {columna: serie}."""
    lados = {}
    for lado in ("BID", "ASK"):
        partes = []
        for d in dias:
            b = bajar(DUKA.format(s=sim, y=d.year, m=d.month - 1, d=d.day, lado=lado)); time.sleep(1.0)
            if not b: continue
            raw = lzma.decompress(b); a = np.frombuffer(raw[: len(raw) // REC.itemsize * REC.itemsize], dtype=REC)
            a = a[a["v"] > 0]
            ts = pd.Timestamp(d).value + a["t"].astype("int64") * 1_000_000_000
            partes.append(pd.Series(a["c"] / divisor, index=pd.DatetimeIndex(ts).as_unit("ns")))
        if partes: lados["c_" + lado.lower()] = pd.concat(partes).sort_index()
    if len(lados) == 2: lados["c_medio"] = ((lados["c_bid"] + lados["c_ask"]) / 2).dropna()
    for k, v in lados.items():
        ses = sesion(v.index.asi8); lados[k] = v[np.isin(ses, list(GUARDA))]
    return lados, dict(simbolo=sim, dias_pedidos=len(dias), minutos={k: int(len(v)) for k, v in lados.items()})

def comparar(x, y):
    idx = x.index.intersection(y.index)
    if not len(idx): return dict(minutos=0)
    a, b = x[idx].to_numpy(float), y[idx].to_numpy(float); rel = np.abs(a - b) / b
    return dict(minutos=int(len(idx)), iguales_1e6=float((rel <= 1e-6).mean()), dif_bps_mediana=float(np.median(rel) * 1e4),
                dif_bps_p99=float(np.quantile(rel, 0.99) * 1e4))

# ------------------------------------------------------------------------------------------------------------------------------------
CRUDO, EST = {}, {}
for par in PARES:
    try:
        CRUDO[par], EST[par] = bajar_par(par)
    except Exception as e:
        CRUDO[par], EST[par] = None, dict(error=repr(e)[:300])
    print(json.dumps(dict(par=par, estados=EST[par], filas_crudas=None if CRUDO[par] is None else int(len(CRUDO[par])))), flush=True)

VAL = dict(esquema=ESQUEMA, etiqueta={}, triangulos=[])
# 1) desfase y lado: EURUSD de la copia contra el datafeed de Dukascopy en unos pocos días DESC/REP
lag, lado = None, None
DIAS_REF = dias_referencia()
try:
    ex_eu, info = referencia_dukascopy("EURUSD", 1e5, DIAS_REF); VAL["etiqueta"]["referencia"] = info
    if CRUDO.get("eur_usd") is not None and ex_eu:
        pruebas = {}
        for L in (-60, 0, 60):
            D, _ = etiquetar(CRUDO["eur_usd"], L)
            for n, s in ex_eu.items():
                pruebas[f"{L}|{n}"] = comparar(D.c, s)
        VAL["etiqueta"]["pruebas"] = pruebas
        mejor = max(pruebas, key=lambda k: (pruebas[k].get("iguales_1e6", 0), -pruebas[k].get("dif_bps_mediana", 9e9)))
        lag, lado = int(mejor.split("|")[0]), mejor.split("|")[1]
        VAL["etiqueta"]["elegido"] = dict(desfase_s=lag, columna_existente=lado, **pruebas[mejor])
except Exception as e:
    VAL["etiqueta"]["error"] = repr(e)[:300]; VAL["etiqueta"]["traza"] = traceback.format_exc()[-600:]
if lag is None: lag = 0; VAL["etiqueta"]["nota"] = "sin comparación posible: se deja el índice como viene"

# 2) etiquetar todo con ese desfase
LIM, FUERA = {}, {}
for par, D in CRUDO.items():
    if D is None: continue
    LIM[PARES[par][0]], FUERA[PARES[par][0]] = etiquetar(D, lag)

# 3) triangulación de cada cruce con mayor (copia) × USDJPY (datafeed, mismos días)
try:
    ex_uj, info_uj = referencia_dukascopy("USDJPY", 1e3, DIAS_REF); VAL["usdjpy_referencia"] = info_uj
    uj = ex_uj.get(lado) if lado in ex_uj else (next(iter(ex_uj.values())) if ex_uj else None)
    for cruce, mayor in TRIANGULOS.items():
        if cruce in LIM and mayor in LIM and uj is not None:
            imp = LIM[mayor].c * uj.reindex(LIM[mayor].index)
            r = comparar(LIM[cruce].c, imp.dropna()); r.update(cruce=cruce, patas=[mayor, "USDJPY datafeed"]); VAL["triangulos"].append(r)
except Exception as e:
    VAL["triangulos"].append(dict(error=repr(e)[:300]))

# 4) escribir los cruces nuevos + calidad
CAL = []
for par, (sim, clase, guardar) in PARES.items():
    if sim not in LIM: CAL.append(dict(simbolo=sim, estado="SIN_DATOS", estados=EST.get(par))); continue
    D = LIM[sim]
    r1 = np.log(D.c).diff(); r1[D.sesion.ne(D.sesion.shift())] = np.nan
    porses = D.groupby("sesion").size()
    q = dict(simbolo=sim, clase=clase, estado="OK", guardado=guardar, filas=int(len(D)), filas_fuera_de_lo_permitido=FUERA[sim],
             sesion_desde=int(D.sesion.min()), sesion_hasta=int(D.sesion.max()), sesiones_desc=int(D.loc[D.particion == "DESC", "sesion"].nunique()),
             sesiones_rep=int(D.loc[D.particion == "REP", "sesion"].nunique()), minutos_mediana_sesion=float(porses.median()),
             ohlc_incoherente=int(((D.l > D[["o", "c"]].min(axis=1) + 1e-12) | (D.h < D[["o", "c"]].max(axis=1) - 1e-12)).sum()),
             saltos_1m_mayores_1pct=int((r1.abs() > 0.01).sum()), meses=EST.get(par))
    if guardar:
        S = pd.DataFrame(dict(ts_utc=pd.DatetimeIndex(D.index).tz_localize("UTC"), sesion=D.sesion.to_numpy(np.int32),
                              particion=pd.Categorical(D.particion, ["DESC", "REP"]), o=D.o.to_numpy(), h=D.h.to_numpy(), l=D.l.to_numpy(),
                              c=D.c.to_numpy(), v=D.v.to_numpy(np.float32)))
        ruta = f"{OUT}/m1/{sim}_m1.parquet"; S.to_parquet(ruta, index=False, compression="zstd")
        q.update(bytes=os.path.getsize(ruta), sha256=hashlib.sha256(open(ruta, "rb").read()).hexdigest())
    CAL.append(q); print(json.dumps({k: q.get(k) for k in ("simbolo", "estado", "filas", "filas_fuera_de_lo_permitido", "sesiones_desc", "sesiones_rep", "ohlc_incoherente")}), flush=True)

json.dump(CAL, open(f"{OUT}/CALIDAD.json", "w"), indent=1, default=str)
json.dump(VAL, open(f"{OUT}/VALIDACION.json", "w"), indent=1, default=str)
PROC = dict(fuente=f"Hugging Face {REPO} (MIT), velas de 1 minuto derivadas de los ticks de Dukascopy", url=URL,
            regla="sólo meses cuyos días UTC tocan únicamente sesiones DESC, REP o EMBARGO de A5; el embargo se descarta al leer",
            meses=MESES, desfase_aplicado_s=lag, lado_que_coincide=lado,
            columnas="ts_utc (apertura del minuto, UTC), sesion, particion, o/h/l/c (precio de la copia), v (volumen de la copia)",
            codigo_sha256=CODIGO_SHA, armador="tools/kaggle_espejo_hf_20261211.py", generado_utc=pd.Timestamp.now("UTC").isoformat(),
            archivos={q["simbolo"]: dict(sha256=q.get("sha256"), bytes=q.get("bytes"), filas=q.get("filas")) for q in CAL if q.get("guardado") and q.get("estado") == "OK"})
json.dump(PROC, open(f"{OUT}/PROCEDENCIA.json", "w"), indent=1, default=str)
RES = dict(calidad=[{k: q.get(k) for k in ("simbolo", "estado", "guardado", "filas", "filas_fuera_de_lo_permitido", "sesion_desde", "sesion_hasta",
                                              "sesiones_desc", "sesiones_rep")} for q in CAL],
           etiqueta=VAL["etiqueta"].get("elegido", VAL["etiqueta"]), triangulos=VAL["triangulos"], esquema=ESQUEMA, minutos=round((time.time() - T0) / 60, 1))
json.dump(RES, open(f"{OUT}/RESUMEN.json", "w"), indent=1, default=str)
print("RESUMEN " + json.dumps(RES, default=str), flush=True)
'''


def armar() -> str:
    meses = meses_permitidos()
    trs = [t for t in tramos() if t[1] >= 20200401 and t[0] <= 20260401]
    cab = (f"# EdgeLab: M1 de los cruces del yen desde la copia de Dukascopy en Hugging Face (sólo sesiones DESC y REP de A5). "
           f"Armado por tools/kaggle_espejo_hf_20261211.py; no editar a mano.\n"
           f"REPO = {REPO!r}\nMESES = {meses!r}\nTRAMOS = {trs!r}\nEMBARGO = {embargo(meses)!r}\nPARES = {PARES!r}\n"
           f"TRIANGULOS = {TRIANGULOS!r}\n")
    sha = hashlib.sha256((cab + CUERPO).encode()).hexdigest()
    texto = cab + f'CODIGO_SHA = "{sha}"\n' + CUERPO
    m = PALABRAS_VEDADAS.search(texto)
    if m:
        raise SystemExit(f"palabra vedada en el script: {m.group(0)!r}")
    assert max(t[1] for t in trs) <= 20260930
    return texto


if __name__ == "__main__":
    sys.stdout.write(armar())
