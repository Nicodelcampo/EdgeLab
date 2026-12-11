#!/usr/bin/env python3
"""Arma en Kaggle los datos de desarrollo del forward (< 2026-10-01) sin la PC de Nico, y calibra.

Reconstruye, con los mismos descargadores del repo, lo que `subir_desarrollo_kaggle.py` subiría desde la PC:
- data/macro_risk_premia/*.parquet   ← `macro_risk_premia_20261127._fetch_all` (Yahoo v8, period2 = 2026-10-01: la fuente no devuelve
                                        nada desde el corte)
- data/fabrica_primas_prop/*.parquet ← `descargar_primas_diarias.main` (Yahoo v8, mismo corte)
- data/m1nt8/cboe_volatility_daily.parquet ← el dataset privado adjunto `edgelab-nt8-m1-futuros`, leyendo sólo filas < 2026-10-01

Escribe /kaggle/working/desarrollo_forward/{data/…, MANIFIESTO.json} (con el mismo armado y recorte que la subida desde la PC) para que
el notebook semanal lo adjunte como salida de este notebook, y con `calibrar` corre `forward_eproceso.calibrar` y copia
CALIBRACION.json a /kaggle/working/salida. Además arma el caché del pozo del motor V3-C (`pozo_v3c`: sólo lo que V3-C mira) y verifica
que reproduce la cartera V3-C de 2026; con eso corren la paridad del motor y la regeneración del 1 de enero.

Notebook (privado, con internet, con `nicolasbuttaro/edgelab-nt8-m1-futuros` adjunto):
  !git clone -q -b claude/forward-eproceso-motor-20270101 https://github.com/Nicodelcampo/EdgeLab.git /tmp/EdgeLab
  !cd /tmp/EdgeLab && python tools/kaggle_armar_desarrollo.py calibrar
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
# K68: excluye — arma ES y GC D1 del M1 sin ajuste sólo porque el generador V2 los pide para XASSET_EQ_GOLD_ROT_63d; esa regla
# y toda serie CME sin ajuste quedan fuera del pozo V3-C (motor_v3c_regenerar_20270101.excluidas_2027).
for _p in (ROOT, ROOT / "tools"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import subir_desarrollo_kaggle as S  # noqa: E402

ENTRADA = Path(os.environ.get("EDGELAB_KAGGLE_INPUT", "/kaggle/input"))
TRABAJO = Path(os.environ.get("EDGELAB_KAGGLE_WORKING", "/kaggle/working"))
CORTE_TS = pd.Timestamp("2026-10-01")
FUENTES_KAGGLE = tuple((pat, ob and "metasimu_cache" not in pat) for pat, ob in S.FUENTES)   # el caché, si se armó el pozo
M1_POZO = ("ES", "GC")
MOTOR_RES = ROOT / "docs/research/motor_v3c_20261208/RESULTADO.json"


def leer_antes_del_corte(p: Path) -> pd.DataFrame:
    """Lee un parquet trayendo sólo filas < 2026-10-01 cuando el filtro se puede empujar a la lectura; si no, lee y recorta."""
    import pyarrow as pa
    import pyarrow.dataset as ds
    import pyarrow.parquet as pq
    sch = pq.read_schema(p)
    meta = json.loads((sch.metadata or {}).get(b"pandas", b"{}") or b"{}")
    cols = [c for c in meta.get("index_columns", []) if isinstance(c, str)] + ["fecha"]
    for c in cols:
        if c not in sch.names:
            continue
        t = sch.field(c).type
        if pa.types.is_timestamp(t):
            lim = CORTE_TS.tz_localize(t.tz) if t.tz else CORTE_TS
            return ds.dataset(p).to_table(filter=ds.field(c) < pa.scalar(lim.to_pydatetime(), type=t)).to_pandas()
        if pa.types.is_integer(t) and c == "fecha":
            return ds.dataset(p).to_table(filter=ds.field(c) < S.CORTE).to_pandas()
    df, _ = S.recortar(pd.read_parquet(p))
    return df


def cboe(entrada: Path = ENTRADA, root: Path = ROOT) -> Path | None:
    cands = [c for c in entrada.rglob("cboe_volatility_daily.parquet") if not any(w in str(c).lower() for w in S.PROHIBIDAS)]
    if not cands:
        return None
    if len(cands) > 1:
        raise SystemExit(f"hay {len(cands)} cboe_volatility_daily.parquet adjuntos; tiene que haber uno")
    df = leer_antes_del_corte(cands[0])
    f = S.fechas_tabla(df)
    if f is not None and len(f) and np.nanmax(f) >= S.CORTE:
        raise SystemExit("cboe: quedó una fecha ≥ 2026-10-01")
    dst = root / "data/m1nt8/cboe_volatility_daily.parquet"
    dst.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(dst)
    return dst


def descargar(root: Path = ROOT) -> None:
    import descargar_primas_diarias as D
    import macro_risk_premia_20261127 as M
    for d in (root / "data/macro_risk_premia", root / "data/fabrica_primas_prop"):
        if d.exists() and any(d.iterdir()):
            raise SystemExit(f"{d} ya tiene archivos: el armado parte de un clon limpio")
    M.DATA_DIR.mkdir(parents=True, exist_ok=True)
    df = M._fetch_all()
    print(f"macro_risk_premia: {df.shape[1]} series, {df.index.min().date()} .. {df.index.max().date()}", flush=True)
    D.main()


def pozo_v3c(root: Path = ROOT, entrada: Path = ENTRADA) -> dict:
    """Caché del pozo del motor V3-C (39 ETF D1, ES y GC D1 para la rotación acciones/oro, y los pesos cruzados; sólo reales): lo único que el pozo mira, porque V3-C saca H1 y
    CME sin ajuste. Mismo generador y mismas barras que `metasimu_v2_m1_universo` (barras de ETF desde data/macro_risk_premia, calendario
    de SPY 2006-01-03..2026-09-30, r1/tr/p_daily sellados fuera de DESC+REP). Se verifica reproduciendo la cartera V3-C de 2026."""
    from edgelab.metasimu import CACHE_DIR
    from edgelab.metasimu.datos_v2 import ETFS_D1_V2, load_or_build_bars_v2, mascara_dr_fechas_v2, verificar_sin_holdout_v2
    from edgelab.metasimu.generador_v2 import generate_universe_v2
    import motor_v3c_20261208 as MV
    if (CACHE_DIR / "catalogo_v2.parquet").exists() or (CACHE_DIR / "universo_v2.npz").exists():
        raise SystemExit("ya hay un caché del metasimulador: el pozo se arma sólo en un clon limpio")
    import edgelab.metasimu.datos_v2 as DV
    # XASSET_EQ_GOLD_ROT_63d usa ES y GC D1 (M1 de NT8 sin ajustar): se arman sólo esos dos, desde el dataset privado de M1
    for sym in M1_POZO:
        m1 = [c for c in entrada.rglob(f"{sym}_M1_nonadj_utc.parquet") if not any(w in str(c).lower() for w in S.PROHIBIDAS)]
        if len(m1) != 1:
            raise SystemExit(f"hace falta exactamente un {sym}_M1_nonadj_utc.parquet adjunto (dataset de M1 de NT8); hay {len(m1)}")
        dst = root / f"data/m1nt8/{sym}_M1_nonadj_utc.parquet"
        dst.parent.mkdir(parents=True, exist_ok=True)
        if not dst.exists():
            dst.symlink_to(m1[0])
    orig = (DV.CME_D1_V2, DV.CME_H1_V2, DV.DK_H1_SPECS)
    DV.CME_D1_V2, DV.CME_H1_V2, DV.DK_H1_SPECS = M1_POZO, (), {}
    try:
        bars = load_or_build_bars_v2(use_cache=True)
    finally:
        DV.CME_D1_V2, DV.CME_H1_V2, DV.DK_H1_SPECS = orig
    bars = {k: v for k, v in bars.items() if k in ETFS_D1_V2 or k in M1_POZO}
    f = bars["SPY"].df["fecha"].to_numpy(np.int64)
    f = f[(f >= 20060103) & (f <= 20260930)]
    cal = pd.to_datetime(f.astype(str), format="%Y%m%d")
    dr = mascara_dr_fechas_v2(f)
    verificar_sin_holdout_v2(f, dr)
    uni = generate_universe_v2(bars, cal, include_nulls=False, save_h1_pos_dir="NONE", compute_timing_100=False, cross_asset=True)
    cat = uni["cat"]
    sellado = {}
    for k in ("r1", "tr", "p_daily"):
        a = np.asarray(uni[k], dtype=np.float32).copy()
        a[~dr, :] = np.nan
        sellado[k] = a
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cat.to_parquet(CACHE_DIR / "catalogo_v2.parquet", index=False)
    np.savez_compressed(CACHE_DIR / "universo_v2.npz", fechas_int=f, mask_dr=dr, asset_keys=uni["asset_keys"], **sellado)
    R1, TR = sellado["r1"].astype(np.float64), sellado["tr"].astype(np.float64)
    sel = MV.con_topes(cat, MV.pozo(cat, R1, TR, f, dr, 20260101, MV.excluidas_v3c(cat)))
    mia = cat.iloc[sel]["strat_id"].astype(str).tolist()
    ref = [p["strat_id"] for p in json.loads(MOTOR_RES.read_text(encoding="utf-8"))["cartera_vigente_V3C_2026"]]
    import motor_v3c_regenerar_20270101 as RG
    p27 = MV.pozo(cat, R1, TR, f, dr, 20260101, RG.excluidas_2027(cat, MV))
    con27 = cat.iloc[MV.con_topes(cat, p27)]["strat_id"].astype(str).tolist()
    ver = dict(estrategias=int(len(cat)), ultima=int(f.max()), cartera_2026_reproducida=mia == ref,
               misma_composicion=sorted(mia) == sorted(ref), rearmada=mia, oficial=ref,
               cartera_2026_igual_con_exclusion_2027=con27 == ref)
    (CACHE_DIR / "POZO_V3C.json").write_text(json.dumps(ver, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"pozo V3-C: {len(cat)} estrategias; cartera 2026 reproducida: {ver['cartera_2026_reproducida']} "
          f"(misma composición: {ver['misma_composicion']})", flush=True)
    return ver


def armar(destino: Path | None = None, root: Path = ROOT) -> dict:
    destino = Path(destino or TRABAJO / "desarrollo_forward")
    man = S.armar(destino, root, fuentes=FUENTES_KAGGLE, origen="reconstruido en Kaggle con los descargadores del repo")
    ultima = max((v.get("ultima", 0) for v in man["archivos"].values()), default=0)
    if ultima >= S.CORTE:
        raise SystemExit("el armado quedó con fechas ≥ 2026-10-01")
    print(f"armado: {len(man['archivos'])} archivos, última fecha {ultima}", flush=True)
    return man


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("cmd", choices=("armar", "calibrar"))
    ap.add_argument("--sin-pozo", action="store_true", help="no arma el caché del pozo V3-C")
    x = ap.parse_args(argv)
    descargar()
    print("cboe:", cboe())
    ver = None if x.sin_pozo else pozo_v3c()
    man = armar()
    out = TRABAJO / "salida"
    out.mkdir(parents=True, exist_ok=True)
    (out / "MANIFIESTO_DESARROLLO.json").write_text(json.dumps(man, ensure_ascii=False, indent=1), encoding="utf-8")
    if ver is not None:
        (out / "POZO_V3C.json").write_text(json.dumps(ver, ensure_ascii=False, indent=1), encoding="utf-8")
    if x.cmd == "calibrar":
        import forward_eproceso as FE
        FE.calibrar()
        shutil.copy2(FE.CALIB, out / FE.CALIB.name)
        print("salida:", out / FE.CALIB.name)
    for nombre in ("MANIFIESTO_DESARROLLO.json", "POZO_V3C.json", "CALIBRACION.json"):
        volcar(out / nombre)


def volcar(p: Path) -> None:
    """Copia textual del archivo en el log, con su sha256, para versionarlo en el repo sin bajar la salida."""
    if not p.exists():
        return
    b = p.read_bytes()
    print(f"=== {p.name} sha256={hashlib.sha256(b).hexdigest()} bytes={len(b)} ===", flush=True)
    print(b.decode("utf-8"), flush=True)
    print(f"=== fin {p.name} ===", flush=True)


if __name__ == "__main__":
    main()
