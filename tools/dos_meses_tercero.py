#!/usr/bin/env python3
"""DOS_MESES_TERCERO (EF2, sólo DESC de A5): ¿lo que se ve increíble en dos meses de backtest conserva algo en el tercero?

Pre-registro: docs/research/dos_meses_tercero_20261208/PREREGISTRO.md (10 pruebas, BH q 0,10). Cinco niveles de rigor anidados (N0 curva …
N4 máximo) sobre dos universos ya existentes con el motor calibrado:
  U1  Mini-Builder H1 (13.860 reglas, salida a 7 barras dentro de la sesión): `metodo_hobbiecode.operaciones_instrumento`.
  U2  catálogo v5 D1 (2.405 celdas con stop/objetivo, salida forzada al fin de bloque): data/corridas/catalogo_mecanismos_v5/ops.parquet.
Orígenes: los 39 tríos de meses consecutivos en DESC. Se elige con operaciones cerradas en los meses 1–2; se mide el mes 3.

    python tools/dos_meses_tercero.py construir [--procesos 3]     # U1 → data/corridas/dos_meses_tercero/u1_<SYM>.parquet
    python tools/dos_meses_tercero.py analizar                     # → docs/research/dos_meses_tercero_20261208/RESULTADO.json
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path
from statistics import NormalDist

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]

OUT = ROOT / "docs/research/dos_meses_tercero_20261208"
PRE = OUT / "PREREGISTRO.md"
DATA = ROOT / "data/corridas/dos_meses_tercero"
U2_OPS = ROOT / "data/corridas/catalogo_mecanismos_v5/ops.parquet"
INSTS = ("NQ", "ES", "YM", "RTY", "EMD", "GC", "SI", "HG", "CL", "NG", "6E", "6B", "ZN", "ZB")
NIVELES = ("N0", "N1", "N2", "N3", "N4")
K, TOPE_INST, N_AZAR, SEMILLA = 10, 2, 200, 20261208
N_MIN_POZO, R2_MIN, N_MIN_N1, PF_MIN, T_MIN, RET_DD_MIN = 5, 0.80, 20, 1.3, 2.0, 3.0
Q_BH, MESETA, HIST_MESES, HIST_N_MIN, ALFA_BONF = 0.10, 0.5, 12, 10, 0.05
_N = NormalDist()


# ------------------------------------------------------------------ datos -----------------------------------------------------------
def triples_desc(desde: int = 2006, hasta: int = 2025) -> list[tuple[int, int, int]]:
    """Tríos de meses calendario consecutivos con los tres meses en DESC de A5 (a5_bloque del día 15)."""
    from edgelab.holdout import a5_bloque
    out = []
    for y in range(desde, hasta + 1):
        for m in range(1, 13):
            ps = [pd.Period(f"{y}-{m:02d}", "M") + k for k in range(3)]
            if all(a5_bloque(int(p.start_time.strftime("%Y%m15"))) == "DESC" for p in ps):
                out.append(tuple(int(p.strftime("%Y%m")) for p in ps))
    return out


def _construir_inst(sym: str) -> str:
    import metodo_hobbiecode as MH
    b = MH.operaciones_instrumento(sym)
    dia = pd.to_datetime(b["dia"]).strftime("%Y%m%d").astype(np.int32)
    df = pd.DataFrame(dict(r=b["j"].astype(np.int32), t=b["t"].astype(np.int64), dia=dia, mes=(dia // 100).astype(np.int32),
                           bruto=b["bruto"].astype(np.float32), fric=b["fric"].astype(np.float32)))
    DATA.mkdir(parents=True, exist_ok=True)
    df.to_parquet(DATA / f"u1_{sym}.parquet")
    (DATA / f"u1_{sym}_tags.json").write_text(json.dumps(list(b["tags"]), ensure_ascii=False), encoding="utf-8")
    return f"{sym}: {len(b['tags'])} reglas, {len(df)} operaciones"


def construir(procesos: int = 3) -> None:
    from multiprocessing import get_context
    faltan = [s for s in INSTS if not (DATA / f"u1_{s}.parquet").exists()]
    t0 = time.time()
    with get_context("fork").Pool(procesos) as pool:
        for msg in pool.imap_unordered(_construir_inst, faltan):
            print(msg, f"({time.time() - t0:.0f}s)", flush=True)


def cargar_u1() -> pd.DataFrame:
    partes = []
    for s in INSTS:
        d = pd.read_parquet(DATA / f"u1_{s}.parquet")
        tags = json.loads((DATA / f"u1_{s}_tags.json").read_text(encoding="utf-8"))
        d["regla"] = np.asarray([f"{x}__{s}" for x in tags], dtype=object)[d["r"].to_numpy()]
        d["tag"] = np.asarray(tags, dtype=object)[d["r"].to_numpy()]
        d["inst"] = s
        d["mes_cierre"] = d["mes"]                              # salida dentro de la misma sesión
        d["orden"] = d["t"]
        partes.append(d[["regla", "tag", "inst", "mes", "mes_cierre", "orden", "bruto", "fric"]])
    u = pd.concat(partes, ignore_index=True)
    u["neto"] = u["bruto"].astype(np.float64) - u["fric"].astype(np.float64)
    return u


def cargar_u2() -> pd.DataFrame:
    o = pd.read_parquet(U2_OPS)
    u = pd.DataFrame(dict(regla=(o["inst"] + "|" + o["mec"] + "|" + o["cx"]).to_numpy(), tag=(o["mec"] + "|" + o["cx"]).to_numpy(),
                          inst=o["inst"].to_numpy(), mes=o["mes"].astype(np.int32).to_numpy(),
                          mes_cierre=(o["fecha_sal"] // 100).astype(np.int32).to_numpy(),
                          orden=o["fecha_ent"].astype(np.int64).to_numpy() * 10000 + o["i0"].to_numpy(),
                          bruto=o["bruto_R"].to_numpy(np.float64), fric=o["fric_R"].to_numpy(np.float64)))
    u["neto"] = u["bruto"] - u["fric"]
    return u


# ------------------------------------------------------------------ medidas en W ----------------------------------------------------
def stats_ventana(w: pd.DataFrame, m1: int) -> pd.DataFrame:
    """Por regla, sobre sus operaciones de W en orden de tiempo: n, S, PF, R² de la curva acumulada contra el número de operación, caída
    máxima, t, S de cada mes, S con costos dobles."""
    w = w.sort_values(["regla", "orden"], kind="mergesort")
    g = w.groupby("regla", sort=False)
    y = g["neto"].cumsum().to_numpy()
    k = (g.cumcount() + 1).to_numpy(np.float64)
    pico = pd.Series(np.maximum(y, 0.0)).groupby(w["regla"].to_numpy()).cummax().to_numpy()
    dd = pico - y
    a = pd.DataFrame(dict(regla=w["regla"].to_numpy(), y=y, k=k, ky=k * y, kk=k * k, yy=y * y, dd=dd,
                          pos=np.clip(w["neto"].to_numpy(), 0, None), neg=np.clip(-w["neto"].to_numpy(), 0, None),
                          r=w["neto"].to_numpy(), rr=w["neto"].to_numpy() ** 2, m1=np.where(w["mes"].to_numpy() == m1, w["neto"].to_numpy(), 0.0),
                          s2=(w["bruto"] - 2 * w["fric"]).to_numpy(np.float64)))
    s = a.groupby("regla", sort=False).agg(n=("k", "size"), S=("r", "sum"), rr=("rr", "sum"), sk=("k", "sum"), sy=("y", "sum"),
                                           sky=("ky", "sum"), skk=("kk", "sum"), syy=("yy", "sum"), dd=("dd", "max"), pos=("pos", "sum"),
                                           neg=("neg", "sum"), m1=("m1", "sum"), S2x=("s2", "sum"))
    n = s["n"].to_numpy(np.float64)
    cov = s["sky"] - s["sk"] * s["sy"] / n
    vk = s["skk"] - s["sk"] ** 2 / n
    vy = s["syy"] - s["sy"] ** 2 / n
    with np.errstate(divide="ignore", invalid="ignore"):
        s["R2"] = np.where((vk > 0) & (vy > 0), cov ** 2 / (vk * vy), 0.0)
        s["pendiente"] = np.where(vk > 0, cov / vk, 0.0)
        s["PF"] = np.where(s["neg"] > 0, s["pos"] / s["neg"], np.inf)
        media = s["S"] / n
        sd = np.sqrt(np.maximum(s["rr"] / n - media ** 2, 0) * n / np.maximum(n - 1, 1))
        s["t"] = np.where(sd > 0, media / sd * np.sqrt(n), 0.0)
        s["ret_dd"] = np.where(s["dd"] > 0, s["S"] / s["dd"], np.inf)
    s["m2"] = s["S"] - s["m1"]
    first = w.drop_duplicates("regla").set_index("regla")
    s["tag"], s["inst"] = first["tag"], first["inst"]
    return s.drop(columns=["rr", "sk", "sy", "sky", "skk", "syy", "pos", "neg"])


def niveles(s: pd.DataFrame, hist: pd.Series) -> dict[str, np.ndarray]:
    """Máscaras anidadas de los cinco niveles sobre el pozo (n ≥ 5 en W)."""
    from edgelab.audit import benjamini_hochberg
    s = s[s["n"] >= N_MIN_POZO]
    n0 = (s["S"] > 0) & (s["R2"] >= R2_MIN)
    n1 = n0 & (s["n"] >= N_MIN_N1) & (s["PF"] >= PF_MIN)
    n2 = n1 & (s["t"] >= T_MIN) & (s["m1"] > 0) & (s["m2"] > 0) & (s["ret_dd"] >= RET_DD_MIN)
    p = 1 - np.asarray([_N.cdf(x) for x in s["t"].to_numpy()])
    bh = np.asarray(benjamini_hochberg(list(p), Q_BH), dtype=bool)
    pos = (s["S"] > 0).astype(float)
    g = pd.DataFrame(dict(tag=s["tag"], pos=pos)).groupby("tag")["pos"]
    otros = g.transform("size") - 1
    otros_pos = g.transform("sum") - pos
    meseta = (otros >= 1) & (otros_pos >= MESETA * otros.clip(lower=1))
    n3 = n2 & bh & meseta
    z_bonf = _N.inv_cdf(1 - ALFA_BONF / max(len(s), 1))
    h = hist.reindex(s.index)
    n4 = n3 & (s["S2x"] > 0) & (s["t"] >= z_bonf) & h.notna() & (h > 0)
    return s, dict(N0=n0.to_numpy(), N1=n1.to_numpy(), N2=n2.to_numpy(), N3=n3.to_numpy(), N4=n4.to_numpy())


def top_k(puntaje: np.ndarray, inst: np.ndarray, orden: np.ndarray | None = None) -> np.ndarray:
    """Índices de las K de mayor puntaje (o en el orden dado) con ≤ TOPE_INST por instrumento."""
    orden = np.argsort(-puntaje, kind="mergesort") if orden is None else orden
    sel, cnt = [], {}
    for j in orden:
        c = cnt.get(inst[j], 0)
        if c >= TOPE_INST:
            continue
        sel.append(j); cnt[inst[j]] = c + 1
        if len(sel) == K:
            break
    return np.asarray(sel, dtype=np.int64)


# ------------------------------------------------------------------ proceso ---------------------------------------------------------
def correr_universo(u: pd.DataFrame, nombre: str, rng: np.random.Generator) -> dict:
    tri = triples_desc()
    meses_desc = np.unique(u["mes"].to_numpy())
    filas = []
    azar = {}
    ic = []
    contraria = []
    diag = {nv: [] for nv in NIVELES}
    for (m1, m2, m3) in tri:
        w = u[(u["mes"].isin((m1, m2))) & (u["mes_cierre"] <= m2)]
        if w.empty:
            continue
        s = stats_ventana(w, m1)
        prev = meses_desc[meses_desc < m1][-HIST_MESES:]
        hv = u[u["mes"].isin(prev) & (u["mes_cierre"] < m1)].groupby("regla")["neto"].agg(["sum", "size"])
        hist = hv["sum"].where(hv["size"] >= HIST_N_MIN)
        s, mk = niveles(s, hist)
        r3 = u[u["mes"] == m3].groupby("regla")["neto"].agg(["sum", "size"])
        y3 = r3["sum"].reindex(s.index).fillna(0.0).to_numpy()
        n3 = r3["size"].reindex(s.index).fillna(0).to_numpy()
        puntaje = (s["S"] * s["R2"]).to_numpy()
        inst = s["inst"].to_numpy()
        base = dict(origen=m3, pozo=len(s), universo=float(y3.mean()), w_universo=float(s["S"].mean() / 2))
        for nv in NIVELES:
            m = mk[nv]
            idx = np.flatnonzero(m)
            sel = idx[top_k(puntaje[idx], inst[idx])] if len(idx) else idx
            base[f"{nv}_pasan"] = int(len(idx))
            base[f"{nv}_top"] = float(y3[sel].mean()) if len(sel) else 0.0
            base[f"{nv}_top_ops"] = float(n3[sel].sum() / len(sel)) if len(sel) else 0.0
            base[f"{nv}_top_rop"] = float(y3[sel].sum() / n3[sel].sum()) if len(sel) and n3[sel].sum() > 0 else np.nan
            base[f"{nv}_top_w"] = float(s["S"].to_numpy()[sel].mean() / 2) if len(sel) else 0.0
            base[f"{nv}_pool"] = float(y3[idx].mean()) if len(idx) else 0.0
            if len(sel):
                diag[nv].append(dict(origen=m3, k=len(sel), inst=sorted(set(inst[sel])),
                                     arq=sorted({str(t).split("|")[1].split("(")[0] if "|" in str(t) else str(t) for t in s["tag"].to_numpy()[sel]})[:6]))
        # azar del pozo, con el mismo tope por instrumento
        azar[m3] = np.asarray([y3[top_k(puntaje, inst, rng.permutation(len(s)))].mean() for _ in range(N_AZAR)])
        # IC de rango entre S de W y el mes 3 sobre todo el pozo
        if len(s) > 20:
            ic.append(float(pd.Series(s["S"].to_numpy()).rank().corr(pd.Series(y3).rank())))
        # cola contraria: las peores curvas estables
        neg = np.flatnonzero((s["S"].to_numpy() < 0) & (s["R2"].to_numpy() >= R2_MIN))
        contraria.append(float(y3[neg[top_k(-puntaje[neg], inst[neg])]].mean()) if len(neg) else 0.0)
        filas.append(base)
    df = pd.DataFrame(filas).set_index("origen")
    df["contraria"] = contraria[:len(df)]
    A = np.vstack([azar[o] for o in df.index])                       # orígenes × sorteos
    return dict(df=df, azar=A, ic=np.asarray(ic), diag=diag, nombre=nombre)


def resumir(res: dict) -> dict:
    from edgelab.research import lectura_dos_preguntas as L2
    df, A = res["df"], res["azar"]
    out = dict(origenes=len(df), pozo_mediano=int(df["pozo"].median()), universo=_m(df["universo"]),
               azar_media=round(float(A.mean()), 4), contraria=_m(df["contraria"]),
               ic_rango=_ic(res["ic"]), niveles={})
    media_azar = A.mean(axis=0)                                     # promedio de los orígenes, por sorteo
    for nv in NIVELES:
        y = df[f"{nv}_top"]
        con = int((df[f"{nv}_pasan"] > 0).sum())
        wv = df[f"{nv}_top_w"][df[f"{nv}_pasan"] > 0]
        yv = y[df[f"{nv}_pasan"] > 0]
        out["niveles"][nv] = dict(
            origenes_con_seleccion=con, pasan_mediana=int(df[f"{nv}_pasan"].median()), top=_m(y), pool=_m(df[f"{nv}_pool"]),
            top_menos_universo=_m(y - df["universo"]), ops_mes3=round(float(df[f"{nv}_top_ops"][df[f"{nv}_pasan"] > 0].mean()), 2) if con else 0.0,
            R_por_op_mes3=round(float(df[f"{nv}_top"][df[f"{nv}_pasan"] > 0].sum() / max(float(df[f"{nv}_top_ops"][df[f"{nv}_pasan"] > 0].sum()), 1e-9)), 4) if con else None,
            W_R_mes=round(float(wv.mean()), 3) if con else None,
            conserva=round(float(yv.mean() / wv.mean()), 3) if con and wv.mean() != 0 else None,
            p_azar=round((1 + int((media_azar >= y.mean()).sum())) / (len(media_azar) + 1), 4),
            pct_pos=round(float((yv > 0).mean()), 3) if con else None)
    return out


def _ic(ic: np.ndarray) -> dict:
    """IC medio sin los orígenes con IC indefinido (un mes 3 constante da NaN: el 9-dic eso dejó el IC de U1 en NaN; ver IC_U1.csv)."""
    x = np.asarray(ic, float); x = x[np.isfinite(x)]
    return dict(media=round(float(x.mean()), 4), t=round(float(x.mean() / (x.std(ddof=1) / np.sqrt(len(x)))), 2), origenes=len(x))


def _m(x) -> dict:
    x = np.asarray(x, float)
    sd = x.std(ddof=1)
    return dict(media=round(float(x.mean()), 4), t=round(float(x.mean() / (sd / np.sqrt(len(x)))), 2) if sd > 0 else 0.0,
                pct_pos=round(float((x > 0).mean()), 3))


def analizar() -> dict:
    from registro_global import exigir_contada
    from edgelab.research import lectura_dos_preguntas as L2
    exigir_contada(PRE)
    rng = np.random.default_rng(SEMILLA)
    t0 = time.time()
    univ = {}
    for nombre, carga in (("U1", cargar_u1), ("U2", cargar_u2)):
        u = carga()
        print(nombre, len(u), "operaciones", u["regla"].nunique(), "reglas", f"({time.time() - t0:.0f}s)", flush=True)
        univ[nombre] = correr_universo(u, nombre, rng)
        print(nombre, "listo", f"({time.time() - t0:.0f}s)", flush=True)
    out = {k: resumir(v) for k, v in univ.items()}
    # Pregunta 1: familia de 10 (5 niveles × 2 universos); < 30 orígenes con selección → SIN_POTENCIA_PREVIA (fuera de BH)
    series, sin_pot = {}, []
    for un, r in univ.items():
        for nv in NIVELES:
            if out[un]["niveles"][nv]["origenes_con_seleccion"] >= 30:
                series[f"{un}_{nv}"] = r["df"][f"{nv}_top"].to_numpy()
            else:
                sin_pot.append(f"{un}_{nv}")
    p1 = L2.leer_familia(series, no_usados_para_elegir=True) if series else {}
    lect = {}
    for k in [f"{u}_{n}" for u in univ for n in NIVELES]:
        un, nv = k.split("_")
        if k in sin_pot:
            lect[k] = dict(pregunta_1=dict(estado="SIN_POTENCIA_PREVIA"), decision="SIN_POTENCIA_PREVIA")
            continue
        pa = out[un]["niveles"][nv]["p_azar"]
        fuente = dict(fuente="ACIERTO" if pa <= L2.Q_FUENTE else "EXPOSICION", p_azar=pa)
        lect[k] = dict(pregunta_1=p1[k], pregunta_2=fuente, decision=L2.decidir(p1[k], fuente, prior_economico=True))
    out["lectura"] = lect
    out["diagnostico"] = {un: {nv: r["diag"][nv][-3:] for nv in NIVELES} for un, r in univ.items()}
    OUT.mkdir(parents=True, exist_ok=True)
    for un, r in univ.items():
        r["df"].to_csv(OUT / f"ORIGENES_{un}.csv")
    (OUT / "RESULTADO.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    print(json.dumps({k: v for k, v in out.items() if k != "diagnostico"}, indent=1, ensure_ascii=False, default=str))
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("accion", choices=["construir", "analizar"])
    ap.add_argument("--procesos", type=int, default=3)
    a = ap.parse_args(argv)
    if a.accion == "construir":
        construir(a.procesos)
    else:
        analizar()
    return 0


if __name__ == "__main__":
    sys.exit(main())
