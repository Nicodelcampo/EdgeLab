"""Lectores seguros de datos locales (< 2026-10-01) y registro de datasets."""
# K68: ajusta — roll_nt8 vía CC.saltos_por_empalme; la columna `empalme` marca la sesión para que el consumidor la excluya.
from __future__ import annotations

import json
import os
from functools import lru_cache
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from edgelab.calendario_fomc import corregir_columnas
from edgelab import holdout
from edgelab.metasimu import roll_nt8 as RN
from edgelab.research import catalogo_condiciones as CC
from edgelab.research.m1_intradia import leer_m1nt8
from edgelab.sdk.stats import bloques_contiguos

ROOT = Path(__file__).resolve().parents[2]
EMPALME_SIN_PAUSA = ("6J", "NKD")          # archivos cuyo cambio de contrato no deja pausa


def raiz_datos() -> Path:
    """Carpeta `data/`: la de `EDGELAB_DATOS` si está definida (un worktree sin copia de los datos usa la de otro), si no la del repo."""
    return Path(os.environ.get("EDGELAB_DATOS") or ROOT / "data")


def inventario_datos(root: Path | None = None) -> list[dict[str, Any]]:
    """Lista disponibilidad de cada dataset declarado sin abrir nunca rutas SELLADO/TERMINAL."""
    base = Path(root) if root is not None else ROOT
    reg_path = base / "config" / "datasets_locales.json"
    cfg = json.loads(reg_path.read_text(encoding="utf-8"))
    out: list[dict[str, Any]] = []
    for ds in cfg.get("datasets", []):
        raw = Path(ds["ruta"])
        ruta = raw if raw.is_absolute() else (base / raw)
        if root is None and raw.parts[:1] == ("data",):
            ruta = raiz_datos().joinpath(*raw.parts[1:])
        sellado = str(ds.get("acceso_agente", "")).startswith("PROHIBIDO")
        existe = ruta.exists()
        conteo = None
        if existe and not sellado and ruta.is_dir():
            conteo = sum(1 for _ in ruta.iterdir())
        out.append({
            "id": ds["id"],
            "ruta": str(ds["ruta"]),
            "existe": bool(existe),
            "conteo_elementos": conteo,
            "corte_temporal": ds.get("corte_temporal", ""),
            "acceso_agente": ds.get("acceso_agente", ""),
            "lector_recomendado": ds.get("lector_recomendado", ""),
        })
    return out


def cargar_vix_dtb3_causal(path: Path | None = None) -> pd.DataFrame:
    """Carga VIX + tasa DTB3 recortado estrictamente < 2026-10-01 para uso causal K61."""
    vp = Path(path) if path is not None else (raiz_datos() / "m1nt8" / "cboe_volatility_daily.parquet")
    v = pd.read_parquet(vp)
    v.index = pd.to_datetime(v.index)
    v = v.sort_index()
    v = v[v.index < pd.Timestamp("2026-10-01")].copy()
    vc = v["vix_close"].astype(float)
    sma20 = vc.rolling(20, min_periods=15).mean()
    m6 = vc.rolling(6, min_periods=6).mean()
    s6 = vc.rolling(6, min_periods=6).std(ddof=1)
    z6 = (vc - m6) / s6.replace(0.0, np.nan)
    rf = pd.to_numeric(v["risk_free_dtb3_prev"], errors="coerce").ffill().fillna(0.02)
    rf = np.where(rf > 0.5, rf / 100.0, rf)
    fe_vix = np.array([int(d.strftime("%Y%m%d")) for d in v.index], dtype=np.int64)
    return (
        pd.DataFrame({
            "fecha": fe_vix,
            "vc": vc.to_numpy(float),
            "sma20": sma20.to_numpy(float),
            "z6": z6.to_numpy(float),
            "rf": np.asarray(rf, dtype=float),
        })
        .dropna(subset=["vc"])
        .reset_index(drop=True)
    )


