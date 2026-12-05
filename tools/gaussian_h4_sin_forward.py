#!/usr/bin/env python3
"""GAUSSIAN-H4 sin forward (pre-registro: docs/research/gaussian_h4_sin_forward_20261201/PREREGISTRO.md).

Transferencia de E240V136/E240V137 (EXTERNAS-ESCALA, congeladas) a 8 mercados no accionarios con M1 de Dukascopy exportado de SQX,
y placebo de exposición (mismas entradas, siempre compra, misma geometría). Reusa `externas_escala_a5.eventos` y `ejecucion.desenlaces`.

  python tools/gaussian_h4_sin_forward.py ops <SIMBOLO>      # -> data/gaussian_h4/<SIMBOLO>.csv.gz (operaciones regla y control)
  python tools/gaussian_h4_sin_forward.py ops_rty <M1NT8>    # RTY, descriptivo (M1 NT8)
  python tools/gaussian_h4_sin_forward.py leer               # -> RESULTADO.json (pruebas C1/C2 + descriptivos)
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "tools"))
DIR = ROOT / "docs/research/gaussian_h4_sin_forward_20261201"
PRE = "docs/research/gaussian_h4_sin_forward_20261201/PREREGISTRO.md"
CSV = Path("C:/StrategyQuantX145/user/mcp-work/gaussian_h4")
OUT = ROOT / "data/gaussian_h4"
DEFS = ["E240V136", "E240V137"]
FIN = 20260929                                         # terminal A4: nada después
# símbolo SQX -> (futuro equivalente para el costo canónico, tick de redondeo del CFD)
# Zona horaria de cada símbolo en SQX (list_data detail=true, verificada 2026-12-01): los dados de alta el 2026-11-30 vienen en UTC.
UTC = {"LIGHTCMDUSD", "COPPERCMDUSD", "GASCMDUSD", "XAGUSD", "USTBONDTRUSD"}
MERCADOS = {"LIGHTCMDUSD": ("CL", 0.001), "COPPERCMDUSD": ("HG", 0.0001), "GASCMDUSD": ("NG", 0.001), "XAGUSD": ("SI", 0.001),
            "EURUSD_M1_dukas": ("6E", 0.00001), "GBPUSD_M1_dukas": ("6B", 0.00001), "USDJPY_M1_dukas": ("6J", 0.001),
            "USTBONDTRUSD": ("ZB", 0.001)}


def _fric_pts(fut):
    from edgelab import costos as C
    from edgelab.research.embudo_runners import friccion
    with C.estimados_permitidos(PRE):
        return float(friccion(fut)[0])


def ctx_csv(sym):
    """ctx M1 (mismo contrato que `cargar_ctx_m1nt8_rapido`) desde el CSV de SQX. Reloj EST+07 = NY + 7 h: la fecha del CSV ES la sesión
    (cierre 17:00 NY). t = cierre del minuto en segundos UTC."""
    tk = MERCADOS[sym][1]
    D = pd.read_csv(CSV / f"{sym}-M1-.csv", dtype={"Date": np.int64, "Time": str})
    ses = D["Date"].to_numpy(np.int64)
    marca = pd.to_datetime(D["Date"].astype(str) + D["Time"], format="%Y%m%d%H:%M:%S")
    if sym in UTC:                                 # UTC -> NY -> sesión = fecha de NY + 7 h (cierre 17:00 NY), como los EST+07
        ny = marca.dt.tz_localize("UTC").dt.tz_convert("America/New_York").dt.tz_localize(None)
        ses = (ny + pd.Timedelta(hours=7)).dt.strftime("%Y%m%d").astype(np.int64).to_numpy()
    else:
        ny = marca - pd.Timedelta(hours=7)
    hora = ny.dt.floor("h"); uh, inv = np.unique(hora.to_numpy(), return_inverse=True)
    off = pd.DatetimeIndex(uh).tz_localize("America/New_York", ambiguous=True, nonexistent="shift_forward").tz_convert("UTC").tz_localize(None)
    utc = off.to_numpy()[inv] + (ny.to_numpy() - hora.to_numpy())
    t = utc.astype("datetime64[s]").astype(np.int64) + 60
    dow = pd.to_datetime(ses.astype(str), format="%Y%m%d").dayofweek.to_numpy()
    keep = (dow < 5) & (ses <= FIN)
    D, t, ses = D[keep], t[keep], ses[keep]
    o_ = np.argsort(t, kind="stable"); t, ses = t[o_], ses[o_]
    px = {k: np.round(D[c].to_numpy(float)[o_] / tk) * tk for k, c in zip("ohlc", ["Open", "High", "Low", "Close"])}
    v = D["Volume"].to_numpy(float)[o_]
    u = np.r_[True, t[1:] != t[:-1]]
    t, ses, v = t[u], ses[u], v[u]; px = {k: a[u] for k, a in px.items()}
    n = len(t); sube = px["c"] >= px["o"]
    tpx = np.column_stack([px["o"], np.where(sube, px["l"], px["h"]), np.where(sube, px["h"], px["l"]), px["c"]]).ravel()
    return dict(m1_sintetico=True, t=t, o=px["o"], h=px["h"], l=px["l"], c=px["c"], v=v, ses=ses, seg=np.zeros(n, np.int64),
                vp_px=np.zeros(0), vp_vol=np.zeros(0), vp_start=np.zeros(n + 1, np.int64), tpx=tpx,
                tstart=np.arange(n + 1, dtype=np.int64) * 4, tick=tk, ticks_por_barra=None)


def operaciones(ctx, fric_fn):
    """Regla y control (siempre compra, misma k, misma distancia de stop/objetivo, mismo fin) en DESC+REP de A5."""
    from edgelab.research import externas_escala_a5 as X, ejecucion as EJ, a5
    c = np.asarray(ctx["c"], float)
    f = max(1.0, 10000.0 / float(np.median(c)))      # enmienda v3: el piso de 0,5 pts de emitir_espaciadas no debe actuar
    cx = dict(ctx, **{x: np.asarray(ctx[x], float) * f for x in "ohlc"})
    E = X.eventos(cx, activas=DEFS)
    if not len(E): return pd.DataFrame()
    for x in ("ref", "ext", "rg", "obj", "stop"): E[x] = E[x] / f
    k = E.k.to_numpy(np.int64)
    E["ses"] = np.asarray(ctx["ses"])[k]; E["bloque"] = a5.bloques(E.ses.to_numpy())
    E = E[E.bloque.isin(["DESC", "REP"])].reset_index(drop=True)
    k = E.k.to_numpy(np.int64)
    C = E.copy(); tp = np.abs(E.obj.to_numpy() - c[k]); sl = E.rg.to_numpy()
    C["lado"] = 1; C["stop"] = c[k] - sl; C["obj"] = c[k] + tp; C["ref"] = C["obj"]; C["ext"] = C["stop"]
    sal = []
    for nombre, T in (("regla", E), ("control", C)):
        R = EJ.desenlaces(T, ctx, X.EJECUCIONES)
        rc = [x for x in R.columns if x.startswith("r_")][0]; kc = [x for x in R.columns if x.startswith("k_")][0]
        sal.append(pd.DataFrame({"tipo": nombre, "ses": R.ses, "bloque": R.bloque, "lado": R.lado, **{d: R[d].astype(bool) for d in DEFS},
                                 "R": R[rc], "riesgo": R[kc], "fric": fric_fn(c[R.k.to_numpy(np.int64)])}))
    O = pd.concat(sal, ignore_index=True)
    O["fric_R"] = O.fric / O.riesgo
    return O


def ops(sym):
    fut = MERCADOS[sym][0]; f = _fric_pts(fut)
    fn = (lambda p: f * p ** 2) if fut == "6J" else (lambda p: np.full(len(p), f))   # 6J = 1/USDJPY
    O = operaciones(ctx_csv(sym), fn); O["mercado"] = sym
    OUT.mkdir(parents=True, exist_ok=True); O.to_csv(OUT / f"{sym}.csv.gz", index=False)
    print(sym, len(O[O.tipo == "regla"]), "operaciones de la regla", flush=True)


def ops_rty(carpeta):
    from externas_estructurales_a5 import cargar_ctx_m1nt8_rapido
    from a5_campana import _fric
    f = _fric("RTY"); O = operaciones(cargar_ctx_m1nt8_rapido("RTY", 20060106, FIN, Path(carpeta)), lambda p: np.full(len(p), f))
    O["mercado"] = "RTY"; OUT.mkdir(parents=True, exist_ok=True); O.to_csv(OUT / "RTY.csv.gz", index=False); print("RTY", len(O))


def _t(x):
    x = np.asarray(x, float); x = x[~np.isnan(x)]
    return (float(x.mean() / (x.std(ddof=1) / np.sqrt(len(x)))) if len(x) > 2 and x.std() > 0 else float("nan")), len(x)


def _prueba(serie, ses):
    """t sobre las sumas por fecha de sesión (agrupa mercados que se mueven juntos)."""
    d = pd.Series(np.asarray(serie, float)).groupby(np.asarray(ses)).sum()
    t, n = _t(d.to_numpy())
    try:  # dependencia opcional fuera del lock (tests/test_dependencias_lock.py)
        from scipy.stats import norm
    except ImportError as _e:  # pragma: no cover
        raise SystemExit(f"falta {_e.name}: instalalo para usar tools/gaussian_h4_sin_forward.py") from _e
    return dict(t=t, dias=n, p=float(norm.sf(t)) if t == t else 1.0)


def _resumen(g):
    neto = g.R - g.fric_R; anio = (g.ses // 10000)
    pa = neto.groupby(anio).sum()
    return dict(n=int(len(g)), R_bruto=float(g.R.mean()), R_neto=float(neto.mean()), R_neto_costos2=float((g.R - 2 * g.fric_R).mean()),
                fric_R_mediana=float(g.fric_R.median()), n_operable=int((g.fric_R <= 0.08).sum()),
                R_neto_operable=float(neto[g.fric_R <= 0.08].mean()) if (g.fric_R <= 0.08).any() else None,
                frac_anios_pos=float((pa > 0).mean()), anios=int(len(pa)))


def leer():
    A = pd.concat([pd.read_csv(OUT / f"{s}.csv.gz") for s in MERCADOS], ignore_index=True)
    res, pr = {}, {}
    for d in DEFS:
        Rg = A[(A.tipo == "regla") & A[d]].reset_index(drop=True); Cg = A[(A.tipo == "control") & A[d]].reset_index(drop=True)
        n = len(Rg)
        pr[f"C1-{d}"] = dict(**_prueba(Rg.R - Rg.fric_R, Rg.ses), n=n)
        pr[f"C2-{d}"] = dict(**_prueba(Rg.R.to_numpy() - Cg.R.to_numpy(), Rg.ses), n=n)   # mismas filas en el mismo orden
        for k in (f"C1-{d}", f"C2-{d}"):
            if n < 1000: pr[k]["estado"] = "SIN_POTENCIA_PREVIA"
        res[d] = dict(total=_resumen(Rg), control=_resumen(Cg),
                      por_mercado={m: _resumen(g) for m, g in Rg.groupby("mercado")},
                      por_bloque={b: _resumen(g) for b, g in Rg.groupby("bloque")},
                      mitades={"hasta_2014": _resumen(Rg[Rg.ses < 20150101]), "desde_2015": _resumen(Rg[Rg.ses >= 20150101])})
    # BH q 0,10 sobre las 4 (las SIN_POTENCIA_PREVIA no se leen)
    vivas = sorted([k for k in pr if "estado" not in pr[k]], key=lambda k: pr[k]["p"]); m = len(pr)
    corte = max([i + 1 for i, k in enumerate(vivas) if pr[k]["p"] <= 0.10 * (i + 1) / m], default=0)
    for i, k in enumerate(vivas): pr[k]["bh_q10"] = i < corte
    lectura = {}
    for d in DEFS:
        c1 = pr[f"C1-{d}"].get("bh_q10", False); c2 = pr[f"C2-{d}"].get("bh_q10", False)
        lectura[d] = "PASA_C1_Y_C2" if c1 and c2 else ("PASA_C1" if c1 else ("PASA_C2" if c2 else "NO_PASA"))
    neg = all(res[d]["total"]["R_neto"] <= 0 for d in DEFS)
    global_ = "SUBE" if any(v == "PASA_C1_Y_C2" for v in lectura.values()) else ("BAJA" if neg else "SIN_CAMBIO")
    rty = None
    if (OUT / "RTY.csv.gz").exists():
        Q = pd.read_csv(OUT / "RTY.csv.gz"); rty = {d: _resumen(Q[(Q.tipo == "regla") & Q[d]]) for d in DEFS}
    out = dict(preregistro=PRE, pruebas=pr, lectura_por_variante=lectura, confianza=global_, resultados=res, rty_descriptivo=rty)
    (DIR / "RESULTADO.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(dict(pruebas=pr, lectura=lectura, confianza=global_), indent=1, ensure_ascii=False))


if __name__ == "__main__":
    a = sys.argv[1:]
    {"ops": lambda: ops(a[1]), "ops_rty": lambda: ops_rty(a[1]), "leer": leer}[a[0]]()
