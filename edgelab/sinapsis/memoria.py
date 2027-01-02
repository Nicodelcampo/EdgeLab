"""Memoria: todas las operaciones intradía guardadas en el repo, una fila por estrategia y una columna por sesión. Sólo DESC de A5; las corridas de control no entran."""
from __future__ import annotations

import hashlib
import json
import re
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

from edgelab import costos
from edgelab.holdout import a5_bloque

FECHA = ("ses", "dia", "fecha", "fecha_int")
# `salida` no va: en estos archivos es el MOTIVO de cierre (STOP, TARGET, EOD_CLOSE). Separar por él elige operaciones sabiendo cómo terminaron.
REGLA = ("regla", "variante", "definicion", "celda", "codigo", "clave", "modulo", "familia", "module", "ejecucion", "tf", "estrategia", "ficha"); MERCADO = ("inst", "mercado", "sym", "indice", "simbolo")
CLASE = {**dict.fromkeys("ES NQ YM RTY EMD NKD MES MNQ MYM M2K DAX CAC FTSE NIKKEI SPY QQQ IWM DIA USA500 USATECH USA30 USSC2000 DEUIDXEUR FRAIDXEUR GBRIDXGBP JPNIDXJPY".split(), "INDICES"),
         **dict.fromkeys("GC SI HG PL MGC XAUUSD XAGUSD".split(), "METALES"), **dict.fromkeys("CL NG RB HO LIGHTCMDUSD".split(), "ENERGIA"), **dict.fromkeys("ZN ZB ZF ZT".split(), "BONOS"),
         **dict.fromkeys("6E 6B 6J 6A 6C EURUSD GBPUSD USDJPY AUDUSD EURJPY GBPJPY".split(), "DIVISAS")}
FUTUROS = ("ES", "NQ", "YM", "RTY", "EMD")
VERSION = b"bruto-2"          # cambia cuando cambia la forma de leer: así no se usa una memoria vieja
FUERA = re.compile(r"HOLDOUT|PLACEBO|CTRL|NULO|TERMINAL|/forward/|/fw2026|_dias\.csv", re.I)


@dataclass
class Memoria:
    """`Y[estrategia, sesión]`: resultado BRUTO del día en desvíos propios, vacío si no operó."""
    Y: np.ndarray; ses: np.ndarray; campana: np.ndarray; regla: np.ndarray; mercado: np.ndarray; clase: np.ndarray


@lru_cache(None)
def _desc(d: int) -> bool: return 20000101 <= d < 20261001 and a5_bloque(d) == "DESC"


def clase_de(texto: str) -> tuple[str, str]:
    """Mercado y clase a partir del nombre del archivo o de sus columnas."""
    for w in re.split(r"[^A-Z0-9]+", texto.upper())[::-1]:
        for k in (w, re.sub(r"(USD|IDX.*)$", "", w)):
            if k in CLASE: return k, CLASE[k]
    return "?", "?"


def en_bruto(d: pd.DataFrame, mercado: str) -> pd.Series | None:
    """Resultado ANTES de costos por unidad de riesgo, o None si el archivo no lo trae. En neto la red aprende algo trivial: con rango amplio el mismo costo
    pesa menos, y cualquier regla parece mejor con miedo (medido el 2026-12-26: 811 reglas nuevas, correlación 0,043 en neto y −0,005 en bruto)."""
    n = lambda k: pd.to_numeric(d[k], errors="coerce"); riesgo = next((n(k).where(lambda v: v > 0) for k in ("riesgo", "riesgo_pts") if k in d), None)
    for k in ("Rb", "R_bruto"):
        if k in d: return n(k)
    if "bruto" in d and "R" in d: return n("bruto") if riesgo is None or "costo" not in d or (n("bruto") - n("costo") - n("R")).abs().median() < .01 else n("bruto") / riesgo
    if "fricR" in d and "R" in d and n("R").min() >= -1.0001: return n("R")          # el stop vale −1 justo: R está en bruto y la fricción aparte
    if riesgo is None: return None
    if "pnl_pts" in d: return n("pnl_pts") / riesgo
    return (n("neto") + costos.friccion_rt_puntos(mercado)) / riesgo if "neto" in d and mercado in FUTUROS else None          # neto en puntos: se le devuelve la fricción fija que se le restó


