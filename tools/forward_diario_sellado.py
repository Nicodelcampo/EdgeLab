#!/usr/bin/env python3
"""FORWARD-DIARIO: cierres diarios de ETF, FX G10 y tasas cortas al MISMO espejo sellado que los ticks de NT8 y Dukascopy.

Item 4 del handoff (docs/research/HANDOFF_PLAN_NICO_20261211.md): el forward de las piezas de ETF (motor V3-C, Tesoros fin de mes,
familias de la fábrica de primas) necesita una fuente diaria versionada, igual que los ticks. Corre en la PC de Nico dentro del ritual
semanal (docs/forward/FLUJO_SEMANAL.md, paso 1), ANTES de `kaggle datasets version`, así cada versión del dataset sellado lleva también
los diarios de esa semana.

Reglas (las mismas que `tools/nt8_sellado_diario.py`):
- Escribe en `<espejo>/diario/<SIMBOLO>.parquet` (no coincide con el patrón `*_*_ticks.parquet` de los ticks) y exige `SELLADO.txt`.
- Append-only: una fila (día) ya guardada no se reescribe nunca. Si Yahoo la cambia después, se anota la revisión (día y campo, sin
  valores) en `diario/REGISTRO_DIARIO.jsonl` y la fila guardada queda como estaba.
- Sólo días cerrados (fecha < hoy en Buenos Aires) y hábiles. Ancla: el cierre del 2026-09-30 (último día de desarrollo), que sólo
  sirve para el primer retorno del 2026-10-01.
- Guarda el precio CRUDO (open/high/low/close sin ajustar por dividendos) más dividendos y splits del día, y la fecha de descarga de
  cada fila. El retorno total sale de `retorno_total` (el adjclose de Yahoo se reescribe con cada dividendo; por eso no se guarda).
- Nunca imprime precios ni retornos: sólo conteos, fechas y sha256.

Uso (PC de Nico):
  python tools/forward_diario_sellado.py diario --espejo C:\\EdgeLab\\sellado        # baja lo que falta y lo agrega
  python tools/forward_diario_sellado.py estado --espejo C:\\EdgeLab\\sellado        # última fecha y filas por símbolo (sin valores)
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import sys
import time
import urllib.request
from pathlib import Path
from typing import Callable

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

CARPETA = "diario"
REGISTRO = "REGISTRO_DIARIO.jsonl"
ANCLA = 20260930                 # último cierre de desarrollo: sólo para el primer retorno del forward
PRIMERA_FORWARD = 20261001       # HOLDOUT-A4: primera sesión terminal
COLUMNAS = ("fecha", "o", "h", "l", "c", "div", "split", "descarga")

# 39 ETF del motor (edgelab.metasimu.datos_v2.ETFS_D1_V2) ∪ ETF de la fábrica de primas (ETFS_MACRO, GLOBAL_DM_ETFS,
# BONOS_METALES_ETFS). La lista está escrita a mano para que la ingesta no importe el simulador; un test verifica que cubre todo.
ETFS = ("DBC", "EEM", "EFA", "EWA", "EWC", "EWG", "EWH", "EWJ", "EWL", "EWP", "EWQ", "EWS", "EWT", "EWU", "EWW", "EWY", "EWZ",
        "FXA", "FXB", "FXE", "FXY", "GLD", "HYG", "IEF", "IEI", "IYR", "LQD", "QQQ", "SHY", "SLV", "SPY", "TIP", "TLT", "USO", "UUP",
        "XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY")
# FX G10 con el mismo nombre y sentido que data/fabrica_primas_prop (USD de cotización: los pares USDxxx se invierten).
FX = {"EURUSD": ("EURUSD=X", False), "GBPUSD": ("GBPUSD=X", False), "JPYUSD": ("USDJPY=X", True),
      "AUDUSD": ("AUDUSD=X", False), "CADUSD": ("USDCAD=X", True), "CHFUSD": ("USDCHF=X", True), "NZDUSD": ("NZDUSD=X", False)}
# Tasas: letra a 13 semanas (exceso de caja, K66) y bono a 10 años (contexto). Nivel en %, sin retorno.
TASAS = {"IRX": ("^IRX", False), "TNX": ("^TNX", False)}
SIMBOLOS: dict[str, tuple[str, bool]] = {**{s: (s, False) for s in ETFS}, **FX, **TASAS}


def _fecha_int(ts: list, gmtoffset: int) -> np.ndarray:
    idx = (pd.to_datetime(ts, unit="s") + pd.Timedelta(seconds=int(gmtoffset))).normalize()
    return np.asarray(idx.strftime("%Y%m%d"), dtype=np.int64)


def parsear_chart(j: dict, invertir: bool, descarga: int) -> pd.DataFrame:
    """Respuesta de /v8/finance/chart (`chart.result[0]`) → una fila por día con precio crudo, dividendo y split de ese día."""
    off = int(j.get("meta", {}).get("gmtoffset", 0) or 0)
    q = j["indicators"]["quote"][0]
    df = pd.DataFrame({"fecha": _fecha_int(j.get("timestamp") or [], off),
                       **{k: pd.to_numeric(pd.Series(q.get(n) or [np.nan] * len(j.get("timestamp") or [])), errors="coerce").to_numpy()
                          for k, n in (("o", "open"), ("h", "high"), ("l", "low"), ("c", "close"))}})
    df = df.dropna(subset=["c"])
    df = df[(df["c"] > 0)].drop_duplicates("fecha", keep="last").sort_values("fecha").reset_index(drop=True)
    for k in ("o", "h", "l"):                       # sin OHLC completo se usa el cierre (FX e índices a veces no traen open)
        df[k] = df[k].where(df[k] > 0, df["c"])
    if invertir:
        df = df.assign(o=1.0 / df["o"], h=1.0 / df["l"], l=1.0 / df["h"], c=1.0 / df["c"])
    ev = j.get("events") or {}
    div = pd.Series({int(_fecha_int([v["date"]], off)[0]): float(v["amount"]) for v in (ev.get("dividends") or {}).values()}, dtype=float)
    spl = pd.Series({int(_fecha_int([v["date"]], off)[0]): float(v["numerator"]) / float(v["denominator"])
                     for v in (ev.get("splits") or {}).values() if float(v.get("denominator") or 0) > 0}, dtype=float)
    df["div"] = df["fecha"].map(div).fillna(0.0).astype(float) if len(div) else 0.0
    df["split"] = df["fecha"].map(spl).fillna(1.0).astype(float) if len(spl) else 1.0
    df["descarga"] = int(descarga)
    dow = pd.to_datetime(df["fecha"].astype(str), format="%Y%m%d").dt.dayofweek
    return df.loc[dow < 5, list(COLUMNAS)].reset_index(drop=True)


def fusionar(viejo: pd.DataFrame | None, nuevo: pd.DataFrame, hoy: int, desde: int = ANCLA) -> tuple[pd.DataFrame, dict]:
    """Agrega días nuevos sin tocar los guardados. Devuelve (fusión, informe con nuevas, rellenos y revisiones sin valores)."""
    nuevo = nuevo[(nuevo["fecha"] >= desde) & (nuevo["fecha"] < int(hoy))]
    if viejo is None or viejo.empty:
        return nuevo.reset_index(drop=True), dict(nuevas=int(len(nuevo)), rellenos=0, revisiones=[])
    guardadas = set(viejo["fecha"].astype(int))
    ultima = int(viejo["fecha"].max())
    add = nuevo[~nuevo["fecha"].isin(guardadas)]
    comun = viejo.merge(nuevo, on="fecha", suffixes=("", "_n"))
    rev = []
    for k in ("c", "div", "split"):
        a, b = comun[k].to_numpy(float), comun[f"{k}_n"].to_numpy(float)
        dif = ~np.isclose(a, b, rtol=1e-7, atol=1e-12)
        rev += [dict(fecha=int(f), campo=k) for f in comun.loc[dif, "fecha"]]
    out = pd.concat([viejo, add], ignore_index=True).sort_values("fecha").reset_index(drop=True)
    return out[list(COLUMNAS)], dict(nuevas=int((add["fecha"] > ultima).sum()), rellenos=int((add["fecha"] < ultima).sum()), revisiones=rev)


def retorno_total(df: pd.DataFrame) -> pd.Series:
    """Retorno total diario desde el precio crudo guardado: (c_t + div_t)·k_t / c_{t-1} − 1, indexado por fecha.

    En el día de un split, k_t es el factor del split si la fila anterior quedó guardada en unidades viejas (se bajó antes del split) y 1
    si ya venía en unidades nuevas (las dos filas bajadas juntas después). Como las filas no se reescriben, no se sabe de antemano cuál de
    los dos casos es: se elige el que da el retorno más chico en valor absoluto (un split 2:1 sin ajustar es un −50 % que no existió).
    """
    d = df.sort_values("fecha").reset_index(drop=True)
    c, dv, sp = (d[k].to_numpy(float) for k in ("c", "div", "split"))
    bruto = (c[1:] + dv[1:]) / c[:-1]
    con = bruto * sp[1:]
    k = np.where((sp[1:] != 1.0) & (np.abs(np.log(con)) < np.abs(np.log(bruto))), sp[1:], 1.0)
    r = bruto * k - 1.0
    return pd.Series(r, index=d["fecha"].to_numpy(np.int64)[1:], name="r")


def _bajar_yahoo(ticker: str, desde: int, intentos: int = 4) -> dict:
    p1 = int(pd.Timestamp(str(desde)).timestamp())
    p2 = int(time.time()) + 86400
    url = (f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.request.quote(ticker)}"
           f"?period1={p1}&period2={p2}&interval=1d&events=div,split")
    for i in range(intentos):
        try:
            raw = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=45).read()
            return json.loads(raw)["chart"]["result"][0]
        except Exception as exc:  # 429 de Yahoo: esperar y reintentar
            if i == intentos - 1:
                raise RuntimeError(f"{ticker}: {type(exc).__name__}") from None
            time.sleep(5 * (i + 1))
    raise RuntimeError(ticker)


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def hoy_ba() -> int:
    """Hoy en Buenos Aires (UTC−3): un día es «cerrado» si es anterior a hoy."""
    return int((dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=3)).strftime("%Y%m%d"))


def diario(espejo: Path, hoy: int | None = None, bajar: Callable[[str, int], dict] = _bajar_yahoo,
           simbolos: dict[str, tuple[str, bool]] | None = None) -> dict:
    espejo = Path(espejo)
    if not (espejo / "SELLADO.txt").exists():
        raise SystemExit(f"{espejo} no tiene SELLADO.txt: no es el espejo sellado")
    hoy = int(hoy or hoy_ba())
    simbolos = SIMBOLOS if simbolos is None else simbolos
    out = espejo / CARPETA
    out.mkdir(parents=True, exist_ok=True)
    informe, errores = {}, {}
    for nombre, (ticker, invertir) in simbolos.items():
        p = out / f"{nombre}.parquet"
        viejo = pd.read_parquet(p) if p.exists() else None
        desde = ANCLA if viejo is None or viejo.empty else int(viejo["fecha"].max())
        desde_bajada = int((pd.Timestamp(str(desde)) - pd.Timedelta(days=10)).strftime("%Y%m%d"))
        try:
            nuevo = parsear_chart(bajar(ticker, desde_bajada), invertir, hoy)
        except Exception as exc:
            errores[nombre] = str(exc)[:200]
            continue
        fus, inf = fusionar(viejo, nuevo, hoy)
        if viejo is None and (fus.empty or int(fus["fecha"].min()) != ANCLA):
            errores[nombre] = f"sin el cierre ancla {ANCLA}: no se guarda (el primer retorno no se podría calcular)"
            continue
        if viejo is None or len(fus) != len(viejo):
            fus.to_parquet(p, index=False)
        informe[nombre] = dict(filas=int(len(fus)), ultima=int(fus["fecha"].max()) if len(fus) else None, **inf,
                               sha256=_sha(p) if p.exists() else None)
    linea = dict(ts=dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), hoy=hoy, simbolos=informe, errores=errores)
    with (out / REGISTRO).open("a", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(linea, ensure_ascii=False) + "\n")
    nuevas = sum(v["nuevas"] for v in informe.values())
    revs = sum(len(v["revisiones"]) for v in informe.values())
    print(f"diario: {len(informe)} símbolos al día, {nuevas} filas nuevas, {revs} revisiones anotadas, {len(errores)} errores")
    for k, v in errores.items():
        print(f"  ERROR {k}: {v}")
    return linea


def ohlc_incoherente(df: pd.DataFrame, tol: float = 1e-9) -> int:
    """Días con máximo < max(apertura, cierre) o mínimo > min(apertura, cierre). Sólo se cuenta: el diario guarda lo que da la fuente.

    Decisión (2026-12-11, chequeo 2005-2025 en Kaggle): Yahoo trae FX con apertura de otro corte que el máximo y el mínimo (77 a 261 días
    por par en 21 años; 0 en los ETF). No se corrige ni se descarta: el diario es append-only y ninguna pata medida usa o/h/l (motor,
    tesoros y las cinco familias leen sólo el cierre), así que corregir cambiaría datos sin cambiar ninguna medición. Se informa el conteo.
    """
    if df is None or df.empty or not {"o", "h", "l", "c"} <= set(df.columns):
        return 0
    o, h, l, c = (df[k].to_numpy(float) for k in ("o", "h", "l", "c"))
    ok = np.isfinite(o) & np.isfinite(h) & np.isfinite(l) & np.isfinite(c)
    mal = (h < np.maximum(o, c) - tol * np.abs(c)) | (l > np.minimum(o, c) + tol * np.abs(c))
    return int((mal & ok).sum())


def estado(espejo: Path) -> dict:
    out = {}
    for p in sorted((Path(espejo) / CARPETA).glob("*.parquet")):
        d = pd.read_parquet(p)
        out[p.stem] = dict(filas=int(len(d)), ultima=int(d["fecha"].max()) if len(d) else None, ohlc_incoherente=ohlc_incoherente(d))
        print(f"{p.stem:8s} {out[p.stem]['filas']:5d} filas, última {out[p.stem]['ultima']}, "
              f"OHLC incoherente {out[p.stem]['ohlc_incoherente']}")
    faltan = sorted(set(SIMBOLOS) - set(out))
    if faltan:
        print("faltan:", ", ".join(faltan))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    for n in ("diario", "estado"):
        a = sub.add_parser(n)
        a.add_argument("--espejo", required=True)
        if n == "diario":
            a.add_argument("--hoy", type=int, help="AAAAMMDD (por defecto, hoy en Buenos Aires)")
    x = ap.parse_args(argv)
    if x.cmd == "diario":
        diario(Path(x.espejo), x.hoy)
    else:
        estado(Path(x.espejo))


if __name__ == "__main__":
    sys.exit(main())
