#!/usr/bin/env python3
"""Generador por transferencia, primera lectura (handoff 2026-12-11 §3). Pre-registro: docs/research/transferencia_generador_20261211/PREREGISTRO.md.

Aplica SIN CAMBIOS dos mecanismos del libro a los futuros donde nunca se midieron (`edgelab.generador_prior.transferir.hipotesis`):
TESOROS_FIN_MES_LARGO → ES NQ YM RTY EMD 6E 6B GC SI HG CL NG; PRE_FOMC → ZN ZB 6E 6B SI HG CL NG. Sólo sesiones DESC de A5 (sin embargo,
nada desde 2026-10-01): el filtro se aplica a cada vela apenas se lee, antes de cualquier cálculo. Una tenencia que cruza un posible empalme
de contrato se descarta.
K68: excluye — descarta toda tenencia cuya sesión de salida reabre como posible empalme (`transferir.sesiones_con_roll`), así ninguna
tenencia aceptada cruza un roll y no hace falta ajustar.

Uso (donde esté el M1 de NT8, p. ej. la PC de Nico; no hace falta Claude):
  python tools/transferencia_generador_20261211.py                 # lee datos.ruta("M1NT8")
  python tools/transferencia_generador_20261211.py --datos <carpeta>
Escribe EVENTOS.csv.gz y RESULTADO.json en la carpeta del pre-registro e imprime las líneas para el RESULTADO.md.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from math import sqrt
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT, ROOT / "tools"):
    sys.path.insert(0, str(p))

from edgelab import costos  # noqa: E402
from edgelab.generador_prior import transferir as T  # noqa: E402
from edgelab.holdout import HOLDOUT_PRIMERA_SESION_INT, a5_bloque  # noqa: E402

PRE = "docs/research/transferencia_generador_20261211/PREREGISTRO.md"
OUT = ROOT / "docs/research/transferencia_generador_20261211"
SEMILLA = 20261211
DESDE = {"TESOROS_FIN_MES_LARGO": "2006-01-01", "PRE_FOMC": "2008-01-01"}   # PRE_FOMC: mismo comienzo que el origen


def sesiones_desc(desde=dt.date(2006, 1, 1), hasta=dt.date(2026, 9, 30)) -> set:
    out, d = set(), desde
    while d <= hasta:
        f = int(d.strftime("%Y%m%d"))
        if d.weekday() < 5 and f < HOLDOUT_PRIMERA_SESION_INT and a5_bloque(f) == "DESC": out.add(f)
        d += dt.timedelta(days=1)
    return out


def leer(path: Path, desc: set) -> pd.DataFrame:
    """Como `m1_intradia.leer_m1nt8` (índice NY sin zona), con el filtro DESC inmediatamente después de leer."""
    D = pd.read_parquet(path)
    t = pd.DatetimeIndex(D.index if "datetime" not in D else D["datetime"]).astype("datetime64[ns]")
    ny = t.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None)
    M = pd.DataFrame(dict(o=D.open.to_numpy(float), h=D.high.to_numpy(float), l=D.low.to_numpy(float), c=D.close.to_numpy(float)), index=ny)
    M = T.filtrar_desc(M, desc).sort_index()
    f = T.fecha_operativa(M.index)
    assert all(x in desc for x in np.unique(f)), "una vela fuera de DESC pasó el filtro"
    return M


def serie_mensual(X: pd.DataFrame, meses: list) -> pd.Series:
    c = X.mean(axis=1, skipna=True).dropna(); m = pd.Series(c.to_numpy(), index=c.index // 100).groupby(level=0).sum()
    return m.reindex(meses, fill_value=0.0)


def sharpe_m(s) -> float:
    s = np.asarray(s, float); sd = s.std(ddof=1); return float(s.mean() / sd * sqrt(12)) if sd > 0 else float("nan")


def placebos(X: pd.DataFrame, pool: dict, meses: list, reps: int = 2000) -> dict:
    """Dirección: signo al azar por fecha de evento. Momento (mismo lado, misma tenencia): cada evento de cada mercado se reemplaza por
    una tenencia placebo del mismo mercado sorteada del mismo año (si no hay, de cualquier año)."""
    rng = np.random.default_rng(SEMILLA); c = X.mean(axis=1, skipna=True).dropna(); mes = c.index // 100
    direc = [sharpe_m(pd.Series(c.to_numpy() * rng.choice((-1.0, 1.0), len(c)), index=mes).groupby(level=0).sum().reindex(meses, fill_value=0.0))
             for _ in range(reps)]
    mom = []
    for _ in range(reps // 4):
        Y = X.copy()
        for s in X.columns:
            pl = pool.get(s)
            if pl is None or not len(pl): Y[s] = np.nan; continue
            anio_pl = pl.index // 10000; vals = pl.to_numpy()
            for f in X.index[X[s].notna()]:
                cand = vals[anio_pl == f // 10000]; cand = cand if len(cand) else vals
                Y.at[f, s] = rng.choice(cand)
        mom.append(sharpe_m(serie_mensual(Y, meses)))
    return dict(direccion=direc, momento=mom)


def exposicion(paneles: dict, meses: list) -> float:
    """Exposición equivalente más simple: largo todos los días DESC (mismo tamaño 1/vol, sin roll), canasta por fecha, suma mensual."""
    cols = {}
    for s, P in paneles.items():
        v = T.vol20(P); r = P["cierre"] / P["cierre"].shift(1) - 1.0
        ok = P["consec"].astype(bool) & ~P["roll"].astype(bool)
        cols[s] = pd.Series((T.peso_vol(v.shift(1)) * r).where(ok).to_numpy(), index=P["fecha"].to_numpy())
    X = pd.DataFrame(cols)
    return sharpe_m(serie_mensual(X, meses))


def main(a=None):
    ap = argparse.ArgumentParser(); ap.add_argument("--datos"); ap.add_argument("--reps", type=int, default=2000); arg = ap.parse_args(a)
    from registro_global import exigir_contada
    exigir_contada(PRE)
    if arg.datos: base = Path(arg.datos)
    else:
        from datos import ruta
        base = Path(ruta("M1NT8"))
    desc = sesiones_desc()
    cal = pd.read_parquet(base / "us_market_events_calendar_2006_2026.parquet")
    fomc_por_desde = T.calendario_fomc(cal, desc, DESDE["PRE_FOMC"])
    with costos.estimados_permitidos(PRE):
        fric = {s: costos.friccion_rt_puntos(s) for s in T.UNIVERSO}
    hip = T.hipotesis(); por_mec = {}
    for m in T.MECANISMOS: por_mec[m.id] = [s for (k, s) in hip if k == m.id]
    necesarios = sorted({s for v in por_mec.values() for s in v})
    ev = {k: {} for k in por_mec}; pan_d, pan_h = {}, {}
    for s in necesarios:
        M = leer(base / f"{s}_M1_nonadj_utc.parquet", desc)
        if s in por_mec["TESOROS_FIN_MES_LARGO"]:
            P = T.panel_diario(M, s, desc); P = P[P["fecha"] >= int(DESDE["TESOROS_FIN_MES_LARGO"].replace("-", ""))]
            pan_d[s] = P; ev["TESOROS_FIN_MES_LARGO"][s] = T.eventos_fin_mes(P, fric[s])
        if s in por_mec["PRE_FOMC"]:
            P = T.panel_horario(M, s, desc); P = P[P["fecha"] >= int(DESDE["PRE_FOMC"].replace("-", ""))].reset_index(drop=True)
            pan_h[s] = P; ev["PRE_FOMC"][s] = T.eventos_pre_fomc(P, fomc_por_desde, fric[s])
        print(s, {k: int((v[s]["tipo"] == "evento").sum()) for k, v in ev.items() if s in v}, flush=True)
    filas = [e.assign(mecanismo=k, mercado=s) for k, d in ev.items() for s, e in d.items()]
    E = pd.concat(filas, ignore_index=True); assert all(a5_bloque(int(f)) == "DESC" for f in E["fecha"].unique())
    OUT.mkdir(parents=True, exist_ok=True); E.to_csv(OUT / "EVENTOS.csv.gz", index=False)

    from edgelab.research import diagnostico_grilla as G
    from edgelab.research import lectura_dos_preguntas as L
    res, series, fuentes = {}, {}, {}
    for k, d in ev.items():
        r = T.medir_mecanismo(d, por_mec[k]); X = T.matriz_eventos(d)
        desde = int(DESDE[k][:4]) * 100 + 1
        meses = sorted({f // 100 for f in desc if f // 100 >= desde})
        sm = serie_mensual(X, meses); series[k] = sm.to_numpy()
        pool = {s: e[e["tipo"] == "placebo"].set_index("fecha")["r_neto"] for s, e in d.items()}
        pl = placebos(X, pool, meses, arg.reps); real = sharpe_m(sm)
        paneles = pan_d if k == "TESOROS_FIN_MES_LARGO" else pan_h
        fuentes[k] = L.pregunta_fuente(real, pl["direccion"], pl["momento"], exposicion({s: paneles[s] for s in X.columns}, meses))
        ops = E[(E["mecanismo"] == k) & (E["tipo"] == "evento")].assign(R=lambda x: x["r_neto"], mes=lambda x: x["fecha"] // 100)
        r.update(sharpe_mensual=real, meses=len(meses), frecuencia=G.frecuencia(ops, len(meses)), episodios=G.episodios(ops))
        res[k] = r
    gana = L.leer_familia(series, no_usados_para_elegir=True, q=0.10)
    for k in res:
        res[k]["pregunta_1"] = gana[k]; res[k]["pregunta_2"] = fuentes[k]
        res[k]["decision"] = L.decidir(gana[k], fuentes[k], prior_economico=True)
    out = dict(preregistro=PRE, hipotesis=[list(h) for h in hip], sesiones_desc=len(desc), friccion_rt_puntos=fric, resultados=res)
    (OUT / "RESULTADO.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    for k, r in res.items():
        c = r["canasta_neta"]; g = r["ganancia_n"]
        print(f"\n== {k}: canasta neta media {c['media']:+.5f} (t {c['t']:.2f}, p {c['p']:.4f}, {c['n_fechas']} fechas), Sharpe mensual "
              f"{r['sharpe_mensual']:.2f}; N efectivo {g.get('n_efectivo_autovalores'):.2f} de {g.get('mercados')} mercados, ganancia {g.get('ganancia'):.2f}")
        fr = r['frecuencia']; print(fr.get('linea', fr) if isinstance(fr, dict) else fr)
        print(f"Lectura en dos preguntas: {k} → P1 {r['pregunta_1'].get('estado')}, P2 {r['pregunta_2'].get('fuente')}, decisión {r['decision']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
