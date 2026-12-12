"""Filtros masivos, lote 1 (series ATH con operaciones DESC guardadas): adaptador, tablas de condiciones y medición.

  python tools/filtros_masivos_correr.py preparar   # target-free: series, condiciones sólo DESC, estado de cada celda sin R
  python tools/filtros_masivos_correr.py correr     # después del pre-registro: placebo de igual cobertura + BH

Pre-registro: docs/research/filtros_masivos_20261212/PREREGISTRO_LOTE1.md. Motor y controles: edgelab/research/filtros_masivos.py.
Lee sólo sesiones DESC de A5 (precios M1 de NT8, VIX de CBOE, DIX/GEX de SqueezeMetrics): las filas de otros bloques se descartan
por fecha antes de leer valores. Las operaciones son las `OPS_*_DESC.csv.gz` ya publicadas por ATH-PLANTILLAS (no se simula nada).
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from edgelab.holdout import a5_bloque  # noqa: E402
from edgelab.metasimu import roll_nt8 as R  # noqa: E402
from edgelab.research import catalogo_condiciones as CC  # noqa: E402
from edgelab.research import filtros_masivos as FM  # noqa: E402
from edgelab.research.eventos import TIPOS_TIER1  # noqa: E402
from edgelab.research.eventos_datos import EVENTOS  # noqa: E402

DATOS = Path(os.environ.get("EDGELAB_DATOS", "E:/EdgeLab-fabrica/data"))
OPS_DIR = ROOT / "docs/research/ath_plantillas_20261209"
OUT = ROOT / "docs/research/filtros_masivos_20261212"
CACHE = DATOS / "filtros_masivos_cache"
SEMILLA = 20261212

# serie: (archivo OPS, mercado, hora NY de entrada si el archivo trae sólo la fecha, id del universo)
ATH = {
    "IBS-NQ": ("OPS_IBS", "NQ", "15:55", "IBS_NQ"),
    "IBS-ES": ("OPS_IBS-ES", "ES", "15:55", "IBS_INDICES"), "IBS-YM": ("OPS_IBS-YM", "YM", "15:55", "IBS_INDICES"),
    "IBS10-ES": ("OPS_IBS10-ES", "ES", "15:55", "IBS_INDICES"), "IBS10-YM": ("OPS_IBS10-YM", "YM", "15:55", "IBS_INDICES"),
    "IBS10-RTY": ("OPS_IBS10-RTY", "RTY", "15:55", "IBS_INDICES"), "IBS10-GC": ("OPS_IBS10-GC", "GC", "15:55", "IBS_ORO_EURO"),
    "IBS10-6E": ("OPS_IBS10-6E", "6E", "15:55", "IBS_ORO_EURO"),
    **{f"IBSD-{m}-{x}": (f"OPS_IBSD-{m}-{x}", m, "16:59", "IBS_DIA_COMPLETO") for m in ("NQ", "ES", "YM", "GC", "6E") for x in ("X1D", "X90")},
    "DONCH-GC": ("OPS_DONCH-GC", "GC", None, "DONCHIAN_GC"),
    "TT-NQ": ("OPS_TT-NQ", "NQ", None, "TT_NQ"), "TT-YM": ("OPS_TT-YM", "YM", None, "TT_NQ"),
    "ATREXP-GC": ("OPS_ATREXP-GC", "GC", None, "ATH_LOTE2"), "ATRORO-GC": ("OPS_ATRORO", "GC", None, "ATH_LOTE2"),
    "FRMS-NQ": ("OPS_FRMS-NQ", "NQ", None, "ATH_LOTE2"), "FURETEST-ES": ("OPS_FURETEST-ES", "ES", None, "ATH_LOTE2"),
    "GOLONG-NQ": ("OPS_GOLONG-NQ", "NQ", None, "ATH_LOTE2"), "RSIEMA-NQ": ("OPS_RSIEMA-NQ", "NQ", None, "ATH_LOTE2"),
    "TJR-NQ": ("OPS_TJR-NQ", "NQ", None, "ATH_LOTE2"),
    "RB-DE40": ("OPS_RB-DE40", "DEUIDXEUR", "04:00", "RB_DE40"),            # órdenes a las 11:00 servidor = 04:00 NY
    "RB-USDJPY": ("OPS_RB-USDJPY", "USDJPY", "-01:00", "RUPTURA3H_USDJPY"),  # 06:00 servidor = 23:00 NY del día anterior
}
MERCADOS_M1 = ("NQ", "ES", "YM", "GC", "6E", "RTY")
EXCLUIDAS: dict = {}
NUEVOS = {"sobre_sma10": "cierre_previo", "mom10_pos": "cierre_previo", "vix_bajo_REQ": "cierre_previo", "vix_cae": "cierre_previo", "gex_negativo": "cierre_previo", "dix_alto": "cierre_previo"}


def _int(d) -> int:
    return d.year * 10000 + d.month * 100 + d.day


def sesiones_desc(desde=20050101, hasta=20260930) -> np.ndarray:
    d, fin, out = dt.date(desde // 10000, desde // 100 % 100, desde % 100), dt.date(hasta // 10000, hasta // 100 % 100, hasta % 100), []
    while d <= fin:
        if d.weekday() < 5 and a5_bloque(_int(d)) == "DESC": out.append(_int(d))
        d += dt.timedelta(days=1)
    return np.asarray(out, np.int64)


# ------------------------------------------------------------------------------------------------------------- series
def serie(nombre: str) -> pd.DataFrame:
    arch, mk, hora, _ = ATH[nombre]
    d = pd.read_csv(OPS_DIR / f"{arch}_DESC.csv.gz")
    if hora is None:
        ts = pd.to_datetime(d["entrada"])
        ses = CC.fecha_operativa(ts)
    else:
        dia = pd.to_datetime(d["entrada"]).dt.normalize()
        sg = -1 if hora.startswith("-") else 1; hh, mm = (int(x) for x in hora.lstrip("-").split(":"))
        ts = dia + sg * pd.Timedelta(hours=hh, minutes=mm)
        ses = (dia.dt.year * 10000 + dia.dt.month * 100 + dia.dt.day).to_numpy()
    o = pd.DataFrame(dict(mercado=mk, sesion=ses, ts_entrada=ts, r_neto=d["R"].astype(float)))
    # regla declarada: una operación cuya sesión CME (t + 6 h) no es DESC se excluye (ATRORO-GC: 3 entradas nocturnas del último
    # día de un mes DESC caen en la sesión del 1.º del mes siguiente, REP; el OPS original las clasificaba por día calendario)
    desc = np.array([a5_bloque(int(x)) == "DESC" for x in o["sesion"]])
    EXCLUIDAS[nombre] = int((~desc).sum())
    return FM.validar_operaciones(o[desc])


# --------------------------------------------------------------------------------------------------------- condiciones
def leer_m1_desc(sym: str, desc: np.ndarray) -> pd.DataFrame:
    """M1 NT8 sólo de sesiones DESC: se lee la columna de tiempo, se filtra por fecha operativa y recién ahí se leen los precios.
    Índice = CIERRE de la vela en hora NY (convención de catalogo_condiciones)."""
    p = DATOS / "m1nt8" / f"{sym}_M1_nonadj_utc.parquet"
    sch = pq.read_schema(p); col = "datetime" if "datetime" in sch.names else "__index_level_0__"
    t = pq.read_table(p, columns=[col]).column(0).to_pandas()
    t = pd.DatetimeIndex(t)
    if t.tz is not None: t = t.tz_convert("UTC").tz_localize(None)
    ny = t.astype("datetime64[ns]").tz_localize("UTC").tz_convert("America/New_York").tz_localize(None) + pd.Timedelta(minutes=1)
    filas = np.flatnonzero(np.isin(CC.fecha_operativa(ny), desc))
    T = pq.read_table(p, columns=["open", "high", "low", "close"]).take(pa.array(filas)).to_pandas()
    M = pd.DataFrame(dict(o=T.open.to_numpy(float), h=T.high.to_numpy(float), l=T.low.to_numpy(float), c=T.close.to_numpy(float)),
                     index=ny[filas]).sort_index()
    M = M[~M.index.duplicated(keep="last")]
    assert set(np.unique(CC.fecha_operativa(M.index))) <= set(desc.tolist())
    return M


def _pctl(x, ventana=252, minimo=120):
    return CC._pctl_previo(np.asarray(x, float), ventana, minimo)


def _contiguas(fechas: np.ndarray) -> np.ndarray:
    d = pd.to_datetime(pd.Series(fechas).astype(str), format="%Y%m%d")
    return np.r_[False, (d.diff().dt.days.to_numpy()[1:] <= CC.HUECO_MAX_DIAS)]


def condiciones_globales(desc: np.ndarray) -> pd.DataFrame:
    """VIX (catálogo + vix_bajo, vix_cae) y DIX/GEX, por fecha de sesión, sólo con días DESC."""
    p = DATOS / "m1nt8/cboe_volatility_daily.parquet"
    idx = pd.DatetimeIndex(pq.read_table(p, columns=["date"]).column(0).to_pandas())          # sólo fechas; valores después del recorte
    fe = (idx.year * 10000 + idx.month * 100 + idx.day).to_numpy()
    filas = np.flatnonzero(np.isin(fe, desc))
    V = pq.read_table(p, columns=["vix_prev_close", "vix9d_prev_close"]).take(pa.array(filas)).to_pandas()
    V.index = fe[filas]; V = V.sort_index()
    X = CC.condiciones_vix(V)
    v = V["vix_prev_close"].to_numpy(float); pv = _pctl(v)
    X["vix_bajo_REQ"] = CC._bool(pv < 20, np.isfinite(pv))
    cont = _contiguas(V.index.to_numpy()); vprev = CC._previo(v)
    X["vix_cae"] = CC._bool(v < vprev, cont & np.isfinite(v) & np.isfinite(vprev))
    # DIX/GEX: la fila del día d se publica después del cierre de d → para la sesión d se usa la del día DESC previo contiguo
    G = pd.read_csv(DATOS / "dix/DIX_squeezemetrics_20261212.csv", parse_dates=["date"])
    G["f"] = G["date"].dt.year * 10000 + G["date"].dt.month * 100 + G["date"].dt.day
    G = G[np.isin(G["f"], desc)].sort_values("f").set_index("f")
    dix, gex = G["dix"].to_numpy(float), G["gex"].to_numpy(float)
    pdix = _pctl(dix)
    D = pd.DataFrame(dict(dix_alto=CC._bool(pdix > 80, np.isfinite(pdix)), gex_negativo=CC._bool(gex < 0, np.isfinite(gex))), index=G.index)
    # desplazar a la sesión siguiente DESC (si es contigua)
    sig = {a: b for a, b in zip(desc[:-1], desc[1:])}
    ok = _contiguas(desc); ok_sig = {b: bool(o) for b, o in zip(desc, ok)}
    D.index = [sig.get(f, -1) for f in D.index]
    D = D[[i != -1 and ok_sig.get(i, False) for i in D.index]]
    D = D[~D.index.duplicated()]
    C = pd.DataFrame(index=pd.Index(desc, name="fecha"))
    return C.join(X).join(D)


def condiciones_mercado(sym: str, desc: np.ndarray) -> pd.DataFrame:
    M = leer_m1_desc(sym, desc)
    S = CC.resumen_sesiones(M, CC.saltos_por_empalme(M, sym, R))
    return CC.condiciones_mercado(S).join(FM.condiciones_sesion_extra(S))


def preparar():
    CACHE.mkdir(parents=True, exist_ok=True)
    desc = sesiones_desc()
    cal = CC.condiciones_calendario(desc, marcas=CC.marcas_por_dia(EVENTOS, TIPOS_TIER1)).join(FM.condiciones_calendario_extra(desc))
    glob_ = condiciones_globales(desc)
    partes = []
    mercados = sorted({v[1] for v in ATH.values()})
    for mk in mercados:
        base = cal.join(glob_)
        if mk in MERCADOS_M1:
            base = base.join(condiciones_mercado(mk, desc)); print(mk, "M1 ok", flush=True)
        partes.append(base.reset_index().assign(mercado=mk))
    C = pd.concat(partes, ignore_index=True)
    C.to_parquet(CACHE / "condiciones_lote1.parquet")
    print("condiciones:", C.shape)
    return C


def momentos() -> dict:
    F = json.loads((OUT / "FILTROS.json").read_text(encoding="utf-8")); F = F if isinstance(F, list) else F["filtros"]
    m = {f["id"]: f["momento"] for f in F if f["estado"] == "CONSTRUIDO"}
    m.update(NUEVOS)
    return m


def estado_sin_r(ops, x) -> dict:
    """Controles target-free (sin mirar R): definición, cobertura, operaciones y meses por lado."""
    defin = np.isfinite(x); sd = 1 - defin.mean(); res = dict(n=len(ops), sin_definir=round(float(sd), 3))
    if sd > FM.MAX_SIN_DEFINIR: return {**res, "estado": "NO_CAUSAL_O_SIN_DATO"}
    con = defin & (x == 1); sin = defin & (x == 0); cob = con.sum() / max(defin.sum(), 1); res["cobertura"] = round(float(cob), 3)
    if not (FM.COB_MIN <= cob <= 1 - FM.COB_MIN): return {**res, "estado": "DEGENERADO"}
    mes = ops["mes"].to_numpy(); nm = len(np.unique(mes)); med = []
    for lado, mk in (("con", con), ("sin", sin)):
        n, fm = int(mk.sum()), len(np.unique(mes[mk])) / nm
        res[f"n_{lado}"] = n
        if n >= FM.MIN_OPS and fm >= FM.MIN_FRAC_MESES: med.append(lado)
    res["medibles"] = med; res["estado"] = "MEDIBLE" if med else "POCAS_OPERACIONES"
    return res


def celdas(C, solo_estado=True):
    mom = momentos(); filas = []
    for nombre in ATH:
        ops = serie(nombre)
        for f, m in mom.items():
            if m != "entrada" and f not in C.columns: continue
            x = FM.condicion_por_operacion(ops, C if m != "entrada" else None, f, m)
            filas.append(dict(serie=nombre, filtro=f, momento=m, **FM.estado_celda(ops, x, m)))
    return pd.DataFrame(filas)


def main():
    a = argparse.ArgumentParser(); a.add_argument("paso", choices=["preparar", "correr"]); p = a.parse_args()
    if p.paso == "preparar":
        C = preparar(); T = celdas(C)
        T.to_csv(OUT / "CELDAS_LOTE1.csv", index=False)
        lados = int(T["medibles"].dropna().map(len).sum())
        resumen = dict(excluidas_no_desc={k: v for k, v in EXCLUIDAS.items() if v}, series=len(ATH), celdas=len(T), por_estado=T["estado"].value_counts().to_dict(), lados_medibles=lados)
        (OUT / "CELDAS_LOTE1.json").write_text(json.dumps(resumen, indent=1, ensure_ascii=False), encoding="utf-8")
        print(json.dumps(resumen, ensure_ascii=False))
    else:
        correr()


def correr():
    C = pd.read_parquet(CACHE / "condiciones_lote1.parquet"); mom = momentos()
    T = pd.read_csv(OUT / "CELDAS_LOTE1.csv"); T = T[T["estado"] == "MEDIBLE"]
    rot = FM.RotacionesMercado({mk: g["fecha"].to_numpy() for mk, g in C.groupby("mercado")}, semilla=SEMILLA)
    filas = []
    for nombre, g in T.groupby("serie", sort=False):
        ops = serie(nombre); r = ops["r_neto"].to_numpy(float)
        for _, c in g.iterrows():
            f, m = c["filtro"], c["momento"]
            x = FM.condicion_por_operacion(ops, C if m != "entrada" else None, f, m)
            res = FM.p_placebo_rapido(ops, x, C if m != "entrada" else None, f, m, rot, semilla=SEMILLA)
            dfn = np.isfinite(x); meses_d = np.unique(ops["mes"].to_numpy()[dfn]); nmd = len(meses_d)
            for lado in eval(c["medibles"]):
                mk = dfn & (x == (1 if lado == "con" else 0))
                rm = pd.Series(r[mk]).groupby(ops["mes"].to_numpy()[mk]).sum().reindex(meses_d, fill_value=0)
                filas.append(dict(serie=nombre, filtro=f, momento=m, lado=lado, n=int(mk.sum()), media=float(r[mk].mean()),
                                  media_madre=float(r[dfn].mean()), r_mes=float(r[mk].sum() / nmd), r_mes_madre=float(r[dfn].sum() / nmd),
                                  t_mes=float(rm.mean() / (rm.std(ddof=1) / np.sqrt(len(rm)))) if rm.std(ddof=1) > 0 else np.nan,
                                  dif=res[lado][0], p=res[lado][1]))
        print(nombre, flush=True)
    Rz = pd.DataFrame(filas)
    Rz["bh"] = FM.bh(Rz["p"].to_numpy(), 0.10)
    Rz["nominada"] = Rz["bh"] & (Rz["media"] > 0) & (Rz["t_mes"] > 0)
    Rz.to_csv(OUT / "RESULTADO_LOTE1.csv", index=False)
    print(json.dumps(dict(lados=len(Rz), bh=int(Rz["bh"].sum()), nominadas=int(Rz["nominada"].sum())), ensure_ascii=False))


if __name__ == "__main__":
    main()
