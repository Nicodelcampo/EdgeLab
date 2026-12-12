#!/usr/bin/env python3
"""Arma el script autocontenido del «mapa de potencia y N efectivo por clase» (segunda ronda del generador, 2026-12-11) para un notebook
privado de Kaggle sobre `nicolasbuttaro/edgelab-nt8-m1-futuros`.

Es calibración del PROCESO, no prueba de ninguna regla: mide cuánta información independiente da cada canasta de mercados (N efectivo,
ganancia de varianza) y qué potencia tiene una prueba de evento según frecuencia, canasta y efecto, plantando el efecto sobre ruido real
con el signo de cada fecha sorteado. No evalúa ningún mecanismo ni produce desenlaces: no va al contador global (igual que el banco de
señales plantadas, PR 210). Plan escrito antes de correr: docs/research/generador_ronda2_20261211/PLAN_CALIBRACION.md.

Datos: sólo sesiones DESC de A5 hasta 2026-09-30, filtradas en pyarrow por tramos antes de llegar a pandas y con `assert` por sesión.
K68: excluye — descarta el retorno de toda sesión con empalme sospechoso que detecta `roll_nt8` (`sesiones_con_roll` del mapa de potencia, criterio de PR 205): ningún salto de roll entra en un retorno.

  python tools/kaggle_mapa_potencia_20261211.py > /tmp/mapa.py
"""
from __future__ import annotations

import ast
import datetime as dt
import inspect
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from edgelab.holdout import HOLDOUT_PRIMERA_SESION_INT, a5_bloque  # noqa: E402
from edgelab.metasimu import roll_nt8  # noqa: E402

PALABRAS_VEDADAS = re.compile(r"hold\s*out|termina[l]|sellad", re.I)
CLASE = {**{s: "Equity_US" for s in ("ES", "NQ", "YM", "RTY", "EMD")}, **{s: "Rates" for s in ("ZN", "ZB")},
         **{s: "FX" for s in ("6E", "6B")}, **{s: "Metals" for s in ("GC", "SI", "HG")}, **{s: "Energy" for s in ("CL", "NG")}}


def tramos_desc(desde=dt.date(2006, 1, 1), hasta=dt.date(2026, 9, 30)) -> list:
    out, d, cur = [], desde, None
    while d <= hasta:
        f = int(d.strftime("%Y%m%d"))
        if d.weekday() < 5:
            if f < HOLDOUT_PRIMERA_SESION_INT and a5_bloque(f) == "DESC":
                cur = [f, f] if cur is None else [cur[0], f]
            elif cur is not None:
                out.append(cur); cur = None
        d += dt.timedelta(days=1)
    if cur is not None: out.append(cur)
    return out


def fuente(mod, quitar=()) -> str:
    arbol = ast.parse(inspect.getsource(mod))
    for n in ast.walk(arbol):
        if isinstance(n, (ast.Module, ast.FunctionDef)) and n.body and isinstance(n.body[0], ast.Expr) \
                and isinstance(getattr(n.body[0], "value", None), ast.Constant) and isinstance(n.body[0].value.value, str):
            n.body = n.body[1:] or [ast.Pass()]
    arbol.body = [n for n in arbol.body if not (isinstance(n, ast.FunctionDef) and n.name in quitar)]
    return ast.unparse(arbol)