def vix_dtb3_previo_para_fechas(fe: np.ndarray, vdf: pd.DataFrame) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Devuelve (vc, sma20, z6, rf) del último cierre estrictamente < fecha (lag causal K61)."""
    vf = vdf["fecha"].to_numpy(np.int64)
    pos = np.searchsorted(vf, fe, side="left") - 1
    ok = pos >= 0
    idx = np.maximum(pos, 0)
    return (
        np.where(ok, vdf["vc"].to_numpy(float)[idx], np.nan),
        np.where(ok, vdf["sma20"].to_numpy(float)[idx], np.nan),
        np.where(ok, vdf["z6"].to_numpy(float)[idx], np.nan),
        np.where(ok, vdf["rf"].to_numpy(float)[idx], 0.02),
    )


def cargar_calendario_eventos(path: Path | None = None) -> pd.DataFrame:
    """Carga calendario de eventos US (FOMC, OPEX, VIX exp) recortado estrictamente < 2026-10-01."""
    cp = Path(path) if path is not None else (raiz_datos() / "m1nt8" / "us_market_events_calendar_2006_2026.parquet")
    df = pd.read_parquet(cp)
    df.index = pd.to_datetime(df.index)
    df = df.sort_index()
    df = corregir_columnas(df[df.index < pd.Timestamp("2026-10-01")])      # K73: sólo anuncios programados del FOMC
    df["fecha"] = np.array([int(d.strftime("%Y%m%d")) for d in df.index], dtype=np.int64)
    return df.reset_index(drop=True)


def media_previa(x: np.ndarray, contigua: np.ndarray, n: int = 20, minimo: int = 10) -> np.ndarray:
    """Media de las `n` sesiones anteriores SIN cruzar huecos entre tramos: la cuenta empieza de nuevo donde la sesión previa no es contigua.
    Pegar tramos separados por meses daba una unidad de otra época (docs/incidents/RANGO_MEDIO_CRUZA_HUECOS_DESC_2026-12-25.md)."""
    g = np.cumsum(~np.asarray(contigua, bool)); d = pd.Series(np.asarray(x, float)).groupby(g)
    return d.transform(lambda y: y.rolling(n, min_periods=minimo).mean().shift(1)).to_numpy()


def cargar_sesiones_nt8(
    sym: str,
    bloques: tuple[str, ...] = ("DESC", "REP"),
    datos_dir: Path | None = None,
) -> pd.DataFrame:
    """Carga M1 NT8 (< 2026-10-01), verifica sellado, marca empalme K68 y calcula sesiones + ATR20 previo."""
    d_root = Path(datos_dir) if datos_dir is not None else (raiz_datos() / "m1nt8")
    d = leer_m1nt8(d_root / f"{sym}_M1_nonadj_utc.parquet")
    fe_m1 = CC.fecha_operativa(d.index)
    u_fe = np.unique(fe_m1)
    bad = [int(f) for f in u_fe if holdout.es_holdout_trade_date(int(f))]
    if bad:
        raise ValueError(f"{sym}: contiene fechas TERMINAL {bad[:3]}")
    bmap = {int(f): holdout.a5_bloque(int(f)) for f in u_fe}
    blq_m1 = np.array([bmap[int(f)] for f in fe_m1], dtype=object)
    m = d[np.isin(blq_m1, list(bloques))].sort_index()
    if sym in EMPALME_SIN_PAUSA: m, saltos = coser_sin_pausa(m)
    else: saltos = CC.saltos_por_empalme(m, sym, RN)
    s = CC.resumen_sesiones(m, saltos)
    # c1355 ajustada con el mismo offset de roll que o/c16 (para análisis pre-FOMC 14:00 ET)
    idx_m = pd.DatetimeIndex(m.index)
    fe_m = CC.fecha_operativa(idx_m)
    hm_m = idx_m.hour * 60 + idx_m.minute
    h1355 = (hm_m >= 18 * 60) | (hm_m <= 13 * 60 + 55)
    c1355_raw = pd.Series(m["c"].to_numpy(float)[h1355], index=fe_m[h1355]).groupby(level=0).last()
    rth_1355 = pd.Series(np.ones(len(m), dtype=int), index=fe_m)[(hm_m > 9 * 60 + 30) & (hm_m <= 13 * 60 + 55)].groupby(level=0).size()
    offs_roll = s["c"] - s["c_crudo"]
    s["c1355"] = c1355_raw.reindex(s.index) + offs_roll
    s.loc[~s.index.isin(rth_1355.index), "c1355"] = np.nan
    h, l, c = s["h"].to_numpy(float), s["l"].to_numpy(float), s["c"].to_numpy(float)
    cp = CC._previo(c)
    ok_c = s["contigua"].to_numpy(bool) & np.isfinite(cp)
    tr = np.where(ok_c, np.maximum(h, cp) - np.minimum(l, cp), h - l)
    s["atr"] = media_previa(tr, s["contigua"].to_numpy(bool), CC.VENTANA_ATR, 15)
    s["fecha"] = s.index.to_numpy(np.int64)
    s["blq"] = [bmap[int(f)] for f in s["fecha"]]
    return s.reset_index(drop=True)


def fechas_rapidas(idx: Any) -> np.ndarray:
    """Lo mismo que `catalogo_condiciones.fecha_operativa` para marcas sin zona, con la fecha calculada una vez por día y no por vela.
    Va acá y no en el catálogo porque ese archivo está copiado dentro de scripts de Kaggle ya publicados y no se toca."""
    d = (pd.DatetimeIndex(idx) + pd.Timedelta(hours=6)).to_numpy().astype("datetime64[D]").astype(np.int64)
    if not len(d): return CC.fecha_operativa(idx)
    a = int(d.min()); u = pd.DatetimeIndex(np.arange(a, int(d.max()) + 1).astype("datetime64[D]")); return (u.year * 10000 + u.month * 100 + u.day).to_numpy()[d - a]


def minuto_del_dia(idx: Any) -> np.ndarray:
    """Hora × 60 + minuto de cada marca sin zona, con cuentas enteras."""
    t = pd.DatetimeIndex(idx).to_numpy(); return (t - t.astype("datetime64[D]")).astype("timedelta64[m]").astype(np.int32)


_bloque = lru_cache(maxsize=None)(holdout.a5_bloque)          # la partición de cada fecha es fija: se calcula una vez por proceso, no por mercado


def coser_sin_pausa(M: pd.DataFrame) -> tuple[pd.DataFrame, dict[int, float]]:
    """6J y NKD cambian de contrato a la 01:00 de Nueva York del jueves ocho días antes del tercer viernes de marzo, junio, septiembre y diciembre, sin la pausa que
    delata al resto (docs/incidents/EMPALME_6J_NKD_SIN_PAUSA_2026-12-26.md). Pasa las velas previas de esa sesión al contrato nuevo y devuelve {sesión: salto},
    para que el empalme quede en la apertura de la sesión y se excluya como los demás."""
    ix = pd.DatetimeIndex(M.index); X = {k: M[k].to_numpy(float).copy() for k in ("o", "h", "l", "c")}; saltos: dict[int, float] = {}
    for a in range(ix[0].year, ix[-1].year + 1) if len(ix) else ():
        for m in (3, 6, 9, 12):
            uno = pd.Timestamp(a, m, 1); d = uno + pd.Timedelta(days=(4 - uno.dayofweek) % 7 + 14 - 8)
            i0, i1, i2, i3 = ix.searchsorted([d - pd.Timedelta(hours=6), d + pd.Timedelta(minutes=58), d + pd.Timedelta(minutes=91), d + pd.Timedelta(hours=17)])
            if i1 <= i0 or i1 >= i3: continue                                      # sin velas antes o después: no hay nada que coser dentro de la sesión
            v = np.arange(i1, max(i2, i1 + 1)); g = X["o"][v] - X["c"][v - 1]; j = int(np.abs(g).argmax()); saltos[int(d.strftime("%Y%m%d"))] = float(g[j])
            for k in X: X[k][i0:v[j]] += g[j]
    return M.assign(**X), saltos


def sesiones_y_velas_nt8(sym: str, bloques: tuple[str, ...] = ("DESC", "REP")) -> tuple[pd.DataFrame, pd.DataFrame]:
    """(S por sesión con atr previo, bloque e id de tramo contiguo, velas con fecha operativa y minuto NY)."""
    M = leer_m1nt8(raiz_datos() / "m1nt8" / f"{sym}_M1_nonadj_utc.parquet")
    f = fechas_rapidas(M.index); u, k = np.unique(f, return_inverse=True); bl = {int(x): _bloque(int(x)) for x in u}
    M = M[np.array([bl[int(x)] in bloques for x in u])[k]]; saltos = None
    if not M.index.is_monotonic_increasing: M = M.sort_index()
    if sym in EMPALME_SIN_PAUSA: M, saltos = coser_sin_pausa(M)
    S = CC.resumen_sesiones(M, CC.saltos_por_empalme(M, sym, RN) if saltos is None else saltos)
    cp = CC._previo(S.c.to_numpy(float)); h, l = S.h.to_numpy(float), S.l.to_numpy(float)
    tr = np.where(S.contigua.to_numpy(bool) & np.isfinite(cp), np.maximum(h, cp) - np.minimum(l, cp), h - l)
    S["atr"] = media_previa(tr, S.contigua.to_numpy(bool), CC.VENTANA_ATR, 15)
    S["blq"] = [bl[int(x)] for x in S.index]; S["bid"] = bloques_contiguos(S.index.to_numpy(np.int64), S.blq.to_numpy(str))
    ix = pd.DatetimeIndex(M.index)
    D = pd.DataFrame(dict(t=ix, f=fechas_rapidas(ix), m=minuto_del_dia(ix), o=M.o.to_numpy(float),
                          h=M.h.to_numpy(float), l=M.l.to_numpy(float), c=M.c.to_numpy(float)))
    if "v" in M: D["v"] = M.v.to_numpy(float)
    return S, D


def cargar_sesiones_dukascopy_m1(
    inst: str,
    tz: str,
    ap_m: int,
    ci_m: int,
    min_ibs: int,
    min_velas: int = 220,
    bloques: tuple[str, ...] = ("DESC", "REP"),
    parquet_root: Path | None = None,
) -> pd.DataFrame:
    """Carga M1 real Dukascopy (< 2026-10-01 y fecha local no-TERMINAL) con spread ask-bid."""
    p_root = Path(parquet_root) if parquet_root is not None else Path(r"E:\dukascopy_parquet_dev"); archivo = p_root / inst / f"{inst}_m1.parquet"
    if parquet_root is None and not archivo.exists(): archivo = raiz_datos() / "dukascopy_m1" / f"{inst}_m1.parquet"
    d = pd.read_parquet(archivo)
    if (d["time_utc_ns"] >= holdout.HOLDOUT_APERTURA_UTC_NS).any():
        raise ValueError(f"{inst}: contiene barras TERMINAL >= {holdout.HOLDOUT_APERTURA_UTC_NS}")
    t = pd.to_datetime(d["time_utc_ns"].to_numpy(np.int64), unit="ns", utc=True).tz_convert(tz).tz_localize(None)
    m = pd.DataFrame({
        "o": (0.5 * (d["bid_open"] + d["ask_open"])).to_numpy(float),
        "h": (0.5 * (d["bid_high"] + d["ask_high"])).to_numpy(float),
        "l": (0.5 * (d["bid_low"] + d["ask_low"])).to_numpy(float),
        "c": (0.5 * (d["bid_close"] + d["ask_close"])).to_numpy(float),
        "sp": (d["ask_close"] - d["bid_close"]).to_numpy(float),
    }, index=t).sort_index()
    f_all = (m.index.year * 10000 + m.index.month * 100 + m.index.day).to_numpy(np.int64)
    m_all = (m.index.hour * 60 + m.index.minute).to_numpy(np.int64)
    u_f = np.unique(f_all)
    bmap = {int(f): holdout.a5_bloque(int(f)) for f in u_f if not holdout.es_holdout_trade_date(int(f))}
    keep = np.isin(f_all, [k for k, v in bmap.items() if v in set(bloques)]) & (m_all >= ap_m) & (m_all < ci_m)
    m = m.loc[keep].copy()
    m["f"] = f_all[keep]
    m["m"] = m_all[keep]
    vf = m.groupby("f")["c"].count()
    vf = vf[vf >= min_velas].index
    m = m[m["f"].isin(vf)]
    g = m.groupby("f")
    s = pd.DataFrame({
        "fecha": vf.to_numpy(np.int64),
        "o": g["o"].first().to_numpy(float),
        "h": g["h"].max().to_numpy(float),
        "l": g["l"].min().to_numpy(float),
        "c": g["c"].last().to_numpy(float),
    })
    m_ibs = m[m["m"] <= min_ibs].groupby("f")
    s["p_ibs"] = m_ibs["c"].last().reindex(vf).to_numpy(float)
    s["spread"] = m_ibs["sp"].last().reindex(vf).to_numpy(float)
    s = s.dropna().sort_values("fecha").reset_index(drop=True)
    h, l, c = s["h"].to_numpy(float), s["l"].to_numpy(float), s["c"].to_numpy(float)
    # Los bloques vienen en tramos: ni el cierre previo ni la media de 20 cruzan un hueco de más de 5 días.
    salto = pd.to_datetime(s["fecha"].astype(str)).diff() > pd.Timedelta(days=5)
    cp = np.where(salto, np.nan, np.r_[np.nan, c[:-1]])
    tr = np.where(np.isfinite(cp), np.maximum(h, cp) - np.minimum(l, cp), h - l)
    s["atr"] = pd.Series(tr).groupby(salto.cumsum()).transform(lambda x: x.rolling(20, min_periods=15).mean().shift(1)).to_numpy(float)
    s["blq"] = [bmap[int(f)] for f in s["fecha"]]
    return s
