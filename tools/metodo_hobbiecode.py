#!/usr/bin/env python3
"""METODO_HOBBIECODE (EF2, sólo DESC de A5): el método de un usuario de StrategyQuant con cuentas auditadas, medido como proceso.

Pre-registro: docs/research/metodo_hobbiecode_20261208/PREREGISTRO.md (2 pruebas, BH q 0,10).

El método (entrevista pública con StrategyQuant y su video de filtros, 2026):
  1. Buscar ENTRADAS con una salida fija por tiempo (cierre a las 7 barras, sin stop ni objetivo) sobre un universo amplio de bloques.
  2. Filtrar lo generado: n > 200, PF > 1,2, retorno/caída > 4, R² de la curva > 0,8, acierto > 40 %, < 7 pérdidas seguidas,
     estancamiento < 365 días.
  3. Cartera multiactivo de reglas poco correlacionadas, regenerada una vez por año.

Reutiliza sin cambios: el Mini-Builder (`compositor.construir_matriz_ctx_gat`, `bloques_salida.sal_horizonte_fijo`,
`loader_datos.cargar_desde_m1nt8`), los costos canónicos (`edgelab.costos`) y el validador de procesos
(`validador_proceso.simular_proceso_pasado`: orígenes anuales 2010–2025, elección causal con datos previos). Lo nuevo:
- operaciones sin solapamiento por regla, con entrada y salida dentro de la misma sesión CME (K68: sin roll en la tenencia);
- R = neto / ATR(20) H1 de la barra de señal (no hay stop: la unidad de riesgo declarada es 1 ATR);
- los filtros de hobbiecode como elegibilidad por origen, calculados con prefijos causales en CADA conjunto (real y cada placebo);
- dos nulos de proceso: DIRECCION (cada operación toma su lado o el opuesto al azar) y TIMING (mismo lado, misma regla, mismo día de
  registro, pero el movimiento de 7 barras de otra barra válida al azar del mismo año y el mismo instrumento: conserva exposición y
  deriva del año, destruye el momento).

    python tools/metodo_hobbiecode.py correr [--semillas 20] [--inst NQ,ES,...]
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from numba import njit

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]

OUT = ROOT / "docs/research/metodo_hobbiecode_20261208"
PRE = OUT / "PREREGISTRO.md"
CAT = ROOT / "config/mini_builder/catalogo_bloques.json"
INSTS = ("NQ", "ES", "YM", "RTY", "EMD", "GC", "SI", "HG", "CL", "NG", "6E", "6B", "ZN", "ZB")
BARRAS = 7
ORIGENES = tuple(range(2010, 2026))
FILTROS = dict(n_min=200, pf_min=1.2, retdd_min=4.0, r2_min=0.8, acierto_min=0.40, perdidas_seguidas_max=7, estanc_dias_max=365)
SELECTOR = dict(k=10, tope_activo=2, tope_arq=4, corr_max=0.5, edge_req_max=None, min_dias_is=160)
SEMILLA = 20261208


# ---------------------------------------------------------------- operaciones ----------------------------------------------------
@njit(cache=True)
def _operaciones_sin_solape(S, valido, barras):
    """Para cada regla j: entra en t si S[t, j] != 0, la barra es válida y no hay una operación abierta (libre desde t + barras)."""
    T, M = S.shape
    out_j, out_t, out_lado = [], [], []
    for j in range(M):
        libre = 0
        for t in range(T):
            if t < libre or not valido[t]:
                continue
            s = S[t, j]
            if s != 0:
                out_j.append(j)
                out_t.append(t)
                out_lado.append(1 if s > 0 else -1)
                libre = t + barras
    return np.array(out_j, np.int32), np.array(out_t, np.int64), np.array(out_lado, np.int8)


def operaciones_instrumento(sym: str) -> dict:
    """Operaciones reales de las ~990 reglas del catálogo en `sym` (DESC de A5, H1, cierre a 7 barras dentro de la sesión)."""
    from contextlib import nullcontext
    from edgelab import costos
    from tools.kaggle_mini_builder import bloques_salida
    from tools.kaggle_mini_builder.compositor import construir_matriz_ctx_gat
    from tools.kaggle_mini_builder.loader_datos import cargar_desde_m1nt8
    bloques_salida.CORTAR_HUECOS = True
    datos, _ = cargar_desde_m1nt8(sym, entrada=ROOT / "data/m1nt8", freq="1h", bloque_a5="DESC")
    with (costos.estimados_permitidos(str(PRE.relative_to(ROOT))) if PRE.exists() else nullcontext()):
        fric = float(costos.friccion_rt_puntos(sym, "base"))
    tags, S = construir_matriz_ctx_gat(datos, CAT)
    ret = np.asarray(bloques_salida.sal_horizonte_fijo(datos, {"barras": BARRAS})["retornos_brutos"], np.float64)
    atr = np.asarray(datos.atr(20), np.float64)
    T = datos.n
    ses = (datos.timestamps + pd.Timedelta(hours=6)).normalize()
    ses_i = ses.asi8
    sal = np.minimum(np.arange(T) + BARRAS, T - 1)
    ent = np.minimum(np.arange(T) + 1, T - 1)
    valido = np.isfinite(ret) & np.isfinite(atr) & (atr > 0) & (ses_i[ent] == ses_i[sal]) & (np.arange(T) + BARRAS < T)
    j, t, lado = _operaciones_sin_solape(np.ascontiguousarray(S, np.int8) if S.dtype != np.int8 else S, valido, BARRAS)
    bruto = lado * ret[t] / atr[t]
    fr = fric / atr[t]
    anio = ses.year.to_numpy()
    # banco para el nulo de timing: barras válidas por año
    validas = np.flatnonzero(valido)
    return dict(dia_valida=ses_i[ent[validas]], sym=sym, tags=[f"{x}" for x in tags], j=j, t=t, lado=lado, bruto=bruto, fric=fr, dia=ses_i[ent[t]],
                anio_t=anio[t], ret=ret, atr=atr, validas=validas, anio=anio, friccion_pts=fric, T=T,
                outliers=int((np.abs(bruto) > 20).sum()))


OUT_D1 = ROOT / "docs/research/metodo_hobbiecode_d1_20261208"
N_MIN_D1 = 60            # D1: 7 barras sin solape en meses DESC dan ≈ 20 operaciones por año; 200 no se alcanza antes de 2018


def _df_d1(sym: str, pre: str) -> pd.DataFrame:
    """D1 de sesión con roll ajustado por razón (`datos_fut.barras_futuro`, K68), sello = fecha de sesión, con fricción en puntos
    ajustados (fric_rt_pct sobre el precio real × precio ajustado)."""
    from edgelab.metasimu.datos_fut import barras_futuro
    B = barras_futuro(sym, "D1", pre)
    return pd.DataFrame(dict(timestamp=pd.to_datetime(B["fecha"].astype(str), format="%Y%m%d"), open=B["o"].to_numpy(),
                             high=B["h"].to_numpy(), low=B["l"].to_numpy(), close=B["c"].to_numpy(), volume=B["v"].to_numpy(),
                             fric_pts=(B["fric_rt_pct"] * B["c"]).to_numpy()))


def operaciones_instrumento_d1(sym: str) -> dict:
    """Como `operaciones_instrumento`, en D1 con roll ajustado: entra en la apertura siguiente, sale al cierre de la 7.ª barra (≈ 1,5
    semanas), sin cruzar huecos entre bloques A5. R = neto / ATR(20) D1; fricción canónica en puntos ajustados de la barra de señal."""
    from tools.kaggle_mini_builder import bloques_salida
    from tools.kaggle_mini_builder.compositor import construir_matriz_ctx_gat
    from tools.kaggle_mini_builder.loader_datos import HERMANO_M1NT8, construir_datos_desde_df
    bloques_salida.CORTAR_HUECOS = True
    pre = str((OUT_D1 / "PREREGISTRO.md").relative_to(ROOT))
    df = _df_d1(sym, pre)
    cross = {}
    for alias, c in (("ZB", "ZB"), ("HERMANO", HERMANO_M1NT8.get(sym, ""))):
        if c and c != sym:
            cross[alias] = _df_d1(c, pre).drop(columns="fric_pts")
    datos = construir_datos_desde_df(df.drop(columns="fric_pts"), cross_dfs=cross, freq=None, bloque_a5="DESC")
    fr_pts = df.set_index("timestamp")["fric_pts"].reindex(datos.timestamps).to_numpy(np.float64)
    tags, S = construir_matriz_ctx_gat(datos, CAT)
    ret = np.asarray(bloques_salida.sal_horizonte_fijo(datos, {"barras": BARRAS})["retornos_brutos"], np.float64)
    atr = np.asarray(datos.atr(20), np.float64)
    T = datos.n
    ses_i = pd.DatetimeIndex(datos.timestamps).as_unit("ns").asi8   # el D1 llega en µs: asi8 sin convertir rompe el calendario
    ent = np.minimum(np.arange(T) + 1, T - 1)
    valido = np.isfinite(ret) & np.isfinite(atr) & (atr > 0) & np.isfinite(fr_pts) & (np.arange(T) + BARRAS < T)
    j, t, lado = _operaciones_sin_solape(np.ascontiguousarray(S, np.int8), valido, BARRAS)
    bruto = lado * ret[t] / atr[t]
    fr = fr_pts[t] / atr[t]
    anio = datos.timestamps.year.to_numpy()
    validas = np.flatnonzero(valido)
    return dict(dia_valida=ses_i[ent[validas]], sym=sym, tags=list(tags), j=j, t=t, lado=lado, bruto=bruto, fric=fr, dia=ses_i[ent[t]],
                anio_t=anio[t], ret=ret, atr=atr, validas=validas, anio=anio, friccion_pts=fr_pts, T=T,
                outliers=int((np.abs(bruto) > 20).sum()))


# ---------------------------------------------------------------- filtros causales -----------------------------------------------
@njit(cache=True)
def _prefijos(rid, dia_d, r):
    """Estadísticos por prefijo dentro de cada regla (operaciones ordenadas por regla y día). Devuelve arrays alineados."""
    n = len(r)
    cnt = np.zeros(n); gan = np.zeros(n); per = np.zeros(n); win = np.zeros(n); E = np.zeros(n); dd = np.zeros(n)
    sx = np.zeros(n); sxx = np.zeros(n); sy = np.zeros(n); syy = np.zeros(n); sxy = np.zeros(n)
    racha = np.zeros(n); estanc = np.zeros(n)
    i = 0
    while i < n:
        k = i
        c = 0.0; g = 0.0; p = 0.0; w = 0.0; e = 0.0; pico = 0.0; ddm = 0.0
        a = 0.0; aa = 0.0; b = 0.0; bb = 0.0; ab = 0.0; rach = 0.0; rachm = 0.0; dia_pico = dia_d[i]; estm = 0.0
        while k < n and rid[k] == rid[i]:
            x = r[k]
            c += 1.0
            if x > 0:
                g += x; w += 1.0; rach = 0.0
            else:
                p -= x; rach += 1.0
            if rach > rachm:
                rachm = rach
            e += x
            if e > pico:
                pico = e; dia_pico = dia_d[k]
            if pico - e > ddm:
                ddm = pico - e
            st = dia_d[k] - dia_pico
            if st > estm:
                estm = st
            a += c; aa += c * c; b += e; bb += e * e; ab += c * e
            cnt[k] = c; gan[k] = g; per[k] = p; win[k] = w; E[k] = e; dd[k] = ddm
            sx[k] = a; sxx[k] = aa; sy[k] = b; syy[k] = bb; sxy[k] = ab; racha[k] = rachm; estanc[k] = estm
            k += 1
        i = k
    return cnt, gan, per, win, E, dd, sx, sxx, sy, syy, sxy, racha, estanc


def elegibles_por_puntaje(puntaje: np.ndarray, minimo: int) -> np.ndarray:
    """El umbral más alto de filtros cumplidos que deja al menos `minimo` reglas elegibles (puntaje −1 = no elegible: n ≤ 200)."""
    for q in range(6, -1, -1):
        m = puntaje >= q
        if m.sum() >= minimo:
            return m
    return puntaje >= 0


def puntajes_hobbie(rid: np.ndarray, dia_ns: np.ndarray, r: np.ndarray, n_col: int) -> dict[int, np.ndarray]:
    """Por origen: cuántos de los 6 filtros de hobbiecode cumple cada regla con sus operaciones ANTERIORES al origen (causal).
    −1 si no tiene más de 200 operaciones previas (filtro obligatorio). 6 = pasa todos (la elegibilidad estricta)."""
    o = np.lexsort((dia_ns, rid))
    rid_s, dia_s, r_s = rid[o], dia_ns[o], r[o]
    dia_d = (dia_s // 86_400_000_000_000).astype(np.float64)
    cnt, gan, per, win, E, dd, sx, sxx, sy, syy, sxy, racha, estanc = _prefijos(rid_s, dia_d, r_s)
    inicio = np.r_[0, np.flatnonzero(np.diff(rid_s)) + 1] if len(rid_s) else np.zeros(0, int)
    fin = np.r_[inicio[1:], len(rid_s)]
    cols = rid_s[inicio]
    res = {}
    for y in ORIGENES:
        corte = np.datetime64(f"{y}-01-01", "ns").astype(np.int64)
        p = np.full(n_col, -1, np.int8)
        for a, b, c in zip(inicio, fin, cols):
            q = a + int(np.searchsorted(dia_s[a:b], corte, side="left")) - 1
            if q < a or cnt[q] <= FILTROS["n_min"]:
                continue
            n = cnt[q]
            pf = gan[q] / per[q] if per[q] > 0 else np.inf
            retdd = E[q] / dd[q] if dd[q] > 0 else (np.inf if E[q] > 0 else 0.0)
            vx = sxx[q] - sx[q] ** 2 / n; vy = syy[q] - sy[q] ** 2 / n; cxy = sxy[q] - sx[q] * sy[q] / n
            r2 = (cxy * cxy) / (vx * vy) if (vx > 0 and vy > 0 and cxy > 0) else 0.0
            p[c] = int(pf > FILTROS["pf_min"]) + int(retdd > FILTROS["retdd_min"]) + int(r2 > FILTROS["r2_min"]) \
                + int(win[q] / n > FILTROS["acierto_min"]) + int(racha[q] < FILTROS["perdidas_seguidas_max"]) \
                + int(estanc[q] < FILTROS["estanc_dias_max"])
        res[y] = p
    return res


def elegibles_hobbie(rid: np.ndarray, dia_ns: np.ndarray, r: np.ndarray, n_col: int, estricto: bool = True) -> dict[int, np.ndarray]:
    """Máscara por origen. Estricto: pasa los 6 filtros. Relativo: el umbral más alto que deja ≥ 3·K reglas (`elegibles_por_puntaje`)."""
    P = puntajes_hobbie(rid, dia_ns, r, n_col)
    if estricto:
        return {y: p == 6 for y, p in P.items()}
    return {y: elegibles_por_puntaje(p, 3 * SELECTOR["k"]) for y, p in P.items()}


# ---------------------------------------------------------------- conjuntos y proceso --------------------------------------------
def matriz_diaria(rid: np.ndarray, dia_ns: np.ndarray, r: np.ndarray, cal: pd.DatetimeIndex, cols: list[str]) -> pd.DataFrame:
    di = np.searchsorted(cal.asi8, dia_ns)
    X = np.zeros((len(cal), len(cols)))
    np.add.at(X, (di, rid), r)
    primero = np.full(len(cols), len(cal))
    np.minimum.at(primero, rid, di)
    X[np.arange(len(cal))[:, None] < primero[None, :]] = np.nan
    return pd.DataFrame(X, index=cal, columns=cols)


def correr_proceso(rid, dia_ns, r, cal, cols, meta, con_filtros=True) -> dict:
    """Proceso con los filtros de hobbiecode como puntaje relativo (primario) o sin filtros (sólo el t de la muestra previa)."""
    from edgelab.metasimu.validador_proceso import simular_proceso_pasado
    X = matriz_diaria(rid, dia_ns, r, cal, cols)
    P = puntajes_hobbie(rid, dia_ns, r, len(cols)) if con_filtros else None
    eleg = {y: elegibles_por_puntaje(p, 3 * SELECTOR["k"]) for y, p in P.items()} if P is not None else None
    res = simular_proceso_pasado(X, meta, ORIGENES, elegibles_por_origen=eleg, **SELECTOR)
    if P is not None:
        res["elegibles_por_origen"] = {int(y): int(m.sum()) for y, m in eleg.items()}
        res["pasan_los_6_por_origen"] = {int(y): int((p == 6).sum()) for y, p in P.items()}
        res["umbral_por_origen"] = {int(y): int(P[y][eleg[y]].min()) if eleg[y].any() else None for y in P}
    return res


def beta_referencia(B: list[dict], cal: pd.DatetimeIndex) -> dict:
    """Largo en todos los instrumentos, misma ventana de 7 barras en cada barra válida, peso igual por instrumento (R/ATR por día)."""
    from edgelab.metasimu.validador_proceso import _resumen_mensual
    filas = []
    for b in B:
        v = b["validas"]
        fp = b["friccion_pts"][v] if np.ndim(b["friccion_pts"]) else b["friccion_pts"]
        rr = b["ret"][v] / b["atr"][v] - fp / b["atr"][v]
        d = pd.Series(rr, index=pd.DatetimeIndex(b["dia_valida"])).groupby(level=0).mean()
        filas.append(d.reindex(cal))
    s = pd.concat(filas, axis=1).mean(axis=1).fillna(0.0)
    s = s[s.index >= pd.Timestamp(f"{ORIGENES[0]}-01-01")]
    return _resumen_mensual(s.groupby(s.index.to_period("M")).sum())


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("accion", choices=["correr"])
    ap.add_argument("--semillas", type=int, default=20)
    ap.add_argument("--inst", default=",".join(INSTS))
    ap.add_argument("--tf", choices=["H1", "D1"], default="H1")
    a = ap.parse_args(argv)
    global OUT
    if a.tf == "D1":
        OUT = OUT_D1
        FILTROS["n_min"] = N_MIN_D1
    t0 = time.time()
    B = []
    for sym in a.inst.split(","):
        b = operaciones_instrumento_d1(sym) if a.tf == "D1" else operaciones_instrumento(sym)
        B.append(b)
        print(sym, len(b["tags"]), "reglas,", len(b["j"]), "operaciones, fricción", round(float(np.nanmedian(b["friccion_pts"])), 4), "pts,",
              "|R bruto| > 20:", b["outliers"], f"({time.time() - t0:.0f}s)", flush=True)
    # índices globales de columnas y calendario
    cols, arq, inst, off = [], [], [], 0
    rid, dia, bruto, fric, lado, ib, tt = [], [], [], [], [], [], []
    for n, b in enumerate(B):
        cols += [f"{t}__{b['sym']}" for t in b["tags"]]
        arq += [t.split("|")[1].split("(")[0] for t in b["tags"]]
        inst += [b["sym"]] * len(b["tags"])
        rid.append(b["j"] + off); dia.append(b["dia"]); bruto.append(b["bruto"]); fric.append(b["fric"]); lado.append(b["lado"])
        ib.append(np.full(len(b["j"]), n, np.int16)); tt.append(b["t"])
        off += len(b["tags"])
    rid, dia, bruto, fric = np.concatenate(rid), np.concatenate(dia), np.concatenate(bruto), np.concatenate(fric)
    ib, tt = np.concatenate(ib), np.concatenate(tt)
    cal = pd.DatetimeIndex(np.unique(dia))
    meta = pd.DataFrame(dict(instrumento=inst, arquetipo=arq, familia=arq), index=cols)
    neto = bruto - fric
    rng = np.random.default_rng(SEMILLA)
    resumen = dict(universo=dict(reglas=len(cols), operaciones=int(len(neto)), instrumentos=[b["sym"] for b in B],
                                 R_neto_medio=float(neto.mean()), R_bruto_medio=float(bruto.mean()),
                                 fraccion_largos=float((np.concatenate([b["lado"] for b in B]) > 0).mean()),
                                 friccion_R_media=float(fric.mean()),
                                 outliers=sum(b["outliers"] for b in B)))
    print("universo", resumen["universo"], flush=True)

    res_real = correr_proceso(rid, dia, neto, cal, cols, meta)
    res_t = correr_proceso(rid, dia, neto, cal, cols, meta, con_filtros=False)
    resumen["beta_largo_todo"] = beta_referencia(B, cal)
    print("beta", resumen["beta_largo_todo"], flush=True)
    print("real", res_real["exceso"], res_real["compuerta_lanzamiento"], f"({time.time() - t0:.0f}s)", flush=True)
    print("selector t sin filtros", res_t["exceso"], flush=True)

    # banco del nulo de timing: por instrumento y año, las barras válidas
    banco = {}
    for n, b in enumerate(B):
        v = b["validas"]
        for y in np.unique(b["anio"][v]):
            banco[(n, int(y))] = v[b["anio"][v] == y]
    plac = {"DIRECCION": {}, "TIMING": {}}
    for s in range(1, a.semillas + 1):
        flip = rng.random(len(neto)) < 0.5
        r_dir = np.where(flip, -bruto, bruto) - fric
        plac["DIRECCION"][s] = correr_proceso(rid, dia, r_dir, cal, cols, meta)["exceso"]
        # timing: mismo lado, otra barra válida del mismo año e instrumento
        r_tim = np.empty_like(neto)
        for n, b in enumerate(B):
            m = ib == n
            idx = np.flatnonzero(m)
            anios = b["anio"][tt[idx]]
            lado_n = b["lado"]
            for y in np.unique(anios):
                sel = idx[anios == y]
                pool = banco[(n, int(y))]
                tp = pool[rng.integers(0, len(pool), len(sel))]
                lad = lado_n[(sel - idx[0])]
                fp = b["friccion_pts"][tp] if np.ndim(b["friccion_pts"]) else b["friccion_pts"]
                r_tim[sel] = lad * b["ret"][tp] / b["atr"][tp] - fp / b["atr"][tp]
        plac["TIMING"][s] = correr_proceso(rid, dia, r_tim, cal, cols, meta)["exceso"]
        print("semilla", s, "dir", plac["DIRECCION"][s]["sh"], "tim", plac["TIMING"][s]["sh"], f"({time.time() - t0:.0f}s)", flush=True)

    pruebas = {}
    for nom, d in plac.items():
        sh = np.array([v["sh"] for v in d.values()])
        sr = res_real["exceso"]["sh"]
        pruebas[nom] = dict(sh_real=sr, sh_placebo_medio=float(sh.mean()), sh_placebo_sd=float(sh.std(ddof=1)) if len(sh) > 1 else None,
                            diferencia=float(sr - sh.mean()), p=float((1 + (sh >= sr).sum()) / (1 + len(sh))),
                            percentil=float((sh < sr).mean()), sh_por_semilla=sh.round(3).tolist())
    ps = sorted((v["p"], k) for k, v in pruebas.items())
    prev = 1.0
    for i in range(len(ps) - 1, -1, -1):
        prev = min(prev, ps[i][0] * len(ps) / (i + 1)); pruebas[ps[i][1]]["q_bh"] = prev
    resumen.update(real=res_real, selector_t_sin_filtros=dict(exceso=res_t["exceso"], frac_origenes_pos=res_t["frac_origenes_pos"],
                                                              por_origen=res_t["por_origen"]),
                   pruebas=pruebas, segundos=round(time.time() - t0))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "RESULTADOS.json").write_text(json.dumps(resumen, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    print(json.dumps(pruebas, indent=1, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