CUERPO = r'''
import datetime as dt, glob, json, os, sys, types
from math import sqrt
import numpy as np, pandas as pd, pyarrow as pa, pyarrow.dataset as pds, pyarrow.parquet as pq
from scipy import stats

def _modulo(nombre, src):
    m = types.ModuleType(nombre); sys.modules[nombre] = m; exec(compile(src, nombre, "exec"), m.__dict__); return m
for p in ("edgelab", "edgelab.metasimu"): sys.modules.setdefault(p, types.ModuleType(p))
R = _modulo("edgelab.metasimu.roll_nt8", SRC_ROLL)

SEMILLA = 20261211
OUT = os.environ.get("SALIDA", "/kaggle/working"); ENTRADA = os.environ.get("ENTRADA", "/kaggle/input")
REPS = int(os.environ.get("REPS", "1000"))

def sesiones_desc():
    out = set()
    for a, b in TRAMOS:
        d = dt.date(a // 10000, a // 100 % 100, a % 100); h = dt.date(b // 10000, b // 100 % 100, b % 100)
        while d <= h:
            if d.weekday() < 5: out.add(int(d.strftime("%Y%m%d")))
            d += dt.timedelta(days=1)
    return out

def _utc(f, hh):
    d = pd.Timestamp(str(f)) + pd.Timedelta(hours=hh)
    return d.tz_localize("America/New_York").tz_convert("UTC").tz_localize(None)

def fecha_operativa(idx):
    t = idx + pd.Timedelta(hours=6); return (t.year * 10000 + t.month * 100 + t.day).to_numpy()

def leer(path, desc):
    sch = pq.read_schema(path); meta = json.loads((sch.metadata or {}).get(b"pandas", b"{}") or b"{}")
    idx = [c for c in meta.get("index_columns", []) if isinstance(c, str)]
    col = "datetime" if "datetime" in sch.names else (idx[0] if idx else None)
    typ = sch.field(col).type; campo = pds.field(col); expr = None
    for a, b in TRAMOS:
        ini = pa.scalar(_utc(a, -6).value, type=pa.timestamp("ns")).cast(typ); fin = pa.scalar(_utc(b, 18).value, type=pa.timestamp("ns")).cast(typ)
        e = (campo >= ini) & (campo < fin); expr = e if expr is None else (expr | e)
    D = pds.dataset(path, format="parquet").to_table(filter=expr, columns=[c for c in (col, "open", "high", "low", "close") if c in sch.names]).to_pandas()
    t = pd.DatetimeIndex(D[col] if col in D.columns else D.index)
    if t.tz is not None: t = t.tz_convert("UTC").tz_localize(None)
    ny = t.astype("datetime64[ns]").tz_localize("UTC").tz_convert("America/New_York").tz_localize(None)
    M = pd.DataFrame(dict(o=D.open.to_numpy(float), h=D.high.to_numpy(float), l=D.low.to_numpy(float), c=D.close.to_numpy(float)), index=ny)
    M = M[np.isin(fecha_operativa(M.index), np.fromiter(desc, int))].sort_index()
    assert set(np.unique(fecha_operativa(M.index))) <= desc, "una vela fuera de DESC paso el filtro"
    return M

def sesiones_con_roll(M, s):
    meses, (d0, d1) = R.CALENDARIO[s]
    r = R.reaperturas(M); r = r[r["horas"] < 96]
    med = float(np.median(np.abs(r.loc[r["tipo"] == "larga", "salto"]))) if (r["tipo"] == "larga").any() else 0.0
    v = r[r.index.month.isin(meses) & (r.index.day >= d0) & (r.index.day <= d1)]
    sosp = v[(v["tipo"] == "anomala") | ((v["tipo"] == "larga") & (v["salto"].abs() >= R.K_MEDIANA * (med or 1e-12)))]
    return set(fecha_operativa(pd.DatetimeIndex(sosp.index)).tolist())

def siguiente_desc(desc):
    orden = sorted(desc); prev = {}
    for a, b in zip(orden[:-1], orden[1:]):
        da = dt.date(a // 10000, a // 100 % 100, a % 100); db = dt.date(b // 10000, b // 100 % 100, b % 100)
        habiles = sum(1 for k in range(1, (db - da).days) if (da + dt.timedelta(days=k)).weekday() < 5)
        if habiles <= 1 and (db - da).days < 6: prev[b] = a          # consecutivas salvo un feriado
    return prev

def z_diario(M, s, desc, prev):
    f = fecha_operativa(M.index); c = pd.Series(M["c"].to_numpy(), index=f).groupby(level=0).last()
    roll = sesiones_con_roll(M, s)
    r = {}
    for b, v in c.items():
        a = prev.get(b)
        if a is None or a not in c.index or b in roll: continue
        r[b] = v / c[a] - 1.0
    r = pd.Series(r).sort_index()
    vol = r.rolling(20, min_periods=15).std().shift(1)
    return (r / vol).replace([np.inf, -np.inf], np.nan).dropna(), r

def n_efectivo(C):
    C = np.asarray(C, float); C = np.nan_to_num(C); lam = np.clip(np.linalg.eigvalsh(C), 0, None)
    return float(lam.sum() ** 2 / (lam ** 2).sum()) if (lam ** 2).sum() > 0 else float("nan")

def canasta_info(Z, cols):
    X = Z[cols]; C = X.corr(min_periods=250).to_numpy()
    comp = X.dropna(); g = float(comp.var(ddof=1).mean() / comp.mean(axis=1).var(ddof=1)) if len(comp) > 30 else float("nan")
    rho = C[np.triu_indices(len(cols), 1)] if len(cols) > 1 else np.array([])
    return dict(mercados=cols, n_efectivo=n_efectivo(C) if len(cols) > 1 else 1.0, ganancia_varianza=g if len(cols) > 1 else 1.0,
                rho_media=float(np.nanmean(rho)) if len(rho) else None, dias_completos=int(len(comp)))

def potencia(Z, cols_canasta, cols_efecto, frec_mes, d, meses, rng, reps):
    fechas = Z.index.to_numpy(); mes_de = fechas // 100
    por_mes = {m: fechas[mes_de == m] for m in meses}
    det = 0; sh = []
    for _ in range(reps):
        ev = []
        for m in meses:
            pool = por_mes[m]
            if not len(pool): continue
            k = rng.poisson(frec_mes)
            if k: ev.extend(rng.choice(pool, size=min(k, len(pool)), replace=False))
        if len(ev) < 6: continue
        ev = np.array(sorted(ev)); X = Z.loc[ev, cols_canasta].to_numpy(copy=True)
        signo = rng.choice((-1.0, 1.0), len(ev))[:, None]; X = X * signo
        if cols_efecto:
            mask = np.isin(np.array(cols_canasta), np.array(cols_efecto)); X[:, mask] += d
        b = np.nanmean(X, axis=1); ok = np.isfinite(b)
        s = pd.Series(b[ok], index=ev[ok] // 100).groupby(level=0).sum().reindex(meses, fill_value=0.0).to_numpy()
        sd = s.std(ddof=1)
        if sd <= 0: continue
        t = s.mean() / sd * sqrt(len(s)); det += t > stats.t.ppf(0.95, len(s) - 1); sh.append(s.mean() / sd * sqrt(12))
    return dict(potencia=det / reps, sharpe_anual_mediano=float(np.median(sh)) if sh else None)

def main():
    t0 = dt.datetime.now(dt.timezone.utc)
    arch = glob.glob(ENTRADA + "/**/*_M1_nonadj_utc.parquet", recursive=True)
    if not arch: raise SystemExit("no encuentro los parquet M1 en " + ENTRADA)
    base = os.path.dirname(arch[0]); desc = sesiones_desc(); prev = siguiente_desc(desc)
    print("sesiones DESC", len(desc), flush=True)
    Zs, Rs = {}, {}
    for s in CLASE:
        p = os.path.join(base, f"{s}_M1_nonadj_utc.parquet")
        if not os.path.exists(p): print("falta", s, flush=True); continue
        M = leer(p, desc); z, r = z_diario(M, s, desc, prev); Zs[s] = z; Rs[s] = r
        print(s, len(M), "velas,", len(z), "dias", flush=True); del M
    Z = pd.DataFrame(Zs).sort_index(); Z = Z[Z.index >= 20080101]
    assert set(Z.index) <= desc
    Z = Z.clip(-8, 8)
    clases = sorted(set(CLASE[s] for s in Z.columns))
    canastas = {f"clase:{c}": [s for s in Z.columns if CLASE[s] == c] for c in clases}
    canastas["todas"] = list(Z.columns)
    canastas["una_por_clase"] = [next(s for s in Z.columns if CLASE[s] == c) for c in clases]
    info = {k: canasta_info(Z, v) for k, v in canastas.items()}
    corr = Z.corr(min_periods=250).round(3)
    meses = sorted({f // 100 for f in Z.index})
    rng = np.random.default_rng(SEMILLA); pot = []
    escenarios = []
    for frec in (0.4, 1.0, 4.0, 20.0):
        for d in (0.05, 0.10, 0.20):
            for s in ("NQ", "6E", "CL", "GC", "ZN"):
                escenarios.append(("un_mercado:" + s, [s], [s], frec, d))
            for c in clases:
                cols = canastas[f"clase:{c}"]
                if len(cols) > 1: escenarios.append((f"misma_clase:{c}", cols, cols, frec, d))
            escenarios.append(("todas_efecto_en_todas", canastas["todas"], canastas["todas"], frec, d))
            escenarios.append(("todas_efecto_solo_Equity", canastas["todas"], canastas["clase:Equity_US"], frec, d))
            escenarios.append(("todas_efecto_solo_FX", canastas["todas"], canastas["clase:FX"], frec, d))
            escenarios.append(("nulo_todas", canastas["todas"], [], frec, d))
    for nombre, cols, efc, frec, d in escenarios:
        r = potencia(Z, cols, efc, frec, d, meses, rng, REPS if frec < 10 else REPS // 2)
        pot.append(dict(escenario=nombre, eventos_por_mes=frec, efecto_desvios=d, **r))
        print(nombre, frec, d, r, flush=True)
    out = dict(sesiones_desc=len(desc), dias=int(len(Z)), meses=len(meses), desde=int(Z.index.min()), hasta=int(Z.index.max()),
               canastas=info, correlacion=corr.to_dict(), potencia=pot, reps=REPS,
               segundos=(dt.datetime.now(dt.timezone.utc) - t0).total_seconds())
    txt = json.dumps(out, indent=1, ensure_ascii=False, default=float)
    open(os.path.join(OUT, "MAPA_POTENCIA.json"), "w", encoding="utf-8").write(txt)
    print("MAPA_JSON_INICIO"); print(txt); print("MAPA_JSON_FIN")

if __name__ == "__main__":
    main()
'''


def _cadena(nombre: str, src: str) -> str:
    assert "'''" not in src, nombre
    return f"{nombre} = r'''\n{src}\n'''"


def armar() -> str:
    cab = ["# EdgeLab: mapa de potencia y N efectivo por clase (calibracion del proceso, 2026-12-11).",
           "# Generado por tools/kaggle_mapa_potencia_20261211.py; no editar a mano.",
           f"TRAMOS = {json.dumps(tramos_desc())}", f"CLASE = {json.dumps(CLASE)}",
           _cadena("SRC_ROLL", fuente(roll_nt8, ("detectar_rolls", "ajustar")))]
    txt = "\n".join(cab) + "\n" + CUERPO
    malas = PALABRAS_VEDADAS.findall(txt)
    if malas: raise SystemExit(f"el script menciona palabras que el puente rechaza: {sorted(set(malas))}")
    return txt


if __name__ == "__main__":
    sys.stdout.write(armar())