def en_neto(d: pd.DataFrame, mercado: str) -> pd.Series | None:
    """Lo mismo que `en_bruto` ya descontado el costo que cobró cada corrida (o la fricción vigente si el archivo trae puntos sin costo). Para medir filtros, no para entrenar."""
    if (b := en_bruto(d, mercado)) is None: return None
    n = lambda k: pd.to_numeric(d[k], errors="coerce"); solo_fric = "fricR" in d and "Rb" not in d and "bruto" not in d and "R_bruto" not in d
    if solo_fric and "R" in d and n("R").min() >= -1.0001: return n("R") - n("fricR")
    if "R" in d: return n("R")
    c = next((k for k in MERCADO if k in d), None); m = d[c].astype(str).map(lambda v: clase_de(v)[0]) if c else pd.Series(mercado, index=d.index); de = lambda f: m.map({k: _costo(f, k) for k in m.unique()})
    r = next(n(k) for k in ("riesgo", "riesgo_pts") if k in d); r = r.where(r >= de(costos.tick_size)); return n("neto") / r if "neto" in d else b - de(costos.friccion_rt_puntos) / r          # con riesgo menor a un tick la R no significa nada


def _costo(f, mercado: str) -> float:
    try: return f(mercado)
    except costos.CostoNoMedido: return float("nan")          # sin dato medido la operación no entra en neto


def leer(ruta: str, fuera: tuple[str, ...] = (), mercado: str = "", medida=None) -> list[tuple[dict[str, str], pd.Series]]:
    """Las estrategias de un archivo de operaciones, cada una con su resultado por sesión."""
    p = Path(ruta); d = pd.read_csv(ruta, low_memory=False); fe = next((c for c in FECHA if c in d), None); x = (medida or en_bruto)(d, mercado or clase_de(p.name.split(".")[0])[0])
    if fe is None or x is None or len(d) < 60: return []
    n = pd.to_numeric(d[fe], errors="coerce"); entera = n.notna().mean() > .9 and n.dropna().between(19900101, 20991231).all()
    t = pd.to_datetime(n.astype("Int64").astype(str), errors="coerce") if entera else pd.to_datetime(d[fe].astype(str), errors="coerce", utc=True, format="mixed").dt.tz_localize(None)
    d = d.assign(_s=pd.to_numeric(t.dt.strftime("%Y%m%d"), errors="coerce"), _x=x).dropna(subset=["_s", "_x"]); d["_s"] = d["_s"].astype(int); d = d[np.array([_desc(int(s)) for s in d["_s"]], bool)]
    if "nulo" in d: d = d[~d.nulo.astype(str).str.lower().isin(["true", "1", "1.0"])]
    if "clase" in d and (e := d.clase.astype(str).str.upper().eq("EVENTO")).any(): d = d[e]
    g = [c for c in (*REGLA, *MERCADO) if c in d and d[c].nunique() <= 200]; out = []
    for k, z in (d.groupby(g, dropna=False) if g else [((), d)]):
        v = dict(zip(g, map(str, k if isinstance(k, tuple) else (k,)))); r = "|".join(v[c] for c in g if c in REGLA)
        if any(f in r for f in fuera) or z["_s"].nunique() < 100: continue
        m, c = clase_de(" ".join([mercado, p.name.split(".")[0], *(v[q] for q in g if q in MERCADO)])); s = z.groupby("_s")["_x"].sum(); out.append((dict(campana=p.parts[p.parts.index("research") + 1], regla=r, mercado=m, clase=c), s))
    return out


def archivos(raiz: Path) -> list[Path]:
    """Operaciones de las campañas revisadas y de todo lote de fichas que no cruce días."""
    ok = json.loads((raiz / "config/sinapsis.json").read_text(encoding="utf-8"))["campanas"]; out = []
    for c in ok: out += [p for p in (raiz / "docs/research" / c).rglob("*.csv*") if re.search(r"ops|oper|trade", p.name, re.I) and not FUERA.search(p.as_posix())]
    for p in (raiz / "docs/research").glob("*/OPS_DESC.csv.gz"):
        f = p.parent / "FICHAS.json"
        if f.exists() and "salida_dias" not in f.read_text(encoding="utf-8"): out.append(p)
    return sorted(set(out))


def armar(filas: list[tuple[dict[str, str], pd.Series]], parecido: float = .98) -> Memoria:
    """Pone cada estrategia en desvíos propios, saca las casi constantes y deja una sola de las que son la misma operación con otro nombre."""
    ses = np.unique(np.concatenate([s.index.to_numpy() for _, s in filas])); Y = np.full((len(filas), len(ses)), np.nan, np.float32)
    for i, (_, s) in enumerate(filas): Y[i, np.searchsorted(ses, s.index.to_numpy())] = s.to_numpy()
    sd = np.nanstd(Y, 1); mu = np.nanmean(Y, 1); n = np.isfinite(Y).sum(1); ok = (sd > 1e-9) & (np.abs(mu) < .6 * np.maximum(sd, 1e-9)); Y = np.clip(Y / np.maximum(sd, 1e-9)[:, None], -6, 6)
    P = np.nan_to_num(Y); q = np.sqrt((P ** 2).sum(1)) + 1e-9; R = P @ P.T / q[:, None] / q[None]; vivo: list[int] = []
    for i in np.argsort(-n, kind="stable"):
        if ok[i] and not (R[i, vivo] > parecido).any(): vivo.append(int(i))
    v = np.sort(vivo); a = lambda k: np.array([filas[i][0][k] for i in v]); return Memoria(Y[v], ses, a("campana"), a("regla"), a("mercado"), a("clase"))


def _leer(x: tuple[str, tuple[str, ...], str]) -> list[tuple[dict[str, str], pd.Series]]: return leer(*x)


def cargar(raiz: Path, procesos: int = 3) -> tuple[Memoria, str, bool]:
    """(memoria, huella de los archivos, si hubo que releer). Se relee sola cuando aparece o cambia una corrida."""
    fs = archivos(raiz); h = hashlib.sha256("".join(f"{p.relative_to(raiz).as_posix()}:{hashlib.sha256(p.read_bytes()).hexdigest()}\n" for p in fs).encode() + VERSION).hexdigest()[:16]; c = raiz / "data/sinapsis" / f"memoria_{h}.npz"
    if c.exists():
        with np.load(c) as z: return Memoria(**{k: z[k] for k in z.files}), h, False
    cf = json.loads((raiz / "config/sinapsis.json").read_text(encoding="utf-8")); fuera = tuple(cf["reglas_afuera"]); de = lambda p: cf["mercado_de"].get(p.relative_to(raiz / "docs/research").parts[0], "")
    with ProcessPoolExecutor(procesos) as ex: filas = [y for r in ex.map(_leer, [(str(p), fuera, de(p)) for p in sorted(fs, key=lambda p: -p.stat().st_size)]) for y in r]
    filas.sort(key=lambda f: tuple(f[0].values())); M = armar(filas); c.parent.mkdir(parents=True, exist_ok=True)
    for v in c.parent.glob("memoria_*.npz"): v.unlink()
    np.savez_compressed(c, **M.__dict__); return M, h, True


def unir(A: Memoria, B: Memoria) -> Memoria:
    """Las estrategias de las dos, sobre las mismas sesiones."""
    return Memoria(np.concatenate([A.Y, B.Y]), A.ses, *(np.concatenate([getattr(A, k), getattr(B, k)]) for k in ("campana", "regla", "mercado", "clase")))


def curadas(raiz: Path, ses: np.ndarray, minimo: int = 60) -> Memoria:
    """Las estrategias auditadas de `docs/estrategias/` que no duermen de un día al otro. No entran al clima ni a los ejes: se examinan aparte."""
    filas = []
    for p in sorted((raiz / "docs/estrategias").glob("*.csv.gz")):
        d = pd.read_csv(p)
        if not {"entra_ny", "sale_ny", "R_bruto"} <= set(d): continue          # en esa carpeta también vive YA_LEIDAS, que no es una estrategia (K83)
        if (pd.to_datetime(d.sale_ny) - pd.to_datetime(d.entra_ny)).max() > pd.Timedelta(hours=24): continue
        for m, g in d.groupby("mercado"):
            s = g.groupby("sesion").R_bruto.sum(); s = s[np.isin(s.index, ses) & np.array([_desc(int(i)) for i in s.index], bool)]
            if len(s) >= minimo: filas.append((dict(campana="curada_" + p.name.split(".")[0], regla=p.name.split(".")[0], mercado=str(m), clase=CLASE.get(str(m), "?")), s))
    M = armar(filas); Y = np.full((len(M.Y), len(ses)), np.nan, np.float32); Y[:, np.searchsorted(ses, M.ses)] = M.Y; return Memoria(Y, ses, M.campana, M.regla, M.mercado, M.clase)
